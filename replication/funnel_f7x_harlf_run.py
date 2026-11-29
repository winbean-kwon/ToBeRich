# -*- coding: utf-8 -*-
# HARLF 탐색적 F7x 실행기. notes/funnel_f7x_harlf_prereg.md 2절 그대로.
# 1단계(main): F4(replication/funnel_f4_harlf_mac.py)와 같은 방식으로 각주 2 노트북 코드 셀 전체를 1회 실행한다.
#   '!' 셸 줄 3개만 빼고, 한 이름공간에서 순서대로, 예외가 나면 그 셀에서 멈춘다. 새 빈 폴더에서 실행(첫 셀이 cwd를 지운다).
# 2단계(aux): main이 끝난 같은 작업 폴더에서 셀 65(지표 메타 에이전트)를 시드 1~5로 따로 다시 돈다.
#   바꾸는 것은 'seed=1' 2곳과 출력 경로 2곳뿐(문자열 치환, 개수 assert). 원 산출물은 덮어쓰지 않는다.
# 성과(표준출력·결과 CSV·그림)는 열지 않는다. 진행은 rc·시간·표지 존재로만 본다.
# 사용: python3 replication/funnel_f7x_harlf_run.py main   |   python3 replication/funnel_f7x_harlf_run.py aux
import hashlib, json, os, pathlib, subprocess, sys, time

HOME = pathlib.Path.home()
NB = HOME / 'f4mac' / 'harlf' / 'nb2.ipynb'
NB_SHA = '2552debf194b3e1169ec38f65205851a440186d57fa72f0eee37349ac994d423'
PY = HOME / 'f4mac' / 'py311' / 'bin' / 'python'
BASE = HOME / 'f4mac' / 'harlf'
OUT = HOME / 'f4mac' / 'out' / 'harlf_f7x'
CAP = 3 * 3600
MAX_ATT = 3
ENV = dict(os.environ, MPLBACKEND='Agg', PYTHONNOUSERSITE='1')
OUT.mkdir(parents=True, exist_ok=True)

DRIVER = r'''
import json, sys, time, traceback
cells = json.load(open(sys.argv[1]))
ev = open(sys.argv[2], 'a')
g = {'__name__': '__main__'}
for i, src in cells:
    ev.write(json.dumps({'ev': 'cell_start', 'cell': i, 't': time.time()}) + '\n'); ev.flush()
    try:
        exec(compile(src, f'<cell {i}>', 'exec'), g)
    except BaseException:
        tb = traceback.format_exc().splitlines()
        ev.write(json.dumps({'ev': 'cell_error', 'cell': i, 't': time.time(), 'tb_tail': tb[-12:]}) + '\n'); ev.flush()
        sys.exit(3)
    ev.write(json.dumps({'ev': 'cell_end', 'cell': i, 't': time.time()}) + '\n'); ev.flush()
ev.write(json.dumps({'ev': 'all_done', 't': time.time()}) + '\n')
'''


def load_cells():
    assert hashlib.sha256(NB.read_bytes()).hexdigest() == NB_SHA
    nb = json.loads(NB.read_text())
    cells, dropped = [], []
    for i, c in enumerate(nb['cells']):
        if c['cell_type'] != 'code':
            continue
        lines = ''.join(c['source']).splitlines()
        keep = [l for l in lines if not l.lstrip().startswith('!')]
        dropped += [(i, l.strip()) for l in lines if l.lstrip().startswith('!')]
        cells.append((i, '\n'.join(keep)))
    return cells, dropped


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def main_run():
    if (OUT / 'main_done.json').exists():
        print('이미 끝남', (OUT / 'main_done.json').read_text()); return
    atts = sorted(OUT.glob('main_attempt*.json'))
    if len(atts) >= MAX_ATT:
        (OUT / 'main_done.json').write_text(json.dumps({'status': '실패(시도 3회)'}, ensure_ascii=False)); return
    att = len(atts) + 1
    run = BASE / f'f7x_run{att}'
    meta = BASE / f'f7x_meta{att}'
    assert not run.exists() and not meta.exists(), '새 빈 폴더여야 한다'
    run.mkdir(parents=True); meta.mkdir(parents=True)
    cells, dropped = load_cells()
    assert len(cells) == 44 and len(dropped) == 3, (len(cells), dropped)
    (meta / 'cells.json').write_text(json.dumps(cells))
    (meta / 'driver.py').write_text(DRIVER)
    (OUT / f'main_attempt{att}.json').write_text(json.dumps({'attempt': att, 'start': time.time(), 'dropped': dropped}, ensure_ascii=False))
    t0 = time.time()
    with open(meta / 'stdout.log', 'w') as fo, open(meta / 'stderr.log', 'w') as fe:
        p = subprocess.Popen([str(PY), str(meta / 'driver.py'), str(meta / 'cells.json'), str(meta / 'events.jsonl')],
                             cwd=str(run), stdout=fo, stderr=fe, env=ENV)
        try:
            rc = p.wait(timeout=CAP); capped = False
        except subprocess.TimeoutExpired:
            p.kill(); p.wait(); rc = None; capped = True
    sec = time.time() - t0
    ab = run / 'ALL_BACKTEST'
    need = [run / 'Meta' / 'Metrics_obs' / 'backtest_meta_seed_1.csv'] + \
           [run / 'backtest_results' / a / f'seed_{s}.csv' for a in ['ppo', 'sac', 'ddpg', 'td3'] for s in [1, 2, 3, 4, 5]] + \
           [run / 'metrics_used' / 'price' / 'clean_data.csv']
    marker = {'roi': (ab / 'ROI.csv').exists(), 'pv': (ab / 'portfolio_value.csv').exists(),
              'super': any('super' in str(q).lower() for q in ab.rglob('*.csv')) if ab.exists() else False,
              'judge_inputs': all(q.exists() for q in need)}   # 존재만 확인
    evs = [json.loads(l) for l in open(meta / 'events.jsonl')] if (meta / 'events.jsonl').exists() else []
    res = {'attempt': att, 'run_dir': str(run), 'rc': rc, 'capped': capped, 'seconds': round(sec, 1), 'marker': marker,
           'cells_done': sum(e['ev'] == 'cell_end' for e in evs), 'cells_total': len(cells),
           'all_done': any(e['ev'] == 'all_done' for e in evs)}
    err = [e for e in evs if e['ev'] == 'cell_error']
    if capped:
        res['status'] = '상한 내 미완'
    elif rc == 0 and res['all_done'] and all(marker.values()):
        res['status'] = '완료'
        px = run / 'metrics_used' / 'price'
        res['data'] = {f: sha(px / f) for f in ['stock_closing_prices.csv', 'clean_data.csv'] if (px / f).exists()}
    else:
        res['status'] = '실패(시도)'
        res['error'] = err[-1] if err else (meta / 'stderr.log').read_text(errors='ignore').splitlines()[-40:]
    (OUT / f'main_attempt{att}.json').write_text(json.dumps(res, ensure_ascii=False, indent=1))
    if res['status'] != '실패(시도)':
        (OUT / 'main_done.json').write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print(json.dumps({k: v for k, v in res.items() if k != 'error'}, ensure_ascii=False))


def aux_run():
    md = json.loads((OUT / 'main_done.json').read_text())
    assert md['status'] == '완료', md['status']
    run = pathlib.Path(md['run_dir'])
    cells, _ = load_cells()
    src = dict(cells)[65]
    reps = [('seed=1', 2), ('meta_results/meta_agent_seed1', 1), ('Meta/Metrics_obs/backtest_meta_seed_1.csv', 1)]
    for t, n in reps:
        assert src.count(t) == n, (t, src.count(t))
    (run / 'F7X_META').mkdir(exist_ok=True)
    logd = BASE / 'f7x_aux_logs'; logd.mkdir(exist_ok=True)
    res = {}
    for k in [1, 2, 3, 4, 5]:
        outcsv = run / 'F7X_META' / f'backtest_meta_metrics_seed_{k}.csv'
        if outcsv.exists():
            res[k] = 'skip(있음)'; continue
        s = src.replace('seed=1', f'seed={k}') \
               .replace('meta_results/meta_agent_seed1', f'F7X_META/meta_agent_metrics_seed{k}') \
               .replace('Meta/Metrics_obs/backtest_meta_seed_1.csv', f'F7X_META/backtest_meta_metrics_seed_{k}.csv')
        f = logd / f'cell65_seed{k}.py'; f.write_text(s)
        t0 = time.time()
        with open(logd / f'seed{k}_stdout.log', 'w') as fo, open(logd / f'seed{k}_stderr.log', 'w') as fe:
            rc = subprocess.run([str(PY), str(f)], cwd=str(run), stdout=fo, stderr=fe, env=ENV, timeout=3600).returncode
        res[k] = {'rc': rc, 'seconds': round(time.time() - t0, 1), 'exists': outcsv.exists()}
        print(k, res[k], flush=True)
    (OUT / 'aux_done.json').write_text(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    {'main': main_run, 'aux': aux_run}[sys.argv[1]]()
