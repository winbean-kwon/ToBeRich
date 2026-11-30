# -*- coding: utf-8 -*-
"""Data alignment audit (notes/data_alignment_audit_prereg.md). Exploratory. Data files only, no performance files.
Local part (Mac):   python3 replication/data_alignment_audit.py local  OUT_JSON
Server part (WSL):  python3 replication/data_alignment_audit.py server OUT_JSON
"""
import json
import os
import sqlite3
import sys

import pandas as pd

HOME = os.path.expanduser('~')
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def long_check(df, date_col, tic_col, start=None, end=None):
    d = df.copy()
    d[date_col] = pd.to_datetime(d[date_col], utc=True).dt.strftime('%Y-%m-%d')
    if start:
        d = d[d[date_col] >= start]
    if end:
        d = d[d[date_col] <= end]
    g_set = d.groupby(date_col)[tic_col].apply(lambda s: tuple(sorted(s)))
    g_ord = d.groupby(date_col, sort=True)[tic_col].apply(tuple)
    dup = int(d.duplicated([date_col, tic_col]).sum())
    sizes = sorted(set(map(len, g_set)))
    return {'n_dates': int(len(g_set)), 'range': [g_set.index.min(), g_set.index.max()],
            'distinct_ticker_sets': int(g_set.nunique()), 'tickers_per_date': sizes,
            'distinct_row_orders_in_file': int(g_ord.nunique()), 'duplicate_date_tic_rows': dup,
            'nan_cells': int(d.isna().sum().sum())}


def wide_check(df, date_col):
    idx = pd.to_datetime(df[date_col], utc=True)
    return {'n_rows': int(len(df)), 'dates_unique': bool(idx.is_unique), 'dates_monotonic': bool(idx.is_monotonic_increasing),
            'range': [str(idx.min().date()), str(idx.max().date())], 'nan_cells': int(df.isna().sum().sum())}


def local():
    out = {}
    # FinRL T3 (snapshot used by our runs)
    d = pd.read_csv(os.path.join(REPO, 'replication/finrl_t3/data/snapshot.csv.gz'))
    out['FinRL'] = long_check(d, 'time', 'tic')
    # DeepAries (dj30 data used by our runs)
    d = pd.read_csv(os.path.join(REPO, '.t1env/DeepAries/data/dj30/dj30_data.csv'))
    out['DeepAries'] = long_check(d, 'date', 'tic')
    out['DeepAries_from_2000'] = long_check(d, 'date', 'tic', start='2000-01-01')
    # MARS (wide file per split)
    for sp in ('training', 'validation', 'test'):
        d = pd.read_csv(os.path.join(REPO, '.marswork/L/data/%s_data.csv' % sp))
        out['MARS_' + sp] = wide_check(d, 'Date')
    # Markowitz Meets Bellman (30-stock raw and author files)
    d = pd.read_csv(os.path.join(HOME, 'f4mac/p2407/raw30/raw_data.csv'))
    out['MMB_raw30'] = long_check(d, 'date', 'tic')
    for f in ('train_data.csv', 'trade_data.csv'):
        d = pd.read_csv(os.path.join(HOME, 'f4mac/p2407/author', f))
        out['MMB_author_' + f] = long_check(d, 'date', 'tic')
    # FRONTIER preprocessed (wide, date index)
    for f in ('returns.csv.gz', 'log_returns.csv.gz', 'prices.csv.gz'):
        d = pd.read_csv(os.path.join(HOME, 'f4mac/frontier/data/DOW_30/preprocessed_data', f))
        out['FRONTIER_' + f] = wide_check(d, d.columns[0])
    return out


def server():
    out = {}
    f4 = os.path.join(HOME, 'f4work')
    # RAT: PGPortfolio sqlite; count NaN cells in the raw history panel per coin over the test span is done in code
    db = os.path.join(f4, 'Data.db')
    if os.path.exists(db):
        con = sqlite3.connect(db)
        tabs = [r[0] for r in con.execute("select name from sqlite_master where type='table'")]
        info = {'tables': tabs}
        if 'History' in tabs:
            info['coins'] = con.execute('select count(distinct coin) from History').fetchone()[0]
            info['rows'] = con.execute('select count(*) from History').fetchone()[0]
            info['date_range'] = con.execute('select min(date), max(date) from History').fetchone()
        out['RAT_db'] = info
    # FinRL-lineage server targets: find their processed CSVs by name
    for name, sub in (('Ensemble', 'ensemble'), ('PracticalDRL', 'f7x/xiong'), ('AdaptiveDDPG', 'f7x/li')):
        root = os.path.join(f4, sub)
        found = []
        for dp, dn, fn in os.walk(root):
            if '/env' in dp or '/p37' in dp or 'site-packages' in dp:
                continue
            for f in fn:
                if f.endswith('.csv') and os.path.getsize(os.path.join(dp, f)) > 200000:
                    found.append(os.path.join(dp, f))
        res = {}
        for p in found[:12]:
            try:
                d = pd.read_csv(p, nrows=5)
                cols = [c.lower() for c in d.columns]
                dc = next((c for c in d.columns if c.lower() in ('date', 'datadate', 'time')), None)
                tc = next((c for c in d.columns if c.lower() in ('tic', 'ticker')), None)
                if dc and tc:
                    res[p] = long_check(pd.read_csv(p), dc, tc)
                else:
                    res[p] = {'columns': cols[:8]}
            except Exception as e:  # noqa
                res[p] = {'error': str(e)[:200]}
        out[name] = res
    return out


if __name__ == '__main__':
    r = local() if sys.argv[1] == 'local' else server()
    json.dump(r, open(sys.argv[2], 'w'), indent=1, default=str)
    print(json.dumps(r, indent=1, default=str))
