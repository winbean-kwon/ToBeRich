# notes/wavecorr_subset_fingerprint_prereg.md — exploratory, no training
import json, math, os, sys
import numpy as np, pandas as pd
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = sys.argv[1] if len(sys.argv) > 1 else os.path.join(R, '.audit/wavecorr/src/data/can')
names = sorted(f for f in os.listdir(D) if f.endswith('.csv')); assert len(names) == 69
A, B, C = 2766, 4220, 0.0005
Y = np.column_stack([pd.read_csv(os.path.join(D, f)).iloc[A:B, -1].values.astype(float) for f in names]); assert Y.shape == (1454, 69)
ix = {f: i for i, f in enumerate(names)}
def ew(cols):
    y = Y[:, cols]; n = len(cols); g = y.mean(1)
    turn = np.abs(y / n / g[:, None] - 1 / n).sum(1)
    cost = np.concatenate([[0.0], C * turn[:-1]])
    v = np.cumprod(g * (1 - cost)); ar = v[-1] ** (252 / len(v)) - 1
    vol = np.diff(np.log(v)).std() * math.sqrt(252)
    mdd = (v / np.maximum.accumulate(v) - 1).min()
    return ar, vol, ar / vol, -mdd
def match(m): return .035 <= m[0] < .045 and .135 <= m[1] < .145 and .305 <= m[2] < .315 and .355 <= m[3] < .365
out = {}
srv = json.load(open(os.path.join(R, 'replication/funnel_f7x_wavecorr_stocks.json')))['first50']
m = ew([ix[f] for f in srv]); out['server_first50'] = m
assert abs(m[2] - 0.237) <= 0.01, ('gate failed', m)
al = names[:50]; m = ew([ix[f] for f in al])
bad = ['GIB.A.csv', 'MRU.csv', 'SJR.B.csv']
out['alphabetical_first50'] = {'metrics': m, 'match': bool(match(m)), 'misaligned_included': [b for b in bad if b in al]}
rng = np.random.RandomState(0); b3 = [ix[b] for b in bad]; b2 = b3[1:]; rows = []
for _ in range(20000):
    c = rng.choice(69, 50, replace=False); mm = ew(c)
    rows.append((match(mm), any(b in c for b in b3), any(b in c for b in b2), mm[2]))
r = np.array(rows, float); k = r[:, 0] == 1
out['random'] = {'n': len(r), 'n_match': int(k.sum()), 'any3_all': r[:, 1].mean(), 'any2_all': r[:, 2].mean(),
                 'any3_match': r[k, 1].mean() if k.any() else None, 'any2_match': r[k, 2].mean() if k.any() else None,
                 'theory_any3': 1 - math.comb(66, 50) / math.comb(69, 50), 'theory_any2': 1 - math.comb(67, 50) / math.comb(69, 50),
                 'SR_pct_2.5_50_97.5': np.percentile(r[:, 3], [2.5, 50, 97.5]).tolist()}
json.dump(out, open(os.path.join(R, 'replication/wavecorr_subset_fingerprint.json'), 'w'), indent=1, default=float)
print(json.dumps(out, indent=1, default=float))
