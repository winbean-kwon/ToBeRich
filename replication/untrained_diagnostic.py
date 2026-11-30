# -*- coding: utf-8 -*-
"""Untrained-policy diagnostic, confirmatory (notes/untrained_diagnostic_prereg.md). Server WSL.
  python3 replication/untrained_diagnostic.py rat        # 5 untrained RAT evaluations (GPU)
  python3 replication/untrained_diagnostic.py xiong      # 5 untrained Practical DRL runs (0 epochs)
  python3 replication/untrained_diagnostic.py wavecorr   # 5 untrained WaveCorr evaluations (epochs=1, no restore)
  python3 replication/untrained_diagnostic.py judge OUT_JSON
  python3 replication/untrained_diagnostic.py --selftest
Original run folders are never written; every run uses a fresh work folder under ~/f4work/untrained/.
"""
import csv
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
U = os.path.join(F4, 'untrained')
LOG = os.path.join(U, 'log.jsonl')


def log(**kw):
    os.makedirs(U, exist_ok=True)
    kw['t'] = time.strftime('%Y-%m-%d %H:%M:%S')
    with open(LOG, 'a') as f:
        f.write(json.dumps(kw) + '\n')


# ------------------------------------------------------------------ RAT
RAT_COMMON = ['--batch_size', '128', '--coin_num', '11', '--feature_number', '4', '--output_step', '1000',
              '--test_portion', '0.08', '--trading_consumption', '0.0025', '--variance_penalty', '0.0', '--cost_penalty', '0.0',
              '--learning_rate', '0.0001', '--start', '2016/01/01', '--end', '2018/01/01', '--model_name', 'RAT',
              '--model_dim', '12', '--multihead_num', '2', '--local_context_length', '5', '--daily_interest_rate', '0.001',
              '--total_step', '80000', '--weight_decay', '1e-7', '--x_window_size', '30']   # condition P of the F7 run
RAT_WRAP = r'''# -*- coding: utf-8 -*-
import os, sys, json
src = open('main.py').read()
CUTLINE = '\nstart = parse_time(FLAGS.start)\n'
assert src.count(CUTLINE) == 1
head, rest = src.split(CUTLINE)
tail = '\n' * (head.count('\n') + 1) + CUTLINE.lstrip('\n') + rest
g = sys.modules['__main__'].__dict__
g['__file__'] = os.path.abspath('main.py')
exec(compile(head, 'main.py', 'exec'), g)
os.environ['CUDA_VISIBLE_DEVICES'] = '0'   # main.py sets '1'; the F7 wrapper overrides it the same way
import torch
assert torch.cuda.is_available()
FLAGS = g['FLAGS']
calls = []
def tn(*a, **k):   # untrained: save the initialized model where main() loads it, no training step
    calls.append(1)
    torch.save(a[5], os.path.join(FLAGS.model_dir, str(FLAGS.model_index) + '.pkl'))
    return torch.tensor(0.0), torch.tensor(0.0)
g['train_net'] = tn
_tos = g['train_one_step']
steps = [0]
def tos(*a, **k):
    steps[0] += 1
    return _tos(*a, **k)
g['train_one_step'] = tos
exec(compile(tail, 'main.py', 'exec'), g)
json.dump({'train_net_calls': len(calls), 'train_steps': steps[0]}, open(os.environ['U_CHECK'], 'w'))
'''


def rat():
    py = os.path.join(F4, 'p37', 'bin', 'python')
    wrap = os.path.join(U, 'rat_wrap.py')
    os.makedirs(U, exist_ok=True)
    open(wrap, 'w').write(RAT_WRAP)
    for i in range(1, 6):
        rd = os.path.join(U, 'rat', 'U%d' % i)
        if os.path.exists(os.path.join(rd, 'done.json')):
            continue
        os.makedirs(rd, exist_ok=True)
        w = os.path.join(F4, 'untrained_rat_U%d' % i)
        shutil.rmtree(w, ignore_errors=True)
        shutil.copytree(os.path.join(F4, 'RAT'), w, ignore=shutil.ignore_patterns('.git', 'database', 'model', 'log'))
        os.symlink(os.path.join(F4, 'RAT', 'database'), os.path.join(w, 'database'))
        os.makedirs(os.path.join(w, 'log')); os.makedirs(os.path.join(w, 'model'))
        cmd = [py, wrap] + RAT_COMMON + ['--model_index', str(i), '--model_dir', os.path.join(w, 'model'), '--log_dir', os.path.join(w, 'log')]
        env = dict(os.environ, TZ='Asia/Shanghai', LANG='en_US.UTF-8', MPLBACKEND='agg', CUDA_VISIBLE_DEVICES='0',
                   U_CHECK=os.path.join(rd, 'check.json'))
        t0 = time.time()
        with open(os.path.join(rd, 'stdout.log'), 'w') as fo, open(os.path.join(rd, 'stderr.log'), 'w') as fe:
            rc = subprocess.call(cmd, cwd=w, stdout=fo, stderr=fe, env=env, timeout=3 * 3600)
        ts = os.path.join(w, 'log', 'train_summary.csv')
        ok = rc == 0 and os.path.exists(ts)
        if ok:
            shutil.copy(ts, os.path.join(rd, 'train_summary.csv'))
        json.dump({'rc': rc, 'ok': ok, 'seconds': round(time.time() - t0, 1)}, open(os.path.join(rd, 'done.json'), 'w'))
        log(target='rat', run=i, rc=rc, ok=ok)
        shutil.rmtree(w, ignore_errors=True)


# ------------------------------------------------------------------ Practical DRL
def xiong():
    W = os.path.join(F4, 'xiong2018')
    py = os.path.join(W, 'p37', 'bin', 'python')
    for s in range(5):
        rd = os.path.join(U, 'xiong', 'U_s%d' % s)
        if os.path.exists(os.path.join(rd, 'done.json')):
            continue
        shutil.rmtree(rd, ignore_errors=True); os.makedirs(rd)
        args = [py, '-m', 'baselines.run', '--alg=ddpg', '--env=RLStock-v0', '--network=mlp', '--num_timesteps=1e3',
                '--seed=%d' % s, '--play']
        env = dict(os.environ, OPENAI_LOGDIR=os.path.join(rd, 'oailog'), MPLBACKEND='Agg')
        t0 = time.time()
        with open(os.path.join(rd, 'stdout.log'), 'w') as fo, open(os.path.join(rd, 'stderr.log'), 'w') as fe:
            rc = subprocess.call(args, cwd=rd, stdout=fo, stderr=fe, env=env, timeout=3 * 3600)
        pc = os.path.join(rd, 'oailog', 'progress.csv')
        epochs = max(0, sum(1 for l in open(pc) if l.strip()) - 1) if os.path.exists(pc) else 0
        n = sum(1 for _ in open(os.path.join(rd, 'asset_test.txt'))) if os.path.exists(os.path.join(rd, 'asset_test.txt')) else 0
        json.dump({'rc': rc, 'epochs_logged': epochs, 'asset_rows': n, 'seconds': round(time.time() - t0, 1)},
                  open(os.path.join(rd, 'done.json'), 'w'))
        log(target='xiong', seed=s, rc=rc, epochs=epochs, rows=n)


# ------------------------------------------------------------------ WaveCorr
WC_WORKER = r'''# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.getcwd())
SEED = int(os.environ['WC_SEED'])
os.makedirs('results', exist_ok=True)
src = open('wavecorr_run.py', encoding='utf-8').read()
CUTLINE = "\n# load the data from the assigned data set\n"
assert src.count(CUTLINE) == 1
head, rest = src.split(CUTLINE)
g = {'__name__': 'wavecorr_run_head', '__builtins__': __builtins__}
exec(compile(head, 'wavecorr_run.py', 'exec'), g)
assert g['epochs'] == 3000 and g['dataset_name'] == 'can' and g['tradeFee'] == 0.0005
g['train_mode'] = 0
g['epochs'] = 1                 # epoch 0 is the last epoch: no backpropagation (epoch < epochs - 1 is false)
g['restoreSavedModel'] = False
exec(compile(CUTLINE.lstrip('\n') + rest, 'wavecorr_run.py', 'exec'), g)
g['runSingleExperiment'](SEED, 1)
'''


def wavecorr():
    SRC = os.path.join(F4, 'wavecorr', 'repo', 'src')
    py = os.path.join(F4, 'wavecorr', 'p37', 'bin', 'python')
    order = json.load(open(os.path.join(HOME, 'ToBeRich/data/funnel/wavecorr_f7x/loaded_stocks.json')))['listdir_order_first50']
    assert os.listdir(os.path.join(SRC, 'data', 'can'))[:50] == order
    for s in [1112, 1113, 1114, 1115, 1116]:
        rd = os.path.join(U, 'wavecorr', 'U_s%d' % s)
        if os.path.exists(os.path.join(rd, 'done.json')):
            continue
        shutil.rmtree(rd, ignore_errors=True); os.makedirs(rd)
        w = os.path.join(F4, 'untrained_wc_%d' % s)
        shutil.rmtree(w, ignore_errors=True); os.makedirs(w)
        for f in os.listdir(SRC):
            if f.endswith('.py'):
                shutil.copy(os.path.join(SRC, f), w)
        os.symlink(os.path.join(SRC, 'data'), os.path.join(w, 'data'))
        open(os.path.join(w, 'worker.py'), 'w').write(WC_WORKER)
        t0 = time.time()
        with open(os.path.join(rd, 'stdout.log'), 'w') as fo, open(os.path.join(rd, 'stderr.log'), 'w') as fe:
            rc = subprocess.call([py, 'worker.py'], cwd=w, stdout=fo, stderr=fe, env=dict(os.environ, WC_SEED=str(s)), timeout=3600)
        apv = os.path.join(w, 'results', 'can_waveCorr_50stocks_seed%d_permutation1' % s, 'APV_.csv')
        ok = rc == 0 and os.path.exists(apv)
        if ok:
            shutil.copy(apv, os.path.join(rd, 'APV_.csv'))
        json.dump({'rc': rc, 'ok': ok, 'seconds': round(time.time() - t0, 1)}, open(os.path.join(rd, 'done.json'), 'w'))
        log(target='wavecorr', seed=s, rc=rc, ok=ok)
        shutil.rmtree(w, ignore_errors=True)


# ------------------------------------------------------------------ judge
def median(v):
    v = sorted(x for x in v if x is not None)
    n = len(v)
    return None if n == 0 else (v[n // 2] if n % 2 else 0.5 * (v[n // 2 - 1] + v[n // 2]))


def classify(m):
    if m is None:
        return 'undetermined'
    return 'mostly_without_learning' if m >= 0.8 else ('from_learned_policy' if m <= 0.2 else 'partial')


def block(g_tr, g_un, g_cmp, per_year):
    """g values are annualized log growth; per_year only for reporting."""
    gate = sum(1 for g in g_tr if g - g_cmp > 0.01) > len(g_tr) / 2
    den = median(g_tr) - g_cmp
    q = [None if den <= 0.01 else (g - g_cmp) / den for g in g_un]
    m = median(q)
    return {'g_trained': g_tr, 'g_untrained': g_un, 'g_comparator': g_cmp, 'gate_pass': gate, 'q_untrained': q,
            'm_u': m, 'class': classify(m) if gate else 'no_advantage_to_trace'}


def judge(out):
    res = {'prereg': 'notes/untrained_diagnostic_prereg.md'}
    # RAT: same test span for all runs and UCRP -> annualized log growth with the same factor; use ln(APV) per run
    rr = json.load(open(os.path.join(HERE, 'funnel_f7', 'rat_f7_result.json')))
    T = rr['UCRP(점검)']['n_steps']; ann = 48 * 365 / T          # 30-min periods
    g_tr = [math.log(x['fAPV']) * ann for x in rr['P_runs']]
    g_cmp = math.log(rr['UCRP(점검)']['APV']) * ann
    g_un, chk = [], []
    for i in range(1, 6):
        rd = os.path.join(U, 'rat', 'U%d' % i)
        row = list(csv.DictReader(open(os.path.join(rd, 'train_summary.csv'))))[-1]
        g_un.append(math.log(float(row['fAPV'])) * ann)
        chk.append(json.load(open(os.path.join(rd, 'check.json'))))
    res['RAT'] = dict(block(g_tr, g_un, g_cmp, ann), untrained_fAPV=[math.exp(g / ann) for g in g_un], checks=chk)
    # Practical DRL
    sys.path.insert(0, HERE)
    import funnel_f7x_xiongli_judge as J
    import numpy as np
    c = J.P['xiong']
    bm = J.benchmarks(c, __import__('pathlib').Path(F4) / 'xiong2018')
    px_n = c['n']

    def g_path(v):
        v = np.asarray(v, float)
        return math.log(v[-1] / v[0]) * 252 / (len(v) - 1)
    tr = [np.loadtxt(os.path.join(HERE, 'funnel_f7x_xiong2018', 'assets', 'P_s%d' % s, 'asset_test.txt')) for s in range(5)]
    un = [np.loadtxt(os.path.join(U, 'xiong', 'U_s%d' % s, 'asset_test.txt')) for s in range(5)]
    assert all(len(v) == px_n for v in tr + un)
    ew_final = bm['EW_daily_cost0']['final_per_1e4'] / 1e4
    g_ew = math.log(ew_final) * 252 / (px_n - 1)
    res['PracticalDRL'] = dict(block([g_path(v) for v in tr], [g_path(v) for v in un], g_ew, 252),
                               untrained_SR=[J.metrics(v, c)['sr'] for v in un], trained_SR=[J.metrics(v, c)['sr'] for v in tr],
                               EW_SR=bm['EW_daily_cost0']['sr'],
                               epochs_logged=[json.load(open(os.path.join(U, 'xiong', 'U_s%d' % s, 'done.json')))['epochs_logged'] for s in range(5)])
    # WaveCorr (original, misaligned data, as in the reproduction)
    import wavecorr_fixed_weight as fw
    SRC = os.path.join(F4, 'wavecorr', 'repo', 'src', 'results')
    def apv(p):
        rows = [r for r in csv.reader(open(p)) if r]
        return [float(r[1]) for r in rows], [float(r[2]) for r in rows]
    tr, un, ew = [], [], None
    for s in [1112, 1113, 1114, 1115, 1116]:
        a, e = apv(os.path.join(SRC, 'can_waveCorr_50stocks_seed%d_permutation1' % s, 'APV_.csv'))
        b, e2 = apv(os.path.join(U, 'wavecorr', 'U_s%d' % s, 'APV_.csv'))
        tr.append(fw.metrics(a)['g']); un.append(fw.metrics(b)['g']); ew = fw.metrics(e)['g']
    res['WaveCorr'] = block(tr, un, ew, 252)
    json.dump(res, open(out, 'w'), indent=1)
    print(json.dumps({k: (v if not isinstance(v, dict) else {kk: v[kk] for kk in ('gate_pass', 'm_u', 'class') if kk in v}) for k, v in res.items()}, indent=1))


def selftest():
    assert classify(0.9) == 'mostly_without_learning' and classify(0.1) == 'from_learned_policy' and classify(0.5) == 'partial'
    b = block([0.3, 0.3, 0.3], [0.28, 0.29, 0.30], 0.05, 252)
    assert b['gate_pass'] and b['class'] == 'mostly_without_learning'
    b = block([0.05, 0.06, 0.04], [0.1, 0.1, 0.1], 0.05, 252)
    assert not b['gate_pass'] and b['class'] == 'no_advantage_to_trace'
    print('selftest ok')


if __name__ == '__main__':
    if sys.argv[1] == '--selftest':
        selftest()
    elif sys.argv[1] == 'judge':
        judge(sys.argv[2])
    else:
        {'rat': rat, 'xiong': xiong, 'wavecorr': wavecorr}[sys.argv[1]]()
