# -*- coding: utf-8 -*-
"""Unified-protocol re-evaluation extension (notes/reeval_extension_prereg.md). Server WSL.
  python3 replication/reeval_extension.py xiong            # 3 windows x 5 seeds x 2 conditions
  python3 replication/reeval_extension.py wavecorr         # W1, W2 x 5 seeds (waits for the aligned W0 run to finish)
  <wavecorr p37 python> replication/reeval_extension.py judge OUT_JSON
  python3 replication/reeval_extension.py --selftest
"""
import json
import math
import os
import shutil
import subprocess
import sys
import time

HOME = os.path.expanduser('~')
HERE = os.path.dirname(os.path.abspath(__file__))
F4 = os.path.join(HOME, 'f4work')
OUT = os.path.join(F4, 'reeval_ext')
COST = 0.001
SEEDS_X = [0, 1, 2, 3, 4]
SEEDS_W = [1112, 1113, 1114, 1115, 1116]
WC_WINDOWS = {'W1': (2262, 2766), 'W2': (1758, 2262)}   # (test start row, test end row exclusive); training = rows before start


def log(**kw):
    os.makedirs(OUT, exist_ok=True)
    kw['t'] = time.strftime('%Y-%m-%d %H:%M:%S')
    with open(os.path.join(OUT, 'log.jsonl'), 'a') as f:
        f.write(json.dumps(kw) + '\n')


# ------------------------------------------------------------------ Practical DRL
XIONG_LAUNCH = r'''# -*- coding: utf-8 -*-
import os, sys, json, runpy
import numpy as np
cfg = json.loads(os.environ['PD_CFG'])
import gym.envs.rlstock.rlstock_env as E
import gym.envs.rlstock.rlstock_testenv as T
d = E.df.copy()
vc = d.tic.value_counts(); sel = list(vc.index[vc == 4711]) + ['NKE', 'KO']
d = d[d.tic.isin(sel)][~d.datadate.isin(['20010912', '20010913'])][['iid', 'datadate', 'tic', 'prccd', 'ajexdi']].copy()
d['adjcp'] = d['prccd'] / d['ajexdi']
dates = np.unique(d.datadate)
i0 = int(np.searchsorted(dates, 20160000))
assert len(dates[(dates > 20090000) & (dates < 20160000)]) == 1762
k = cfg['k']                      # window index: 0 = W0, 1 = W1, 2 = W2
ts = i0 - 686 * k; tr0 = ts - 1762
assert tr0 >= 0
train_dates, test_dates = dates[tr0:ts], dates[ts:ts + 686]
assert len(train_dates) == 1762 and len(test_dates) == 686
if k == 0:
    assert train_dates[0] == dates[(dates > 20090000)][0]
E.train_daily_data = [d[d.datadate == x] for x in train_dates]
T.test_daily_data = [d[d.datadate == x] for x in test_dates]
assert all(len(x) == 28 for x in E.train_daily_data + T.test_daily_data)
c = float(cfg['train_cost']) ; ce = float(cfg['eval_cost'])
def make(cost, data_name, last, save):
    def _sell(self, index, action):
        if self.state[index + 29] > 0:
            q = min(abs(action), self.state[index + 29])
            self.state[0] += self.state[index + 1] * q * (1 - cost)
            self.state[index + 29] -= q
    def _buy(self, index, action):
        avail = self.state[0] // (self.state[index + 1] * (1 + cost))
        q = min(avail, action)
        self.state[0] -= self.state[index + 1] * q * (1 + cost)
        self.state[index + 29] += q
    def step(self, actions):
        data = getattr(E if data_name == 'train' else T, data_name + '_daily_data')
        self.terminal = self.day >= last
        if self.terminal:
            if save:
                np.savetxt('asset_test.txt', self.asset_memory)
            return self.state, self.reward, self.terminal, {}
        begin = self.state[0] + sum(np.array(self.state[1:29]) * np.array(self.state[29:]))
        a = np.argsort(actions)
        sell_index = a[:np.where(actions < 0)[0].shape[0]]
        buy_index = a[::-1][:np.where(actions > 0)[0].shape[0]]
        for i in sell_index:
            self._sell_stock(i, actions[i])
        for i in buy_index:
            self._buy_stock(i, actions[i])
        self.day += 1
        self.data = data[self.day]
        self.state = [self.state[0]] + self.data.adjcp.values.tolist() + list(self.state[29:])
        end = self.state[0] + sum(np.array(self.state[1:29]) * np.array(self.state[29:]))
        self.reward = end - begin
        self.asset_memory.append(end)
        return self.state, self.reward, self.terminal, {}
    return _sell, _buy, step
E.StockEnv._sell_stock, E.StockEnv._buy_stock, E.StockEnv.step = make(c, 'train', 1761, False)
T.StockTestEnv._sell_stock, T.StockTestEnv._buy_stock, T.StockTestEnv.step = make(ce, 'test', 685, True)
json.dump({'train_first': int(train_dates[0]), 'train_last': int(train_dates[-1]), 'test_first': int(test_dates[0]),
           'test_last': int(test_dates[-1])}, open('window.json', 'w'))
sys.argv = ['baselines.run'] + cfg['args']
runpy.run_module('baselines.run', run_name='__main__')
'''


def xiong():
    W = os.path.join(F4, 'xiong2018')
    py = os.path.join(W, 'p37', 'bin', 'python')
    os.makedirs(OUT, exist_ok=True)
    launch = os.path.join(OUT, 'xiong_launch.py')
    open(launch, 'w').write(XIONG_LAUNCH)
    for k in (0, 1, 2):
        for cond, tc in (('b', COST), ('a', 0.0)):
            for s in SEEDS_X:
                rd = os.path.join(OUT, 'xiong', 'W%d_%s_s%d' % (k, cond, s))
                if os.path.exists(os.path.join(rd, 'done.json')):
                    continue
                shutil.rmtree(rd, ignore_errors=True); os.makedirs(rd)
                cfg = {'k': k, 'train_cost': tc, 'eval_cost': COST,
                       'args': ['--alg=ddpg', '--env=RLStock-v0', '--network=mlp', '--num_timesteps=2e4', '--seed=%d' % s, '--play']}
                env = dict(os.environ, OPENAI_LOGDIR=os.path.join(rd, 'oailog'), MPLBACKEND='Agg', PD_CFG=json.dumps(cfg))
                t0 = time.time()
                with open(os.path.join(rd, 'stdout.log'), 'w') as fo, open(os.path.join(rd, 'stderr.log'), 'w') as fe:
                    rc = subprocess.call([py, launch], cwd=rd, stdout=fo, stderr=fe, env=env, timeout=3 * 3600)
                n = sum(1 for _ in open(os.path.join(rd, 'asset_test.txt'))) if os.path.exists(os.path.join(rd, 'asset_test.txt')) else 0
                json.dump({'rc': rc, 'rows': n, 'seconds': round(time.time() - t0, 1)}, open(os.path.join(rd, 'done.json'), 'w'))
                log(target='xiong', k=k, cond=cond, seed=s, rc=rc, rows=n)


# ------------------------------------------------------------------ WaveCorr
WC_SEED = r'''# -*- coding: utf-8 -*-
import os, sys, json
sys.path.insert(0, os.getcwd())
SEED = int(os.environ['WC_SEED']); TS = int(os.environ['WC_TS']); TE = int(os.environ['WC_TE'])
ORDER = json.load(open(os.environ['WC_ORDER']))['listdir_order_all']
_listdir = os.listdir
def _patched(p='.'):
    if os.path.normpath(str(p)) == os.path.normpath('data/can'):
        assert sorted(_listdir(p)) == sorted(ORDER)
        return list(ORDER)
    return _listdir(p)
os.listdir = _patched
os.makedirs('results', exist_ok=True)
src = open('wavecorr_run.py', encoding='utf-8').read()
CUTLINE = "\n# load the data from the assigned data set\n"
head, rest = src.split(CUTLINE)
g = {'__name__': 'wavecorr_run_head', '__builtins__': __builtins__}
exec(compile(head, 'wavecorr_run.py', 'exec'), g)
assert g['epochs'] == 3000 and g['dataset_name'] == 'can' and g['tradeFee'] == 0.0005
g['train_mode'] = 0
exec(compile(CUTLINE.lstrip('\n') + rest, 'wavecorr_run.py', 'exec'), g)
D = g['data']
assert D.x.shape[0] == 4220
D.x = D.x[:TE]; D.y = D.y[:TE]; D.x_dates = D.x_dates[:TE]
g['trainSetLen'] = TS
g['runSingleExperiment'](SEED, 1)
'''


def wavecorr():
    ALN = os.path.join(F4, 'wavecorr_aligned')
    PY37 = os.path.join(F4, 'wavecorr', 'p37', 'bin', 'python')
    att = os.path.join(HOME, 'ToBeRich', 'data', 'funnel', 'wavecorr_aligned', 'attempts.jsonl')
    while True:                                                   # wait for the aligned W0 run
        if os.path.exists(att) and any('"all_done"' in l or 'stopped' in l or '"deadline"' in l for l in open(att)):
            break
        time.sleep(600)
    order = os.path.join(HOME, 'ToBeRich', 'data', 'funnel', 'wavecorr_aligned', 'order.json')
    jobs = []
    for wname, (ts, te) in WC_WINDOWS.items():
        wd = os.path.join(F4, 'reeval_wc_%s' % wname, 'src')
        if not os.path.exists(wd):
            shutil.copytree(os.path.join(ALN, 'src'), wd, ignore=shutil.ignore_patterns('results'))
        open(os.path.join(OUT, 'wc_seed.py'), 'w').write(WC_SEED)
        for s in SEEDS_W:
            jobs.append((wname, ts, te, s, wd))
    running = []
    deadline = time.mktime(time.strptime('2026-12-05 00:00', '%Y-%m-%d %H:%M'))   # server clock is KST
    while jobs or running:
        for j in list(running):
            if j[0].poll() is not None:
                running.remove(j)
                wname, s, rd, t0 = j[1:]
                apv = os.path.join(F4, 'reeval_wc_%s' % wname, 'src', 'results', 'can_waveCorr_50stocks_seed%d_permutation1' % s, 'APV_.csv')
                tr = os.path.join(os.path.dirname(apv), 'track_test_train_.csv')
                rows = sum(1 for l in open(tr) if l.strip()) if os.path.exists(tr) else 0
                ok = j[0].returncode == 0 and rows == 3000
                if os.path.exists(apv):
                    shutil.copy(apv, os.path.join(rd, 'APV_.csv'))
                json.dump({'rc': j[0].returncode, 'track_rows': rows, 'status': 'ok' if ok else ('early_stop' if j[0].returncode == 0 else 'error'),
                           'hours': round((time.time() - t0) / 3600, 2)}, open(os.path.join(rd, 'done.json'), 'w'))
                log(target='wavecorr', window=wname, seed=s, rc=j[0].returncode, rows=rows)
        if jobs and len(running) < 2 and time.time() < deadline:
            wname, ts, te, s, wd = jobs.pop(0)
            rd = os.path.join(OUT, 'wavecorr', '%s_s%d' % (wname, s))
            if os.path.exists(os.path.join(rd, 'done.json')):
                continue
            os.makedirs(rd, exist_ok=True)
            env = dict(os.environ, WC_SEED=str(s), WC_TS=str(ts), WC_TE=str(te), WC_ORDER=order)
            p = subprocess.Popen([PY37, os.path.join(OUT, 'wc_seed.py')], cwd=wd, env=env,
                                 stdout=open(os.path.join(rd, 'stdout.log'), 'w'), stderr=open(os.path.join(rd, 'stderr.log'), 'w'))
            running.append((p, wname, s, rd, time.time()))
            log(target='wavecorr', window=wname, seed=s, event='start')
            time.sleep(60)
        elif not running and time.time() >= deadline:
            log(target='wavecorr', event='deadline', left=len(jobs)); break
        time.sleep(30)


# ------------------------------------------------------------------ judge
def window_class(deltas):
    n = len(deltas)
    if n < 4:
        return 'undetermined_runs'
    pos = sum(1 for d in deltas if d > 0); neg = sum(1 for d in deltas if d < 0)
    need = math.ceil(0.8 * 5) if n == 5 else math.ceil(0.8 * n)
    return 'advantage' if pos >= need else ('inferior' if neg >= need else 'indeterminate')


def target_class(cls):
    k = len(cls); w0 = cls.get('W0')
    adv = sum(1 for v in cls.values() if v == 'advantage'); inf = sum(1 for v in cls.values() if v == 'inferior')
    if w0 == 'advantage' and adv >= math.ceil(2 * k / 3):
        return 'maintained'
    if w0 == 'inferior' or inf >= math.ceil(2 * k / 3):
        return 'lost'
    return 'indeterminate'


def med(v):
    v = sorted(v); n = len(v)
    return None if not n else (v[n // 2] if n % 2 else 0.5 * (v[n // 2 - 1] + v[n // 2]))


def judge(out):
    import numpy as np
    import pandas as pd
    res = {'prereg': 'notes/reeval_extension_prereg.md'}
    # Practical DRL
    W = os.path.join(F4, 'xiong2018')
    d = pd.read_csv(os.path.join(W, 'p37/lib/python3.7/site-packages/gym/envs/rlstock/Data_Daily_Stock_Dow_Jones_30/dow_jones_30_daily_price.csv'))
    vc = d.tic.value_counts(); sel = list(vc.index[vc == 4711]) + ['NKE', 'KO']
    d = d[d.tic.isin(sel) & ~d.datadate.isin(['20010912', '20010913'])].copy(); d['adjcp'] = d['prccd'] / d['ajexdi']
    px_all = d.pivot(index='datadate', columns='tic', values='adjcp').sort_index()
    xi = {}
    for cond in ('b', 'a'):
        cls, detail = {}, {}
        for k in (0, 1, 2):
            win = json.load(open(os.path.join(OUT, 'xiong', 'W%d_b_s0' % k, 'window.json')))
            px = px_all.loc[win['test_first']:win['test_last']].values
            assert px.shape == (686, 28)
            rel = px[1:] / px[:-1]
            v, w = [1.0 - COST], np.full(28, 1 / 28)           # cash start: buy 1/N at day 0 paying c
            for t in range(685):
                gross = float(w @ rel[t]); drift = w * rel[t] / gross
                v.append(v[-1] * gross * (1 - COST * np.abs(drift - 1 / 28).sum()))
            v = np.array(v)
            g_ew = math.log(v[-1]) * 252 / 685
            bh = (1 - COST) * (px / px[0]).mean(axis=1); g_bh = math.log(bh[-1]) * 252 / 685
            deltas, deltas_bh = [], []
            for s in SEEDS_X:
                rd = os.path.join(OUT, 'xiong', 'W%d_%s_s%d' % (k, cond, s))
                dj = json.load(open(os.path.join(rd, 'done.json')))
                if dj['rc'] != 0 or dj['rows'] != 686:
                    continue
                a = np.loadtxt(os.path.join(rd, 'asset_test.txt'))
                g = math.log(a[-1] / 1e4) * 252 / 685
                deltas.append(g - g_ew); deltas_bh.append(g - g_bh)
            cls['W%d' % k] = window_class(deltas)
            detail['W%d' % k] = {'window': win, 'deltas': deltas, 'median': med(deltas), 'g_EW': g_ew, 'deltas_vs_BH': deltas_bh,
                                 'class_vs_BH': window_class(deltas_bh)}
        tc = target_class(cls)
        small = all(abs(detail[w]['median']) < 0.02 for w in detail if detail[w]['median'] is not None)
        xi[cond] = {'windows': cls, 'class': tc, 'small_difference': small, 'detail': detail}
    res['PracticalDRL'] = xi
    # WaveCorr: W0 from the aligned retraining, W1/W2 from this run
    import csv
    def g_apv(p):
        rows = [r for r in csv.reader(open(p)) if r]
        v = [float(r[1]) for r in rows]; e = [float(r[2]) for r in rows]; n = len(v)
        return math.log(v[-1]) * 252 / n, math.log(e[-1]) * 252 / n
    cls, detail = {}, {}
    srcs = {'W0': (os.path.join(F4, 'wavecorr_aligned', 'src', 'results'), os.path.join(HOME, 'ToBeRich/data/funnel/wavecorr_aligned'))}
    for wname in WC_WINDOWS:
        srcs[wname] = (os.path.join(F4, 'reeval_wc_%s' % wname, 'src', 'results'), os.path.join(OUT, 'wavecorr'))
    for wname, (rdir, ddir) in srcs.items():
        deltas = []
        for s in SEEDS_W:
            dj = os.path.join(ddir, ('seed%d' % s) if wname == 'W0' else ('%s_s%d' % (wname, s)), 'done.json')
            if not os.path.exists(dj) or json.load(open(dj)).get('status') != 'ok':
                continue
            gp, ge = g_apv(os.path.join(rdir, 'can_waveCorr_50stocks_seed%d_permutation1' % s, 'APV_.csv'))
            deltas.append(gp - ge)
        cls[wname] = window_class(deltas); detail[wname] = {'deltas': deltas, 'median': med(deltas)}
    res['WaveCorr'] = {'windows': cls, 'class': target_class(cls) if all(v != 'undetermined_runs' for v in cls.values()) else 'undetermined',
                       'small_difference': all(abs(detail[w]['median']) < 0.02 for w in detail if detail[w]['median'] is not None),
                       'detail': detail}
    json.dump(res, open(out, 'w'), indent=1)
    print(json.dumps({'PracticalDRL_b': {k: res['PracticalDRL']['b'][k] for k in ('windows', 'class', 'small_difference')},
                      'PracticalDRL_a': {k: res['PracticalDRL']['a'][k] for k in ('windows', 'class', 'small_difference')},
                      'WaveCorr': {k: res['WaveCorr'][k] for k in ('windows', 'class', 'small_difference')}}, indent=1))


def selftest():
    assert window_class([0.1, 0.1, 0.1, 0.1, -0.1]) == 'advantage'
    assert window_class([-0.1] * 4 + [0.1]) == 'inferior'
    assert window_class([0.1, 0.1, 0.1, -0.1, -0.1]) == 'indeterminate'
    assert window_class([0.1, 0.1, 0.1]) == 'undetermined_runs'
    assert target_class({'W0': 'advantage', 'W1': 'advantage', 'W2': 'indeterminate'}) == 'maintained'
    assert target_class({'W0': 'inferior', 'W1': 'advantage', 'W2': 'advantage'}) == 'lost'
    assert target_class({'W0': 'indeterminate', 'W1': 'inferior', 'W2': 'inferior'}) == 'lost'
    assert target_class({'W0': 'advantage', 'W1': 'indeterminate', 'W2': 'inferior'}) == 'indeterminate'
    print('selftest ok')


if __name__ == '__main__':
    a = sys.argv[1]
    if a == '--selftest':
        selftest()
    elif a == 'judge':
        judge(sys.argv[2])
    else:
        {'xiong': xiong, 'wavecorr': wavecorr}[a]()
