# 사후 탐색(결과를 본 뒤 작성, 사전 등록 아님): 시드별 Lo(2008) 동적 몫의 종목별 기여, MRU·SJR.B 날짜 정렬. 서버에서 /tmp/wc_posthoc.py로 1회 실행한 사본.
import os, sys, json, numpy as np, pandas as pd, csv
sys.path.insert(0, os.getcwd())
from wavecorr_input import loadInput
from wavecorr_enum import normalization_mode
files = os.listdir('data/can/')[:50]
names = [f.split('.')[0] for f in files]
data = loadInput('can', normalization_mode.capped_norm, 50)
y = np.asarray(data.y, float); TR = 2766
x = y[TR:] - 1
out = {}
# date alignment of the two files vs the first file
ref = pd.read_csv('data/can/' + files[0])['date'].astype(str).tolist()
for nm in ('MRU', 'SJR'):
    f = [ff for ff in files if ff.upper().startswith(nm)][0]
    d = pd.read_csv('data/can/' + f)['date'].astype(str).tolist()
    n = min(len(d), len(ref))
    mism = [i for i in range(n) if d[i] != ref[i]]
    out[nm] = {'file': f, 'len': len(d), 'ref_len': len(ref), 'first_mismatch_row': mism[0] if mism else None,
               'n_mismatch_rows': len(mism),
               'sample': [(i, ref[i], d[i]) for i in (mism[:1] + [TR, TR + 700]) if i < n] if mism else []}
per = {}
for s in [1112, 1113, 1114, 1115, 1116]:
    wm = np.array([[float(v) for v in r[1:]] for r in csv.reader(open('results/can_waveCorr_50stocks_seed%d_permutation1/weightsMatrix_.csv' % s)) if r])
    cov = ((wm - wm.mean(0)) * (x - x.mean(0))).mean(0)
    tot = cov.sum()
    order = np.argsort(-cov)
    per[s] = {'dynamic_total_bp': tot * 1e4,
              'share_MRU_SJR': float(cov[[names.index(n) for n in names if n.upper().startswith(('MRU', 'SJR'))]].sum() / tot),
              'top5_dynamic': [(names[i], round(float(cov[i] / tot), 3)) for i in order[:5]]}
out['per_seed'] = per
json.dump(out, open('/tmp/wc_posthoc.json', 'w'), indent=1, default=str)
print(json.dumps(out, indent=1, default=str))
