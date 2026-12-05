# -*- coding: utf-8 -*-
"""Positive control for the FinRL arm of the executed future-information check.
Rules: notes/future_info_check_pc_prereg.md. Reuses replication/future_info_check.py (not modified).

A known one-day look-ahead is injected in the loading step: right after the snapshot CSV is read, every numeric
field of each ticker is replaced by its value on the next trading day (row t holds t+1), then FinRL's own
load_data continues unchanged (covariances, split, environment). The unchanged check is then run on the same ten
saved models, the same ten dates and the same perturbation noise as the original FinRL arm.
No returns, Sharpe ratios or values are read or computed.

    PYTHONPATH=.t3env/pylib python3 replication/future_info_check_pc.py selftest
    PYTHONPATH=.t3env/pylib python3 replication/future_info_check_pc.py run replication/future_info_check_pc.json
"""
import contextlib
import gzip
import hashlib
import json
import os
import pathlib
import shutil
import sys
import tempfile
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import future_info_check as F  # noqa: E402  (frozen)

ORIG = os.path.join(HERE, 'future_info_check_finrl.json')   # dates of the original arm
ARMS = {'all': None,                                           # verdict arm: every numeric field shifted
        'tech': ['macd', 'boll_ub', 'boll_lb', 'rsi_30', 'cci_30', 'dx_30', 'close_30_sma', 'close_60_sma']}
                                                               # descriptive arm: indicators only (covariance clean)


def shift_frame(df, cols):
    """Row (t, tic) gets the values of (next date, tic) for the given numeric columns; the last date is dropped."""
    import pandas as pd
    df = df.sort_values(['time', 'tic']).reset_index(drop=True)
    num = [c for c in df.columns if c not in ('index', 'time', 'tic') and pd.api.types.is_numeric_dtype(df[c])]
    cols = num if cols is None else cols
    df[cols] = df.groupby('tic')[cols].shift(-1)
    last = sorted(df.time.unique())[-1]
    return df[df.time != last].reset_index(drop=True)


@contextlib.contextmanager
def leaky_read(cols):
    """Inject the leak only inside pandas.read_csv while FinRL's load_data runs."""
    import pandas as pd
    orig = pd.read_csv

    def patched(*a, **k):
        return shift_frame(orig(*a, **k), cols)
    pd.read_csv = patched
    try:
        yield
    finally:
        pd.read_csv = orig


def load_with(T, raw, cols):
    """Write raw bytes to a temp snapshot, point FinRL at it, load with the leak injected."""
    tmpd = tempfile.mkdtemp(prefix='fpc_')
    os.makedirs(os.path.join(tmpd, 'data'))
    open(os.path.join(tmpd, 'data', 'snapshot.csv.gz'), 'wb').write(gzip.compress(raw))
    D0, M0 = T.D, T.SNAP_MD5
    T.D, T.SNAP_MD5 = pathlib.Path(tmpd), hashlib.md5(raw).hexdigest()
    try:
        with leaky_read(cols):
            return T.load_data()
    finally:
        T.D, T.SNAP_MD5 = D0, M0
        shutil.rmtree(tmpd, ignore_errors=True)


def setup():
    import finrl_t3_run as T
    T.setup_fm(str(pathlib.Path(HERE).parent / '.t3env' / 'fm'))
    raw = gzip.decompress((T.D / 'data' / 'snapshot.csv.gz').read_bytes())
    assert hashlib.md5(raw).hexdigest() == T.SNAP_MD5
    return T, raw


def selftest():
    T, raw = setup()
    clean = T.load_data()
    leak = load_with(T, raw, None)
    dates = sorted(clean.time.unique())
    for t in (dates[300], dates[1000], dates[-10]):
        nxt = dates[dates.index(t) + 1]
        a = leak[leak.time == t].set_index('tic')
        b = clean[clean.time == nxt].set_index('tic')
        assert np.allclose(a['close'], b.loc[a.index, 'close']), 'row t must hold t+1 close'
        assert np.allclose(a['cov_list'].iloc[0], b['cov_list'].iloc[0]), 'cov at t must equal clean cov at t+1'
    tl = load_with(T, raw, ARMS['tech'])
    t = dates[500]; nxt = dates[dates.index(t) + 1]
    a = tl[tl.time == t].set_index('tic'); b = clean[clean.time == t].set_index('tic'); c = clean[clean.time == nxt].set_index('tic')
    assert np.allclose(a['close'], b['close']) and np.allclose(a['cov_list'].iloc[0], b['cov_list'].iloc[0])
    assert np.allclose(a['macd'], c.loc[a.index, 'macd'])
    print('selftest ok')


def classify_arm(prog, models):
    out = {}
    for k in models:
        out[k] = F.classify_model(prog[k]['repeat_diff'], list(prog[k]['per_date'].values()))
    return out


def verdict(classes):
    """Pre-registered (notes/future_info_check_pc_prereg.md section 4), verdict arm only."""
    det = sum(v == 'detected' for v in classes.values())
    und = sum(v == 'undetermined' for v in classes.values())
    by = {a: sum(v == 'detected' for k, v in classes.items() if k.startswith(a)) for a in ('a2c', 'ppo')}
    code = 'P1' if det == 10 else ('P3' if det == 0 and und == 0 else 'P2')
    return dict(code=code, detected=det, undetermined=und, by_algo=by)


def run(out_json):
    out_json = os.path.abspath(out_json)
    assert not os.path.exists(out_json), 'already run'
    from stable_baselines3 import A2C, PPO
    T, raw = setup()
    dates = json.load(open(ORIG))['dates']
    assert len(dates) == F.K
    lines = raw.decode('utf-8').splitlines(True)
    import csv
    hdr = next(csv.reader([lines[0]]))
    tcol = hdr.index('time')
    num = [i for i, h in enumerate(hdr) if h not in ('index', 'time', 'tic')]
    SPE, kw = T.make_spe(), T.env_kwargs(28)
    mdir = pathlib.Path(HERE).parent / '.t3env' / 'models'
    models = {}
    for a in F.FR_ALGOS:
        for s in F.FR_SEEDS:
            cls = A2C if a == 'a2c' else PPO
            models['%s_%d' % (a, s)] = cls.load(str(mdir / ('%s_%s_%s_s%d.zip' % (a, F.FR_WIN, F.FR_COND, s))),
                                                device='cpu')

    def weights(df, k):
        a, s = k.split('_')
        trade = T.split(df, *T.WINDOWS[F.FR_WIN])
        r = T._predict(models[k], trade, kw, SPE, int(s)).filter(like='w_')
        return [str(i)[:10] for i in r.index], r.to_numpy()

    res = {'prereg': 'notes/future_info_check_pc_prereg.md', 'dates': dates, 'tol': F.TOL, 'arms': {}}
    for arm, cols in ARMS.items():
        df0 = load_with(T, raw, cols)
        prog, base = {}, {}
        for k in models:
            d0, w0 = weights(df0, k)
            d1, w1 = weights(df0, k)
            assert d0 == d1
            base[k] = (d0, w0)
            prog[k] = {'repeat_diff': float(np.abs(w0 - w1).max()), 'per_date': {}}
        for i, t in enumerate(dates):
            new, n = F.perturb_lines(lines, t, tcol, num, np.random.RandomState(F.NOISE_SEED + i), 'mul')
            df = load_with(T, ''.join(new).encode('utf-8'), cols)
            for k in models:
                d, w = weights(df, k)
                assert d == base[k][0]
                prog[k]['per_date'][t] = dict(F.compare(base[k][1], w, d, t, lag=1), rows_changed=n)
            print(arm, 'date', t, 'done', time.strftime('%F %T'), flush=True)
        cl = classify_arm(prog, models)
        for k in models:
            prog[k]['class'] = cl[k]
            prog[k]['dates_detected'] = sum(r['diff_at_t'] > F.TOL for r in prog[k]['per_date'].values())
        res['arms'][arm] = {'models': prog, 'summary': verdict(cl)}
        json.dump(res, open(out_json + '.partial', 'w'), indent=1)
    res['verdict'] = res['arms']['all']['summary']
    json.dump(res, open(out_json, 'w'), indent=1)
    os.remove(out_json + '.partial')
    print(json.dumps({a: v['summary'] for a, v in res['arms'].items()}, indent=1))


if __name__ == '__main__':
    {'selftest': lambda: selftest(), 'run': lambda: run(sys.argv[2])}[sys.argv[1]]()
