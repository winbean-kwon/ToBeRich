"""Scoring under Appendix B.4-B.5.

Conventions
- Prices: one row per trading day, one column per asset (close). Returns R[d] = P[d] / P[d-1] - 1; R[first] = 0.
- Weights: one row per trading day, risky assets only, labelled by the DECISION date: the row dated t holds the
  target weights decided with data up to the close of t, and earns the return from t to t+1. Cash is
  1 - sum(w) >= 0 and earns zero. Long-only. Code whose rows are labelled by the date the return ends
  (e.g. the FinRL portfolio environment) is converted with label="return_end".
- Cost: V(t+1) = V(t) * (1 - c * tau) * (1 + w . r), tau = sum |w - drifted holdings|, starting from cash,
  so the first purchase is charged.
"""
import numpy as np
import pandas as pd

TRADING_DAYS = 252
BLOCKS_PER_WINDOW = 12          # about 21 trading days per block in a 252-day window


def returns(prices):
    """prices: DataFrame (dates x assets). Returns DataFrame of simple returns with first row 0."""
    if prices.isna().any().any():
        raise ValueError("prices contain missing values")
    return prices.pct_change().fillna(0.0)


def align_weights(weights, R, label="decision"):
    """Return an array W (rows of R) where W[j] is applied to the return R[j] (from j-1 to j).

    label="decision": weights row dated t is applied to R[t+1] (shift by one row).
    label="return_end": weights row dated t is applied to R[t] (no shift).
    Row 0 is never applied. Missing decisions raise."""
    cols = list(R.columns)
    missing = [c for c in cols if c not in weights.columns]
    if missing:
        raise ValueError("weights lack assets: %s" % missing[:5])
    w = weights[cols]
    if label == "decision":
        need = R.index[:-1]
        if not set(need) <= set(w.index):
            raise ValueError("weights lack decision dates, e.g. %s" % sorted(set(need) - set(w.index))[:3])
        W = np.zeros(R.shape)
        W[1:] = w.loc[need].to_numpy(float)
    elif label == "return_end":
        need = R.index[1:]
        if not set(need) <= set(w.index):
            raise ValueError("weights lack dates, e.g. %s" % sorted(set(need) - set(w.index))[:3])
        W = np.zeros(R.shape)
        W[1:] = w.loc[need].to_numpy(float)
    else:
        raise ValueError("label must be 'decision' or 'return_end'")
    if (W < -1e-12).any():
        raise ValueError("negative weight: v0.1 is long-only")
    if (W.sum(1) > 1 + 1e-9).any():
        raise ValueError("weights sum above 1: v0.1 allows no leverage")
    return W


def simulate(W, R, c):
    """Net simple returns per row (row 0 = 0) and turnover, starting from cash. W, R: arrays of equal shape."""
    W = np.asarray(W, float); R = np.asarray(R, float)
    N, n = W.shape
    hold = np.zeros(n); out = np.zeros(N); tau = np.zeros(N)
    for j in range(1, N):
        w = W[j]; t = np.abs(w - hold).sum(); g = 1.0 + float(w @ R[j])
        out[j] = (1 - c * t) * g - 1; tau[j] = t
        hold = w * (1 + R[j]) / g
    return out, tau


def one_over_n(R, kind="daily"):
    """Comparator weights in the same W layout: daily-rebalanced 1/N, or 1/N bought on the first decision and held."""
    if kind not in ("daily", "buy_hold"):
        raise ValueError(kind)
    R = np.asarray(R, float)
    N, n = R.shape
    W = np.zeros((N, n)); ew = np.full(n, 1.0 / n); hold = None
    for j in range(1, N):
        w = ew if (kind == "daily" or hold is None) else hold
        W[j] = w
        hold = w * (1 + R[j]) / (1 + float(w @ R[j]))
    return W


def ann_log_growth_pp(r):
    r = np.asarray(r, float)
    return float(np.log1p(r).sum() * TRADING_DAYS / len(r) * 100)


def sharpe(r):
    r = np.asarray(r, float)
    s = r.std(ddof=1)
    return float(np.sqrt(TRADING_DAYS) * r.mean() / s) if s > 0 else float("nan")


def decide(D, blocks_per_window=BLOCKS_PER_WINDOW):
    """B.5 decision. D: list (one per window, in time order) of seed-averaged daily log-return differences
    (method minus daily 1/N), first row of each window excluded."""
    from scipy import stats
    x = np.array([b.sum() for d in D for b in np.array_split(np.asarray(d, float), blocks_per_window)])
    k = len(x)
    half = stats.t.ppf(0.975, k - 1) * x.std(ddof=1) / np.sqrt(k)
    m = x.mean()
    win = [float(np.sum(d) * TRADING_DAYS / len(d) * 100) for d in D]
    pos, neg = sum(w > 0 for w in win), sum(w < 0 for w in win)
    need = int(np.ceil(len(D) * 2 / 3))
    better = bool(m - half > 0 and pos >= need)
    return dict(blocks=k, diff_pp=float(m * blocks_per_window * 100), lo_pp=float((m - half) * blocks_per_window * 100),
                hi_pp=float((m + half) * blocks_per_window * 100), windows_pp=win, windows_ahead=pos,
                decision="better" if better else "undetermined",
                below_descriptive=bool(m + half < 0 and neg >= need))


def score(prices, windows, c=0.001, label="decision", min_windows=5):
    """prices: DataFrame (all dates x assets). windows: list of dicts
    {"name", "start", "end", "runs": [DataFrame of weights, one per seed]}; dates inclusive, ISO strings.
    Returns the report (B.5: decision, interval, every window and seed; comparators reported beside it)."""
    D, rep = [], {"cost": c, "label": label, "windows": []}
    for wd in windows:
        px = prices.loc[wd["start"]:wd["end"]]
        R = returns(px)
        Rn = R.to_numpy()
        ew, _ = simulate(one_over_n(Rn, "daily"), Rn, c)
        bh, _ = simulate(one_over_n(Rn, "buy_hold"), Rn, c)
        ds, seeds = [], []
        for run in wd["runs"]:
            net, tau = simulate(align_weights(run, R, label), Rn, c)
            d = np.log1p(net)[1:] - np.log1p(ew)[1:]
            ds.append(d)
            seeds.append(dict(diff_vs_1N_pp=float(d.sum() * TRADING_DAYS / len(d) * 100),
                              sharpe=sharpe(net[1:]), mean_turnover=float(tau[1:].mean())))
        D.append(np.mean(ds, axis=0))
        rep["windows"].append(dict(name=wd["name"], start=str(R.index[0]), end=str(R.index[-1]), days=len(R) - 1,
                                   n_seeds=len(ds), seeds=seeds,
                                   one_over_n_daily=dict(log_growth_pp=ann_log_growth_pp(ew[1:]), sharpe=sharpe(ew[1:])),
                                   one_over_n_buy_hold=dict(log_growth_pp=ann_log_growth_pp(bh[1:]), sharpe=sharpe(bh[1:]))))
    rep["decision"] = decide(D)
    rep["meets_window_minimum"] = len(windows) >= min_windows
    if not rep["meets_window_minimum"]:
        rep["decision"]["decision"] = "not_applicable_fewer_than_%d_windows" % min_windows
    return rep
