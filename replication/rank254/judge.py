# -*- coding: utf-8 -*-
"""Rank 254 (VisionTrader) executed reproduction: verdict (notes/rank254_repro_prereg.md, frozen before the run).

    python3 replication/rank254/judge.py selftest
    python3 replication/rank254/judge.py judge <dir with test_run01..10.txt and bh.json> <out.json>   # once

Target: mean over 10 runs of the test-set ASR printed by src/test.py ("ASR: [[x]]").
Anchor: DJIA buy-and-hold ASR from bh.json ({"bh_asr": x}), computed by bh_anchor.py.
Thresholds follow notes/repro_extension_prereg.md §3.3-3.4.
"""
import json
import os
import re
import sys

REPORTED = {'visiontrader': 1.17, 'buy_and_hold': 0.68}      # Table 5 (paper), ASR
N_RUNS = 10
DATA_TOL = 0.02
REPRO_TOL, PART_TOL = 0.10, 0.25
NUM = r'[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?'


def parse_asr(text):
    rows = [ln for ln in text.splitlines() if ln.strip().startswith('ASR:')]
    if not rows:
        return None
    m = re.search(NUM, rows[-1].split('ASR:', 1)[1])
    return float(m.group(0)) if m else None


def judge(run_texts, bh):
    asr = [parse_asr(t) if t is not None else None for t in run_texts]
    res = dict(reported=REPORTED, runs_asr=asr, bh_asr=bh)
    if len(asr) != N_RUNS or any(a is None for a in asr):
        res.update(overall='U', reason='not_executable or incomplete: fewer than %d runs with ASR' % N_RUNS)
        return res
    mean = sum(asr) / N_RUNS
    res['mean_asr'] = round(mean, 4)
    d = mean - REPORTED['visiontrader']
    cls = 'reproduced' if abs(d) <= REPRO_TOL else ('partial' if abs(d) <= PART_TOL else 'not_reproduced')
    res['target'] = dict(diff=round(d, 4), cls=cls)
    if bh is not None:
        da = bh - REPORTED['buy_and_hold']
        res['anchor'] = dict(diff=round(da, 4), cls='data_match' if abs(da) <= DATA_TOL else 'data_mismatch')
        res['C1_ours'] = mean > bh
    else:
        res['anchor'] = dict(cls='missing')
        res['C1_ours'] = None
    if cls == 'reproduced' and res['C1_ours']:
        res['overall'] = 'R'
    elif cls == 'not_reproduced':
        res['overall'] = 'N'
    else:
        res['overall'] = 'P'
    return res


def selftest():
    t = lambda x: 'ARR: [[0.18]]\nMDD: [0.15]\nAVOL: [[0.16]]\nASR: [[%s]]\nSoR: [[1.0]]\n' % x
    j = judge([t(1.15)] * 10, 0.68); assert j['overall'] == 'R' and j['anchor']['cls'] == 'data_match', j
    j = judge([t(1.0)] * 10, 0.70); assert j['overall'] == 'P' and j['target']['cls'] == 'partial', j
    j = judge([t(0.5)] * 10, 0.68); assert j['overall'] == 'N', j
    j = judge([t(1.17)] * 10, 1.30); assert j['overall'] == 'P' and j['C1_ours'] is False, j
    j = judge([t(1.17)] * 9 + [None], 0.68); assert j['overall'] == 'U', j
    j = judge([t(1.17)] * 9 + ['Testing failed!'], 0.68); assert j['overall'] == 'U', j
    j = judge([t('1.2e+00')] * 5 + [t(1.14)] * 5, 0.60); assert abs(j['mean_asr'] - 1.17) < 1e-9 and j['overall'] == 'R', j
    j = judge([t(-0.3)] * 10, 0.68); assert j['overall'] == 'N', j
    print('selftest ok')


def main():
    if sys.argv[1] == 'selftest':
        selftest()
        return
    d, out = sys.argv[2], sys.argv[3]
    if os.path.exists(out):
        sys.exit('refusing to overwrite an existing verdict: %s' % out)
    texts = []
    for i in range(1, N_RUNS + 1):
        p = os.path.join(d, 'test_run%02d.txt' % i)
        texts.append(open(p, encoding='utf-8', errors='replace').read() if os.path.exists(p) else None)
    bp = os.path.join(d, 'bh.json')
    bh = json.load(open(bp))['bh_asr'] if os.path.exists(bp) else None
    res = judge(texts, bh)
    json.dump(res, open(out, 'w'), indent=2)
    print(json.dumps(res, indent=2))


if __name__ == '__main__':
    main()
