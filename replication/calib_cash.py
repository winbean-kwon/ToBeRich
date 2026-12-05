# -*- coding: utf-8 -*-
"""Stress test of the frozen v0.1 decision rule for cash-holding and concentrated no-skill portfolios.
Rules: notes/calib_cash_prereg.md. Reuses replication/benchmark_passline.py (frozen, not modified).
No file of a trained policy is read.

    python3 replication/calib_cash.py selftest
    python3 replication/calib_cash.py synth          # synthetic markets only (operation check)
    ~/f4work/wavecorr/p37/bin/python replication/calib_cash.py run   # real prices, once
Python 3.7 compatible.
"""
import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import benchmark_passline as bp  # noqa: E402

OUT = os.path.join(HERE, "calib_cash.json")
SEED = 20261207
W_GRID, S_MAIN = (3, 5, 8, 12), 5
DELTAS = (0.0236, 0.05, 0.10, 0.15, 0.20, 0.30)   # verdict uses 0.05; the rest are descriptive
M_A, M_B = 400, 100            # markets: null (a) for the criterion, null (b) descriptive
POOL_N, TRIALS = 100, 100      # as in benchmark_passline null_run
FP_MAX, POWER_MIN = 0.05, 0.80
CRIT = ("cash_fixed", "cash_monthly", "expo_monthly", "conc_fixed")
B, NB = bp.B, bp.NB


def block_weights(T, n, rng, shape, expo):
    """New weights every 21 days. shape: 'dir1' (Dirichlet 1) or 'ew'; expo: exposure U(0,1) per block."""
    k = T // B
    w = rng.dirichlet(np.ones(n), k) if shape == "dir1" else np.full((k, n), 1.0 / n)
    e = rng.uniform(0, 1, k) if expo else np.ones(k)
    return np.repeat(w * e[:, None], B, axis=0)


def path_log(R, w):
    """Log returns of a daily weight path w(T, n) (cash = 1 - sum w, earning 0), cost on drifted turnover;
    row i of w is applied to R[i]. The first purchase is not charged (as in benchmark_passline)."""
    g = (R * w).sum(1)
    d = w * (1 + R) / (1 + g)[:, None]
    nxt = np.vstack([w[1:], w[-1:]])
    return np.log1p(g) + np.log1p(-bp.C * np.abs(d - nxt).sum(1))


def trend_weights(R, look=63, low=0.2):
    """Descriptive: 1/N with exposure 1 if the 1/N log return of the previous 63 days is positive, else 0.2.
    Uses only days before i for the weight applied to R[i]."""
    n = R.shape[1]
    c = np.r_[0.0, np.cumsum(np.log1p(R.mean(1)))]
    past = np.array([c[i] - c[max(0, i - look)] for i in range(len(R))])
    e = np.where(np.arange(len(R)) >= look, np.where(past > 0, 1.0, low), 1.0)
    return np.repeat(e[:, None], n, axis=1) / n


def deviation(w):
    """Mean half L1 distance from 1/N, counting cash as a position (1/N holds no cash)."""
    n = w.shape[-1]
    cash = 1 - w.sum(-1)
    return float(np.mean(0.5 * (np.abs(w - 1.0 / n).sum(-1) + cash)))


def analyse(R, trials, pool_n, seed):
    rng = np.random.default_rng([SEED, seed])
    total = len(R) // (B * NB)
    R = R[len(R) - total * B * NB:]
    T, n = R.shape
    ew = bp.ew_log(R)
    classes, dev = {}, {}
    # fixed weights with a constant cash share e ~ U(0.1, 0.9)
    wc = rng.dirichlet(np.ones(n), pool_n) * rng.uniform(0.1, 0.9, (pool_n, 1))
    p = bp.blocks(bp.fixed_log(R, wc) - ew[:, None], total)
    dev["cash_fixed"] = deviation(wc)
    for kind in ("same_all", "same_seeds", "same_windows", "indep"):
        classes["cash_fixed_" + kind] = (kind, p)
    # concentrated, fully invested (Dirichlet 0.1)
    wk = rng.dirichlet(np.full(n, 0.1), pool_n)
    p = bp.blocks(bp.fixed_log(R, wk) - ew[:, None], total)
    dev["conc_fixed"] = deviation(wk)
    for kind in ("same_all", "same_seeds", "same_windows", "indep"):
        classes["conc_fixed_" + kind] = (kind, p)
    # weights and exposure redrawn every 21 days; exposure-only timing with the 1/N shape
    for name, shape in (("cash_monthly", "dir1"), ("expo_monthly", "ew")):
        ws = [block_weights(T, n, rng, shape, True) for _ in range(pool_n)]
        m = np.stack([path_log(R, w) for w in ws], 1)
        dev[name] = float(np.mean([deviation(w) for w in ws[:20]]))
        for kind in ("same_all", "same_windows"):
            classes[name + "_" + kind] = (kind, bp.blocks(m - ew[:, None], total))
    # descriptive single paths (not in the criterion)
    wt = trend_weights(R)
    classes["trend_timing"] = ("same_all", bp.blocks((path_log(R, wt) - ew)[:, None], total))
    dev["trend_timing"] = deviation(wt)
    classes["all_cash"] = ("same_all", bp.blocks((-ew)[:, None], total))
    rows = []
    for W in [w for w in W_GRID if w <= total]:
        for cname, (kind, pool) in classes.items():
            D = bp.draw(kind, pool, rng, S_MAIN, W, total, trials)
            net = D - pool.mean()
            for r, f in bp.RULES.items():
                row = dict(rule=r, W=W, S=S_MAIN, cls=cname, fp=float(f(D).mean()))
                for d in DELTAS:
                    row["power_%s" % d] = float(f(net + d / NB).mean())
                rows.append(row)
    return pd.DataFrame(rows), total, dev


def null_b(R):
    """Zero-premium null: every asset's arithmetic mean set to 0, then the same block resampling."""
    return R - R.mean(0)


def run_markets(R, markets, offset, zero_premium=False):
    days = len(R) // (B * NB) * (B * NB)
    out, devs = [], []
    for m in range(markets):
        rng = np.random.default_rng([bp.RNG, 7, offset + m])
        base = null_b(R) if zero_premium else R
        d, total, dev = analyse(bp.null_market(base, rng, days), TRIALS, POOL_N, offset + m)
        out.append(d); devs.append(dev)
    g = pd.concat(out).groupby(["rule", "W", "S", "cls"])
    df = g.mean()
    df["fp_se"] = g["fp"].std() / np.sqrt(markets)
    dev = {k: float(np.mean([x[k] for x in devs])) for k in devs[0]}
    return df.reset_index(), total, dev


def family(c):
    for f in CRIT:
        if c.startswith(f):
            return f
    return None


def summarise(df):
    """Per rule and W: largest acceptance and smallest power over the criterion classes, and per family."""
    df = df.assign(fam=df.cls.map(family))
    crit = df[df.fam.notnull()]
    p236, p5 = "power_%s" % bp.DELTAS[0], "power_%s" % bp.DELTAS[1]
    g = crit.groupby(["rule", "W"]).agg({"fp": "max", p236: "min", p5: "min"}).reset_index()
    g = g.rename(columns={"fp": "fp_max", p236: "p236", p5: "p5"})          # pandas 0.24 compatible
    fam = crit.groupby(["rule", "W", "fam"]).agg({"fp": "max", p5: "min"}).reset_index()
    fam = fam.rename(columns={"fp": "fp_max", p5: "p5"})
    return g, fam


def mde(df):
    """Descriptive: per rule, W and family, the smallest tested advantage with minimum power >= 80% (None if none)."""
    df = df.assign(fam=df.cls.map(family))
    out = []
    for (r, W, f), x in df[df.fam.notnull()].groupby(["rule", "W", "fam"]):
        hit = [d for d in DELTAS if x["power_%s" % d].min() >= POWER_MIN]
        out.append(dict(rule=r, W=int(W), fam=f, mde=hit[0] if hit else None))
    return out


def verdict(g):
    """Pre-registered classification for rule 'both', W = 5, S = 5."""
    r = g[(g.rule == "both") & (g.W == 5)].iloc[0]
    fp_ok, pw_ok = bool(r.fp_max <= FP_MAX), bool(r.p5 >= POWER_MIN)
    code = {(True, True): "V1", (True, False): "V2", (False, True): "V3", (False, False): "V4"}[(fp_ok, pw_ok)]
    return dict(code=code, fp_max=float(r.fp_max), power5_min=float(r.p5), power236_min=float(r.p236))


def selftest():
    rng = np.random.default_rng(0)
    R = rng.normal(0.0004, 0.01, (B * NB * 2, 6))
    w = np.full_like(R, 1 / 6)
    a = path_log(R, w); b = bp.ew_log(R)
    assert np.allclose(a[:-1], b[:-1]), "1/N path must equal ew_log"
    assert np.allclose(path_log(R, np.zeros_like(R)), 0.0), "all cash earns 0"
    wf = rng.dirichlet(np.ones(6), 3) * 0.5
    fx = bp.fixed_log(R, wf)
    for k in range(3):
        assert np.allclose(path_log(R, np.repeat(wf[k:k + 1], len(R), 0)), fx[:, k]), "fixed path == fixed_log"
    wt = trend_weights(R)
    R2 = R.copy(); R2[300:] *= -3                       # changing the future must not change earlier weights
    assert np.allclose(trend_weights(R2)[:301], wt[:301])
    assert abs(deviation(np.full((2, 6), 1 / 6))) < 1e-12 and abs(deviation(np.zeros((1, 6))) - 1.0) < 1e-12
    g = pd.DataFrame([dict(rule="both", W=5, fp_max=0.02, p236=0.3, p5=0.85)])
    assert verdict(g)["code"] == "V1"
    assert verdict(g.assign(p5=0.5))["code"] == "V2" and verdict(g.assign(fp_max=0.2))["code"] == "V3"
    print("selftest ok")


def main(mode):
    if mode == "selftest":
        selftest(); return
    if mode == "synth":
        R = bp.synth_returns(np.random.default_rng(5))
        df, total, dev = run_markets(R, 5, 10_000)
        g, fam = summarise(df)
        print(g.round(3).to_string()); print(fam.round(3).to_string()); print(dev)
        print([m for m in mde(df) if m["rule"] == "both"])
        return
    if mode == "drysynth":          # same code path as run, synthetic market, small sizes, temp output
        full(bp.synth_returns(np.random.default_rng(6)), 28, ["synthetic"], "/tmp/calib_cash_dry.json", 2, 2, 50)
        return
    assert mode == "run" and not os.path.exists(OUT), "already run"
    R, n, span = bp.real_returns()
    assert n == 28, n
    full(R, n, span, OUT, M_A, M_B, 4000)


def full(R, n, span, out, ma, mb, path_trials):
    dfa, total, deva = run_markets(R, ma, 0)
    ga, fama = summarise(dfa)
    dfb, _, devb = run_markets(R, mb, 100_000, zero_premium=True)
    gb, famb = summarise(dfb)
    path, _, devp = analyse(R[len(R) - total * B * NB:], path_trials, POOL_N, 999)
    gp, famp = summarise(path)
    res = dict(prereg="notes/calib_cash_prereg.md", n_assets=n, span=span, windows=total,
               verdict=verdict(ga), mde_null_a=mde(dfa), mde_null_b=mde(dfb),
               null_a=dict(summary=ga.to_dict("records"), by_family=fama.to_dict("records"),
                                               detail=dfa.to_dict("records"), deviation=deva),
               null_b_zero_premium=dict(summary=gb.to_dict("records"), by_family=famb.to_dict("records"),
                                        detail=dfb.to_dict("records"), deviation=devb),
               actual_path=dict(summary=gp.to_dict("records"), detail=path.to_dict("records"), deviation=devp))
    json.dump(res, open(out, "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    print(json.dumps(res["verdict"], indent=1))
    print(ga.round(3).to_string())


if __name__ == "__main__":
    main(sys.argv[1])
