"""AlphaMix+ 29-stock run (notes/alphamix_t2_b29_prereg.md): write the authors' bundled price files as the data snapshot
read by the UNCHANGED runner replication/alphamix_t2.py. usage: python alphamix_t2_bundle.py <PM/data/dj30 dir> <T2_OUT>"""
import hashlib, json, pathlib, sys, time
import pandas as pd
DIGEST = 'd9d1dc1d3af18b7d0106f9b4f54bc5347eda4915f090bc06f5b03aa4060e3c26'
TICKERS = ['AXP', 'AMGN', 'AAPL', 'BA', 'CAT', 'CSCO', 'CVX', 'GS', 'HD', 'HON', 'IBM', 'INTC', 'JNJ', 'KO', 'JPM', 'MCD', 'MMM', 'MRK', 'MSFT', 'NKE', 'PG', 'TRV', 'UNH', 'CRM', 'VZ', 'V', 'WBA', 'WMT', 'DIS', 'DOW']
COLS = ['date', 'open', 'high', 'low', 'close', 'adjcp', 'volume', 'tic', 'day']
def digest(d): return hashlib.sha256(''.join('%s:%s\n' % (t, hashlib.sha256((d / (t + '.csv')).read_bytes()).hexdigest()) for t in sorted(TICKERS)).encode()).hexdigest()
def build(d, out):
    d, snap = pathlib.Path(d), pathlib.Path(out) / 'snapshot'
    assert digest(d) == DIGEST, ('author files differ', digest(d))
    if (snap / 'meta.json').exists(): print('snapshot exists'); return
    df = pd.concat([pd.read_csv(d / (t + '.csv'), dtype={'date': str, 'tic': str}, float_precision='round_trip')[COLS] for t in TICKERS])
    df = df[(df.date >= '2012-01-01') & (df.date < '2022-01-01')].sort_values(['date', 'tic']).reset_index(drop=True)
    assert df.tic.nunique() == 30 and not df.isna().any().any() and not df.duplicated(['date', 'tic']).any()
    n = df.groupby('tic').date.nunique(); assert n.drop('DOW').nunique() == 1 and n['DOW'] < n['WBA'], n.to_dict()
    dt = {'date': 'object', 'open': 'float64', 'high': 'float64', 'low': 'float64', 'close': 'float64', 'adjcp': 'float64', 'volume': 'float64', 'tic': 'object', 'day': 'int32'}
    df = df.astype(dt); snap.mkdir(parents=True, exist_ok=True); f = snap / 'dj30_raw.csv.gz'; df.to_csv(f, index=False)
    back = pd.read_csv(f, dtype={'date': str, 'tic': str}, float_precision='round_trip').astype(dt)[COLS]
    pd.testing.assert_frame_equal(back, df, check_exact=True)
    (snap / 'meta.json').write_text(json.dumps(dict(key=dict(start='2012-01-01', end='2022-01-01', tickers=TICKERS, interval='1D'), sha256=hashlib.sha256(f.read_bytes()).hexdigest(),
        shape=list(df.shape), columns=COLS, dtypes=dt, tickers_got=sorted(df.tic.unique()), created=time.strftime('%Y-%m-%d %H:%M:%S %Z'), source='PRUDEX-Compass @2b62831 AlphaMix+/PM/data/dj30', author_digest=DIGEST), indent=1))
    print('snapshot written', df.shape, df.date.min(), df.date.max())
if __name__ == '__main__': build(sys.argv[1], sys.argv[2])
