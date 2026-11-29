# -*- coding: utf-8 -*-
# 탐색적 F7x: xiong2018ddpg(Practical DRL)·li2019adaptive(Adaptive DDPG) 실행기(서버 WSL CPU).
# 사전 등록: notes/funnel_f7x_xiong2018_prereg.md, notes/funnel_f7x_li2019_prereg.md (이 파일과 같은 커밋).
# F4 환경(~/f4work/xiong2018/p37, ~/f4work/li2019/p37)을 그대로 쓴다. 성과(표준출력·자산 파일 값·그림)는 열지 않는다.
# 진행 확인은 attempts.jsonl, done_*.json(rc·시간·표지 존재·행 수)만 본다.
# 사용: <p37 python> funnel_f7x_xiongli_run.py --paper xiong|li [--setup-only]
import hashlib, json, os, pathlib, subprocess, sys, time

HOME = pathlib.Path.home()
CAP = 3 * 3600
MAX_ATT = 3
SEEDS = [0, 1, 2, 3, 4]

CFG = {
    'xiong': dict(
        work=HOME / 'f4work' / 'xiong2018',
        gymenvs='p37/lib/python3.7/site-packages/gym/envs',
        runpy='src/baselines/baselines/run.py',
        # 설정: P = README 거래 명령(--num_timesteps=2e4 --play, baselines master 상수 20x100 → 10에폭)
        #       L = baselines 원래 기본값 1e6(500에폭), 보조
        arms=[('P', '2e4'), ('L', '1e6')],
        base=['--alg=ddpg', '--env=RLStock-v0', '--network=mlp'],
        markers=[('asset_test.txt', 686)],
        expect_epochs={'P': 10, 'L': 500},
    ),
    'li': dict(
        work=HOME / 'f4work' / 'li2019',
        gymenvs='p37/lib/python3.7/site-packages/gym/envs',
        runpy='src/baselines/baselines/run.py',
        # 설정: P = 1에폭(저자 상수 50x500 = 25,000스텝; F4 단위), U = 저장소 기본값 1e4(0에폭, 학습 없음), L = 1e6(40에폭)
        arms=[('P', '25000'), ('U', '1e4'), ('L', '1e6')],
        base=['--alg=ddpg', '--env=Portfolio-v0', '--network=mlp'],
        markers=[('Adaptive DDPG.txt', 1190), ('asset_N.txt', 1190)],
        expect_epochs={'P': 1, 'U': 0, 'L': 40},
    ),
}


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def replace_once(path, old, new, tag):
    p = pathlib.Path(path)
    s = p.read_text()
    if tag in s:
        return 'already'
    assert s.count(old) == 1, (path, old, s.count(old))
    p.write_text(s.replace(old, new))
    return 'patched'


def setup(paper, c, out):
    """허용 수정 4(결과 기록)와 li의 진단 평가(N)만 더한다. 알고리즘·보상·관측·하이퍼파라미터는 그대로."""
    W = c['work']; GE = W / c['gymenvs']; rec = {}
    if paper == 'xiong':
        te = GE / 'rlstock' / 'rlstock_testenv.py'
        rec['testenv_sha_before'] = sha(te)
        rec['testenv_patch'] = replace_once(
            te, "        if self.terminal:\n",
            "        if self.terminal:\n            np.savetxt('asset_test.txt', self.asset_memory)  # F7x: result logging only\n",
            'F7x: result logging only')
        rec['testenv_sha_after'] = sha(te)
        rec['runpy_sha'] = sha(W / c['runpy'])
    else:
        pd_ = GE / 'portfolio'
        te = pd_ / 'portfolio_testenv.py'
        rec['testenv_sha'] = sha(te)          # 원래 시험 env는 바꾸지 않는다
        n = pd_ / 'portfolio_testenv_n.py'
        s = te.read_text()
        assert s.count('            actions = -2*np.abs(actions)\n') == 1
        assert s.count('np.savetxt("Adaptive DDPG.txt", self.asset_memory)') == 1
        s = s.replace('            actions = -2*np.abs(actions)\n',
                      '            pass  # F7x N: forced-sell override in labelled windows disabled\n')
        s = s.replace('np.savetxt("Adaptive DDPG.txt", self.asset_memory)', 'np.savetxt("asset_N.txt", self.asset_memory)')
        n.write_text(s)
        rec['testenv_n_sha'] = sha(n)
        init = GE / '__init__.py'
        si = init.read_text()
        if 'PortfolioTestN-v0' not in si:
            init.write_text(si + "\nregister(\n    id='PortfolioTestN-v0',\n    entry_point='gym.envs.portfolio.portfolio_testenv_n:StockTestEnv',\n)\n")
        rp = W / c['runpy']
        rec['runpy_sha_before'] = sha(rp)
        old = "            # if done:\n            #     obs = env.reset()\n\n        env.close()\n"
        new = old + (
            "        # F7x: diagnostic second evaluation of the same trained model (override off). Runs after the original loop.\n"
            "        if __import__('os').environ.get('F7X_N') == '1':\n"
            "            env_type_n, env_id_n = get_env_type('PortfolioTestN-v0')\n"
            "            env = make_vec_env(env_id_n, env_type_n, args.num_env or 1, args.seed, reward_scale=args.reward_scale)\n"
            "            obs = env.reset()\n"
            "            for i in range(1190):\n"
            "                actions, _, _, _, _ = model.step(obs)\n"
            "                obs, _, done, _, _ = env.step(actions)\n"
            "            env.close()\n")
        rec['runpy_patch'] = replace_once(rp, old, new, 'F7x: diagnostic second evaluation')
        rec['runpy_sha_after'] = sha(rp)
    sj = out / 'setup.json'
    (sj if not sj.exists() else out / 'setup_rerun.json').write_text(json.dumps(rec, indent=1))
    print(json.dumps(rec, indent=1))


def mem_avail_gb():
    for line in open('/proc/meminfo'):
        if line.startswith('MemAvailable'):
            return int(line.split()[1]) / 1e6
    return 0


def count_lines(p):
    with open(p) as f:
        return sum(1 for _ in f)


def run_one(paper, c, out, arm, steps, seed):
    W = c['work']; py = str(W / 'p37' / 'bin' / 'python')
    key = f'{arm}_s{seed}'
    if (out / f'done_{key}.json').exists():
        return
    for att in range(1, MAX_ATT + 1):
        while mem_avail_gb() < 0.8:
            time.sleep(30)
        if (out / 'STOP').exists():
            raise SystemExit('STOP 파일(디스크 감시) — 중단')
        run = W / 'f7x' / key
        subprocess.run(['rm', '-rf', str(run)]); run.mkdir(parents=True)
        args = [py, '-m', 'baselines.run'] + c['base'] + [f'--num_timesteps={steps}', f'--seed={seed}', '--play']
        env = dict(os.environ, OPENAI_LOGDIR=str(run / 'oailog'), MPLBACKEND='Agg')
        if paper == 'li':
            env['F7X_N'] = '1'
        t0 = time.time()
        with open(out / 'attempts.jsonl', 'a') as fa:
            fa.write(json.dumps({'key': key, 'attempt': att, 'start': t0, 'args': args[3:]}) + '\n')
        with open(run / 'stdout.log', 'w') as fo, open(run / 'stderr.log', 'w') as fe:
            p = subprocess.Popen(args, cwd=str(run), stdout=fo, stderr=fe, env=env)
            try:
                rc = p.wait(timeout=CAP); capped = False
            except subprocess.TimeoutExpired:
                p.kill(); p.wait(); rc = None; capped = True
        sec = time.time() - t0
        mk = {}
        for name, n in c['markers']:
            f = run / name
            mk[name] = count_lines(f) if f.exists() else None   # 행 수만 센다(값은 열지 않음)
        prog = run / 'oailog' / 'progress.csv'
        prows = max(count_lines(prog) - 1, 0) if prog.exists() and prog.stat().st_size > 0 else 0
        ok = (rc == 0) and all(mk[name] == n for name, n in c['markers'])
        res = {'key': key, 'attempt': att, 'rc': rc, 'capped': capped, 'seconds': round(sec, 1),
               'marker_lines': mk, 'progress_rows': prows, 'expect_epochs': c['expect_epochs'][arm],
               'status': 'ok' if ok else ('capped' if capped else 'fail')}
        if not ok:
            res['stderr_tail'] = (run / 'stderr.log').read_text(errors='ignore').splitlines()[-40:]
        with open(out / 'attempts.jsonl', 'a') as fa:
            fa.write(json.dumps({k: v for k, v in res.items() if k != 'stderr_tail'}) + '\n')
        if ok or capped:
            (out / f'done_{key}.json').write_text(json.dumps(res, indent=1))
            print(json.dumps({k: v for k, v in res.items() if k != 'stderr_tail'}), flush=True)
            return
        (out / f'fail_{key}_att{att}.json').write_text(json.dumps(res, indent=1))
        print('fail', key, att, flush=True)
    (out / f'done_{key}.json').write_text(json.dumps({'key': key, 'status': 'fail_3'}, indent=1))


def main():
    paper = sys.argv[sys.argv.index('--paper') + 1]
    c = CFG[paper]
    out = HOME / 'f4work' / 'f7x' / paper
    out.mkdir(parents=True, exist_ok=True)
    assert (c['work'] / 'out' / 'gate_ok').exists(), 'F4 관문 기록 없음'
    setup(paper, c, out)
    if '--setup-only' in sys.argv:
        return
    for arm, steps in c['arms']:
        for s in SEEDS:
            run_one(paper, c, out, arm, steps, s)
    (out / 'ALL_DONE').write_text(time.strftime('%Y-%m-%d %H:%M:%S'))


if __name__ == '__main__':
    main()
