# 기술 점검(판정 아님, 2026-12-01, 반박 심사 권고): 정렬 데이터에서 MRU·SJR.B의 결정 시점 가시 입력과
# 다른 48종목 보상일 평균 수익의 상관이 사라졌는지 확인한다. 원 데이터 값(0.47, 0.55)과 비교용.
import json, sys, numpy as np, pandas as pd
D = sys.argv[1]  # .../data/can/
files = json.load(open(sys.argv[2]))['stocks_first50']
TR, N = 2766, 4220
dfs = {f: pd.read_csv(D + f) for f in files}
ref = dfs[files[0]]['date'].astype(str).values
bad = [f for f in files if (dfs[f]['date'].astype(str).values[:N] != ref[:N]).any()]
L = np.log(np.array([dfs[f]['y_close'].values[:N] for f in files]).T)
rows = np.arange(TR, N)
others = [i for i, f in enumerate(files) if f not in ('MRU.csv', 'SJR.B.csv')]
mkt = L[rows][:, others].mean(1)
out = {'date_mismatch_files': bad}
for f in ('MRU.csv', 'SJR.B.csv'):
    i = files.index(f)
    out[f] = {'file_row_r%+d' % k: round(float(np.corrcoef(L[rows + k, i], mkt)[0, 1]), 3) for k in (-4, -3, -2)}
print(json.dumps(out, indent=1))
