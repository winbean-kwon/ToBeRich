import json, numpy as np
R=json.load(open('/Users/seungbin/school/4-1/졸업프로젝트/replication/rank76/results_seed68.json'))['models']
for k,m in R.items():
    print('==',k,m.get('status'))
    for kind in ('spo','dpo','dpo_cost'):
        if m.get(kind): print(' ',kind,np.round([r[1] for r in m[kind]],3), 'mean %.3f'%np.mean([r[1] for r in m[kind]]))
    if m.get('spo') and kind: print('  spo profit',np.round([r[0] for r in m['spo']],3))
    if m.get('dpo') : print('  dpo profit',np.round([r[0] for r in m['dpo']],3))
    if 'dpo_alloc' in m:
        for f,al in enumerate(m['dpo_alloc']):
            A=np.array(al)
            gross=np.abs(A).sum(1); 
            print('  fold',f,'n',len(A),'sum[%.3f,%.3f]'%(A.sum(1).min(),A.sum(1).max()),
                  'gross lev med %.2f max %.2f'%(np.median(gross),gross.max()),
                  'min w %.2f max w %.2f'%(A.min(),A.max()),
                  'frac neg %.2f'%(A<0).mean(),
                  'turnover/reb %.2f'%np.abs(np.diff(A,axis=0)).sum(1).mean(),
                  'corr consec %.2f'%np.mean([np.corrcoef(A[i],A[i+1])[0,1] for i in range(len(A)-1)]))
