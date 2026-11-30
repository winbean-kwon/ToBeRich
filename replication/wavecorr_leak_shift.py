# -*- coding: utf-8 -*-
"""WaveCorr leak: shift-width test on the same two stocks (notes/wavecorr_leak_shift_prereg.md). Exploratory.
Reuses the frozen runner of wavecorr_leak_inference.py (86cb174) with a different row map.
    ~/f4work/wavecorr/p37/bin/python ~/ToBeRich/replication/wavecorr_leak_shift.py OUT_JSON
    python3 wavecorr_leak_shift.py --selftest
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wavecorr_leak_inference as li
import wavecorr_fixed_weight as fw

SEEDS = li.SEEDS
PREV = os.path.join(HERE, 'wavecorr_leak_inference.json')


def row_map(s, n_rows=4220, start=856):
    src = np.arange(n_rows)
    src[start:start + s] = start - 1
    src[start + s:] = np.arange(start + s, n_rows) - s
    return [int(v) for v in src]


def classify(m1, m2):
    if m1 is None or m2 is None:
        return 'undetermined'
    if m1 >= 0.8 and m2 <= 0.5:
        return 'split_by_same_day_information'
    if m1 <= 0.5:
        return 'collapses_at_shift1_indistinguishable_from_sensitivity'
    return 'mixed'


def real(out_json):
    stocks = json.load(open(li.LOADED))['listdir_order_first50']
    names = [f.split('.')[0] for f in stocks]
    bad = [i for i, n in enumerate(names) if n.upper().startswith('MRU') or n.upper().startswith('SJR')]
    assert len(bad) == 2
    prev = json.load(open(PREV))
    os.makedirs(li.TMP, exist_ok=True)
    runs = {}
    for cond, cols, rm in [('G0', [], row_map(0)), ('S1', bad, row_map(1)), ('S2', bad, row_map(2))]:
        for s in SEEDS:
            r = li.run_one('shift_' + cond, s, cols, stocks, rm)
            rec = {k: v for k, v in r.items() if k not in ('apv', 'wm')}
            if r['rc'] == 0:
                pol = np.array([float(x[1]) for x in r['apv']]); ew = np.array([float(x[2]) for x in r['apv']])
                rec['metrics_policy'] = fw.metrics(pol); rec['metrics_EW'] = fw.metrics(ew)
                rec['w'] = np.array([[float(v) for v in x[1:]] for x in r['wm']])
            runs['%s_%d' % (cond, s)] = rec
            print(cond, s, rec['rc'], rec['seconds'], flush=True)
    per = {}
    for s in SEEDS:
        g0r = runs['G0_%d' % s]
        p = {'rc_ok': all(runs['%s_%d' % (c, s)]['rc'] == 0 for c in ('G0', 'S1', 'S2'))}
        if p['rc_ok']:
            g0, gew = g0r['metrics_policy']['g'], g0r['metrics_EW']['g']
            p.update({'g_G0': g0, 'g_EW': gew,
                      'G0_vs_prev_abs': abs(g0 - prev['per_seed'][str(s)]['g_G0']),
                      'q1': li.q_value(runs['S1_%d' % s]['metrics_policy']['g'], gew, g0),
                      'q2': li.q_value(runs['S2_%d' % s]['metrics_policy']['g'], gew, g0),
                      'q3_prev_FIX': prev['per_seed'][str(s)]['q']['FIX'],
                      'SR': {c: runs['%s_%d' % (c, s)]['metrics_policy']['SR'] for c in ('G0', 'S1', 'S2')},
                      'weight_diff_vs_G0': {c: float(np.mean(0.5 * np.abs(runs['%s_%d' % (c, s)]['w'] - g0r['w']).sum(1)))
                                            for c in ('S1', 'S2')}})
        per[str(s)] = p
    ok = [s for s in per if per[s]['rc_ok']]
    res = {'prereg': 'notes/wavecorr_leak_shift_prereg.md', 'per_seed': per,
           'runs_meta': {k: {kk: vv for kk, vv in v.items() if kk not in ('w', 'metrics_policy', 'metrics_EW')} for k, v in runs.items()}}
    if len(ok) < 4:
        res['class'] = 'undetermined'; res['m1'] = res['m2'] = None
    else:
        res['m1'] = li.median([per[s]['q1'] for s in ok]); res['m2'] = li.median([per[s]['q2'] for s in ok])
        res['class'] = classify(res['m1'], res['m2'])
    res['m3_prev'] = prev['m_FIX']
    json.dump(res, open(out_json, 'w'), indent=1)
    print('written', out_json, res['class'])


def selftest():
    m1, m2 = row_map(1), row_map(2)
    assert m1[855] == 855 and m1[856] == 855 and m1[857] == 856 and m1[4219] == 4218
    assert m2[857] == 855 and m2[858] == 856 and m2[4219] == 4217
    assert row_map(3) == [int(v) for v in li.transform_rows(None, 4220)]
    assert classify(0.9, 0.1) == 'split_by_same_day_information'
    assert classify(0.4, 0.1) == 'collapses_at_shift1_indistinguishable_from_sensitivity'
    assert classify(0.7, 0.1) == 'mixed'
    print('selftest ok')


if __name__ == '__main__':
    if '--selftest' in sys.argv:
        selftest()
    else:
        real(sys.argv[1])
