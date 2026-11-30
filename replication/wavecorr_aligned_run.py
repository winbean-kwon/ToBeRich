# -*- coding: utf-8 -*-
"""WaveCorr retraining on date-aligned data (notes/wavecorr_aligned_prereg.md). Exploratory. Server WSL, CPU.

Same code, seeds, hyperparameters and wrapper as the F7x run (funnel_f7x_wavecorr_run.py); only the data differ:
MRU.csv and SJR.B.csv are re-joined to the reference file's dates. The original repo/src and its results are not written.
  python3 wavecorr_aligned_run.py build      # build aligned data copy + gates (no training)
  python3 wavecorr_aligned_run.py run        # train 5 seeds (after build)
  python3 wavecorr_aligned_run.py --selftest # synthetic check of the alignment function
Judge: python3 funnel_f7x_wavecorr_judge.py ~/f4work/wavecorr_aligned/src/results ~/ToBeRich/data/funnel/wavecorr_aligned OUT_JSON
"""
import calendar
import hashlib
import json
import math
import os
import pathlib
import shutil
import subprocess
import sys
import time

HOME = pathlib.Path.home()
ORIG = HOME / 'f4work' / 'wavecorr' / 'repo' / 'src'
WORK = HOME / 'f4work' / 'wavecorr_aligned'
SRC = WORK / 'src'
PY37 = str(HOME / 'f4work' / 'wavecorr' / 'p37' / 'bin' / 'python')
OUT = HOME / 'ToBeRich' / 'data' / 'funnel' / 'wavecorr_aligned'
SEEDS = [1112, 1113, 1114, 1115, 1116]
MAX_PAR, MIN_MEM_KB, MAX_ATTEMPTS = 2, 1_000_000, 3
DEADLINE = calendar.timegm(time.strptime('2026-12-03 00:00', '%Y-%m-%d %H:%M')) - 9 * 3600  # 2026-12-03 00:00 KST
FIX_FILES = ['MRU.csv', 'SJR.B.csv']
N_USED = 4220
HASHES = {  # same as funnel_f7x_wavecorr_run.py
    'wavecorr_run.py': 'dbad7de02a87339dd2991ec2def926c81786920b6974b0c0896760f650436d3b',
    'wavecorr_agent.py': '1b9e83c18e339fdefc673e4409251a0e6886025e241bde2e52511cac34fc7193',
    'wavecorr_network.py': '69ee695e28c92c76861689e453f556045d75f1b1fe5e8d195d35742d67516559',
    'wavecorr_input.py': 'a5c3eaf90cf4281a1094d6c74283b743f412a1f2b6584a57ebf6e56e516252ae',
    'wavecorr_enum.py': '7df5a5ccee48c40293ac68547d63acf48258b351a1c0dd990485782a5285c2a5',
}

SEED_PY = r'''# -*- coding: utf-8 -*-
import os, sys, json
sys.path.insert(0, os.getcwd())
SEED = int(os.environ['WC_SEED'])
ORDER = json.load(open(os.environ['WC_ORDER']))['listdir_order_all']
_listdir = os.listdir
def _patched(p='.'):
    if os.path.normpath(str(p)) == os.path.normpath('data/can'):
        got = _listdir(p)
        assert sorted(got) == sorted(ORDER), 'file set differs'
        return list(ORDER)
    return _listdir(p)
os.listdir = _patched
os.makedirs('results', exist_ok=True)
src = open('wavecorr_run.py', encoding='utf-8').read()
CUTLINE = "\n# load the data from the assigned data set\n"
assert src.count(CUTLINE) == 1
head, rest = src.split(CUTLINE)
g = {'__name__': 'wavecorr_run_head', '__builtins__': __builtins__}
exec(compile(head, 'wavecorr_run.py', 'exec'), g)
assert g['epochs'] == 3000 and g['dataset_name'] == 'can' and g['tradeFee'] == 0.0005
g['train_mode'] = 0
exec(compile(CUTLINE.lstrip('\n') + rest, 'wavecorr_run.py', 'exec'), g)
g['runSingleExperiment'](SEED, 1)
'''


def align_rows(ref_dates, f_dates, f_x, f_y):
    """Re-join one file to ref_dates. Price is held flat on dates missing from the file (the move across a gap is
    assigned to the last missing day). y[t] = P[t+1]/P[t]; x[t] = ln(y[t-2]) (the file's own relation).
    Original values are kept wherever the file's row-lag structure already matches the reference calendar."""
    pos = {d: i for i, d in enumerate(f_dates)}
    n = len(ref_dates)
    # price on file dates: P[0] = 1, P[k+1] = P[k] * y[k]
    P = [1.0]
    for k in range(len(f_dates) - 1):
        P.append(P[-1] * f_y[k])
    Pref, last = [], None
    for d in ref_dates:
        if d in pos:
            last = P[pos[d]]
        Pref.append(last)
    first_present = next(i for i, d in enumerate(ref_dates) if d in pos)
    assert first_present == 0, 'file must start on the reference start date'
    y = [None] * n
    for t in range(n):
        d, dn = ref_dates[t], (ref_dates[t + 1] if t + 1 < n else None)
        if d in pos and dn is not None and dn in pos and pos[dn] == pos[d] + 1:
            y[t] = f_y[pos[d]]                       # original value, same next-day structure
        elif dn is not None:
            y[t] = Pref[t + 1] / Pref[t]
        else:
            y[t] = f_y[pos[d]] if d in pos else 1.0  # last row
    x = [None] * n
    for t in range(n):
        d = ref_dates[t]
        same = (d in pos and t >= 2 and ref_dates[t - 1] in pos and ref_dates[t - 2] in pos
                and pos[ref_dates[t - 2]] == pos[d] - 2 and pos[ref_dates[t - 1]] == pos[d] - 1)
        if t < 2:
            x[t] = f_x[pos[d]]
        elif same:
            x[t] = f_x[pos[d]]
        else:
            x[t] = math.log(y[t - 2])
    return x, y


def read_csv3(p):
    rows = [l.rstrip('\n').split(',') for l in open(p) if l.strip()]
    hdr, body = rows[0], rows[1:]
    assert hdr == ['date', 'x_close', 'y_close'], hdr
    fl = lambda v: float('nan') if v == '' else float(v)
    return [r[0] for r in body], [fl(r[1]) for r in body], [fl(r[2]) for r in body]


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def build():
    for f, h in HASHES.items():
        assert sha(ORIG / f) == h, 'hash mismatch ' + f
    order = os.listdir(str(ORIG / 'data' / 'can'))
    f7x = json.load(open(HOME / 'ToBeRich' / 'data' / 'funnel' / 'wavecorr_f7x' / 'loaded_stocks.json'))
    assert order[:50] == f7x['listdir_order_first50'], 'original listdir order changed'
    if SRC.exists():
        shutil.rmtree(str(SRC))
    (SRC / 'data' / 'can').mkdir(parents=True)
    for f in HASHES:
        shutil.copy(str(ORIG / f), str(SRC / f))
    for f in os.listdir(str(ORIG)):
        if f.endswith('.py') and f not in HASHES:
            shutil.copy(str(ORIG / f), str(SRC / f))
    for f in order:
        shutil.copy(str(ORIG / 'data' / 'can' / f), str(SRC / 'data' / 'can' / f))
    ref_dates, _, _ = read_csv3(ORIG / 'data' / 'can' / order[0])
    report = {'reference_file': order[0], 'fixed': {}}
    for f in FIX_FILES:
        assert f in order[:50]
        d, x, y = read_csv3(ORIG / 'data' / 'can' / f)
        missing = sorted(set(ref_dates) - set(d))
        assert not (set(d) - set(ref_dates)), 'file has dates outside the reference'
        xa, ya = align_rows(ref_dates, d, x, y)
        with open(SRC / 'data' / 'can' / f, 'w') as fo:
            fo.write('date,x_close,y_close\n')
            for t in range(len(ref_dates)):
                fo.write('%s,%s,%s\n' % (ref_dates[t], '' if xa[t] != xa[t] else repr(xa[t]), '' if ya[t] != ya[t] else repr(ya[t])))
        same = lambda a, b: a == b or (a != a and b != b)
        changed = [t for t in range(len(ref_dates)) if t >= len(d) or d[t] != ref_dates[t] or not same(x[t], xa[t]) or not same(y[t], ya[t])]
        report['fixed'][f] = {'missing_dates': missing, 'orig_rows': len(d), 'new_rows': len(ref_dates),
                              'first_changed_row': changed[0] if changed else None,
                              'orig_sha256': sha(ORIG / 'data' / 'can' / f), 'new_sha256': sha(SRC / 'data' / 'can' / f)}
    # gate: within the rows the loader uses, every one of the first 50 files has the reference dates row by row
    lens, bad = {}, []
    for f in order[:50]:
        d, _, _ = read_csv3(SRC / 'data' / 'can' / f)
        lens[f] = len(d)
        n = min(N_USED, len(d))
        if n < N_USED or d[:N_USED] != ref_dates[:N_USED]:
            bad.append(f)
    report['gate_aligned_first50'] = not bad
    report['misaligned_after_fix'] = bad
    report['min_len_first50'] = min(lens.values())
    report['listdir_order_all'] = order
    json.dump(report, open(WORK / 'build.json', 'w'), indent=1)
    print(json.dumps({k: v for k, v in report.items() if k != 'listdir_order_all'}, indent=1))
    assert not bad, 'alignment gate failed'


def mem_available_kb():
    for line in open('/proc/meminfo'):
        if line.startswith('MemAvailable:'):
            return int(line.split()[1])
    return 0


def log(name, **kw):
    kw['t'] = time.strftime('%Y-%m-%d %H:%M:%S')
    with open(OUT / name, 'a') as f:
        f.write(json.dumps(kw, ensure_ascii=False) + '\n')


def res_dir(seed):
    return SRC / 'results' / ('can_waveCorr_50stocks_seed%d_permutation1' % seed)


def track_rows(seed):
    p = res_dir(seed) / 'track_test_train_.csv'
    return sum(1 for line in open(p) if line.strip()) if p.exists() else 0


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    b = json.load(open(WORK / 'build.json'))
    assert b['gate_aligned_first50']
    for f, h in HASHES.items():
        assert sha(SRC / f) == h, 'hash mismatch ' + f
    for f, info in b['fixed'].items():
        assert sha(SRC / 'data' / 'can' / f) == info['new_sha256']
    (OUT / 'seed_run.py').write_text(SEED_PY)
    (OUT / 'order.json').write_text(json.dumps({'listdir_order_all': b['listdir_order_all']}))
    attempts = {s: 0 for s in SEEDS}
    done = {s: (OUT / ('seed%d' % s) / 'done.json').exists() for s in SEEDS}
    running, peak = {}, {}
    while True:
        for s, (p, t0) in list(running.items()):
            try:
                for line in open('/proc/%d/status' % p.pid):
                    if line.startswith('VmHWM:'):
                        peak[s] = max(peak.get(s, 0), int(line.split()[1]))
            except OSError:
                pass
            rc = p.poll()
            if rc is None:
                continue
            del running[s]
            rows = track_rows(s)
            status = ('ok' if rows == 3000 else 'early_stop') if rc == 0 else 'error'
            log('attempts.jsonl', seed=s, attempt=attempts[s], rc=rc, status=status, track_rows=rows,
                hours=round((time.time() - t0) / 3600, 3), peak_rss_kb=peak.get(s))
            if status != 'error':
                d = OUT / ('seed%d' % s)
                d.mkdir(exist_ok=True)
                (d / 'done.json').write_text(json.dumps({'status': status, 'attempt': attempts[s], 'track_rows': rows}))
                done[s] = True
        if all(done.values()):
            log('attempts.jsonl', event='all_done')
            break
        if time.time() > DEADLINE:
            log('attempts.jsonl', event='deadline', running=list(running))
            for p, _ in running.values():
                p.kill()
            break
        pending = [s for s in SEEDS if not done[s] and s not in running and attempts[s] < MAX_ATTEMPTS]
        if not pending and not running:
            log('attempts.jsonl', event='stopped_with_failures')
            break
        if pending and len(running) < MAX_PAR and mem_available_kb() >= MIN_MEM_KB:
            s = pending[0]
            attempts[s] += 1
            d = OUT / ('seed%d' % s)
            d.mkdir(exist_ok=True)
            shutil.rmtree(str(res_dir(s)), ignore_errors=True)
            env = dict(os.environ, WC_SEED=str(s), WC_ORDER=str(OUT / 'order.json'))
            p = subprocess.Popen([PY37, str(OUT / 'seed_run.py')], cwd=str(SRC), env=env,
                                 stdout=open(d / ('stdout.attempt%d.log' % attempts[s]), 'w'),
                                 stderr=open(d / ('stderr.attempt%d.log' % attempts[s]), 'w'))
            running[s] = (p, time.time())
            log('attempts.jsonl', seed=s, attempt=attempts[s], event='start', mem_available_kb=mem_available_kb())
            time.sleep(60)
        time.sleep(30)


def selftest():
    ref = ['d%02d' % i for i in range(12)]
    fd = [d for d in ref if d not in ('d05', 'd06', 'd07')]
    # true prices on reference calendar; the file lacks d05-d07
    Ptrue = [1.0, 1.01, 0.99, 1.02, 1.03, 1.05, 1.04, 1.06, 1.08, 1.07, 1.09, 1.10]
    Pf = [Ptrue[ref.index(d)] for d in fd]
    fy = [Pf[k + 1] / Pf[k] for k in range(len(fd) - 1)] + [1.0]
    fx = [0.0, 0.0] + [math.log(fy[k - 2]) for k in range(2, len(fd))]
    x, y = align_rows(ref, fd, fx, fy)
    # before the gap: identical
    assert y[:4] == fy[:4] and x[:6] == fx[:6]
    # flat during the gap, full move on the last missing day
    assert y[4] == 1.0 and y[5] == 1.0 and y[6] == 1.0 and abs(y[7] - Ptrue[8] / Ptrue[4]) < 1e-12
    assert abs(y[8] - Ptrue[9] / Ptrue[8]) < 1e-12
    assert all(abs(x[t] - math.log(y[t - 2])) < 1e-12 for t in range(2, 12))
    print('selftest ok')


if __name__ == '__main__':
    {'build': build, 'run': run, '--selftest': selftest}[sys.argv[1]]()
