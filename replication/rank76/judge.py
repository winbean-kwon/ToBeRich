# -*- coding: utf-8 -*-
"""Pre-registered judge for the executed reproduction of rank 76 (arXiv 2601.18811, qrl-dpo-public).
Rules: notes/rank76_repro_prereg.md (section 5). Reads only the per-fold Sharpe ratios written by the driver.

Input JSON (written by the driver):
  {"models": {"<name>": {"spo": [[profit, sharpe] x 7] | null, "dpo": [[profit, sharpe] x 7] | null,
                          "status": "done" | "not_run" | "failed", "reason": str}}}
Names: equal_weights, mvo, qdpg60, qdqn60, ddpg_main, dqn_main.

    python3 replication/rank76/judge.py selftest
    python3 replication/rank76/judge.py judge replication/rank76/results_seed68.json replication/rank76/judge.json
"""
import json
import sys

import numpy as np

# Table 5.1 of the paper (mean Sharpe over 7 folds; value in parentheses labelled "standard deviation")
REPORTED = {'equal_weights': (0.4375, 0.6558), 'mvo': (0.5919, 0.9170),
            'qdpg60': (0.7281, 0.7395), 'qdqn60': (0.6537, 0.6155)}
PRIMARY = {'equal_weights': 'spo', 'mvo': 'spo', 'qdpg60': 'dpo', 'qdqn60': 'dpo'}   # section 4
DATA_TOL = 0.02          # anchors (deterministic baselines)
REPRO_TOL, PART_TOL = 0.10, 0.25
N_FOLDS = 7


def sharpes(m, kind):
    if m is None or m.get('status') != 'done' or m.get(kind) is None:
        return None
    s = np.array([r[1] for r in m[kind]], dtype=float)
    assert len(s) == N_FOLDS, len(s)
    return s


def dispersion(s):
    return dict(sd_ddof0=float(np.std(s)), sd_ddof1=float(np.std(s, ddof=1)),
                iqr=float(np.nanpercentile(s, 75) - np.nanpercentile(s, 25)))


def target(name, models):
    s = sharpes(models.get(name), PRIMARY[name])
    rep = REPORTED[name][0]
    if s is None:
        return dict(status='not_run', cls='not_reproduced', reason=(models.get(name) or {}).get('reason', 'missing'))
    d = float(s.mean() - rep)
    tol = DATA_TOL if name in ('equal_weights', 'mvo') else None
    if tol is not None:
        cls = 'match' if abs(d) <= tol else 'mismatch'
    else:
        cls = 'reproduced' if abs(d) <= REPRO_TOL else ('partial' if abs(d) <= PART_TOL else 'not_reproduced')
    return dict(status='done', mean=float(s.mean()), reported=rep, diff=d, cls=cls,
                dispersion=dispersion(s), reported_paren=REPORTED[name][1])


def judge(res):
    models = res['models']
    t = {k: target(k, models) for k in REPORTED}
    # C1: "consistently outperforms MVO" -> both 60-parameter quantum agents (DPO) above our MVO (SPO) mean
    mvo = sharpes(models.get('mvo'), 'spo')
    c1 = None
    if mvo is not None and all(t[k]['status'] == 'done' for k in ('qdpg60', 'qdqn60')):
        c1 = bool(t['qdpg60']['mean'] > mvo.mean() and t['qdqn60']['mean'] > mvo.mean())
    q = [t['qdpg60']['cls'], t['qdqn60']['cls']]
    if q == ['reproduced', 'reproduced'] and c1:
        overall = 'R'      # reproduced
    elif q == ['not_reproduced', 'not_reproduced']:
        overall = 'N'      # not reproduced
    else:
        overall = 'P'      # partially reproduced
    data_flag = 'data_match' if all(t[k]['cls'] == 'match' for k in ('equal_weights', 'mvo')) else 'data_mismatch'
    # D: which dispersion statistic matches the reported parenthesis for the deterministic equal-weights portfolio
    dmatch = None
    if t['equal_weights']['status'] == 'done':
        dd = t['equal_weights']['dispersion']
        dmatch = [k for k, v in dd.items() if abs(v - REPORTED['equal_weights'][1]) <= 0.01]
    return dict(prereg='notes/rank76_repro_prereg.md', overall=overall, data=data_flag, c1_quantum_above_mvo=c1,
                targets=t, equal_weights_paren_matches=dmatch)


def selftest():
    def fake(mean, kind):
        s = mean + np.linspace(-0.3, 0.3, N_FOLDS)
        rows = [[0.0, float(x)] for x in s]
        return {'status': 'done', 'spo': rows if kind == 'spo' else None, 'dpo': rows if kind == 'dpo' else None}
    base = {'equal_weights': fake(0.44, 'spo'), 'mvo': fake(0.59, 'spo'),
            'qdpg60': fake(0.73, 'dpo'), 'qdqn60': fake(0.66, 'dpo')}
    j = judge({'models': base})
    assert j['overall'] == 'R' and j['data'] == 'data_match' and j['c1_quantum_above_mvo'], j
    b = dict(base, qdpg60=fake(0.20, 'dpo'), qdqn60=fake(0.30, 'dpo'))
    assert judge({'models': b})['overall'] == 'N'
    b = dict(base, qdpg60=fake(0.55, 'dpo'))
    j = judge({'models': b}); assert j['overall'] == 'P' and j['targets']['qdpg60']['cls'] == 'partial'
    b = dict(base, qdqn60={'status': 'not_run', 'reason': 'time'})
    j = judge({'models': b}); assert j['overall'] == 'P' and j['targets']['qdqn60']['cls'] == 'not_reproduced'
    b = dict(base, mvo=fake(0.70, 'spo'))
    j = judge({'models': b}); assert j['data'] == 'data_mismatch' and j['overall'] == 'P'   # C1 fails (0.66 < 0.70)
    print('selftest ok')


if __name__ == '__main__':
    if sys.argv[1] == 'selftest':
        selftest()
    else:
        out = judge(json.load(open(sys.argv[2])))
        json.dump(out, open(sys.argv[3], 'w'), indent=1)
        print(json.dumps({k: out[k] for k in ('overall', 'data', 'c1_quantum_above_mvo')}))
