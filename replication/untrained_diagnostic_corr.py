# -*- coding: utf-8 -*-
"""Prereg 3절 보조 지표(빠뜨린 항목, 결과 뒤 계산): 미학습·학습 실행의 일별 수익과 비교 대상(1/N)의 상관. Server.
~/f4work/wavecorr/p37/bin/python replication/untrained_diagnostic_corr.py OUT_JSON"""
import csv, json, os, sys
import numpy as np
HOME = os.path.expanduser('~'); HERE = os.path.dirname(os.path.abspath(__file__)); U = os.path.join(HOME, 'f4work', 'untrained')
sys.path.insert(0, HERE)
import funnel_f7x_xiongli_judge as J
import funnel_f7_rat_judge as RJ
def corr(a, b): return float(np.corrcoef(a, b)[0, 1])
res = {}
# RAT: per-step portfolio change history vs UCRP per-step (same cost formula as the judge)
rel = np.load(os.path.join(HOME, 'ToBeRich', 'data', 'funnel', 'rat_f7_gtx1650', 'P1', 'test_close_relatives.npy'))
T = rel.shape[1]; c = np.vstack([np.ones((1, T)), rel]); w = np.full(c.shape[0], 1.0 / c.shape[0]); u = []; prev = None
for t in range(T):
    r = float(w @ c[:, t]); pc = 1.0 if prev is None else 1.0 - np.abs(prev - w).sum() * RJ.COST; u.append(r * pc); prev = w * c[:, t] / r
u = np.log(np.array(u))
def rat_hist(p):
    row = list(csv.DictReader(open(p)))[-1]
    return np.log(np.array([float(x) for x in row['backtest_test_history'].split(',') if x.strip()]))
res['RAT_untrained'] = [corr(rat_hist(os.path.join(U, 'rat', 'U%d' % i, 'train_summary.csv'))[-T:], u) for i in range(1, 6)]
# Practical DRL vs 1/N daily rebalanced (judge benchmark construction)
import pandas as pd
c2 = J.P['xiong']; W = os.path.join(HOME, 'f4work', 'xiong2018')
d = pd.read_csv(os.path.join(W, c2['data'], 'dow_jones_30_daily_price.csv')); vc = d.tic.value_counts(); sel = list(vc.index[vc == 4711]) + ['NKE', 'KO']
d = d[d.tic.isin(sel) & ~d.datadate.isin(['20010912', '20010913'])].copy(); d['adjcp'] = d['prccd'] / d['ajexdi']
px = d[d.datadate > c2['start']].pivot(index='datadate', columns='tic', values='adjcp').sort_index().iloc[:c2['n']]
ew = np.log((px.values[1:] / px.values[:-1]).mean(axis=1))
lr = lambda v: np.diff(np.log(np.asarray(v, float)))
res['PracticalDRL_untrained'] = [corr(lr(np.loadtxt(os.path.join(U, 'xiong', 'U_s%d' % s, 'asset_test.txt'))), ew) for s in range(5)]
res['PracticalDRL_trained'] = [corr(lr(np.loadtxt(os.path.join(HERE, 'funnel_f7x_xiong2018', 'assets', 'P_s%d' % s, 'asset_test.txt'))), ew) for s in range(5)]
# WaveCorr vs code EW
def apv(p):
    rows = [r for r in csv.reader(open(p)) if r]; return np.array([float(r[1]) for r in rows]), np.array([float(r[2]) for r in rows])
SRC = os.path.join(HOME, 'f4work', 'wavecorr', 'repo', 'src', 'results')
res['WaveCorr_untrained'], res['WaveCorr_trained'] = [], []
for s in [1112, 1113, 1114, 1115, 1116]:
    a, e = apv(os.path.join(U, 'wavecorr', 'U_s%d' % s, 'APV_.csv')); b, _ = apv(os.path.join(SRC, 'can_waveCorr_50stocks_seed%d_permutation1' % s, 'APV_.csv'))
    res['WaveCorr_untrained'].append(corr(lr(a), lr(e))); res['WaveCorr_trained'].append(corr(lr(b), lr(e)))
json.dump(res, open(sys.argv[1], 'w'), indent=1); print(json.dumps({k: [round(x, 3) for x in v] for k, v in res.items()}, indent=1))
