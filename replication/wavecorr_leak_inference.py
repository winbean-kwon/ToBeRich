# -*- coding: utf-8 -*-
"""WaveCorr leak inference test (notes/wavecorr_leak_inference_prereg.md). Exploratory.

Server WSL, F7x WaveCorr env (p37). Originals under ~/f4work/wavecorr/repo/src/results are never written:
each run uses a fresh temp copy (code .py files, data symlink, that seed's results folder).
    ~/f4work/wavecorr/p37/bin/python ~/ToBeRich/replication/wavecorr_leak_inference.py OUT_JSON
    python3 wavecorr_leak_inference.py --selftest      (synthetic only)
Python 3.7 compatible.
"""
import json
import os
import shutil
import subprocess
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wavecorr_fixed_weight as fw  # metrics, turnover, apv helpers (frozen with b2b45ae)

HOME = os.path.expanduser('~')
SRC = os.path.join(HOME, 'f4work', 'wavecorr', 'repo', 'src')
PY37 = os.path.join(HOME, 'f4work', 'wavecorr', 'p37', 'bin', 'python')
TMP = os.path.join(HOME, 'f4work', 'wc_infer_tmp')
LOADED = os.path.join(HOME, 'ToBeRich', 'data', 'funnel', 'wavecorr_f7x', 'loaded_stocks.json')
FWJSON = os.path.join(HERE, 'wavecorr_fixed_weight.json')
SEEDS = [1112, 1113, 1114, 1115, 1116]
SHIFT_FROM, SHIFT = 856, 3
G0_TOL, EW_TOL = 0.01, 1e-8
CONDS = ['G0', 'FIX', 'PL1', 'PL2', 'PL3']


def transform_rows(col, n_rows):
    """Row map for T(c): new[k] = old[src[k]]; k>=859 -> k-3, k=856..858 -> 855, else k."""
    src = np.arange(n_rows)
    src[SHIFT_FROM:SHIFT_FROM + SHIFT] = SHIFT_FROM - 1
    src[SHIFT_FROM + SHIFT:] = np.arange(SHIFT_FROM + SHIFT, n_rows) - SHIFT
    return src


def q_value(g_c, g_ew, g_0):
    d = g_0 - g_ew
    return None if d <= 0 else (g_c - g_ew) / d


def classify(m_fix, m_pl):
    if m_fix is None or m_pl is None:
        return 'undetermined'
    if m_fix <= 0.5 and m_pl >= 0.8:
        return 'depends_on_misaligned_input'
    if m_fix >= 0.8:
        return 'dependence_not_found'
    if m_fix <= 0.5 and m_pl < 0.8:
        return 'sensitive_to_shift_itself_undetermined'
    return 'mixed'


def median(v):
    v = sorted(x for x in v if x is not None)
    if not v:
        return None
    n = len(v)
    return v[n // 2] if n % 2 else 0.5 * (v[n // 2 - 1] + v[n // 2])


WORKER = r'''# -*- coding: utf-8 -*-
import os, sys, json
import numpy as np, pandas as pd
sys.path.insert(0, os.getcwd())
cond = json.load(open('cond.json'))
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
files = os.listdir('data/can/')
assert files[:50] == cond['stocks_first50']
# raw x, same steps as wavecorr_input.loadInput before normalization
filenames = ['data/can/' + i for i in files]
sample = pd.read_csv(filenames[0]); d1 = np.shape(sample)[0]; d2 = np.shape(sample)[1] - 2
x = np.empty([d1, 0, d2])
for filename in filenames[0:50]:
    df = pd.read_csv(filename)
    df_array = np.expand_dims(df, 1)
    new_d = np.minimum(x.shape[0], df_array.shape[0])
    x = np.append(x[0:new_d, :, :], df_array[0:new_d, :, 1:-1], axis=1)
x = x[0:4220, :, :]
def norm(a):
    a_min = np.min(a, axis=1, keepdims=True); a_max = np.max(a, axis=1, keepdims=True)
    return (2 * np.divide((a - a_min), (a_max - a_min) + 1e-8) - 1) / 10
L0 = float(np.max(np.abs((norm(x) - g['data'].x).astype(float))))
xr = x.copy()
for c in cond['cols']:
    srcrows = np.array(cond['row_map'])
    xr[:, c, :] = x[srcrows, c, :]
g['data'].x = norm(xr)
json.dump({'L0_maxabs': L0}, open('worker_check.json', 'w'))
g['runSingleExperiment'](cond['seed'], 1)
'''


def read_csv_rows(p):
    import csv
    return [r for r in csv.reader(open(p)) if r]


def run_one(cond, seed, cols, stocks, row_map):
    name = '%s_%d' % (cond, seed)
    d = os.path.join(TMP, name)
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(os.path.join(d, 'results'))
    for f in os.listdir(SRC):
        if f.endswith('.py'):
            shutil.copy(os.path.join(SRC, f), d)
    os.symlink(os.path.join(SRC, 'data'), os.path.join(d, 'data'))
    rd = 'can_waveCorr_50stocks_seed%d_permutation1' % seed
    shutil.copytree(os.path.join(SRC, 'results', rd), os.path.join(d, 'results', rd))
    open(os.path.join(d, 'worker.py'), 'w').write(WORKER)
    json.dump({'seed': seed, 'cols': cols, 'stocks_first50': stocks, 'row_map': row_map},
              open(os.path.join(d, 'cond.json'), 'w'))
    t0 = time.time()
    with open(os.path.join(TMP, name + '.stdout.log'), 'w') as fo, open(os.path.join(TMP, name + '.stderr.log'), 'w') as fe:
        rc = subprocess.call([PY37, 'worker.py'], cwd=d, stdout=fo, stderr=fe, timeout=3600)
    out = {'cond': cond, 'seed': seed, 'cols': cols, 'rc': rc, 'seconds': round(time.time() - t0, 1)}
    if rc == 0:
        out['L0_maxabs'] = json.load(open(os.path.join(d, 'worker_check.json')))['L0_maxabs']
        out['apv'] = read_csv_rows(os.path.join(d, 'results', rd, 'APV_.csv'))
        out['wm'] = read_csv_rows(os.path.join(d, 'results', rd, 'weightsMatrix_.csv'))
    shutil.rmtree(d, ignore_errors=True)
    return out


def real(out_json):
    stocks = json.load(open(LOADED))['listdir_order_first50']
    names = [f.split('.')[0] for f in stocks]
    bad = [i for i, n in enumerate(names) if n.upper().startswith('MRU') or n.upper().startswith('SJR')]
    assert len(bad) == 2
    fwj = json.load(open(FWJSON))
    wbar = np.mean([np.array(p['wbar_test']) for p in fwj['per_seed'].values()], axis=0)
    order = [i for i in np.argsort(-wbar) if i not in bad]
    pl1 = [int(order[0]), int(order[1])]
    rest = [i for i in range(50) if i not in bad and i not in pl1]
    assert len(rest) == 46
    pick = np.random.RandomState(20261130).choice(46, 4, replace=False)
    pl2, pl3 = [rest[pick[0]], rest[pick[1]]], [rest[pick[2]], rest[pick[3]]]
    colsets = {'G0': [], 'FIX': bad, 'PL1': pl1, 'PL2': [int(c) for c in pl2], 'PL3': [int(c) for c in pl3]}
    row_map = [int(v) for v in transform_rows(None, 4220)]
    os.makedirs(TMP, exist_ok=True)
    prog_p = out_json + '.progress.json'
    prog = json.load(open(prog_p)) if os.path.exists(prog_p) else {}

    sys.path.insert(0, SRC)
    from wavecorr_agent import agent_manager
    import types
    fee = types.SimpleNamespace(tradeFee=fw.FEE)
    calc_mu = lambda a, b: agent_manager.calculateMu(fee, a, b)
    from wavecorr_input import loadInput
    from wavecorr_enum import normalization_mode
    cwd = os.getcwd(); os.chdir(SRC)
    rates = np.asarray(loadInput('can', normalization_mode.capped_norm, 50).y, float)[fw.TRAIN_LEN:]
    os.chdir(cwd)

    saved = {}
    for s in SEEDS:
        a = read_csv_rows(os.path.join(SRC, 'results', 'can_waveCorr_50stocks_seed%d_permutation1' % s, 'APV_.csv'))
        saved[s] = (np.array([float(r[1]) for r in a]), np.array([float(r[2]) for r in a]))

    for cond in CONDS:
        for s in SEEDS:
            key = '%s_%d' % (cond, s)
            if key in prog:
                continue
            r = run_one(cond, s, colsets[cond], stocks, row_map)
            rec = {k: v for k, v in r.items() if k not in ('apv', 'wm')}
            if r['rc'] == 0:
                pol = np.array([float(x[1]) for x in r['apv']]); ew = np.array([float(x[2]) for x in r['apv']])
                w = np.array([[float(v) for v in x[1:]] for x in r['wm']])
                rec['metrics_policy'] = fw.metrics(pol)
                rec['metrics_EW'] = fw.metrics(ew)
                rec['EW_vs_saved_max_rel'] = float(np.max(np.abs(ew / saved[s][1] - 1)))
                rec['turnover'] = fw.turnover(w, rates, calc_mu)
                np.save(os.path.join(TMP, key + '_w.npy'), w)
            prog[key] = rec
            json.dump(prog, open(prog_p, 'w'), indent=1)
            print(key, rec.get('rc'), rec.get('seconds'), flush=True)

    res = {'prereg': 'notes/wavecorr_leak_inference_prereg.md', 'colsets': colsets,
           'colset_names': {k: [names[c] for c in v] for k, v in colsets.items()}, 'runs': prog}
    ok_rc = all(prog['%s_%d' % (c, s)]['rc'] == 0 for c in CONDS for s in SEEDS)
    res['all_rc_ok'] = ok_rc
    l0 = [prog[k].get('L0_maxabs') for k in prog if prog[k].get('L0_maxabs') is not None]
    res['L0_pass'] = bool(l0) and max(l0) == 0.0
    res['EW_check_pass'] = all(prog[k].get('EW_vs_saved_max_rel', 1) <= EW_TOL for k in prog if prog[k]['rc'] == 0)
    per = {}
    for s in SEEDS:
        g_saved = fw.metrics(saved[s][0])['g']
        g0r = prog['G0_%d' % s]
        if g0r['rc'] != 0:
            per[s] = {'G0_pass': False}
            continue
        g0, gew = g0r['metrics_policy']['g'], g0r['metrics_EW']['g']
        p = {'g_saved': g_saved, 'g_G0': g0, 'g_EW': gew, 'G0_pass': abs(g0 - g_saved) <= G0_TOL, 'q': {}, 'SR': {},
             'weight_diff_vs_G0': {}}
        w0 = np.load(os.path.join(TMP, 'G0_%d_w.npy' % s))
        for c in CONDS:
            rc = prog['%s_%d' % (c, s)]
            if rc['rc'] != 0:
                continue
            p['SR'][c] = rc['metrics_policy']['SR']
            if c != 'G0':
                p['q'][c] = q_value(rc['metrics_policy']['g'], gew, g0)
                wc = np.load(os.path.join(TMP, '%s_%d_w.npy' % (c, s)))
                p['weight_diff_vs_G0'][c] = float(np.mean(0.5 * np.abs(wc - w0).sum(1)))
        per[s] = p
    res['per_seed'] = {str(k): v for k, v in per.items()}
    good = [s for s in SEEDS if per[s].get('G0_pass')]
    res['seeds_G0_pass'] = good
    if not (res['L0_pass'] and res['EW_check_pass'] and ok_rc) or len(good) < 4:
        res['class'] = 'undetermined'
        res['m_FIX'] = res['m_PL'] = None
    else:
        res['m_FIX'] = median([per[s]['q'].get('FIX') for s in good])
        res['m_PL'] = median([per[s]['q'].get(c) for s in good for c in ('PL1', 'PL2', 'PL3')])
        res['class'] = classify(res['m_FIX'], res['m_PL'])
    fixsr = [per[s]['SR'].get('FIX') for s in good if 'FIX' in per[s]['SR']]
    res['describe_FIX'] = {'mean_SR': float(np.mean(fixsr)) if fixsr else None,
                           'mean_SR_in_R1_band_[1.435,2.025]': (1.435 <= float(np.mean(fixsr)) <= 2.025) if fixsr else None,
                           'n_seeds_SR_gt_1.14': int(sum(1 for v in fixsr if v > 1.14))}
    json.dump(res, open(out_json, 'w'), indent=1)
    print('written', out_json, res['class'])


def selftest():
    m = transform_rows(None, 4220)
    assert m[855] == 855 and m[856] == 855 and m[858] == 855 and m[859] == 856 and m[4219] == 4216 and m[100] == 100
    assert classify(0.3, 0.9) == 'depends_on_misaligned_input'
    assert classify(0.9, 0.2) == 'dependence_not_found'
    assert classify(0.3, 0.5) == 'sensitive_to_shift_itself_undetermined'
    assert classify(0.6, 0.9) == 'mixed'
    assert q_value(0.1, 0.0, 0.2) == 0.5 and q_value(0.1, 0.2, 0.1) is None
    assert median([0.1, None, 0.3, 0.2]) == 0.2 and median([1, 2, 3, 4]) == 2.5
    print('selftest ok')


if __name__ == '__main__':
    if '--selftest' in sys.argv:
        selftest()
    else:
        real(sys.argv[1])
