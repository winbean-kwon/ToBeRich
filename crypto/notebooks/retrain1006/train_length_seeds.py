#!/usr/bin/env python3
"""30분 v4 학습 기간 민감도 — 16시드 (사전 고정, 실행 전 커밋).

원래 3.2절의 16시드 재학습(crypto_beta_robustness_colab, 커밋 0e86a41)과 같은 코드를
학습 기간만 2021-01-01~2025-09-30, 임베딩만 6년 인코더(crypto_rl_embeddings_30m_6y.h5)로 바꿔 돌린다.
맥·서버(WSL)·Colab 어디서든 같은 스크립트로 돌아간다.

  학습:  python3 train_length_seeds.py train --emb <6y h5> --feat <features_5m 폴더> --out <모델 폴더> --seeds 11 22 ...
  점검:  python3 train_length_seeds.py check --emb <6y h5> --feat <features_5m 폴더> --out <폴더>
  평가:  python3 train_length_seeds.py eval  --drive <Drive 졸업프로젝트 루트> --out <결과 폴더>

사전 판정은 같은 폴더 crypto_train_length_30m_seeds.ipynb 첫 셀에 있다.
"""
import argparse
import gc
import json
import os
import socket
import sys
import time
import urllib.request
from pathlib import Path

COMMIT = '0e86a41a701841d9a17398a8cebf240cd0c40218'
SRC_NB = 'crypto/notebooks/crypto_beta_robustness_colab.ipynb'
RAW = f'https://raw.githubusercontent.com/winbean-kwon/ToBeRich/{COMMIT}/'

# 3.2절 원래 16시드: 배포 시드 42(풀 학습) + 11~55 + 66~165
SEEDS_NEW = [11, 22, 33, 44, 55, 66, 77, 88, 99, 110, 121, 132, 143, 154, 165]
TEST_END = '2026-07-13'          # 미지 구간(2026-07-14~)은 쓰지 않는다
WARMUP_DAYS = 14


def fetch_cells(cache_dir):
    cache = Path(cache_dir) / f'_src_{COMMIT[:7]}.ipynb'
    if not cache.exists():
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_bytes(urllib.request.urlopen(RAW + SRC_NB).read())
    nb = json.loads(cache.read_text(encoding='utf-8'))
    return {i: (c['source'] if isinstance(c['source'], str) else ''.join(c['source']))
            for i, c in enumerate(nb['cells']) if c['cell_type'] == 'code'}


def build(emb_h5, feat_dir, train_start, train_end, cache_dir, need_seg):
    """원본 노트북 셀을 그대로 실행해 데이터·환경·평가 함수를 만든다. 바꾸는 것은 경로·기간·β뿐."""
    import matplotlib
    matplotlib.use('Agg')
    cells = fetch_cells(cache_dir)
    ns = {'__name__': '__train_length__'}
    # 셀 3(설정): Colab 경로 검사(assert) 두 줄만 빼고 실행한 뒤 경로·기간·β를 덮어쓴다
    c3 = '\n'.join(l for l in cells[3].splitlines() if not l.startswith('assert '))
    exec(c3, ns)
    ns.update(RL_EMB_H5=Path(emb_h5), FEAT_DIR=Path(feat_dir), RL_TRAIN_START=train_start,
              RL_TRAIN_END=train_end, RL_TEST_END=TEST_END, BETA=30)
    exec(cells[5], ns)
    exec(cells[6], ns)
    exec(cells[8], ns)
    # 셀 10: 검증 분기가 학습 구간 밖(6년 학습)이어도 잡히도록 all_buckets에서 자른다(원래 설정에선 결과 같음)
    c10 = cells[10].replace(
        'valid_buckets = [b for b in train_buckets if VALID_START',
        'valid_buckets = [b for b in all_buckets if VALID_START')
    assert c10 != cells[10]
    exec(c10, ns)
    exec(cells[12], ns)
    if need_seg:
        exec(cells[13], ns)
    exec(cells[15], ns)
    exec(cells[17], ns)
    return ns


def fingerprint(ns):
    import numpy as np
    r = np.fromiter(ns['ret_index'].values(), dtype=np.float64)
    fp = {'host': socket.gethostname(), 'embs': list(ns['embs_all'].shape),
          'n_ret': int(r.size), 'ret_sum': round(float(r.sum()), 6),
          'train': [str(ns['bucket_to_ts'](ns['train_buckets'][0])), str(ns['bucket_to_ts'](ns['train_buckets'][-1])), len(ns['train_buckets'])],
          'valid_steps': len(ns['valid_buckets']), 'test_steps': len(ns['test_buckets'])}
    if 'seg' in ns:
        fp['chunks'] = int(len(ns['seg'].chunks))
    return fp


def train_seed(ns, seed, out_dir):
    """원본 셀 19의 시드 루프 본문과 같다(저장 전 임시 파일, 이미 있으면 건너뜀)."""
    import numpy as np
    path = Path(out_dir) / f'agent_beta30_seed{seed}.zip'
    if path.exists():
        print(f'[건너뜀] {path.name} 이미 있음', flush=True)
        return
    print(f'=== seed={seed} 학습 시작 ({ns["POOL_TIMESTEPS_EACH"]:,} 스텝, β={ns["BETA"]}) ===', flush=True)
    t0 = time.time()
    rng = np.random.default_rng(seed)
    chunk_env = ns['Monitor'](ns['ChunkedSparseGatedEnv'](
        all_buckets=ns['train_buckets'], chunks=ns['seg'].chunks, beta=ns['BETA'],
        risk_threshold=ns['RISK_THRESHOLD'], rng=rng, top_k=ns['TOP_K'], **ns['env_kwargs'],
    ))
    model = ns['PPO'](
        'MlpPolicy', chunk_env,
        learning_rate=3e-4, n_steps=1024, batch_size=64, n_epochs=10,
        gamma=0.99, gae_lambda=0.95, clip_range=0.2, ent_coef=0.01, vf_coef=0.5,
        max_grad_norm=0.5, policy_kwargs=dict(net_arch=[512, 256]),
        verbose=0, device='cpu', seed=seed,
    )
    model.learn(total_timesteps=ns['POOL_TIMESTEPS_EACH'], progress_bar=False)
    tmp = path.with_name(f'_tmp_seed{seed}.zip')
    model.save(str(tmp))
    os.replace(tmp, path)
    print(f'저장: {path.name} ({(time.time() - t0) / 60:.1f}분)', flush=True)


def ew_check(ns):
    rows = {}
    for split in ('valid', 'test'):
        v, t = ns['equal_weight_backtest'](ns['CryptoPortfolioEnv'](ns[f'{split}_buckets'], **ns['env_kwargs']))
        p = ns['compute_perf'](v)
        rows[split] = {'ret': round(float(p['총 수익률']), 6), 'sharpe': round(float(p['Sharpe']), 4)}
    return rows


# ---------------------------------------------------------------- 평가
def run_warm(ns, model, alpha, buckets):
    """6년 노트북 run_solo와 같다: 2주 전부터 현금으로 시작해 돌리고, 평가 구간만 잘라 1로 맞춘다."""
    import numpy as np
    allb = ns['all_buckets']
    warm = WARMUP_DAYS * 48
    i0 = allb.index(buckets[0]); lo = max(0, i0 - warm)
    run_bk, skip = allb[lo:i0] + list(buckets), i0 - lo
    env = ns['SparseGatedCryptoPortfolioEnv'](buckets=run_bk, top_k=ns['TOP_K'], **ns['env_kwargs'])
    env.reset(); env.weights = np.zeros(env.n_assets, dtype=np.float32); obs = env._get_obs()
    expo, done = [], False
    while not done:
        a, _ = model.predict(obs, deterministic=True)
        tw, rho, top_idx = env.action_to_weights(a)
        w = (1 - alpha) * env.weights + alpha * tw
        expo.append(float(w.sum()))
        obs, _, done, _, _ = env.step_with_weights(w, extra_info={'rho': rho, 'selected': top_idx.tolist()})
    v = np.asarray(env.value_history[skip:]); return v / v[0], float(np.mean(expo[skip:]))


def eval_group(ns, group, models):
    rows = []
    for split in ('valid', 'test'):
        bk = ns[f'{split}_buckets']
        v, _ = ns['equal_weight_backtest'](ns['CryptoPortfolioEnv'](bk, **ns['env_kwargs']))
        p = ns['compute_perf'](v)
        rows.append(dict(group=group, seed='EW', start='-', split=split, ret=p['총 수익률'], sharpe=p['Sharpe'], mdd=p['MDD'], expo=1.0))
    for seed, path in models.items():
        m = ns['PPO'].load(str(path), device='cpu')
        for split in ('valid', 'test'):
            bk = ns[f'{split}_buckets']
            v, _ = ns['run_beta_smoothed'](m, ns['ALPHA'], bk)              # 원래 시작(등가중 100%) — 3.2절 표 방식
            p = ns['compute_perf'](v)
            rows.append(dict(group=group, seed=seed, start='orig', split=split, ret=p['총 수익률'], sharpe=p['Sharpe'], mdd=p['MDD'], expo=float('nan')))
            v, ex = run_warm(ns, m, ns['ALPHA'], bk)                         # 2주 워밍업 — 1차 비교
            p = ns['compute_perf'](v)
            rows.append(dict(group=group, seed=seed, start='warm', split=split, ret=p['총 수익률'], sharpe=p['Sharpe'], mdd=p['MDD'], expo=ex))
        print(f'  {group} seed={seed} 완료', flush=True)
        del m
    return rows


def summarize(df):
    import numpy as np
    import pandas as pd
    from scipy.stats import mannwhitneyu
    out = []
    for start in ('warm', 'orig'):
        for split in ('valid', 'test'):
            for group in ('2025', '6y'):
                sub = df[(df.group == group) & (df.start == start) & (df.split == split)]
                ew = float(df[(df.group == group) & (df.seed == 'EW') & (df.split == split)].sharpe.iloc[0])
                s = sub.sharpe.astype(float)
                out.append(dict(start=start, split=split, group=group, n=len(s),
                                pos=int((s > 0).sum()), above_ew=int((s > ew).sum()), ew_sharpe=ew,
                                mean=s.mean(), median=s.median(), min=s.min(), max=s.max(),
                                mean_ret=sub.ret.astype(float).mean(),
                                seed42_rank=int((s > float(sub[sub.seed == 42].sharpe.iloc[0])).sum()) + 1))
    summ = pd.DataFrame(out)
    tests = []
    for start in ('warm', 'orig'):
        for split in ('valid', 'test'):
            a = df[(df.group == '2025') & (df.start == start) & (df.split == split)].sharpe.astype(float)
            b = df[(df.group == '6y') & (df.start == start) & (df.split == split)].sharpe.astype(float)
            u = mannwhitneyu(b, a, alternative='two-sided')
            tests.append(dict(start=start, split=split, U=u.statistic, p=u.pvalue,
                              median_6y_minus_2025=b.median() - a.median()))
    sel = []
    for group in ('2025', '6y'):
        w = df[(df.group == group) & (df.start == 'warm')]
        va = w[w.split == 'valid'].set_index('seed').sharpe.astype(float)
        te = w[w.split == 'test'].set_index('seed')
        best = va.idxmax()
        sel.append(dict(group=group, seed=best, valid_sharpe=va[best],
                        test_ret=float(te.loc[best, 'ret']), test_sharpe=float(te.loc[best, 'sharpe'])))
    return summ, pd.DataFrame(tests), pd.DataFrame(sel)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('mode', choices=['train', 'check', 'eval'])
    ap.add_argument('--emb'); ap.add_argument('--feat'); ap.add_argument('--out', required=True)
    ap.add_argument('--drive', help='eval: Drive의 졸업프로젝트 루트')
    ap.add_argument('--seeds', type=int, nargs='*', default=[])
    ap.add_argument('--threads', type=int, default=0)
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    import torch
    if a.threads:
        torch.set_num_threads(a.threads)

    if a.mode in ('train', 'check'):
        ns = build(a.emb, a.feat, '2021-01-01', '2025-09-30', out, need_seg=(a.mode == 'train'))
        fp = fingerprint(ns)
        fp['ew'] = ew_check(ns)
        print(json.dumps(fp, ensure_ascii=False), flush=True)
        (out / f'fingerprint_{socket.gethostname()}.json').write_text(json.dumps(fp, ensure_ascii=False, indent=1))
        if a.mode == 'train':
            bad = [s for s in a.seeds if s not in SEEDS_NEW]
            assert not bad, f'사전 고정 목록 밖 시드: {bad}'
            for s in a.seeds:
                train_seed(ns, s, out)
        return

    import pandas as pd
    D = Path(a.drive)
    groups = {
        '2025': dict(emb=D / 'data/crypto/crypto_rl_embeddings.h5', train=('2025-01-01', '2025-12-31'),
                     models={42: D / 'models/rt1006/crypto_hrl_pool_v4/agent_beta_30.zip',
                             **{s: D / f'models/rt1006/crypto_beta_robustness/agent_beta30_seed{s}.zip' for s in SEEDS_NEW}}),
        '6y': dict(emb=D / 'data/crypto/crypto_rl_embeddings_30m_6y.h5', train=('2021-01-01', '2025-09-30'),
                   models={42: D / 'models/hz_30m_6y/crypto_hrl_pool_v4/agent_beta_30.zip',
                           **{s: D / f'models/hz_30m_6y/seeds/agent_beta30_seed{s}.zip' for s in SEEDS_NEW}}),
    }
    missing = [str(p) for g in groups.values() for p in [g['emb'], *g['models'].values()] if not Path(p).exists()]
    assert not missing, '없는 파일:\n' + '\n'.join(missing)
    rows = []
    for name, g in groups.items():
        print(f'[{name}] 준비', flush=True)
        ns = build(g['emb'], D / 'data/crypto/features_5m', *g['train'], out, need_seg=False)
        print(json.dumps(fingerprint(ns), ensure_ascii=False), flush=True)
        rows += eval_group(ns, name, g['models'])
        del ns; gc.collect()
    df = pd.DataFrame(rows)
    df.to_csv(out / 'train_length_seeds_runs.csv', index=False, encoding='utf-8-sig')
    summ, tests, sel = summarize(df)
    summ.to_csv(out / 'train_length_seeds_summary.csv', index=False, encoding='utf-8-sig')
    tests.to_csv(out / 'train_length_seeds_tests.csv', index=False, encoding='utf-8-sig')
    sel.to_csv(out / 'train_length_seeds_selection.csv', index=False, encoding='utf-8-sig')
    pd.set_option('display.width', 200)
    print('\n[요약] 샤프 기준'); print(summ.to_string(float_format=lambda x: f'{x:.3f}'))
    print('\n[비교] 맨-휘트니 U(6년 vs 2025년)'); print(tests.to_string(float_format=lambda x: f'{x:.4f}'))
    print('\n[선택 규칙] 워밍업 검증 샤프 최고 시드 → 테스트'); print(sel.to_string(float_format=lambda x: f'{x:.4f}'))
    t = tests[(tests.start == 'warm') & (tests.split == 'test')].iloc[0]
    verdict = ('두 학습 기간의 테스트 샤프 분포가 다르다(p<0.05), 6년 쪽 중앙값이 ' + ('높다' if t.median_6y_minus_2025 > 0 else '낮다')
               if t.p < 0.05 else '16시드 범위에서 두 학습 기간의 차이를 가르지 못했다(p≥0.05)')
    print(f'\n[사전 판정] 1차(워밍업·테스트 샤프): p={t.p:.4f} → {verdict}')


if __name__ == '__main__':
    main()
