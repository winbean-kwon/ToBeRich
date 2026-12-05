"""Tests on synthetic inputs only. Run: python3 -m rlpf_eval selftest

The expected outcomes are written here; they test the software, not any method. Ten validity-check cases repeat
the worked examples of Appendix B.3. Regression tests against the thesis scripts run only inside the repository."""
import os
import sys

import numpy as np
import pandas as pd

from .checks import check_alignment, check_cost, check_future, hand_cost_factor, perturb_csv_lines
from .score import align_weights, decide, one_over_n, returns, score, simulate

C = 0.001
_results = []


def case(name, got, expected):
    _results.append((name, bool(got) == bool(expected)))
    print(("ok   " if bool(got) == bool(expected) else "FAIL ") + name)


# ---------------- synthetic market and implementations (as in the B.3 worked examples)
def synth(seed=0, T=300, N=5):
    rng = np.random.default_rng(seed)
    d = pd.bdate_range("2020-01-01", periods=T).strftime("%Y-%m-%d")
    return {"S%d" % i: pd.DataFrame({"date": d, "close": 100 * np.exp(np.cumsum(rng.normal(0, .01, T)))}) for i in range(N)}


def drop3(files, k="S1"):
    g = dict(files); g[k] = files[k].drop(index=range(50, 53)).reset_index(drop=True); return g


def load_by_date(files):
    return pd.concat({k: f.set_index("date")["close"] for k, f in files.items()}, axis=1).sort_index().ffill()


def load_by_row(files):
    n = min(len(f) for f in files.values())
    return pd.DataFrame({k: f["close"].values[:n] for k, f in files.items()}, index=files["S0"]["date"].values[:n])


def softmax(z):
    e = np.exp(z.sub(z.max(axis=1), axis=0)); return e.div(e.sum(axis=1), axis=0)


momentum = lambda px: softmax(20 * px.pct_change(5).fillna(0))
peek = lambda px: softmax(20 * px.pct_change().shift(-1).fillna(0))


def fitted_on_all(px_all):
    s = np.log(px_all.iloc[-1] / px_all.iloc[0])
    return lambda px: softmax(pd.DataFrame(np.tile(s.values, (len(px), 1)), index=px.index, columns=px.columns))


def env_ok(w, R, c):
    v, hold = 1.0, np.zeros(w.shape[1])
    for x, r in zip(w, R):
        v *= (1 - c * np.abs(x - hold).sum()) * (1 + x @ r); hold = x * (1 + r) / (1 + x @ r)
    return v


def env_target_diff(w, R, c):
    v, prev = 1.0, np.zeros(w.shape[1])
    for x, r in zip(w, R):
        v *= (1 - c * np.abs(x - prev).sum() / 2) * (1 + x @ r); prev = x
    return v


def validity_cases():
    rng = np.random.default_rng(1)
    raw = synth(); bad = drop3(raw)
    days = [raw["S0"]["date"][i] for i in (100, 150, 200, 250)]
    fut = lambda r, l, p: check_future(r, l, p, days, rng)
    case("alignment | correct files: passed", check_alignment(raw) == [], True)
    case("alignment | three days missing in one file: detected", check_alignment(bad) == [], False)
    case("future | joined by date, past returns: passed", fut(raw, load_by_date, momentum), True)
    case("future | next-day return as input: detected", fut(raw, load_by_date, peek), False)
    case("future | missing days joined by row: detected", fut(bad, load_by_row, momentum), False)
    case("future | missing days joined by date: passed", fut(bad, load_by_date, momentum), True)
    case("future | leakage only in training: NOT detected (known limit)",
         fut(raw, load_by_date, fitted_on_all(load_by_date(raw))), True)
    case("cost | charged on drifted turnover: passed", check_cost(env_ok), True)
    case("cost | configured but never charged: detected", check_cost(lambda w, R, c: env_ok(w, R, 0.0)), False)
    case("cost | turnover counted at half: detected", check_cost(env_target_diff), False)
    # lag-1 labels: rows dated by the return's end date; a one-day lookahead must still be caught
    lagged = lambda px: peek(px).shift(1).fillna(1.0 / px.shape[1])
    case("future | lag-1 labels, next-day input, lag=1: detected",
         check_future(raw, load_by_date, lagged, days, rng, lag=1), False)
    case("future | same policy checked with the wrong lag (0): missed",
         check_future(raw, load_by_date, lagged, days, rng, lag=0), True)


def scorer_cases():
    rng = np.random.default_rng(2)
    d = pd.bdate_range("2019-01-01", periods=253).strftime("%Y-%m-%d")
    px = pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(0, .01, (253, 4)), 0)), index=d, columns=list("ABCD"))
    R = returns(px)
    # hand-calculated two-day example
    W = np.array([[0, 0], [1, 0], [0.5, 0.5]]); RR = np.array([[0, 0], [.1, 0], [0, .2]])
    net, tau = simulate(W, RR, C)
    hand1 = (1 - C * 1.0) * 1.1 - 1
    drift = np.array([1.0, 0.0])                      # after day 1 all in A
    hand2 = (1 - C * np.abs(np.array([.5, .5]) - drift).sum()) * 1.1 - 1
    case("simulate | hand-calculated cost, cash start", np.allclose(net[1:], [hand1, hand2], atol=1e-15), True)
    # labels: decision vs return_end give the same W
    wrnd = pd.DataFrame(rng.dirichlet(np.ones(5), 253)[:, :4], index=d, columns=list("ABCD"))
    wret = wrnd.shift(1)                              # same decisions, labelled by the date the return ends
    case("align | decision and return_end layouts agree",
         np.allclose(align_weights(wrnd, R, "decision"), align_weights(wret, R, "return_end")), True)
    case("align | wrong label shifts the decisions",
         np.allclose(align_weights(wrnd, R, "decision"), align_weights(wrnd, R, "return_end")), False)
    wdec = pd.DataFrame(np.full((253, 4), .25), index=d, columns=list("ABCD"))
    try:
        align_weights(wdec * 1.5, R); ok = False
    except ValueError:
        ok = True
    case("align | leverage rejected", ok, True)
    # 1/N against itself: zero difference, undetermined
    rep = score(px, [dict(name="W%d" % i, start=d[0], end=d[-1], runs=[wdec] * 5) for i in range(5)], c=C)
    case("score | 1/N vs 1/N: difference 0", abs(rep["decision"]["diff_pp"]) < 1e-9, True)
    case("score | 1/N vs 1/N: undetermined", rep["decision"]["decision"] == "undetermined", True)
    rep3 = score(px, [dict(name="W", start=d[0], end=d[-1], runs=[wdec])], c=C)
    case("score | fewer than five windows: no decision", rep3["decision"]["decision"].startswith("not_applicable"), True)
    # buy-and-hold comparator charges only the first purchase
    Wb = one_over_n(R.to_numpy(), "buy_hold"); _, tb = simulate(Wb, R.to_numpy(), C)
    case("one_over_n | buy-and-hold turnover only on day one", abs(tb[1] - 1) < 1e-12 and tb[2:].max() < 1e-12, True)
    # decision rule on synthetic differences
    g = np.random.default_rng(0)
    mk = lambda mu, sd: [g.normal(mu / 252, sd, n) for n in (251, 252, 251, 249, 251)]
    case("decide | +20%/yr, low noise: better", decide(mk(.20, .001))["decision"] == "better", True)
    case("decide | zero mean: undetermined", decide(mk(0, .003))["decision"] == "undetermined", True)
    r = decide(mk(-.20, .001))
    case("decide | -20%/yr: undetermined, below (descriptive)", r["decision"] == "undetermined" and r["below_descriptive"]
         and r["blocks"] == 60, True)
    # text-level perturbation keeps earlier lines byte-identical
    lines = ["date,x\n", "2020-01-01,1.0\n", "2020-01-02,2.0\n"]
    new, n = perturb_csv_lines(lines, "2020-01-01", 0, [1], np.random.RandomState(0))
    case("perturb_csv_lines | rows <= t byte-identical", new[:2] == lines[:2] and n == 1 and new[2] != lines[2], True)


def regression_cases():
    """Agreement with the scripts used in the thesis (inside the repository only)."""
    rep = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "replication"))
    if not os.path.exists(os.path.join(rep, "finrl_t3_run.py")):
        print("skip regression (repository scripts not found)"); return
    sys.path.insert(0, rep)
    import finrl_t3_run as T
    g = np.random.default_rng(3)
    R = g.normal(0, .01, (200, 6)); R[0] = 0
    W = g.dirichlet(np.ones(7), 200)[:, :6]        # with cash
    a, ta = simulate(W, R, C); b, tb = T.u1_returns(W, R, C)
    case("regression | simulate == finrl_t3_run.u1_returns", np.allclose(a, b, atol=1e-15) and np.allclose(ta, tb), True)
    case("regression | one_over_n daily == baseline_weights",
         np.allclose(one_over_n(R, "daily"), T.baseline_weights(R, "daily")), True)
    try:
        import finrl_v01_pilot as P
    except Exception as e:                            # needs scipy and the FinRL path only for import
        print("skip decide regression:", type(e).__name__); return
    D = [g.normal(.0002, .004, n) for n in (251, 252, 251, 249, 251)]
    x, y = decide(D), P.decide(D)
    case("regression | decide == finrl_v01_pilot.decide",
         np.isclose(x["lo_pp"], y["lo_pp"]) and np.isclose(x["hi_pp"], y["hi_pp"])
         and (x["decision"] == "better") == (y["decision"] == "나음"), True)


def run():
    validity_cases(); scorer_cases(); regression_cases()
    bad = [n for n, ok in _results if not ok]
    print("%d/%d as expected" % (len(_results) - len(bad), len(_results)))
    if bad:
        raise SystemExit(1)
