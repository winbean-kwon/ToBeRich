# -*- coding: utf-8 -*-
# HARLF 탐색적 F7x 판정. notes/funnel_f7x_harlf_prereg.md 3~4절 그대로(실행 전 고정, 합성 데이터로만 시험).
# 사용: python3 replication/funnel_f7x_harlf_judge.py <run_dir> <out.json>
# 읽는 것: 메타(지표) 백테스트 CSV(노트북 시드 1, 보조 시드 1~5), 지표 하위 에이전트 CSV, clean_data.csv,
#         portfolio_evolution.csv. NLP·슈퍼 CSV는 기술 통계만(비교 대상 아님, 감성 시뮬레이션).
import json, math, pathlib, sys
import numpy as np
import pandas as pd

TICKERS = ['GC=F', 'SI=F', '^DJI', '^IXIC', 'CL=F', '^GSPC', '^STOXX50E',
           '^FCHI', '^FTSE', '^HSI', '000001.SS', '^KS11', '^BSESN', '^NSEI']
T0, T1 = '2018-01', '2024-12'          # 시험 구간 행(노트북 백테스트는 2024-10에서 끝남)
REP = {'meta_metrics': {'sharpe': 0.8, 'roi': 14.7, 'vol': 16.0},   # Table 2·3 [check]
       'ew': {'sharpe': 0.57, 'roi': 7.5, 'vol': 13.3}, 'sp500': {'sharpe': 0.63, 'roi': 13.2, 'vol': 19.7},
       'base': {'ppo': 0.6, 'sac': 0.6, 'td3': 0.8, 'ddpg': 0.5}}
COMP = 0.63                             # 같은 표의 보고값보다 낮은 외부 기준선 중 최고(S&P 500)
HALF = (REP['meta_metrics']['sharpe'] - COMP) / 2          # 0.085
BAND = (REP['meta_metrics']['sharpe'] - HALF, REP['meta_metrics']['sharpe'] + HALF)
ROI_BAND = (14.7 - (14.7 - 13.2) / 2, 14.7 + (14.7 - 13.2) / 2)
MIN_N = 60


def stats(r):
    r = np.asarray(r, dtype=float)
    n = len(r); m = r.mean(); s1 = r.std(ddof=1); s0 = r.std(ddof=0)
    g = np.prod(1 + r)
    return {'n': n,
            'sharpe': float(m / s1 * math.sqrt(12)) if s1 > 0 else float('nan'),          # 주 공식
            'sharpe_ddof0': float(m / s0 * math.sqrt(12)) if s0 > 0 else float('nan'),
            'ann_roi_cagr_pct': float((g ** (12 / n) - 1) * 100) if g > 0 else float('nan'),  # 주 공식
            'ann_roi_arith_pct': float(m * 12 * 100),
            'ann_vol_pct': float(s1 * math.sqrt(12) * 100)}


def test_rows(df):
    df = df.copy(); df['month'] = df['month'].astype(str)
    return df[(df['month'] >= T0) & (df['month'] <= T1)].reset_index(drop=True)


def month_block(px, month):
    s = pd.to_datetime(month + '-01'); e = s + pd.offsets.MonthEnd(0)
    return px.loc[s:e, TICKERS]


def main(run, out):
    run = pathlib.Path(run)
    px = pd.read_csv(run / 'metrics_used' / 'price' / 'clean_data.csv', index_col='Date', parse_dates=True)
    res = {'band': BAND, 'comparator': COMP, 'roi_band': ROI_BAND}

    meta = test_rows(pd.read_csv(run / 'Meta' / 'Metrics_obs' / 'backtest_meta_seed_1.csv'))
    months = meta['month'].tolist()
    res['test_months'] = {'n': len(months), 'first': months[0] if months else None, 'last': months[-1] if months else None}

    # 노트북 환경 회계(가중치 × 가격 수준의 합) 복제 — 메타 CSV의 roi와 같아야 한다
    wcols = [f'weight_{t}' for t in TICKERS]
    rep_err = []
    bm = {'ew_env': [], 'sp500_env': [], 'ew_cap': [], 'ew_bh2003': [], 'meta_capw': []}
    pe = pd.read_csv(run / 'metrics_used' / 'price' / 'portfolio_evolution.csv', index_col='Date', parse_dates=True)['Portfolio_Value']
    for i, m in enumerate(months):
        b = month_block(px, m); P0, P1 = b.iloc[0].values, b.iloc[-1].values
        w = meta.loc[i, wcols].values.astype(float)
        rep_err.append(abs((P1 * w).sum() / (P0 * w).sum() - 1 - meta.loc[i, 'roi']))
        e = np.ones(14) / 14
        bm['ew_env'].append((P1 * e).sum() / (P0 * e).sum() - 1)
        j = TICKERS.index('^GSPC'); bm['sp500_env'].append(P1[j] / P0[j] - 1)
        bm['ew_cap'].append(float(np.mean(P1 / P0 - 1)))
        q = pe.loc[b.index[0]:b.index[-1]]; bm['ew_bh2003'].append(q.iloc[-1] / q.iloc[0] - 1)
        bm['meta_capw'].append(float((w * (P1 / P0 - 1)).sum()))
    res['env_replica_max_abs_err'] = float(max(rep_err)) if rep_err else None
    res['benchmarks'] = {k: stats(v) for k, v in bm.items() if k != 'meta_capw'}
    # 보정 점검용: 표준 월말→월말 수익률(같은 달 목록)
    me = px[TICKERS].resample('ME').last()
    me.index = me.index.strftime('%Y-%m')
    prev = [me.index[me.index.get_loc(m) - 1] for m in months]
    sp_me = (me.loc[months, '^GSPC'].values / me.loc[prev, '^GSPC'].values - 1)
    ew_me = np.mean(me.loc[months, TICKERS].values / me.loc[prev, TICKERS].values - 1, axis=1)
    res['benchmarks']['sp500_monthend'] = stats(sp_me)
    res['benchmarks']['ew_cap_monthend'] = stats(ew_me)
    res['calibration_flags'] = {k: abs(v['sharpe'] - (REP['sp500'] if 'sp500' in k else REP['ew'])['sharpe']) > 0.10
                                for k, v in res['benchmarks'].items()}

    # 주 판정: 노트북 메타(지표) 시드 1
    ms = stats(meta['roi'].values); res['meta_metrics_seed1'] = ms
    res['meta_metrics_seed1_capital_weight_reeval'] = stats(bm['meta_capw'])
    thr = max(res['benchmarks']['ew_env']['sharpe'], res['benchmarks']['ew_cap']['sharpe'],
              res['benchmarks']['sp500_env']['sharpe'])
    res['r2_threshold'] = thr
    if len(months) < MIN_N:
        res['grade'] = '탐색적 판정 불가(시험 행 부족)'
    else:
        r1 = BAND[0] <= ms['sharpe'] <= BAND[1]
        r2 = ms['sharpe'] > thr
        res['R1'] = r1; res['R2'] = r2
        res['R1_side'] = 'in' if r1 else ('below' if ms['sharpe'] < BAND[0] else 'above')
        res['grade'] = '탐색적 ' + ('재현' if r1 and r2 else '부분 재현' if (r1 or r2) else '미재현')
        res['aux_roi_in_band'] = ROI_BAND[0] <= ms['ann_roi_cagr_pct'] <= ROI_BAND[1]
        res['aux_r2_vs_reported_063'] = ms['sharpe'] > COMP
        res['sensitivity'] = {'R1_ddof0': BAND[0] <= ms['sharpe_ddof0'] <= BAND[1]}

    # 보조 판정: 셀 65 시드 1~5
    aux = {}
    for k in [1, 2, 3, 4, 5]:
        f = run / 'F7X_META' / f'backtest_meta_metrics_seed_{k}.csv'
        if f.exists():
            d = test_rows(pd.read_csv(f)); aux[k] = stats(d['roi'].values)
            if k == 1:
                res['aux_seed1_equals_main'] = bool(np.allclose(d['roi'].values, meta['roi'].values, rtol=0, atol=1e-12))
    res['aux_meta_seeds'] = aux
    if len(aux) >= 3:
        sh = [v['sharpe'] for v in aux.values()]
        med = float(np.median(sh))
        res['aux_R1p'] = {'median': med, 'mean': float(np.mean(sh)), 'sd': float(np.std(sh, ddof=1)),
                          'pass': BAND[0] <= med <= BAND[1], 'in_band_count': int(sum(BAND[0] <= s <= BAND[1] for s in sh))}
        res['aux_R2p'] = {'count_above_thr': int(sum(s > thr for s in sh)), 'n': len(sh),
                          'pass': (len(sh) == 5 and sum(s > thr for s in sh) >= 4)}
    else:
        res['aux_R1p'] = res['aux_R2p'] = '판정 불가(완료 3개 미만)'

    # 보조(등급 없음): 지표 하위 에이전트, 시드 1~5 중앙값
    base = {}
    for a in ['ppo', 'sac', 'ddpg', 'td3']:
        per = {}
        for s in [1, 2, 3, 4, 5]:
            f = run / 'backtest_results' / a / f'seed_{s}.csv'
            if f.exists():
                per[s] = stats(test_rows(pd.read_csv(f))['roi'].values)
        sh = [v['sharpe'] for v in per.values()]
        base[a] = {'per_seed': per, 'median_sharpe': float(np.median(sh)) if sh else None,
                   'median_roi_cagr_pct': float(np.median([v['ann_roi_cagr_pct'] for v in per.values()])) if per else None,
                   'median_vol_pct': float(np.median([v['ann_vol_pct'] for v in per.values()])) if per else None,
                   'reported_sharpe': REP['base'][a],
                   'within_pm_0085': (abs(float(np.median(sh)) - REP['base'][a]) <= HALF) if sh else None}
    res['base_metrics'] = base

    # 기술 통계만(비교 대상 아님): NLP·슈퍼(감성 시뮬레이션)
    desc = {}
    for name, f in [('meta_nlp_seed1', run / 'Meta' / 'NLP_obs' / 'backtest_meta_seed_1.csv'),
                    ('super_seed1', run / 'SUPER' / 'backtest_super_meta_seed_1.csv')]:
        if f.exists():
            desc[name] = stats(test_rows(pd.read_csv(f))['roi'].values)
    res['simulated_sentiment_descriptive_only'] = desc
    pathlib.Path(out).write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float))
    print(json.dumps({k: res.get(k) for k in ['test_months', 'grade', 'R1', 'R2', 'r2_threshold', 'env_replica_max_abs_err']},
                     ensure_ascii=False, default=float))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
