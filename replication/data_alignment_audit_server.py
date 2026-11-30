# -*- coding: utf-8 -*-
"""Data alignment audit, server part (notes/data_alignment_audit_prereg.md). Exploratory. Data and code only.
  ~/f4work/wavecorr/p37/bin/python  data_alignment_audit_server.py xiongli  OUT
  ~/f4work/ensemble/p37/bin/python  data_alignment_audit_server.py ensemble OUT   (cwd = ~/f4work/ensemble/repo)
  ~/f4work/p37/bin/python           data_alignment_audit_server.py rat      OUT   (cwd = ~/f4work/RAT)
Python 3.7 compatible.
"""
import json
import os
import sys

import numpy as np
import pandas as pd

HOME = os.path.expanduser('~')


def per_date(d, dcol, tcol):
    g_set = d.groupby(dcol)[tcol].apply(lambda s: tuple(sorted(s)))
    g_ord = d.groupby(dcol, sort=True)[tcol].apply(tuple)
    sizes = pd.Series([len(x) for x in g_set], index=g_set.index)
    out = {'n_dates': int(len(g_set)), 'tickers_per_date_counts': {str(k): int(v) for k, v in sizes.value_counts().items()},
           'distinct_ticker_sets': int(g_set.nunique()), 'distinct_row_orders': int(g_ord.nunique())}
    if sizes.nunique() > 1:
        mode = sizes.mode().iloc[0]
        bad = sizes[sizes != mode]
        out['dates_with_other_count'] = [str(x) for x in bad.index[:20]]
        full = set(g_set[sizes == mode].iloc[0])
        out['missing_on_those_dates'] = {str(k): sorted(full - set(g_set[k])) for k in bad.index[:10]}
    return out


def xiongli():
    f = os.path.join(HOME, 'f4work/li2019/gym_copy/envs/portfolio/Data_Daily_Stock_Dow_Jones_30/dow_jones_30_daily_price.csv')
    d1 = pd.read_csv(f)
    vc = d1.tic.value_counts()
    full = list(vc.index[vc == 4711])
    res = {'n_tickers_with_4711_rows': len(full), 'NKE_rows': int(vc.get('NKE', 0)), 'KO_rows': int(vc.get('KO', 0))}
    sel = full + ['NKE', 'KO']
    d2 = d1[d1.tic.isin(sel)][~d1.datadate.isin([20010912, 20010913, '20010912', '20010913'])]
    res['NKE_KO_in_4711_list'] = [t for t in ('NKE', 'KO') if t in full]
    for name, lo, hi in (('train_2009_2016', 20090000, 20160000), ('test_gt2014', 20140000, 99999999),
                         ('test_gt2016', 20160000, 99999999)):
        dd = d2[(d2.datadate > lo) & (d2.datadate < hi)]
        res[name] = per_date(dd, 'datadate', 'tic')
    return res


def ensemble():
    sys.path.insert(0, os.getcwd())
    from preprocessing import preprocessors as pp
    from config import config
    df = pp.load_dataset(file_name=config.TRAINING_DATA_FILE)
    df = df[df.datadate >= 20090000]
    dfp = pp.calcualte_price(df)
    dff = pp.add_technical_indicator(dfp)          # sorted by tic, datadate; before the code's bfill
    res = {'rows': int(len(dff)), 'nan_by_col': {c: int(v) for c, v in dff.isna().sum().items() if v}}
    # classify each NaN cell: leading run of its ticker (filled from same ticker), else filled from a later row
    pos = {}
    for c in [c for c in dff.columns if dff[c].isna().any()]:
        lead = trail_cross = interior = 0
        for t, g in dff.groupby('tic', sort=False):
            v = g[c].isna().values
            k = 0
            while k < len(v) and v[k]:
                k += 1
            lead += k
            rest = v[k:]
            if rest.any():
                j = len(rest)
                while j > 0 and rest[j - 1]:
                    j -= 1
                trail_cross += int(len(rest) - j)        # trailing NaN -> bfill takes the NEXT ticker's first value
                interior += int(rest[:j].sum())          # interior NaN -> bfill takes a later date's value
        pos[c] = {'leading_same_ticker': lead, 'trailing_filled_from_next_ticker': trail_cross, 'interior_filled_from_later_date': interior}
    res['nan_positions'] = pos
    dff2 = dff.fillna(method='bfill')
    tr = dff2[(dff2.datadate > 20151001) & (dff2.datadate <= 20200707)]
    res['trade_period_per_date'] = per_date(tr, 'datadate', 'tic')
    res['all_per_date'] = per_date(dff2, 'datadate', 'tic')
    return res


def rat():
    src = open('main.py').read()
    cut = '\nstart = parse_time(FLAGS.start)\n'
    assert src.count(cut) == 1
    head = src.split(cut)[0]
    sys.argv = ['main.py', '--x_window_size', '30']
    g = {'__name__': 'rat_head'}
    exec(compile(head, 'main.py', 'exec'), g)
    g['panel_fillna'] = lambda panel, type='bfill': panel          # no fill: count raw gaps
    start, end = g['parse_time']('2016/01/01'), g['parse_time']('2018/01/01')
    vf = g['get_volume_forward'](end - start, 0.08, False)
    hm = g['HistoryManager'](coin_number=11, end=end, volume_average_days=30, volume_forward=vf, online=False)
    panel = hm.get_global_panel(start, end, period=1800, features=g['get_type_list'](4))
    arr = panel.values                                              # [feature, coin, time]
    n = arr.shape[2]
    split = int((1 - 0.08) * n)
    res = {'coins': [str(c) for c in panel.major_axis], 'features': [str(f) for f in panel.items], 'n_periods': int(n),
           'test_from_index': split, 'nan_total': int(np.isnan(arr).sum()), 'nan_test': int(np.isnan(arr[:, :, split:]).sum()),
           'cells_test': int(arr[:, :, split:].size)}
    per = {}
    for i, c in enumerate(panel.major_axis):
        a = arr[:, i, :]
        per[str(c)] = {'nan_total': int(np.isnan(a).sum()), 'nan_test': int(np.isnan(a[:, split:]).sum()),
                       'first_valid_close_index': int(np.argmax(~np.isnan(a[0]))) if (~np.isnan(a[0])).any() else None}
    res['per_coin'] = per
    return res


if __name__ == '__main__':
    r = {'xiongli': xiongli, 'ensemble': ensemble, 'rat': rat}[sys.argv[1]]()
    json.dump(r, open(sys.argv[2], 'w'), indent=1, default=str)
    print(json.dumps(r, indent=1, default=str)[:6000])
