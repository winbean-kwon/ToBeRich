"""Validity checks of Appendix B.3. A failed check means no result is reported; a check that cannot be run is
recorded as "not tested"."""
import csv
import io
import math

import numpy as np
import pandas as pd


def check_alignment(files):
    """files: {name: DataFrame with a 'date' column}, in the order the method joins them by row.
    Returns the names whose date in some row differs from the majority date of that row ([] = passed).
    Assumes most files carry the correct dates."""
    n = min(len(f) for f in files.values())
    D = pd.DataFrame({k: f["date"].astype(str).values[:n] for k, f in files.items()})
    mode = D.mode(axis=1)[0]
    return [k for k in D if (D[k] != mode).any()]


def perturb_after(raw, t, rng, cols=("close",), scale=0.05):
    """raw: {name: DataFrame with 'date'}. Multiplies the given columns of every row dated after t by
    exp(N(0, scale)); rows dated <= t are unchanged."""
    out = {}
    for k, f in raw.items():
        g = f.copy()
        late = g["date"].astype(str) > t
        for c in cols:
            g.loc[late, c] = g.loc[late, c] * np.exp(rng.normal(0, scale, int(late.sum())))
        out[k] = g
    return out


def check_future(raw, load, policy, days, rng, lag=0, atol=1e-12):
    """Change all values after each day t, reload with the method's own loader, rerun the fixed policy, and test
    whether the decision made at the close of t is unchanged. policy(load(raw)) returns a DataFrame of weights
    indexed by date; lag=1 if its rows are labelled by the date the return ends. True = passed.
    Does not detect leakage during training."""
    base = policy(load(raw))
    idx = list(base.index)
    for t in days:
        new = policy(load(perturb_after(raw, t, rng)))
        row = idx[idx.index(t) + lag]
        if not np.allclose(base.loc[row].to_numpy(float), new.loc[row].to_numpy(float), atol=atol):
            return False
    return True


def perturb_csv_lines(lines, t, date_col, num_cols, rng, mode="mul"):
    """Text-level version for raw CSV files: rows dated after t get their numeric cells changed; every other line is
    returned byte-identical, so rewriting cannot alter past inputs through rounding. Returns (lines, n_changed)."""
    out, n = [lines[0]], 0
    for ln in lines[1:]:
        if not ln.strip():
            out.append(ln); continue
        cells = next(csv.reader([ln]))
        if cells[date_col][:10] <= t:
            out.append(ln); continue
        for c in num_cols:
            try:
                v = float(cells[c])
            except ValueError:
                continue
            z = rng.normal()
            cells[c] = repr(v + 0.01 * z if mode == "add" else v * math.exp(0.05 * z))
        s = io.StringIO(); csv.writer(s, lineterminator="").writerow(cells)
        out.append(s.getvalue() + ("\n" if ln.endswith("\n") else ""))
        n += 1
    return out, n


COST_PROBE_W = np.array([[1, 0], [0, 1], [1, 0], [0, 1], [1, 0], [0, 1]], float)
COST_PROBE_R = np.array([[.01, -.02], [.0, .01], [-.01, .02], [.02, .0], [.0, -.01], [.01, .01]])


def hand_cost_factor(W, R, c):
    """Product of (1 - c * tau) from drifted holdings, starting from cash: the charge expected by hand."""
    hold, f = np.zeros(W.shape[1]), 1.0
    for x, r in zip(W, R):
        f *= 1 - c * np.abs(x - hold).sum()
        hold = x * (1 + r) / (1 + x @ r)
    return f


def check_cost(env, c=0.001, W=COST_PROBE_W, R=COST_PROBE_R, tol=1e-12):
    """env(W, R, c) -> final portfolio value of the method's own environment when the trades W are injected.
    Passed when value(c) / value(0) equals the hand-calculated charge."""
    return abs(env(W, R, c) / env(W, R, 0.0) - hand_cost_factor(W, R, c)) < tol
