# -*- coding: utf-8 -*-
"""Driver for the executed reproduction of rank 76 (qrl-dpo-public). Rules: notes/rank76_repro_prereg.md.

The upstream MAIN.py is executed unchanged except for (a) RUN_MODELS restricted to one model, (b) the seed
(68 for the verdict; 69-72 descriptive) and, in pilot mode only, (c) num_epochs and a stop before evaluation.
Allowed upstream edits M1 (models.py) and M2 (data/get_data.py) live in the working copy REPO.
Wrapping (M3, no computation changed): per-fold (profit, sharpe) are taken from MAIN.py's own cv_results; for the
RL models the DPO interval allocations and daily gross returns are recorded to compute the cost-adjusted
Sharpe of amendment A3 (judge.cost_adjusted_sharpe).

    python replication/rank76/driver.py pilot qdpg60 1        # timing only: fold 1, 1 epoch, no evaluation
    python replication/rank76/driver.py run qdpg60 68          # full run of one model
    python replication/rank76/driver.py checkrec ddpg_main      # recorder assertions only (1 epoch, output discarded)
    python replication/rank76/driver.py merge 68               # out/seed68/*.json -> results_seed68.json
"""
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
REPO = os.path.join(ROOT, '.t3env', 'r76', 'repo')
NAMES = {'equal_weights': 'Equal Weights', 'mvo': 'Mean Variance Optimization', 'ddpg_main': 'DDPG',
         'qdpg60': 'QDPG', 'dqn_main': 'Deep Q-Learning', 'qdqn60': 'Quantum Q-Learning'}
RL = ('ddpg_main', 'qdpg60', 'dqn_main', 'qdqn60')


class _StopPilot(Exception):
    pass


def main_source(model, seed, epochs=None):
    src = open(os.path.join(REPO, 'MAIN.py')).read()
    src, n = re.subn(r"RUN_MODELS = \[.*?\]", "RUN_MODELS = [%r]" % NAMES[model], src, count=1, flags=re.S)
    assert n == 1
    src, n = re.subn(r"'SEED': 68,", "'SEED': %d," % seed, src); assert n == 1
    if epochs is not None:
        src, n = re.subn(r"num_epochs=50,", "num_epochs=%d," % epochs, src); assert n == 4
    return src


def install_recorder(rec):
    """Record DPO allocations and gross daily returns inside RLEvaluator.evaluate_dpo (read-only wrappers)."""
    import utilities.metrics as M
    orig_red, orig_perf, orig_dpo = M.reduce_negatives, M.calculate_test_performance, M.RLEvaluator.evaluate_dpo
    state = {'on': False}

    def red(vec, *a, **k):
        out = orig_red(vec, *a, **k)
        if state['on']:
            rec['cur']['alloc'].append(out.tolist())
        return out

    def perf(data, weights=None):
        if state['on'] and weights is None:
            rec['cur']['gross'] = [float(x) for x in data]
        return orig_perf(data, weights)

    def dpo(self, interval, verbose=0):
        rec['cur'] = {'alloc': [], 'gross': None, 'n_test': len(self.test_data), 'interval': interval}
        state['on'] = True
        try:
            out = orig_dpo(self, interval, verbose)
        finally:
            state['on'] = False
        rec['folds'].append(rec.pop('cur'))
        return out
    M.reduce_negatives, M.calculate_test_performance, M.RLEvaluator.evaluate_dpo = red, perf, dpo


def daily_weights(f):
    """Expand interval allocations to the daily weights used by evaluate_dpo (chunks of `interval` test days)."""
    n, iv, out = f['n_test'], f['interval'], []
    for i, a in enumerate(f['alloc']):
        out += [a] * max(0, min(iv, n - i * iv))
    assert len(out) == n == len(f['gross']), (len(out), n, len(f['gross']))
    return out


def execute(model, seed, epochs=None, pilot=False):
    os.chdir(REPO)
    sys.path.insert(0, REPO)
    rec = {'folds': []}
    if model in RL:
        install_recorder(rec)
    if pilot:
        import ddpg.ddpg_functions as D
        import q_learning.q_learning_functions as Q

        def stop(*a, **k):
            raise _StopPilot()
        D.DDPG.evaluate = stop
        Q.DeepQLearning.evaluate = stop
    ns = {'__name__': '__r76__'}
    t0 = time.time()
    try:
        exec(compile(main_source(model, seed, epochs), os.path.join(REPO, 'MAIN.py'), 'exec'), ns)
    except _StopPilot:
        return dict(model=model, epochs=epochs, seconds=time.time() - t0)
    return ns['cv_results'], rec, time.time() - t0


def run(model, seed, epochs=None, out=None):
    import numpy as np
    sys.path.insert(0, HERE)
    import judge
    out = out or os.path.join(HERE, 'out', 'seed%d' % seed, model + '.json')
    assert not os.path.exists(out), 'already run'
    os.makedirs(os.path.dirname(out), exist_ok=True)
    cv, rec, secs = execute(model, seed, epochs)
    res = {'status': 'done', 'seed': seed, 'seconds': secs}
    if model == 'equal_weights':
        res['spo'] = [[float(p), float(s)] for p, s in cv]; res['dpo'] = None
    else:
        res['spo'] = [[float(x) for x in r[0]] for r in cv]
        res['dpo'] = [[float(x) for x in r[1]] for r in cv]
    if model in RL:
        assert len(rec['folds']) == len(cv)
        for f, d in zip(rec['folds'], res['dpo']):       # recorder must reproduce the code's own DPO Sharpe
            assert abs(judge.cost_adjusted_sharpe(f['gross'], np.zeros((len(f['gross']), 1))) - d[1]) < 1e-9
        res['dpo_cost'] = [[None, float(judge.cost_adjusted_sharpe(f['gross'], daily_weights(f)))]
                           for f in rec['folds']]
        res['dpo_alloc'] = [f['alloc'] for f in rec['folds']]
    json.dump(res, open(out, 'w'))
    print('done', model, seed, '%.0f s' % secs, flush=True)


def merge(seed):
    d = os.path.join(HERE, 'out', 'seed%d' % seed)
    models = {}
    for k in NAMES:
        p = os.path.join(d, k + '.json')
        models[k] = json.load(open(p)) if os.path.exists(p) else {'status': 'not_run', 'reason': 'time'}
    json.dump({'seed': seed, 'models': models}, open(os.path.join(HERE, 'results_seed%d.json' % seed), 'w'))


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'pilot':
        print(json.dumps(execute(sys.argv[2], 68, epochs=int(sys.argv[3]), pilot=True)), flush=True)
    elif mode == 'run':
        run(sys.argv[2], int(sys.argv[3]))
    elif mode == 'checkrec':     # recorder check only: 1 epoch, output to a temp file that is deleted unread
        import tempfile
        tmp = os.path.join(tempfile.mkdtemp(), 'x.json')
        run(sys.argv[2], 68, epochs=1, out=tmp)
        os.remove(tmp)
        print('recorder ok', sys.argv[2], flush=True)
    elif mode == 'merge':
        merge(int(sys.argv[2]))
