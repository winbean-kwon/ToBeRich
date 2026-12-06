# -*- coding: utf-8 -*-
"""Rank 97 executed reproduction: verdict (notes/rank97_repro_prereg.md, frozen before the run).

    python3 replication/rank97/judge.py selftest
    python3 replication/rank97/judge.py judge <eval_log.txt> <out.json>     # once

Reads the benchmark table that scripts/evaluation/evaluate_gnn_sac.py prints
("Model | ROI | Sharpe | ..."). Thresholds follow notes/repro_extension_prereg.md §3.3–3.4
(same absolute Sharpe thresholds as the rank 76 judge).
"""
import json
import re
import sys

REPORTED = {'gnn_sac': 2.11, 'buy_and_hold': 1.34}          # Table 10 (paper), Sharpe
ROWS = {'gnn_sac': 'Event-Driven GNN-SAC (Ours)', 'buy_and_hold': 'Buy-and-Hold (Market)'}
DATA_TOL = 0.02
REPRO_TOL, PART_TOL = 0.10, 0.25
SIM_MARKERS = ('FALLING BACK TO SIMULATED', 'Generating Simulated', 'Forcing Simulation')


def parse(log):
    out = {}
    for key, name in ROWS.items():
        rows = [ln for ln in log.splitlines() if ln.strip().startswith(name) and '|' in ln]
        if rows:
            cells = [c.strip() for c in rows[-1].split('|')]
            out[key] = float(cells[2])          # Model | ROI | Sharpe | ...
    return out


def judge(log):
    sim = [m for m in SIM_MARKERS if m in log]
    vals = parse(log)
    res = dict(reported=REPORTED, ours=vals, simulated_markers=sim)
    if sim:
        res.update(overall='U', reason='not_executable: evaluator used simulated GNN-SAC values')
        return res
    if 'gnn_sac' not in vals:
        res.update(overall='U', reason='not_executable: no GNN-SAC row in evaluation output')
        return res
    d = vals['gnn_sac'] - REPORTED['gnn_sac']
    cls = 'reproduced' if abs(d) <= REPRO_TOL else ('partial' if abs(d) <= PART_TOL else 'not_reproduced')
    res['target'] = dict(diff=round(d, 4), cls=cls)
    if 'buy_and_hold' in vals:
        da = vals['buy_and_hold'] - REPORTED['buy_and_hold']
        res['anchor'] = dict(diff=round(da, 4), cls='data_match' if abs(da) <= DATA_TOL else 'data_mismatch')
        res['C1_ours'] = vals['gnn_sac'] > vals['buy_and_hold']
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


def _row(name, sharpe):
    return '%s | 5.00%% | %.2f | 1.00 | 1.00 | -5.00%% | 0.0100' % (name.ljust(25), sharpe)


def selftest():
    hdr = 'Model | ROI | Sharpe | Sortino | Calmar | Max DD | Turnover\n'
    ok = hdr + _row(ROWS['buy_and_hold'], 1.35) + '\n' + _row(ROWS['gnn_sac'], 2.05)
    j = judge(ok); assert j['overall'] == 'R' and j['anchor']['cls'] == 'data_match', j
    j = judge(hdr + _row(ROWS['buy_and_hold'], 1.20) + '\n' + _row(ROWS['gnn_sac'], 1.90))
    assert j['overall'] == 'P' and j['target']['cls'] == 'partial' and j['anchor']['cls'] == 'data_mismatch', j
    j = judge(hdr + _row(ROWS['buy_and_hold'], 1.34) + '\n' + _row(ROWS['gnn_sac'], 0.80))
    assert j['overall'] == 'N', j
    j = judge(hdr + _row(ROWS['buy_and_hold'], 2.20) + '\n' + _row(ROWS['gnn_sac'], 2.12))
    assert j['overall'] == 'P' and j['C1_ours'] is False, j           # reproduced number, claim fails
    j = judge('!!! FALLING BACK TO SIMULATED RESULTS FOR VISUALIZATION !!!\n' + ok)
    assert j['overall'] == 'U', j
    j = judge(hdr + _row(ROWS['buy_and_hold'], 1.34)); assert j['overall'] == 'U', j
    print('selftest ok')


if __name__ == '__main__':
    if sys.argv[1] == 'selftest':
        selftest()
    elif sys.argv[1] == 'judge':
        r = judge(open(sys.argv[2], encoding='utf-8', errors='replace').read())
        json.dump(r, open(sys.argv[3], 'w'), indent=1)
        print(json.dumps(r, indent=1))
