# -*- coding: utf-8 -*-
# 탐색적 F7x 판정: xiong2018ddpg·li2019adaptive. 사전 등록 notes/funnel_f7x_{xiong2018,li2019}_prereg.md와 같은 커밋.
# 읽는 것: 실행별 자산 경로 파일(asset_test.txt / Adaptive DDPG.txt / asset_N.txt), done_*.json, 번들 입력 데이터
# (dow_jones_30_daily_price.csv, ^DJI.csv). 저자 결과 파일(Data/ddpg.csv 등, workshop_data/, DDPG.txt)은 읽지 않는다.
# 사용: python funnel_f7x_xiongli_judge.py --paper xiong|li --out <f7x/paper> --work <f4work/paper> [--benchmarks-only] [--selftest]
import json, math, pathlib, sys
import numpy as np
import pandas as pd

SEEDS = [0, 1, 2, 3, 4]
P = {
    'xiong': dict(
        rep=1.77, comp=1.27, comp_name='DJIA', rep_ar=22.24, comp_ar=16.40,
        other={'Min-variance': 1.45},
        start=20160000, n=686, rf=0.015, ar='arith',
        arms=['P', 'L'], evals={'orig': 'asset_test.txt'},
        data='p37/lib/python3.7/site-packages/gym/envs/rlstock/Data_Daily_Stock_Dow_Jones_30'),
    'li': dict(
        rep=1.63, comp=0.91, comp_name='DJIA', rep_ar=18.84, comp_ar=11.36,
        other={'DDPG': 1.01, 'Min-variance': 0.99, 'Mean-variance': 1.25},
        start=20140000, n=1190, rf=0.0, ar='compound',
        arms=['P', 'U', 'L'], evals={'orig': 'Adaptive DDPG.txt', 'N': 'asset_N.txt'},
        data='p37/lib/python3.7/site-packages/gym/envs/portfolio/Data_Daily_Stock_Dow_Jones_30'),
}
PRIMARY = ('P', 'orig')


def metrics(v, c):
    """v: 자산 경로(길이 n). 논문별 지표 정의(사전 등록 2절)."""
    v = np.asarray(v, dtype=float)
    r = v[1:] / v[:-1] - 1.0                     # pandas pct_change와 같음
    m = r.mean(); sd = r.std(ddof=1)
    vol = sd * math.sqrt(252)
    if c['ar'] == 'arith':                        # xiong: AR = 252·평균, SR = (AR − 1.5%)/σ (표 내부 일관성으로 추정)
        ar = 252 * m
    else:                                         # li: calculate_table.py — AR = (1+평균)^252 − 1, SR = AR/σ
        ar = (1 + m) ** 252 - 1
    sr = (ar - c['rf']) / vol if vol > 0 else float('nan')
    peak = np.maximum.accumulate(v); mdd = float((v / peak - 1).min())
    return dict(sr=float(sr), ar_pct=float(100 * ar), vol_pct=float(100 * vol), final_per_1e4=float(1e4 * v[-1] / v[0]), mdd_pct=100 * mdd)


def benchmarks(c, work):
    d = pd.read_csv(work / c['data'] / 'dow_jones_30_daily_price.csv')
    vc = d.tic.value_counts(); sel = list(vc.index[vc == 4711]) + ['NKE', 'KO']
    d = d[d.tic.isin(sel) & ~d.datadate.isin(['20010912', '20010913'])].copy()
    d['adjcp'] = d['prccd'] / d['ajexdi']
    t = d[d.datadate > c['start']]
    px = t.pivot(index='datadate', columns='tic', values='adjcp').sort_index().iloc[:c['n']]
    assert px.shape == (c['n'], 28) and not px.isna().any().any(), px.shape
    rel = px.values[1:] / px.values[:-1]
    ew = np.concatenate([[1.0], np.cumprod(rel.mean(axis=1))])           # 매일 재조정 등가중, 비용 0
    bh = (px.values / px.values[0]).mean(axis=1)                         # 첫날 등가중 매수 후 보유, 비용 0
    dji = pd.read_csv(work / c['data'] / '^DJI.csv')
    dji['k'] = dji.Date.str.replace('-', '').astype(int)
    dj = dji.set_index('k').reindex(px.index)['Adj Close']
    out = {'dates': [int(px.index[0]), int(px.index[-1])], 'n': int(px.shape[0]), 'tickers': sorted(px.columns.tolist()),
           'EW_daily_cost0': metrics(ew, c), 'EW_buyhold_cost0': metrics(bh, c)}
    out['DJI_same_days'] = metrics(dj.values, c) if not dj.isna().any() else 'missing dates'
    return out


def judge_arm(c, outdir, work, arm, ev, ew_sr):
    seeds = {}
    for s in SEEDS:
        key = f'{arm}_s{s}'
        dj = outdir / f'done_{key}.json'
        if not dj.exists():
            seeds[s] = {'status': 'missing'}; continue
        st = json.loads(dj.read_text())
        f = work / 'f7x' / key / c['evals'][ev]
        if st.get('status') != 'ok' or not f.exists():
            seeds[s] = {'status': st.get('status', '?')}; continue
        v = np.loadtxt(f)
        if len(v) != c['n']:
            seeds[s] = {'status': f'len {len(v)}'}; continue
        seeds[s] = dict(status='ok', **metrics(v, c))
    ok = [s for s in SEEDS if seeds[s]['status'] == 'ok']
    srs = [seeds[s]['sr'] for s in ok]
    lo, hi = c['rep'] - (c['rep'] - c['comp']) / 2, c['rep'] + (c['rep'] - c['comp']) / 2
    res = {'arm': arm, 'eval': ev, 'seeds': seeds, 'n_ok': len(ok), 'band': [lo, hi]}
    if len(ok) >= 3:
        mean = float(np.mean(srs)); res['mean_sr'] = mean; res['sd_sr'] = float(np.std(srs, ddof=1))
        res['R1'] = 'pass' if lo <= mean <= hi else ('fail_below' if mean < lo else 'fail_above')
        res['mean_ar_pct'] = float(np.mean([seeds[s]['ar_pct'] for s in ok]))
        alo = c['rep_ar'] - (c['rep_ar'] - c['comp_ar']) / 2; ahi = c['rep_ar'] + (c['rep_ar'] - c['comp_ar']) / 2
        res['aux_AR_band'] = [alo, ahi]; res['aux_AR_in_band'] = bool(alo <= res['mean_ar_pct'] <= ahi)
        res['aux_other_bands'] = {k: dict(band=[c['rep'] - (c['rep'] - b) / 2, c['rep'] + (c['rep'] - b) / 2],
                                          inside=bool(c['rep'] - (c['rep'] - b) / 2 <= mean <= c['rep'] + (c['rep'] - b) / 2))
                                  for k, b in c['other'].items()}
        res['seeds_in_band'] = int(sum(lo <= x <= hi for x in srs))
    else:
        res['R1'] = 'undecidable'
    if len(ok) == 5:
        k = int(sum(x > c['comp'] for x in srs)); res['R2_count'] = k
        res['R2'] = 'pass' if k >= 4 else 'fail'
        mx = max(c['other'].values())
        res['aux_R2_vs_best_baseline'] = dict(threshold=mx, count=int(sum(x > mx for x in srs)))
        res['R3_EW_count'] = int(sum(x > ew_sr for x in srs)); res['R3_EW'] = 'pass' if res['R3_EW_count'] >= 4 else 'fail'
    else:
        res['R2'] = 'undecidable'; res['R3_EW'] = 'undecidable'
    if 'undecidable' in (res['R1'], res['R2']):
        g = '판정 불가'
    else:
        npass = (res['R1'] == 'pass') + (res['R2'] == 'pass')
        g = {2: '재현', 1: '부분 재현', 0: '미재현'}[npass]
    res['grade'] = '탐색적 ' + g
    return res


def main():
    a = sys.argv
    paper = a[a.index('--paper') + 1]; c = P[paper]
    work = pathlib.Path(a[a.index('--work') + 1]).expanduser()
    bm = benchmarks(c, work)
    if '--benchmarks-only' in a:
        print(json.dumps(bm, indent=1)); return
    outdir = pathlib.Path(a[a.index('--out') + 1]).expanduser()
    ew_sr = bm['EW_daily_cost0']['sr']
    res = {'paper': paper, 'reported': {'sr': c['rep'], 'comparator': c['comp_name'], 'comparator_sr': c['comp']},
           'benchmarks': bm, 'primary': '_'.join(PRIMARY), 'arms': {}}
    for arm in c['arms']:
        for ev in c['evals']:
            res['arms'][f'{arm}_{ev}'] = judge_arm(c, outdir, work, arm, ev, ew_sr)
    res['primary_grade'] = res['arms']['_'.join(PRIMARY)]['grade']
    (outdir / 'judge.json').write_text(json.dumps(res, indent=1, ensure_ascii=False))
    print(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == '__main__':
    main()
