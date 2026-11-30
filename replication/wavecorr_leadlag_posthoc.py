# 사후 탐색(결과를 본 뒤, 반박 심사 중 작성; 사전 등록 아님): MRU·SJR.B 행 밀림과 결정 시점에 보이는 정보의 상관. 장난감 규칙은 크기 감각용이며 근거로 쓰지 않는다.
import json,sys,numpy as np,pandas as pd
D='/Users/seungbin/school/4-1/졸업프로젝트/.audit/wavecorr/src/data/can/'
files=json.load(open('/Users/seungbin/school/4-1/졸업프로젝트/replication/wavecorr_fixed_weight.json'))['stocks_first50']
dfs={f:pd.read_csv(D+f) for f in files}
ref=dfs[files[0]]['date'].astype(str).values
TR=2766; N=4220
# date alignment of every file vs ref on rows used
for f in files:
    d=dfs[f]['date'].astype(str).values
    n=min(len(d),N); mm=np.where(d[:n]!=ref[:n])[0]
    if len(mm): print('MISALIGN',f,len(dfs[f]),'first',mm[0],'n',len(mm))
# row offset of MRU in test: for each MRU row k, ref index of its date
refidx={v:i for i,v in enumerate(ref)}
for f in ['MRU.csv','SJR.B.csv']:
    d=dfs[f]['date'].astype(str).values
    off=np.array([refidx.get(d[k],-999)-k for k in range(TR,N)])
    print(f,'offset values in test',dict(zip(*np.unique(off,return_counts=True))))
    off2=np.array([refidx.get(d[k],-999)-k for k in range(856,TR)])
    print(f,'offset in train>=856',dict(zip(*np.unique(off2,return_counts=True))))
Y=np.array([dfs[f]['y_close'].values[:N] for f in files]).T  # rows x 50
L=np.log(Y)
im,js=files.index('MRU.csv'),files.index('SJR.B.csv')
others=[i for i in range(50) if i not in (im,js)]
rows=np.arange(TR,N)
mkt=L[rows][:,others].mean(1)
# visible at decision r: own file x rows<=r -> y rows<=r-2. For MRU/SJR file row k ~ ref label k+3.
def c(a,b): return np.corrcoef(a,b)[0,1]
for nm,i in [('MRU',im),('SJR',js)]:
    for k in [-4,-3,-2]:  # file rows r+k visible if k<=-2
        s=L[rows+k,i]
        print(nm,'file row r%+d (ref label r%+d)'%(k,k+3),'corr w/ others-mean y[r]: %.3f'%c(s,mkt))
# legit comparator: others' own visible y[r-2]
print('others mean y[r-2] vs y[r]: %.3f'%c(L[rows-2][:,others].mean(1),mkt))
# pairwise: SJR vs RCI, MRU vs each, top
names=[f.split('.')[0] for f in files]
for nm,i in [('MRU',im),('SJR',js)]:
    cc=[(names[o],c(L[rows-2,i],L[rows,o])) for o in others]
    cc.sort(key=lambda t:-abs(t[1])); print(nm,'file r-2 (ref r+1) top',[(a,round(b,3)) for a,b in cc[:6]])
    cc=[(names[o],c(L[rows-3,i],L[rows,o])) for o in others]
    cc.sort(key=lambda t:-abs(t[1])); print(nm,'file r-3 (ref r, contemporaneous) top',[(a,round(b,3)) for a,b in cc[:6]])
# R2 of others' cross-sectional demeaned returns? simple: avg over others of corr(visible leaked, y_o[r])^2
for k in [-3,-2,-4]:
  r2=np.mean([c(L[rows+k,im],L[rows,o])**2+c(L[rows+k,js],L[rows,o])**2 for o in others])
  print('mean sum corr^2 leak k',k,round(r2,4))
print('x vs ln y[t-2] max abs diff ABX', np.max(np.abs(dfs['ABX.csv']['x_close'].values[2:]-np.log(dfs['ABX.csv']['y_close'].values[:-2]))))
# toy: use leaked same-day signal to tilt by beta
tr=np.arange(856,TR)
mtr=L[tr][:,others].mean(1)
beta=np.array([np.cov(L[tr,o],mtr)[0,1]/np.var(mtr) for o in others])
hi=np.array(others)[np.argsort(-beta)[:10]]; lo=np.array(others)[np.argsort(beta)[:10]]
sig=(L[rows-3,im]+L[rows-3,js])/2
Yt=Y[rows]
w=np.zeros((len(rows),50))
for t in range(len(rows)):
    w[t,hi if sig[t]>0 else lo]=0.1
gross=(w*Yt).sum(1)
# fee approx: 0.0005 * turnover (L1 of change after drift)
prev=np.full(50,1/50); fees=[]
for t in range(len(rows)):
    fees.append(0.0005*np.abs(w[t]-prev).sum()); d=w[t]*Yt[t]; prev=d/d.sum()
g=np.log(gross*(1-np.array(fees)))
print('toy leak strategy ann log growth %.3f (no fee %.3f)'%(g.sum()*252/len(rows), np.log(gross).sum()*252/len(rows)))
# placebo: same using legit stale signal (ref label r-1 of MRU/SJR, i.e. file row r-4)
sigp=(L[rows-4,im]+L[rows-4,js])/2
w2=np.zeros_like(w)
for t in range(len(rows)): w2[t,hi if sigp[t]>0 else lo]=0.1
print('placebo stale signal no fee %.3f'%(np.log((w2*Yt).sum(1)).sum()*252/len(rows)))
print('EW no fee %.3f'%(np.log(Yt[:,:].mean(1)).sum()*252/len(rows)))
