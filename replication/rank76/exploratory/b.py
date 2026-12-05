import numpy as np, pandas as pd
from sklearn.model_selection import TimeSeriesSplit
P=pd.read_parquet('/Users/seungbin/school/4-1/졸업프로젝트/.t3env/r76/repo/data/price_data.parquet.gzip')
print(P.shape,P.index[0],P.index[-1])
def sh(r):
    mu=r.mean()*252; sd=r.std()*np.sqrt(252); return (mu-0.0418)/(sd+1e-7)
def ew(D):
    out=[]
    for f,(tr,te) in enumerate(TimeSeriesSplit(8).split(D)):
        if f==0: continue
        out.append(sh(D.iloc[te].values.mean(1)))
    return np.mean(out)
print('full',ew(P))
vals=[]
for k in range(0,1201,50):
    v=ew(P.iloc[k:]); vals.append(v)
for k in range(0,1201,50):
    v=ew(P.iloc[:len(P)-k]); vals.append(v)
print(np.round(vals,3)); print('range',min(vals),max(vals),'sd',np.std(vals))
