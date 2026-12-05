# -*- coding: utf-8 -*-
"""Executed future-information check (Appendix B.3) on trained models. Rules: notes/future_info_check_prereg.md.

For each pre-drawn date t, every value dated after t in the raw input files is changed (rows dated <= t are kept
byte-identical), the data are reloaded through the method's own loader, and the trained model is run again with
its random state fixed. The check passes for a model if the weights labelled t are unchanged on every date.
No returns, Sharpe ratios or APV are read or computed here.

    python3 future_info_check.py --selftest                       # synthetic only, any machine
    ~/f4work/wavecorr/p37/bin/python future_info_check.py wavecorr OUT_JSON   # server WSL
    PYTHONPATH=.t3env/pylib python3 replication/future_info_check.py finrl OUT_JSON   # Mac
Python 3.7 compatible.
"""
import csv
import gzip
import hashlib
import io
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.expanduser('~')

K = 10                      # dates per model
DATE_SEED = 20261205        # numpy RandomState for the dates
NOISE_SEED = 20261206       # base seed for the perturbation noise
TOL = 1e-6                  # weight change counted as "changed"
REPEAT_TOL = 1e-7           # unperturbed repeat must agree to this, or the model is "undetermined"
ISO = re.compile(r'^\d{4}-\d{2}-\d{2}')

# ---------------------------------------------------------------- common


def pick_dates(cands):
    """K dates drawn without replacement from the ordered candidate list; returned in time order."""
    idx = np.random.RandomState(DATE_SEED).choice(len(cands), K, replace=False)
    return sorted(cands[i] for i in idx)


def perturb_lines(lines, t, date_col, num_cols, rng, mode):
    """lines: CSV text lines incl. header. Rows whose date (first 10 chars of date_col) > t get their numeric
    cells changed; all other lines are returned unchanged (byte-identical). mode 'add' adds N(0, .01),
    'mul' multiplies by exp(N(0, .05)). Returns (new_lines, n_changed_rows)."""
    out, n = [lines[0]], 0
    for ln in lines[1:]:
        if not ln.strip():
            out.append(ln)
            continue
        cells = next(csv.reader([ln]))
        d = cells[date_col][:10]
        assert ISO.match(d), d
        if d <= t:
            out.append(ln)
            continue
        for c in num_cols:
            try:
                v = float(cells[c])
            except ValueError:
                continue
            z = rng.normal()
            v = v + 0.01 * z if mode == 'add' else v * math.exp(0.05 * z)
            cells[c] = repr(v)
        s = io.StringIO()
        csv.writer(s, lineterminator='').writerow(cells)
        out.append(s.getvalue() + ('\n' if ln.endswith('\n') else ''))
        n += 1
    return out, n


def compare(base, other, dates, t, lag=0):
    """base/other: (rows, n) weight arrays aligned to dates (list of 'YYYY-MM-DD'). The compared row is the decision
    made at the close of t: row t when the label is the decision date (lag 0, WaveCorr), the next row when the
    label is the date the return ends (lag 1, FinRL). Returns the change at that row, the largest change on earlier
    rows, and the earliest changed row relative to it (None if no change)."""
    d = np.abs(np.asarray(other, float) - np.asarray(base, float)).max(axis=1)
    i = dates.index(t) + lag
    changed = np.where(d > TOL)[0]
    return {'diff_at_t': float(d[i]),
            'max_diff_before_t': float(d[:i].max()) if i > 0 else 0.0,
            'earliest_changed_offset': int(changed[0] - i) if len(changed) else None}


def classify_model(repeat_diff, per_date):
    """per_date: list of compare() results. 'undetermined' if the unperturbed repeat differs."""
    if repeat_diff is None or repeat_diff > REPEAT_TOL or len(per_date) != K:
        return 'undetermined'
    return 'detected' if any(r['diff_at_t'] > TOL for r in per_date) else 'passed'


def arm_summary(models):
    c = [m['class'] for m in models.values()]
    return {'n': len(c), 'detected': c.count('detected'), 'passed': c.count('passed'),
            'undetermined': c.count('undetermined')}


def statement(arms):
    """Fixed sentences (notes/future_info_check_prereg.md section 4)."""
    out = {}
    o, a = arms.get('wavecorr_orig'), arms.get('wavecorr_aligned')
    if o and a and o['n'] == 5 and a['n'] == 5:
        if o['detected'] == 5 and a['passed'] == 5:
            out['wavecorr'] = 'S1'
        elif o['detected'] < 5 and o['undetermined'] == 0:
            out['wavecorr'] = 'S2'
        elif a['detected'] >= 1:
            out['wavecorr'] = 'S3'
        else:
            out['wavecorr'] = 'S4'
    else:
        out['wavecorr'] = 'incomplete'
    f = arms.get('finrl')
    if f and f['n'] == 10:
        if f['passed'] == 10:
            out['finrl'] = 'F1'
        elif f['detected'] >= 1:
            out['finrl'] = 'F2'
        else:
            out['finrl'] = 'F3'
    else:
        out['finrl'] = 'incomplete'
    return out


def load_prog(p):
    return json.load(open(p)) if os.path.exists(p) else {}


def save_prog(p, prog):
    tmp = p + '.tmp'
    json.dump(prog, open(tmp, 'w'), indent=1)
    os.replace(tmp, p)

# ---------------------------------------------------------------- WaveCorr (server WSL, p37)


WC_SRC = {'wavecorr_orig': os.path.join(HOME, 'f4work', 'wavecorr', 'repo', 'src'),
          'wavecorr_aligned': os.path.join(HOME, 'f4work', 'wavecorr_aligned', 'src')}
WC_PY37 = os.path.join(HOME, 'f4work', 'wavecorr', 'p37', 'bin', 'python')
WC_ORDER = os.path.join(HOME, 'ToBeRich', 'data', 'funnel', 'wavecorr_aligned', 'order.json')
WC_LOADED = os.path.join(HOME, 'ToBeRich', 'data', 'funnel', 'wavecorr_f7x', 'loaded_stocks.json')
WC_TMP = os.path.join(HOME, 'f4work', 'future_check_tmp')
WC_SEEDS = [1112, 1113, 1114, 1115, 1116]
WC_TRAIN_LEN, WC_N_USED = 2766, 4220

WC_WORKER = r'''# -*- coding: utf-8 -*-
import os, sys, json
sys.path.insert(0, os.getcwd())
cond = json.load(open('cond.json'))
ORDER = cond['order']
_listdir = os.listdir
def _patched(p='.'):
    if os.path.normpath(str(p)) == os.path.normpath('data/can'):
        got = _listdir(p)
        assert sorted(got) == sorted(ORDER), 'file set differs'
        return list(ORDER)
    return _listdir(p)
os.listdir = _patched
src = open('wavecorr_run.py', encoding='utf-8').read()
CUTLINE = "\n# load the data from the assigned data set\n"
assert src.count(CUTLINE) == 1
head, rest = src.split(CUTLINE)
g = {'__name__': 'wavecorr_run_head', '__builtins__': __builtins__}
exec(compile(head, 'wavecorr_run.py', 'exec'), g)
assert g['epochs'] == 3000 and g['dataset_name'] == 'can' and g['tradeFee'] == 0.0005
g['train_mode'] = 0
g['restoreSavedModel'] = True
g['epochs'] = 1
exec(compile(CUTLINE.lstrip('\n') + rest, 'wavecorr_run.py', 'exec'), g)
g['runSingleExperiment'](cond['seed'], 1)
'''


def wc_read_lines(p):
    with open(p, newline='') as f:
        return f.read().splitlines(True)


def wc_run(arm, seed, tag, t, order):
    """One inference pass. tag 'B0'/'B0r' = unperturbed copy; otherwise perturb every file after t."""
    src = WC_SRC[arm]
    d = os.path.join(WC_TMP, '%s_%d_%s' % (arm, seed, tag))
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(os.path.join(d, 'data', 'can'))
    os.makedirs(os.path.join(d, 'results'))
    for f in os.listdir(src):
        if f.endswith('.py'):
            shutil.copy(os.path.join(src, f), d)
    nchg = 0
    for j, f in enumerate(sorted(order)):
        sp, dp = os.path.join(src, 'data', 'can', f), os.path.join(d, 'data', 'can', f)
        if t is None:
            shutil.copy(sp, dp)
            continue
        lines = wc_read_lines(sp)
        hdr = next(csv.reader([lines[0]]))
        assert hdr == ['date', 'x_close', 'y_close'], hdr
        rng = np.random.RandomState(NOISE_SEED + 1000 * WC_DATES_IDX[t] + j)
        new, n = perturb_lines(lines, t, 0, [1, 2], rng, 'add')
        nchg += n
        open(dp, 'w', newline='').write(''.join(new))
    rd = 'can_waveCorr_50stocks_seed%d_permutation1' % seed
    shutil.copytree(os.path.join(src, 'results', rd), os.path.join(d, 'results', rd))
    open(os.path.join(d, 'worker.py'), 'w').write(WC_WORKER)
    json.dump({'seed': seed, 'order': order}, open(os.path.join(d, 'cond.json'), 'w'))
    t0 = time.time()
    with open(os.path.join(d, 'stdout.log'), 'w') as fo, open(os.path.join(d, 'stderr.log'), 'w') as fe:
        rc = subprocess.call([WC_PY37, 'worker.py'], cwd=d, stdout=fo, stderr=fe, timeout=3600)
    out = {'rc': rc, 'seconds': round(time.time() - t0, 1), 'rows_changed': nchg}
    if rc == 0:
        rows = [r for r in csv.reader(open(os.path.join(d, 'results', rd, 'weightsMatrix_.csv'))) if r]
        out['dates'] = [r[0][:10] for r in rows]
        out['w'] = np.array([[float(v) for v in r[1:]] for r in rows])
        shutil.rmtree(d, ignore_errors=True)        # keep the folder on failure for the log
    return out


WC_DATES_IDX = {}


def wavecorr(out_json):
    order = json.load(open(WC_ORDER))['listdir_order_all']
    assert order[:50] == json.load(open(WC_LOADED))['listdir_order_first50'], 'file order differs from F7x'
    ref = [ln[:10] for ln in wc_read_lines(os.path.join(WC_SRC['wavecorr_aligned'], 'data', 'can', order[0]))[1:]]
    cands = ref[WC_TRAIN_LEN:WC_N_USED - 1]          # test rows except the last used row
    dates = pick_dates(cands)
    WC_DATES_IDX.update({t: i for i, t in enumerate(dates)})
    os.makedirs(WC_TMP, exist_ok=True)
    prog_p = out_json + '.progress.json'
    prog = load_prog(prog_p)
    prog['dates'] = dates
    arms = {}
    for arm in ('wavecorr_orig', 'wavecorr_aligned'):
        models = {}
        for s in WC_SEEDS:
            key = '%s_%d' % (arm, s)
            if key in prog and 'class' in prog[key]:
                models[key] = prog[key]
                continue
            base = wc_run(arm, s, 'B0', None, order)
            rep = wc_run(arm, s, 'B0r', None, order)
            rec = {'rc': [base['rc'], rep['rc']], 'per_date': {}}
            if base['rc'] == 0 and rep['rc'] == 0:
                assert base['dates'] == rep['dates']
                rec['repeat_diff'] = float(np.abs(base['w'] - rep['w']).max())
                for t in dates:
                    r = wc_run(arm, s, 'P%d' % WC_DATES_IDX[t], t, order)
                    rec['rc'].append(r['rc'])
                    if r['rc'] == 0:
                        assert r['dates'] == base['dates']
                        rec['per_date'][t] = dict(compare(base['w'], r['w'], base['dates'], t),
                                                  rows_changed=r['rows_changed'])
                    print(key, t, r['rc'], r['seconds'], flush=True)
            else:
                rec['repeat_diff'] = None
            rec['class'] = classify_model(rec['repeat_diff'], list(rec['per_date'].values()))
            models[key] = prog[key] = rec
            save_prog(prog_p, prog)
            print(key, rec['class'], flush=True)
        arms[arm] = arm_summary(models)
    res = {'prereg': 'notes/future_info_check_prereg.md', 'dates': dates, 'tol': TOL, 'repeat_tol': REPEAT_TOL,
           'arms': arms, 'models': {k: v for k, v in prog.items() if k != 'dates'}}
    json.dump(res, open(out_json, 'w'), indent=1)
    print(json.dumps(arms, indent=1))

# ---------------------------------------------------------------- FinRL (Mac)


FR_ALGOS, FR_SEEDS, FR_WIN, FR_COND = ('a2c', 'ppo'), range(5), 'W0', 'b'


def finrl(out_json):
    out_json = os.path.abspath(out_json)   # setup_fm changes the working directory
    import pathlib
    import tempfile
    sys.path.insert(0, HERE)
    import finrl_t3_run as T
    from stable_baselines3 import A2C, PPO
    T.setup_fm(str(pathlib.Path(HERE).parent / '.t3env' / 'fm'))
    mdir = pathlib.Path(HERE).parent / '.t3env' / 'models'
    raw = gzip.decompress((T.D / 'data' / 'snapshot.csv.gz').read_bytes())
    assert hashlib.md5(raw).hexdigest() == T.SNAP_MD5
    lines = raw.decode('utf-8').splitlines(True)
    hdr = next(csv.reader([lines[0]]))
    tcol = hdr.index('time')
    num = [i for i, h in enumerate(hdr) if h not in ('index', 'time', 'tic')]
    SPE, kw = T.make_spe(), T.env_kwargs(28)
    models = {}
    for a in FR_ALGOS:
        for s in FR_SEEDS:
            cls = A2C if a == 'a2c' else PPO
            models['%s_%d' % (a, s)] = cls.load(str(mdir / ('%s_%s_%s_s%d.zip' % (a, FR_WIN, FR_COND, s))), device='cpu')

    def weights(df, a, s):
        trade = T.split(df, *T.WINDOWS[FR_WIN])
        r = T._predict(models['%s_%d' % (a, s)], trade, kw, SPE, s).filter(like='w_')
        return [str(i)[:10] for i in r.index], r.to_numpy()

    prog_p = out_json + '.progress.json'
    prog = load_prog(prog_p)
    df0 = T.load_data()
    base = {}
    for k in models:
        a, s = k.split('_'); s = int(s)
        d0, w0 = weights(df0, a, s)
        d1, w1 = weights(df0, a, s)
        assert d0 == d1
        base[k] = (d0, w0)
        prog.setdefault(k, {'per_date': {}})['repeat_diff'] = float(np.abs(w0 - w1).max())
    dates = pick_dates(base['a2c_0'][0][:-1])
    prog['dates'] = dates
    del df0
    tmpd = tempfile.mkdtemp(prefix='fic_')
    D0, M0 = T.D, T.SNAP_MD5
    try:
        for i, t in enumerate(dates):
            if all(t in prog[k]['per_date'] for k in models):
                continue
            new, n = perturb_lines(lines, t, tcol, num, np.random.RandomState(NOISE_SEED + i), 'mul')
            b = ''.join(new).encode('utf-8')
            os.makedirs(os.path.join(tmpd, 'data'), exist_ok=True)
            open(os.path.join(tmpd, 'data', 'snapshot.csv.gz'), 'wb').write(gzip.compress(b))
            T.D, T.SNAP_MD5 = pathlib.Path(tmpd), hashlib.md5(b).hexdigest()
            df = T.load_data()
            T.D, T.SNAP_MD5 = D0, M0
            for k in models:
                a, s = k.split('_'); s = int(s)
                d, w = weights(df, a, s)
                assert d == base[k][0]
                prog[k]['per_date'][t] = dict(compare(base[k][1], w, d, t, lag=1), rows_changed=n)
            save_prog(prog_p, prog)
            print('date', t, 'done', time.strftime('%F %T'), flush=True)
    finally:
        T.D, T.SNAP_MD5 = D0, M0
        shutil.rmtree(tmpd, ignore_errors=True)
    for k in models:
        prog[k]['class'] = classify_model(prog[k]['repeat_diff'], list(prog[k]['per_date'].values()))
    save_prog(prog_p, prog)
    arms = {'finrl': arm_summary({k: prog[k] for k in models})}
    res = {'prereg': 'notes/future_info_check_prereg.md', 'dates': dates, 'tol': TOL, 'repeat_tol': REPEAT_TOL,
           'arms': arms, 'models': {k: prog[k] for k in models}}
    json.dump(res, open(out_json, 'w'), indent=1)
    print(json.dumps(arms, indent=1))

# ---------------------------------------------------------------- statements and selftest


def judge(wc_json, fr_json, out_json):
    """Combine the two outputs (either may be missing -> 'incomplete') and attach the fixed statements."""
    arms = {}
    for p in (wc_json, fr_json):
        if p and os.path.exists(p):
            arms.update(json.load(open(p))['arms'])
    res = {'arms': arms, 'statements': statement(arms)}
    json.dump(res, open(out_json, 'w'), indent=1)
    print(json.dumps(res, indent=1))


def selftest():
    cands = ['2020-01-%02d' % i for i in range(1, 31)]
    d1, d2 = pick_dates(cands), pick_dates(cands)
    assert d1 == d2 and len(set(d1)) == K and d1 == sorted(d1)
    lines = ['date,x_close,y_close\n', '2020-01-01,0.1,1.0\n', '2020-01-02,0.2,1.01\n', '2020-01-03,0.3,1.02\n']
    new, n = perturb_lines(lines, '2020-01-02', 0, [1, 2], np.random.RandomState(0), 'add')
    assert n == 1 and new[:3] == lines[:3] and new[3] != lines[3] and new[3].startswith('2020-01-03,')
    fl = ['index,time,close,tic\n', '0,2020-01-01 00:00:00,10.0,AAPL\n', '1,2020-01-02 00:00:00,11.0,AAPL\n']
    new, n = perturb_lines(fl, '2020-01-01', 1, [0, 2], np.random.RandomState(0), 'mul')
    assert n == 1 and new[1] == fl[1] and ',AAPL' in new[2] and new[2].split(',')[1] == '2020-01-02 00:00:00'
    dates = ['2020-01-0%d' % i for i in range(1, 6)]
    w = np.zeros((5, 3))
    leak = w.copy(); leak[2:, 0] = 0.1            # changing data after day 3 moves day 3 itself
    clean = w.copy(); clean[3:, 0] = 0.1          # only later days move
    r = compare(w, leak, dates, '2020-01-03'); assert r['diff_at_t'] > TOL and r['earliest_changed_offset'] == 0
    r = compare(w, clean, dates, '2020-01-03'); assert r['diff_at_t'] == 0 and r['earliest_changed_offset'] == 1
    lagged = w.copy(); lagged[3:, 0] = 0.1         # lag-1 labels: row of day 4 is the decision at close of day 3
    r = compare(w, lagged, dates, '2020-01-03', lag=1); assert r['diff_at_t'] > TOL      # one-day lookahead caught
    r = compare(w, lagged, dates, '2020-01-02', lag=1); assert r['diff_at_t'] == 0
    ok = [{'diff_at_t': 0.0}] * K
    assert classify_model(0.0, ok) == 'passed'
    assert classify_model(0.0, ok[:-1] + [{'diff_at_t': 1e-3}]) == 'detected'
    assert classify_model(1e-6, ok) == 'undetermined' and classify_model(None, ok) == 'undetermined'
    assert classify_model(0.0, ok[:3]) == 'undetermined'
    A = lambda n, d, p, u: {'n': n, 'detected': d, 'passed': p, 'undetermined': u}
    assert statement({'wavecorr_orig': A(5, 5, 0, 0), 'wavecorr_aligned': A(5, 0, 5, 0)})['wavecorr'] == 'S1'
    assert statement({'wavecorr_orig': A(5, 3, 2, 0), 'wavecorr_aligned': A(5, 0, 5, 0)})['wavecorr'] == 'S2'
    assert statement({'wavecorr_orig': A(5, 5, 0, 0), 'wavecorr_aligned': A(5, 1, 4, 0)})['wavecorr'] == 'S3'
    assert statement({'wavecorr_orig': A(5, 4, 0, 1), 'wavecorr_aligned': A(5, 0, 5, 0)})['wavecorr'] == 'S4'
    assert statement({})['wavecorr'] == 'incomplete' and statement({})['finrl'] == 'incomplete'
    assert statement({'finrl': A(10, 0, 10, 0)})['finrl'] == 'F1'
    assert statement({'finrl': A(10, 1, 9, 0)})['finrl'] == 'F2'
    assert statement({'finrl': A(10, 0, 9, 1)})['finrl'] == 'F3'
    print('selftest ok')


if __name__ == '__main__':
    if '--selftest' in sys.argv:
        selftest()
    elif sys.argv[1] == 'wavecorr':
        wavecorr(sys.argv[2])
    elif sys.argv[1] == 'finrl':
        finrl(sys.argv[2])
    elif sys.argv[1] == 'judge':
        judge(sys.argv[2], sys.argv[3], sys.argv[4])
