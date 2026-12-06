# -*- coding: utf-8 -*-
"""Rank 273 (Memory-augmented SAC) executed reproduction: verdict (notes/rank273_repro_prereg.md, frozen before the run).

    python3 replication/rank273/judge.py selftest
    python3 replication/rank273/judge.py judge <dir> <out.json>     # once

<dir> holds detailed_results_multi_arch.csv (from scripts/run_robustness_tests_improved.py),
eval_for_paper_log.txt (anchor) and prep_log.txt (mock-data check).
Target: mean Sharpe of LSTM seeds 42, 43, 44 vs reported 0.86 (Table 2).
Anchor (descriptive only): Equal-Weight Sharpe vs 1.54. C1 not applicable (reported 0.86 < 1.54).
"""
import csv
import io
import json
import os
import re
import sys

REPORTED = {'memory_sac_lstm': 0.86, 'equal_weight': 1.54}
SEEDS = (42, 43, 44)
DATA_TOL = 0.02
REPRO_TOL, PART_TOL = 0.10, 0.25
MOCK_MARKERS = ('Using mock data', 'Using mock treasury rates')
EW_RE = re.compile(r'Equal-Weight Return:.*?Sharpe:\s*([-+]?\d*\.?\d+)')


def parse_csv(text):
    out = {}
    for r in csv.DictReader(io.StringIO(text)):
        if r.get('architecture') == 'LSTM':
            try:
                out[int(float(r['seed']))] = float(r['sharpe_ratio'])
            except (KeyError, ValueError):
                pass
    return out


def judge(csv_text, eval_log, prep_log):
    res = dict(reported=REPORTED, C1='not_applicable (reported proposed < anchor)')
    mock = [m for m in MOCK_MARKERS if m in (prep_log or '')]
    res['mock_markers'] = mock
    if prep_log is None:
        res.update(overall='U', reason='not_executable: no data-preparation log')
        return res
    if mock:
        res.update(overall='U', reason='not_executable: mock treasury data used')
        return res
    by_seed = parse_csv(csv_text or '')
    res['sharpe_by_seed'] = {str(k): v for k, v in sorted(by_seed.items())}
    if any(s not in by_seed for s in SEEDS):
        res.update(overall='U', reason='incomplete: missing LSTM seed rows')
        return res
    mean = sum(by_seed[s] for s in SEEDS) / len(SEEDS)
    res['mean_sharpe'] = round(mean, 4)
    d = mean - REPORTED['memory_sac_lstm']
    cls = 'reproduced' if abs(d) <= REPRO_TOL else ('partial' if abs(d) <= PART_TOL else 'not_reproduced')
    res['target'] = dict(diff=round(d, 4), cls=cls)
    m = EW_RE.findall(eval_log or '')
    if m:
        ew = float(m[-1])
        da = ew - REPORTED['equal_weight']
        res['anchor'] = dict(ours=ew, diff=round(da, 4), cls='data_match' if abs(da) <= DATA_TOL else 'data_mismatch')
        res['lstm_above_ew_ours'] = mean > ew
    else:
        res['anchor'] = dict(cls='missing')
    res['overall'] = {'reproduced': 'R', 'not_reproduced': 'N'}.get(cls, 'P')
    return res


def _csv(rows):
    s = 'total_return,sharpe_ratio,max_drawdown,total_transaction_costs,seed,architecture,checkpoint\n'
    return s + ''.join('15.0,%s,15.0,150,%d,%s,best\n' % (sh, sd, a) for sd, sh, a in rows)


def selftest():
    ok_prep = 'downloaded DGS10\n'
    ew = '  -> Equal-Weight Return: 32.06%, Sharpe: 1.540\n'
    j = judge(_csv([(42, 0.80, 'LSTM'), (43, 0.90, 'LSTM'), (44, 0.88, 'LSTM')]), ew, ok_prep)
    assert j['overall'] == 'R' and j['anchor']['cls'] == 'data_match' and abs(j['mean_sharpe'] - 0.86) < 1e-9, j
    j = judge(_csv([(42, 0.6, 'LSTM'), (43, 0.7, 'LSTM'), (44, 0.75, 'LSTM')]), ew, ok_prep)
    assert j['overall'] == 'P' and j['target']['cls'] == 'partial', j
    j = judge(_csv([(42, 0.1, 'LSTM'), (43, 0.2, 'LSTM'), (44, 0.3, 'LSTM')]), '', ok_prep)
    assert j['overall'] == 'N' and j['anchor']['cls'] == 'missing', j
    j = judge(_csv([(42, 0.86, 'LSTM'), (43, 0.86, 'LSTM'), (44, 0.86, 'GRU')]), ew, ok_prep)
    assert j['overall'] == 'U', j
    j = judge(_csv([(42, 0.86, 'LSTM'), (43, 0.86, 'LSTM'), (44, 0.86, 'LSTM')]), ew,
              'Warning: FRED_API_KEY not found. Using mock data.\n')
    assert j['overall'] == 'U', j
    j = judge(_csv([(42, 0.86, 'LSTM'), (43, 0.86, 'LSTM'), (44, 0.86, 'LSTM')]), ew, None)
    assert j['overall'] == 'U', j
    j = judge(_csv([(42, -0.5, 'LSTM'), (43, 2.5, 'LSTM'), (44, 0.58, 'LSTM')]), ew, ok_prep)
    assert j['overall'] == 'R', j                                   # mean 0.86: only the mean is judged
    print('selftest ok')


def _read(p):
    return open(p, encoding='utf-8', errors='replace').read() if os.path.exists(p) else None


def main():
    if sys.argv[1] == 'selftest':
        selftest()
        return
    d, out = sys.argv[2], sys.argv[3]
    if os.path.exists(out):
        sys.exit('refusing to overwrite an existing verdict: %s' % out)
    res = judge(_read(os.path.join(d, 'detailed_results_multi_arch.csv')),
                _read(os.path.join(d, 'eval_for_paper_log.txt')),
                _read(os.path.join(d, 'prep_log.txt')))
    json.dump(res, open(out, 'w'), indent=2)
    print(json.dumps(res, indent=2))


if __name__ == '__main__':
    main()
