# Exploratory description: AlphaMix+ market average with and without the author's bundled WBA file.
# usage: python3 replication/alphamix_bundled_wba_ew.py <dir with WBA.csv, AAPL.csv from PRUDEX-Compass AlphaMix+/PM/data/dj30>
import sys, pathlib, pandas as pd
R = pathlib.Path(__file__).resolve().parent / 'alphamix_t2/snapshot'; D = pathlib.Path(sys.argv[1])
def ser(t, col): x = pd.read_csv(D / (t + '.csv')); x['date'] = pd.to_datetime(x['date']).dt.strftime('%Y-%m-%d'); return x.set_index('date')[col]
tr = lambda z: ((1 + z.pct_change().iloc[1:].mean(axis=1)).prod() - 1) * 100
for y in ('S2021', 'S2020', 'S2019'):
    c = pd.read_csv(R / ('test_close_%s.csv' % y))
    if 'tic' in c.columns: c = c.pivot(index='date', columns='tic', values='close')
    else: c = c.set_index(c.columns[0])
    c.index = pd.to_datetime(c.index).strftime('%Y-%m-%d')
    for col in ('close', 'adjcp'):
        w = ser('WBA', col).reindex(c.index)
        print(y, c.shape, col, 'AAPL max diff %.4f' % (ser('AAPL', col).reindex(c.index) - c['AAPL']).abs().max(), 'WBA missing', int(w.isna().sum()), 'EW28 %.2f' % tr(c), 'EW29 %.2f' % tr(c.assign(WBA=w)))
