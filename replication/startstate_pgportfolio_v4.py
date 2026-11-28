# -*- coding: utf-8 -*-
"""PGPortfolio 원조의 자산 사이 관성(v4). 사전 등록 notes/startstate_pgportfolio_v4_prereg.md(d9cf5ed). 실행 전 커밋.
설정·학습·자원·오케스트레이터는 v3 스크립트(replication/startstate_pgportfolio.py, bd35d88)와 같은 코드를 복사했다
(기간 2017/01/01–2018/01/01, 시드 0·1·2, train_one 그대로, 모델당 6시간·전체 14시간·C: 2 GB·디스크 중단 모델당 최대 2회).
바뀐 것은 측정(measure)과 판정(judge)뿐이다. 아래 정의는 결과를 본 뒤 바꾸지 않는다.

[v4 측정 정의]
- 펼치기 roll: v3와 같음(BackTest.trade_by_strategy와 같은 계산, 온라인 학습 끔). 시작 벡터 w0는 첫 결정에 previous_w(= w0[1:])로
  들어가는 보유이며 비용도 w0 기준으로 계산된다(코드 BackTest의 _last_omega와 같은 위치). 따라서 사전 등록의 drift(시작)는
  시작 벡터 그 자체다(코드에서 _last_omega가 이미 가격 반영 뒤 보유). v3와 같은 검증 assert(원래 시작 roll fAPV = BackTest test_pv).
- 위험 자산 = BTC를 뺀 코인 m = 11개(코드 순서 dm.coin_list; 벡터 인덱스 1..m).
- 학습 구간 20개 시점 s_i = linspace(train_ind[0], train_ind[-1] − 60, 20) 정수(v3와 같음), i = 0..19, 각 60스텝.
  집중 시작: 코인 (i mod m)번(벡터 인덱스 1 + i mod m)에 1. 등가중 시작: 코인 m개에 1/m, BTC 0.
- gap_k = 20개 평균 L1(omega_집중,k − omega_등가중,k) / L1(집중 − 등가중)(= 20/11), k = 1..60번째 결정(전체 12차원 L1).
  α_L1 = Σ_{k=0}^{59}(1−α)^(k+1) = Σ gap 의 해(v3 alpha_from_gap과 같은 식). gap 합 ≤ 1e-12이면 퇴화(α 없음, 판정에서 α=1로 세지 않음).
  기록: α_L1, gap 머리 5개, 전체 gap, 시점별 gap 합.
- 보조(판정 아님): 시험 구간 test_indices에서 두 시작 비교. 워밍업 = v3와 같음(test_indices[0]−60 … −1을 BTC 100% 시작에서 roll한
  마지막 보유). 집중 시작 코인 = 워밍업 보유에서 가장 큰 비중 코인이 아닌 코인 중 코드 순서 첫 코인. 등가중 시작 = 코인 1/m.
  fAPV(Π change), SR(indicator.sharpe, 코드 정의) 차이 = 등가중 − 집중, 상대 fAPV 차이 = (등가중 − 집중)/등가중.

[v4 판정] H-IA: 유효 모델(퇴화 아님) 중 α_L1 < 0.5인 모델 ≥ 2 → "자산 사이 관성을 학습했다". 유효 모델 < 2 → "판정 불가".
  그 밖 → "학습하지 않았다". 함께: α_L1 값, gap 머리 5개, WaveCorr(α > 0.9999) 대비. 기술적 판정이며 유의성 검정이 아니다.

사용(서버 WSL): PY=~/f4work/adrl/p37/bin/python; export PYTHONPATH=~/f4work/pgss/pylib_pd:~/f4work/pgss/pylib PYTHONDONTWRITEBYTECODE=1
  $PY startstate_pgportfolio_v4.py orchestrate   (tmux pgss 안에서; 학습→측정→판정을 시드마다 혼자 진행)
"""
import json
import os
import subprocess
import sys
import time

PG = os.path.expanduser('~/f4work/pgss')
REPO = os.path.join(PG, 'repo')
OUT = os.path.join(PG, 'out_v4')
STOP = os.path.join(PG, 'STOP')
SEEDS = [0, 1, 2]
H, NPTS = 60, 20
START, END = '2017/01/01', '2018/01/01'
TRAIN_CAP, MEAS_CAP, TOTAL_CAP, GAP = 6 * 3600, 2 * 3600, 14 * 3600, 180


def jlog(**kw):
    os.makedirs(OUT, exist_ok=True)
    kw['t'] = time.strftime('%F %T')
    with open(os.path.join(OUT, 'orchestrate.jsonl'), 'a') as f:
        f.write(json.dumps(kw, ensure_ascii=False) + '\n')


def c_free_kb():
    return int(subprocess.check_output("df -k /mnt/c | tail -1 | awk '{print $4}'", shell=True).decode().strip())


def setup_code():
    os.environ['CUDA_VISIBLE_DEVICES'] = ''     # CPU(학습 cpu 경로와 같음)
    sys.path.insert(0, REPO)
    os.chdir(REPO)
    import pgportfolio.marketdata.poloniex as polo

    def no_net(*a, **k):
        raise RuntimeError('network access blocked (pgss offline run)')
    polo.Poloniex.__init__ = no_net
    polo.Poloniex.api = no_net


def alpha_from_gap(gn):
    import numpy as np
    S, K = float(np.clip(gn, 0, None).sum()), len(gn)
    f = lambda a: ((1 - a) ** (np.arange(K) + 1)).sum() - S  # noqa: E731
    if S <= 1e-12:
        return 1.0
    if f(1e-4) < 0:
        return 1e-4
    lo, hi = 1e-4, 1.0
    for _ in range(100):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) > 0 else (lo, mid)
    return (lo + hi) / 2


# ------------------------------------------------------------------ train
def train(seed):
    setup_code()
    import logging
    from pgportfolio.tools.configprocess import load_config
    from pgportfolio.autotrain.training import train_one
    idx = str(seed + 1)
    cfg = load_config()
    cfg['input']['start_date'], cfg['input']['end_date'] = START, END
    cfg['random_seed'] = seed
    d = os.path.join('train_package', idx)
    os.makedirs(d)
    with open(os.path.join(d, 'net_config.json'), 'w') as f:
        json.dump(cfg, f, indent=4, sort_keys=True)
    train_one('./train_package/' + idx + '/netfile', load_config(idx), './train_package/' + idx + '/tensorboard',
              idx, logging.DEBUG, logging.INFO, 'cpu')
    with open(os.path.join(d, 'TRAIN_DONE'), 'w') as f:
        f.write(time.strftime('%F %T'))


# ------------------------------------------------------------------ measure (v4)
def measure(idx):
    setup_code()
    import numpy as np
    import tensorflow as tf
    from pgportfolio.tools.configprocess import load_config
    from pgportfolio.marketdata.datamatrices import DataMatrices
    from pgportfolio.learn.nnagent import NNAgent
    from pgportfolio.tools.trade import calculate_pv_after_commission
    from pgportfolio.tools.indicator import sharpe, max_drawdown
    from pgportfolio.trade.backtest import BackTest
    idx = str(idx)
    cfg = load_config(idx)
    net = './train_package/' + idx + '/netfile'
    c = cfg['trading']['trading_consumption']
    m = cfg['input']['coin_number']
    t0 = time.time()
    dm = DataMatrices.create_from_config(json.loads(json.dumps(cfg)))
    tf.reset_default_graph()
    agent = NNAgent(cfg, restore_dir=net)

    def roll(idxs, w0):
        last = np.array(w0, dtype=np.float64)
        om, ch = [], []
        for t in idxs:
            M = dm.get_submatrix(t)
            X = M[:, :, :-1]
            fp = np.concatenate((np.ones(1), M[0, :, -1] / M[0, :, -2]))
            omega = agent.decide_by_history(X, last.copy())
            pv = calculate_pv_after_commission(omega, last, c)
            change = pv * np.dot(omega, fp)
            last = pv * omega * fp / change
            om.append(omega)
            ch.append(change)
        return np.array(om, dtype=np.float64), np.array(ch), last

    def metr(ch):
        ch = np.asarray(ch, dtype=np.float64)
        return {'fAPV': float(np.prod(ch)), 'SR': float(sharpe(ch)), 'MDD': float(max_drawdown(ch)), 'n': int(len(ch))}

    def onehot(j):
        w = np.zeros(m + 1); w[j] = 1.0
        return w
    cash = onehot(0)
    ew = np.full(m + 1, 1.0 / m); ew[0] = 0.0
    test = list(dm.test_indices)
    t_first = test[0]
    _, ch_o, _ = roll(test, cash)
    # 자산 사이 α (학습 구간)
    tr = dm._train_ind
    pts = [int(v) for v in np.linspace(tr[0], tr[-1] - H, NPTS)]
    gaps, per_pt, conc_coin = [], [], []
    for i, s in enumerate(pts):
        j = 1 + (i % m)
        wc = onehot(j)
        den = float(np.abs(wc - ew).sum())
        oc, _, _ = roll(range(s, s + H), wc)
        oe, _, _ = roll(range(s, s + H), ew)
        g = np.abs(oc - oe).sum(axis=1) / den
        gaps.append(g); per_pt.append(float(g.sum())); conc_coin.append(j)
    gap = np.mean(gaps, axis=0)
    S = float(np.clip(gap, 0, None).sum())
    degenerate = S <= 1e-12
    a = None if degenerate else alpha_from_gap(gap)
    # 보조: 시험 시작 등가중 대 집중
    _, _, w_warm = roll(range(t_first - H, t_first), cash)
    top = int(np.argmax(w_warm[1:])) + 1
    jc = [j for j in range(1, m + 1) if j != top][0]
    _, ch_e, _ = roll(test, ew)
    _, ch_c, _ = roll(test, onehot(jc))
    me, mc = metr(ch_e), metr(ch_c)
    agent.recycle()
    # 검증(v3와 같음): 원래 시작 roll = 코드 BackTest(rolling 끔)
    cf = json.loads(json.dumps(cfg)); cf['trading']['rolling_training_steps'] = 0
    tf.reset_default_graph()
    ag = NNAgent(cf, restore_dir=net)
    bt = BackTest(cf, net_dir=None, agent=ag)
    bt.start_trading()
    o = metr(ch_o)
    rel = abs(float(bt.test_pv) - o['fAPV']) / o['fAPV']
    assert rel < 1e-6, ('roll != BackTest', bt.test_pv, o['fAPV'])
    res = {
        'idx': idx, 'seed': cfg['random_seed'], 'coins': list(dm.coin_list), 'n_train': int(len(tr)), 'n_test': len(test),
        'alpha_L1': a, 'degenerate': bool(degenerate), 'gap_sum': S, 'gap_head5': [float(v) for v in gap[:5]],
        'gap': [float(v) for v in gap], 'gap_sum_per_point': per_pt, 'conc_coin_index_per_point': conc_coin,
        'alpha_points': pts, 'denominator_L1': float(np.abs(onehot(1) - ew).sum()),
        'aux_test': {'warm_top_coin_index': top, 'conc_coin_index': jc, 'eqw': me, 'conc': mc,
                     'd_fAPV_rel_eqw_minus_conc': (me['fAPV'] - mc['fAPV']) / me['fAPV'], 'd_SR_eqw_minus_conc': me['SR'] - mc['SR'],
                     'warm_holding': [float(v) for v in w_warm]},
        'check_code_backtest_norolling': {'test_pv': float(bt.test_pv), 'roll_fAPV': o['fAPV'], 'rel_diff': rel},
        'seconds': time.time() - t0,
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, 'measure_%s.json' % idx), 'w') as f:
        json.dump(res, f, indent=1)


# ------------------------------------------------------------------ judge (v4)
def judge():
    ms = []
    for s in SEEDS:
        p = os.path.join(OUT, 'measure_%d.json' % (s + 1))
        if os.path.exists(p):
            ms.append(json.load(open(p)))
    valid = [x for x in ms if not x['degenerate']]
    k = sum(x['alpha_L1'] < 0.5 for x in valid)
    if len(valid) < 2:
        v = '판정 불가'
    elif k >= 2:
        v = '자산 사이 관성을 학습했다'
    else:
        v = '학습하지 않았다'
    out = {'n_models': len(ms), 'seeds': [x['seed'] for x in ms], 'n_valid': len(valid),
           'n_degenerate': len(ms) - len(valid), 'alpha_L1': [x['alpha_L1'] for x in ms],
           'gap_head5': [x['gap_head5'] for x in ms], 'n_alpha_lt_0.5': int(k), 'H_IA': v,
           'aux_test': [{'seed': x['seed'], 'd_fAPV_rel': x['aux_test']['d_fAPV_rel_eqw_minus_conc'],
                         'd_SR': x['aux_test']['d_SR_eqw_minus_conc']} for x in ms]}
    with open(os.path.join(OUT, 'judge.json'), 'w') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    print(json.dumps(out, ensure_ascii=False))


# ------------------------------------------------------------------ orchestrate
def run_child(args, cap, log):
    env = dict(os.environ)
    with open(log, 'a') as lf:
        p = subprocess.Popen([sys.executable, os.path.abspath(__file__)] + args, stdout=lf, stderr=subprocess.STDOUT,
                             env=env)
        try:
            rc = p.wait(timeout=cap)
        except subprocess.TimeoutExpired:
            p.kill(); p.wait()
            rc = 'timeout'
    return rc


def orchestrate():
    import shutil
    t_start = time.time()
    os.makedirs(OUT, exist_ok=True)
    jlog(ev='start', c_free_kb=c_free_kb())
    for i, s in enumerate(SEEDS):
        idx = s + 1
        left = TOTAL_CAP - (time.time() - t_start)
        if left < TRAIN_CAP:
            jlog(ev='skip_budget', seed=s, left_s=left)
            break
        if i > 0:
            time.sleep(GAP)
        attempts, ok = 0, False
        while attempts < 2 and not ok:
            for _ in range(30):
                if c_free_kb() >= 3 * 1024 * 1024:
                    break
                time.sleep(60)
            if os.path.exists(STOP):
                os.remove(STOP)
            d = os.path.join(REPO, 'train_package', str(idx))
            if os.path.exists(d):
                shutil.rmtree(d)
            attempts += 1
            jlog(ev='train_start', seed=s, attempt=attempts, c_free_kb=c_free_kb())
            t0 = time.time()
            rc = run_child(['train', str(s)], min(TRAIN_CAP, TOTAL_CAP - (time.time() - t_start)),
                           os.path.join(OUT, 'train_%d.log' % idx))
            done = os.path.exists(os.path.join(d, 'TRAIN_DONE'))
            disk = os.path.exists(STOP)
            jlog(ev='train_end', seed=s, attempt=attempts, rc=rc, done=done, disk_stop=disk, sec=time.time() - t0,
                 c_free_kb=c_free_kb())
            if done:
                t1 = time.time()
                rc = run_child(['measure', str(idx)], MEAS_CAP, os.path.join(OUT, 'measure_%d.log' % idx))
                okm = os.path.exists(os.path.join(OUT, 'measure_%d.json' % idx))
                disk = os.path.exists(STOP)
                jlog(ev='measure_end', seed=s, rc=rc, ok=okm, disk_stop=disk, sec=time.time() - t1, c_free_kb=c_free_kb())
                ok = okm
            if not ok and not disk:
                break                                    # 디스크 외 실패: 재시도 안 함
    run_child(['judge'], 600, os.path.join(OUT, 'judge.log'))
    jlog(ev='all_done', total_s=time.time() - t_start)
    with open(os.path.join(OUT, 'ALL_DONE'), 'w') as f:
        f.write(time.strftime('%F %T'))


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'train':
        train(int(sys.argv[2]))
    elif cmd == 'measure':
        measure(sys.argv[2])
    elif cmd == 'judge':
        judge()
    elif cmd == 'orchestrate':
        orchestrate()
