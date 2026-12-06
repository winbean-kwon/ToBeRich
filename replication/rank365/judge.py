# -*- coding: utf-8 -*-
"""Rank 365 (QF portfolio investment system) executed reproduction: verdict (notes/rank365_repro_prereg.md, frozen before the run).

    python3 replication/rank365/judge.py selftest
    python3 replication/rank365/judge.py judge <dir with run_log.txt, best_stock.json> <out.json>   # once

Target: last "Sharpe ratio x" printed by env.render() in the QFPIS-1 test (Table 1: 1.6132).
Anchor: Best stock SR from best_stock.json (Table 1: 0.2727). C1: ours QFPIS-1 SR > ours Best stock SR.
"""
import json
import math
import os
import re
import sys

REPORTED = {'qfpis1': 1.6132, 'best_stock': 0.2727}
DATA_TOL = 0.02
REPRO_TOL, PART_TOL = 0.10, 0.25
SR_RE = re.compile(r'^Sharpe ratio\s+([-+]?\d*\.?\d+(?:[eE][-+]?\d+)?|nan|inf|-inf)\s*$', re.M)


def judge(log, anchor):
    res = dict(reported=REPORTED)
    m = SR_RE.findall(log or '')
    sr = float(m[-1]) if m else None
    res['ours'] = sr
    if sr is None or math.isnan(sr) or math.isinf(sr):
        res.update(overall='U', reason='not_executable: no finite Sharpe ratio in test output')
        return res
    d = sr - REPORTED['qfpis1']
    cls = 'reproduced' if abs(d) <= REPRO_TOL else ('partial' if abs(d) <= PART_TOL else 'not_reproduced')
    res['target'] = dict(diff=round(d, 4), cls=cls)
    if anchor is not None:
        da = anchor - REPORTED['best_stock']
        res['anchor'] = dict(ours=anchor, diff=round(da, 4), cls='data_match' if abs(da) <= DATA_TOL else 'data_mismatch')
        res['C1_ours'] = sr > anchor
    else:
        res['anchor'] = dict(cls='missing')
        res['C1_ours'] = None
    if cls == 'reproduced' and res['C1_ours'] is True:
        res['overall'] = 'R'
    elif cls == 'not_reproduced':
        res['overall'] = 'N'
    else:
        res['overall'] = 'P'
    return res


def selftest():
    log = 'Episode: 99, Reward: 1.0\nFinish.\nMax drawdown 0.07\nSharpe ratio 1.58\nFinal portfolio value 2.7\n'
    j = judge(log, 0.27); assert j['overall'] == 'R' and j['anchor']['cls'] == 'data_match', j
    j = judge(log.replace('1.58', '1.40'), 0.30); assert j['overall'] == 'P' and j['target']['cls'] == 'partial', j
    j = judge(log.replace('1.58', '0.20'), 0.27); assert j['overall'] == 'N', j
    j = judge(log, 1.70); assert j['overall'] == 'P' and j['C1_ours'] is False, j
    j = judge(log, None); assert j['overall'] == 'P' and j['C1_ours'] is None, j
    j = judge(log.replace('1.58', 'nan'), 0.27); assert j['overall'] == 'U', j
    j = judge('Traceback (most recent call last):\n', 0.27); assert j['overall'] == 'U', j
    j = judge(log.replace('1.58', '-1.2e-01'), 0.27); assert j['overall'] == 'N' and abs(j['ours'] + 0.12) < 1e-12, j
    print('selftest ok')


def main():
    if sys.argv[1] == 'selftest':
        selftest()
        return
    d, out = sys.argv[2], sys.argv[3]
    if os.path.exists(out):
        sys.exit('refusing to overwrite an existing verdict: %s' % out)
    lp, ap = os.path.join(d, 'run_log.txt'), os.path.join(d, 'best_stock.json')
    log = open(lp, encoding='utf-8', errors='replace').read() if os.path.exists(lp) else None
    anchor = json.load(open(ap))['best_stock_sr'] if os.path.exists(ap) else None
    res = judge(log, anchor)
    json.dump(res, open(out, 'w'), indent=2)
    print(json.dumps(res, indent=2))


if __name__ == '__main__':
    main()
