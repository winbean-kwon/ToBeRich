# notes/verdict_multiverse_prereg.md — exploratory re-scoring of existing runs, no training
import json, pathlib, statistics as st
from collections import Counter
ROOT = pathlib.Path(__file__).resolve().parents[1]; R = ROOT / 'replication'
j = lambda p: json.load(open(p, encoding='utf-8'))
r1 = {}
S = j(R / 'r1_criterion_sensitivity.json')
for u in S['units']: r1.setdefault(u['paper'], {})[u['unit']] = {c: bool(u[c]) for c in 'ABCD'}
OFF = {p: v['A'] for p, v in S['papers'].items()}
def unit(runs, agg, comp, reg): return {'runs': runs, 'agg': agg, 'comp': comp, 'reg': reg}
U = {}
d = j(R / 'deeparies/runs/judge_o1.json'); xs = [s['CAGR(%)'] for s in d['시드별']]
U['DeepAries'] = {'': unit(xs, d['R1']['선택 CAGR'], {'DJI (ours)*': d['시드별'][0]['^DJI CAGR(%)'], 'DJI (reported)': 6.15, 'EW 26 (ours, approx.)': 5.20}, .7)}
d = j(R / 'alphamix_t2/judge_o1.json'); bh = {'S2021': 18.09, 'S2020': 8.25, 'S2019': 25.47}
def tr(v): return v['tr'] if isinstance(v, dict) and 'tr' in v else (v if not isinstance(v, dict) else list(v.values())[0])
TR = {'S2021': [17.56, 15.91, 18.61, 18.24, 22.01], 'S2020': [5.92, 9.10, 10.72, 12.27, 9.08], 'S2019': [28.10, 27.01, 26.24, 25.21, 23.88]}   # notes/alphamix_t2_o1_result.md
U['AlphaMix+'] = {y: unit(TR[y], s['tr_mean'], {'EW daily*': s['ew_tr'], 'EW buy-and-hold': bh[y]}, 'agg') for y, s in d['stages'].items()}
d = j(R / 'finrl_t3/o1/judge_W0.json'); dj, mv = d['DJIA 연수익(%)'], d['Min-Var 연수익(%)']
U['FinRL'] = {a['algo']: unit(a['seed별 연수익(%)'], a['중앙값'], {'DJIA & Min-Var (ours)*': max(dj, mv), 'DJIA (reported)': 32.84, 'Min-Var (reported)': 24.10, 'EW (PPO deterministic, ~1/N)': 36.78}, .8) for a in d['알고리즘']}
d = j(ROOT / 'data/mars_t4/judge_o1.json'); L, ref = d['L'], d['reference']
def cr(v): return v['W240']['CR'] if 'W240' in v else v['CR']
U['MARS'] = {'L': unit([cr(v) for v in L['seeds'].values()], L['median']['CR'], {'DJI*': ref['DJI']['W240']['CR'], 'EW cost 0': ref['EW_cost0']['W240']['CR'], 'EW 10bp': ref['EW_cost10bp']['W240']['CR']}, .7)}
d = j(R / 'funnel_f7/ensemble_judge_result.json')
U['Ensemble'] = {'': unit([v['main']['sharpe'] for v in d['runs'].values()], d['R1']['mean_sharpe'], {'A2C (reported)*': 1.12, 'PPO (reported)': 1.10, 'DDPG (reported)': .87, 'Min-Var (reported)': .45, 'DJIA (reported)': .47, 'EW daily (ours)': .436}, .8)}
d = j(R / 'funnel_f7/rat_f7_result.json')
U['RAT'] = {'': unit([v['fAPV'] for v in d['P_runs']], d['P_summary']['mean_fAPV'], {'MTL*': 19.69, 'EIIE': 16.04, 'UCRP': 2.37}, .8)}
xs = [v['SR'] for v in j(R / 'funnel_f7x_wavecorr_judge.json')['per_seed'].values()]
U['WaveCorr'] = {'': unit(xs, st.mean(xs), {'CS-PPN*': 1.14, 'EIIE': -.01, 'EW (reported)': .31, 'EW (code)': .237}, .8)}
def arm(f): a = j(R / f)['arms']['P_orig']; return [v['sr'] for v in a['seeds'].values()], a['mean_sr']
xs, m = arm('funnel_f7x_li2019/judge.json')
U['Adaptive DDPG'] = {'': unit(xs, m, {'DJIA*': .91, 'DDPG': 1.01, 'Min-Var': .99, 'Mean-Var': 1.25, 'EW daily (ours)': 1.019, 'EW buy-and-hold (ours)': 1.038}, .8)}
xs, m = arm('funnel_f7x_xiong2018/judge.json')
U['Practical DRL'] = {'': unit(xs, m, {'DJIA*': 1.27, 'Min-Var': 1.45, 'EW daily (ours)': 1.304, 'EW buy-and-hold (ours)': 1.285}, .8)}
d = j(R / 'funnel_f7x_p2407_judge.json')
U['Markowitz Meets Bellman'] = {'': unit([v['Sharpe'] for v in d['per_seed'].values()], d['mean_curve_metrics']['Sharpe'], {'EW5 (ours)*': d['EW5_cost10bp']['Sharpe'], 'DDPG (reported)': .98, 'DJI (reported)': 1.21, 'BH5 (ours)': d['BH5_cost10bp']['Sharpe']}, .8)}
d = j(R / 'funnel_f7x_harlf/judge.json')
U['HARLF'] = {'': unit([v['sharpe'] for v in d['aux_meta_seeds'].values()], d['meta_metrics_seed1']['sharpe'], {'S&P 500 same accounting*': d['r2_threshold'], 'S&P 500 (reported)': .63, 'EW (reported)': .57, 'EW same accounting': d['benchmarks']['ew_env']['sharpe']}, 'agg')}
d = j(R / 'margintrader_fix/judge_P.json')
U['Margin Trader'] = {'': unit([v['sharpe'] for v in d['per_seed'].values()], d['R1']['mean_sharpe'], {'DJI*': .79, 'FinRL A2C': .684, 'FinRL DDPG': .956, 'EW daily (ours)': .919}, .8)}
def wins(u, k, rule):
    b = u['comp'][k]; n = len(u['runs']); w = sum(x > b for x in u['runs'])
    if rule == 'agg' or (rule == 'reg' and u['reg'] == 'agg'): return u['agg'] > b
    return {'reg': w >= -(-u['reg'] * n // 1) if rule == 'reg' else None, 'maj': w > n / 2, 'all': w == n}[rule]
G = {2: 'reproduced', 1: 'partially reproduced', 0: 'not reproduced'}
def verdict(p, c, k, rule):
    us = U[p]; a = {n: (r1[p][n if n in r1[p] else list(r1[p])[0]][c], wins(u, k, rule)) for n, u in us.items()}
    if p == 'FinRL':
        n = sum(x and y for x, y in a.values()); return G[2] if n >= 3 else G[1] if n else G[0]
    if p == 'AlphaMix+': return G[int(sum(x for x, _ in a.values()) >= 2) + int(sum(y for _, y in a.values()) >= 2)]
    x, y = list(a.values())[0]; return G[int(x) + int(y)]
out = {}; bad = []
for p in U:
    ks = list(list(U[p].values())[0]['comp']); reg = [k for k in ks if k.endswith('*')][0]
    if verdict(p, 'A', reg, 'reg') != OFF[p]: bad.append((p, verdict(p, 'A', reg, 'reg'), OFF[p]))
assert not bad, ('gate failed', bad)
for p in U:
    ks = list(list(U[p].values())[0]['comp'])
    cells = {(c, k, r): verdict(p, c, k, r) for c in 'ABCD' for k in ks for r in ('reg', 'maj', 'all', 'agg')}
    n = Counter(cells.values()); top = max(n.values()); o = OFF[p]
    lab = '고정' if len(n) == 1 else '다수' if n[o] == top else '소수'
    out[p] = {'official': o, 'n_cells': len(cells), 'share': {g: round(n[g] / len(cells), 3) for g in G.values()}, 'label': lab,
              'by_comparator': {k: dict(Counter(v for (c, kk, r), v in cells.items() if kk == k)) for k in ks}}
json.dump(out, open(R / 'verdict_multiverse.json', 'w'), indent=1, ensure_ascii=False)
for p, v in out.items(): print('%-25s %-21s n=%-4d R %.2f P %.2f N %.2f %s' % (p, v['official'], v['n_cells'], *v['share'].values(), v['label']))
