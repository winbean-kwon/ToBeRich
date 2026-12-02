# notes/author_results_check_prereg.md — exploratory check against the authors' stored result files
# usage: python3 author_results_check.py <dir with AdaptiveDDPG.txt DDPG.txt ddpg.csv>
import json, math, pathlib, sys
import numpy as np, pandas as pd
D = pathlib.Path(sys.argv[1]); R = pathlib.Path(__file__).resolve().parent; out = {}
def ret(v): v = np.asarray(v, float); return v[1:] / v[:-1] - 1
def li(v):
    r = ret(v); ar = (1 + r.mean()) ** 252 - 1; s = r.std(ddof=1) * math.sqrt(252); return dict(n=len(v), final=float(v[-1]), AR=ar * 100, sd=s * 100, SR=ar / s)
def xi(v):
    r = ret(v); ar = r.mean() * 252; s = r.std(ddof=1) * math.sqrt(252); return dict(n=len(v), first=float(v[0]), final=float(v[-1]), AR=ar * 100, sd=s * 100, SR=(ar - .015) / s)
def eq(m, t, tol): return abs(m['final'] - t[0]) <= 1 and abs(m['AR'] - t[1]) <= tol and abs(m['sd'] - t[2]) <= tol and abs(m['SR'] - t[3]) <= .01
for nm, f, t in (('AdaptiveDDPG', 'AdaptiveDDPG.txt', (21880, 18.84, 11.59, 1.63)), ('DDPG', 'DDPG.txt', (18156, 14.71, 14.68, 1.01))):
    v = np.loadtxt(D / f).ravel(); m = li(v); m['A1_match'] = bool(eq(m, t, .01))
    if len(v) == 1190:
        z = np.abs(ret(v)) < 1e-12            # z[i]: return from day i to i+1
        w = [np.arange(301, 521), np.arange(981, 1081)]; late = [z[x[len(x) // 2:]].mean() for x in w]
        mask = np.ones(len(z), bool)
        for x in w: mask[x] = False
        ins = [z[x].mean() for x in w]; o = z[mask].mean()
        m.update(zero_late=[float(a) for a in late], zero_window=[float(a) for a in ins], zero_outside=float(o),
                 A2='stops' if min(late) >= .95 and o <= .05 else 'does not stop' if max(ins) <= .05 else 'unclear')
    out[nm] = m
raw = pd.read_csv(D / 'ddpg.csv', header=None); hdr = pd.read_csv(D / 'ddpg.csv')
out['xiong_columns'] = [str(c) for c in hdr.columns]; cols = {}
for c in range(raw.shape[1]):
    v = pd.to_numeric(raw[c], errors='coerce').dropna().values
    if len(v) > 600 and (v > 0).all():
        m = xi(v); m['B1_v1'] = bool(eq(m, (18036, 22.24, 11.72, 1.77), .1)); m['B1_v3'] = bool(eq(m, (19791, 25.87, 13.62, 1.79), .1)); cols[str(c)] = m
out['xiong'] = cols
json.dump(out, open(R / 'author_results_check.json', 'w'), indent=1); print(json.dumps(out, indent=1))
