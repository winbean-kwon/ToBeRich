import json, numpy as np, pandas as pd
from sklearn.model_selection import TimeSeriesSplit
P=pd.read_parquet('/Users/seungbin/school/4-1/졸업프로젝트/.t3env/r76/repo/data/price_data.parquet.gzip')
R=json.load(open('/Users/seungbin/school/4-1/졸업프로젝트/replication/rank76/results_seed68.json'))['models']
def sh(r):
    mu=r.mean()*252; sd=r.std()*np.sqrt(252); return (mu-0.0418)/(sd+1e-7) if sd!=0 else 0
tests=[P.iloc[te].values for f,(tr,te) in enumerate(TimeSeriesSplit(8).split(P)) if f>0]
print([len(t) for t in tests])
def dpo(allocs):
    out=[]
    for T,A in zip(tests,allocs):
        r=np.concatenate([T[i*30:(i+1)*30]@np.array(a) for i,a in enumerate(A)])
        out.append(sh(r))
    return np.array(out)
rng=np.random.default_rng(0)
for k in ('qdpg60','qdqn60'):
    A=R[k]['dpo_alloc']; s=dpo(A)
    print(k,'recomputed',np.round(s,3),'vs',np.round([r[1] for r in R[k]['dpo']],3))
    pool=np.array([a for f in A for a in f])
    sims=[]
    for _ in range(3000):
        al=[[pool[rng.integers(len(pool))][rng.permutation(15)] for _ in f] for f in A]
        sims.append(dpo(al).mean())
    sims=np.array(sims)
    print(k,'null(random draws+asset perm) mean %.3f sd %.3f p95 %.3f P(>=rep) %.4f'%(sims.mean(),sims.std(),np.percentile(sims,95),(sims>=(0.7281 if k=='qdpg60' else 0.6537)).mean()))
    # realized vol of DPO vs EW
    vol=[ (np.concatenate([T[i*30:(i+1)*30]@np.array(a) for i,a in enumerate(Af)]).std()*np.sqrt(252)) for T,Af in zip(tests,A)]
    print(' dpo vol',np.round(vol,3))
print(' ew vol',np.round([T.mean(1).std()*np.sqrt(252) for T in tests],3))
