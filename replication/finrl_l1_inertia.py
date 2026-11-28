"""FinRL EIIE/EI3 between-asset inertia (L1 alpha), O1 vs G1 (pre-registered: notes/finrl_l1_inertia_prereg.md, d9cf5ed).

Reuses replication/finrl_costgrad.py (base) and replication/finrl_costgrad_ext.py (extension), both unmodified.
Training and the existing measurements (alpha_eff on exposure, turnover, test years) are produced by calling
ext.run_setting itself, unchanged, for the extension's O1 / G1 conditions (BR10, fee 0.01, 40 episodes, lr 0.01).

How the model is kept for the new measurement (no change to the base scripts):
  ext.run_setting deletes the trained policy with `final.unlink()` after writing its JSON. This script patches
  pathlib.Path.unlink in-process: when (and only when) the path being unlinked is the current run's final model
  file, the new L1 measurement is run on that file first, its result is written to OUT/l1_part/<tag>.json, and then
  the original unlink proceeds. Everything ext.run_setting computes before that point is untouched, so the existing
  measurements come out exactly as in the extension code path. (Checkpoint unlinks are not intercepted.)
  Run tags are prefixed 'l1_' so that model files in WORK/models cannot collide with other experiments; the tag
  is only a file name (it does not enter seeding or training).

Data: WORK/data/raw_BR10.csv, read only (refuses to start if missing; md5 must equal LONG_MD5; md5 + mtime are
checked before and after loading). Only BR10 is loaded.

Gate (prereg): each re-trained run's alpha_eff and turnover must equal the extension's value for the same setting
(replication/finrl_costgrad_ext/<cond>_<arch>_BR10_s<seed>.json) within relative 1e-6. A mismatch is recorded
(per-run JSON and judge.json) and the run continues; the result note must state it first.

New measurement (prereg, fixed). Risk assets = the n stocks (cash excluded). At the same 20 training-span points as
the base alpha_eff (np.linspace(TW-1+W, len(train dates)-H-2, 20)), for the point with ordinal i = 0..19, two
60-step runs with no learning (cg.run, online off, same span and fee as the base alpha_eff):
  concentrated start: 100% in stock (i mod n) (cash 0);  equal-weight start: 1/n in each stock (cash 0).
Step k = 1..K (K = min(len, H)):
  num_k(i) = sum_j |a^conc_k,j - a^ew_k,j| over stocks, a_k = the action (portfolio weights) of step k
             (env._actions_memory[k]);
  den_k(i) = sum_j |d^conc_k,j - d^ew_k,j| over stocks, d_k = the start portfolio drifted without trading through the
             price variations of steps 1..k-1, i.e. the holdings that a no-trade policy has when action k is taken
             (d_1 = the start itself). This mirrors the base turnover definition |a_t - f_{t-1}|.
  gap_k = mean_i num_k(i) / mean_i den_k(i)  (ratio of the 20-point means), truncated to the shortest point length.
  alpha_L1 = cg.alpha_from_gap(gap) (same formula as the base alpha_eff). If sum_k gap_k <= 1e-12 the run is
  'degenerate': alpha_L1 is null and the run is not valid (never counted as alpha = 1).
  Price variations are recorded by a StartEnv subclass that only appends env._price_variation after each
  non-terminal step (installed only during the new measurement). The concentrated start is added to cg.w0 as kind
  'conc<j>'; 'cash' and 'ew' are passed to the original cg.w0 unchanged.
Exposure is reported alongside: test mean exposure (extension definition) and the mean stock weight sum of the
actions in the L1 runs.

Judge (prereg, fixed):
  H-A1: among the valid G1 models (of 6), #alpha_L1 < 0.5: >=4 '복원판은 자산 사이 관성을 학습했다',
        <=1 '학습하지 않았다', else '엇갈렸다'. O1 described with the same rule.
  H-A2: #pairs (both valid) with alpha_L1(G1) < alpha_L1(O1) - 0.05: >=5 '복원이 자산 사이 관성을 키운다',
        <=1 '키우지 않았다', else '엇갈렸다'; the number of valid pairs is reported, thresholds are not rescaled.

Commands (repo root, PYTHONPATH=.t3env/pylib python3 replication/finrl_l1_inertia.py ...):
  run --worker i --nworkers N [--threads 1] | status | judge
Outputs: replication/finrl_l1_inertia/ (<tag>.json, base_eval/, l1_part/, judge.json, pairs.csv).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import finrl_costgrad as cg  # noqa: E402
import finrl_costgrad_ext as ext  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import torch  # noqa: E402

OUT = cg.REPO / 'replication' / 'finrl_l1_inertia'
BASE_EVAL, PART = OUT / 'base_eval', OUT / 'l1_part'
EXT_OUT = cg.REPO / 'replication' / 'finrl_costgrad_ext'
MARKET, FEE, EPISODES, LR = 'BR10', 0.01, 40, 0.01
LONG_MD5 = 'e595fc39b7f398104dbb212c5b0bfa3f'
RAW = cg.DATA_DIR / f'raw_{MARKET}.csv'
GATE_REL = 1e-6
DEGEN = 1e-12
CONDS = ['O1', 'G1']
CONFIGS = [(a, MARKET, s, c) for s in cg.SEEDS for a in cg.ARCH for c in CONDS]
ext_tag = cg.tag_of
tag_of = lambda a, m, s, c: 'l1_' + cg.tag_of(a, m, s, c)  # noqa: E731


def data_md5():
    return hashlib.md5(RAW.read_bytes()).hexdigest()


def load_br10():
    if not RAW.exists():
        raise SystemExit(f'missing {RAW}: refusing to download or rewrite')
    before = (RAW.stat().st_mtime_ns, data_md5())
    if before[1] != LONG_MD5:
        raise SystemExit(f'data md5 {before[1]} != {LONG_MD5}')
    saved = cg.MARKETS
    cg.MARKETS = {MARKET: saved[MARKET]}
    try:
        D = cg.load_data()
    finally:
        cg.MARKETS = saved
    if (RAW.stat().st_mtime_ns, data_md5()) != before:
        raise SystemExit('data cache changed during load')
    return D, before[1]


# ---------------------------------------------------------------- concentrated start + price-variation recorder
_orig_w0 = cg.w0


def _w0(kind, n):
    if isinstance(kind, str) and kind.startswith('conc'):
        v = np.zeros(n + 1, dtype=np.float32); v[1 + int(kind[4:])] = 1.0
        return v
    return _orig_w0(kind, n)


cg.w0 = _w0  # looked up as a module global by cg._pvm_reset and cg.StartEnv._reset_memory


class RecStartEnv(cg.StartEnv):
    """cg.StartEnv that additionally records the price variation applied at each non-terminal step."""

    def step(self, actions):
        n0 = len(self._actions_memory)
        out = super().step(actions)
        if len(self._actions_memory) > n0:
            if not hasattr(self, 'pv_rec'):
                self.pv_rec = []
            self.pv_rec.append(np.asarray(self._price_variation, dtype=np.float64).copy())
        return out


def drift_before(start, pvs, K):
    """d_k for k = 1..K: start drifted through pvs[0..k-2] (no trading)."""
    d = np.asarray(start, dtype=np.float64).copy(); out = []
    for k in range(K):
        out.append(d.copy())
        if k < len(pvs):
            d = d * pvs[k]; d = d / d.sum()
    return np.array(out)


def measure_l1(D, a, cond, final):
    n = D[MARKET]['N']
    cls, kw = cg.ARCH[a]; pol = cls(**kw, device=cg.device); pol.load_state_dict(torch.load(final))
    ev = ext.new_model(D, MARKET, a, cond)
    saved_env = cg.StartEnv
    cg.StartEnv = RecStartEnv  # make_env looks StartEnv up at call time
    try:
        trd = sorted(D[MARKET]['train']['date'].unique()); nums, dens, expo, pts = [], [], [], []
        for i, p in enumerate(np.linspace(cg.TW - 1 + cg.W, len(trd) - cg.H - 2, 20).astype(int)):
            on = cg.span(D, MARKET, trd[p], trd[p + cg.H], 0)
            j = i % n
            _, _, envc = cg.run(ev, pol, on, FEE, f'conc{j}', False)
            _, _, enve = cg.run(ev, pol, on, FEE, 'ew', False)
            Ac = np.asarray(envc._actions_memory[1:], dtype=np.float64)
            Ae = np.asarray(enve._actions_memory[1:], dtype=np.float64)
            K = min(len(Ac), len(Ae), cg.H)
            pv = envc.pv_rec
            assert all(np.array_equal(x, y) for x, y in zip(envc.pv_rec, enve.pv_rec))
            dc, de = drift_before(_w0(f'conc{j}', n), pv, K), drift_before(_w0('ew', n), pv, K)
            num = np.abs(Ac[:K, 1:] - Ae[:K, 1:]).sum(axis=1)
            den = np.abs(dc[:, 1:] - de[:, 1:]).sum(axis=1)
            nums.append(num); dens.append(den)
            expo.append(float(np.mean([Ac[:K, 1:].sum(axis=1).mean(), Ae[:K, 1:].sum(axis=1).mean()])))
            pts.append(dict(i=i, p=int(p), stock=j, K=int(K), num1=float(num[0]), den1=float(den[0]),
                            num_mean=float(num.mean()), den_mean=float(den.mean())))
    finally:
        cg.StartEnv = saved_env
    L = min(map(len, nums))
    nm = np.mean([q[:L] for q in nums], axis=0); dm = np.mean([q[:L] for q in dens], axis=0)
    gap = nm / dm
    S = float(np.clip(gap, 0, None).sum())
    degenerate = bool(S <= DEGEN)
    return dict(n_stocks=int(n), L=int(L), gap_sum=S, degenerate=degenerate,
                alpha_L1=None if degenerate else float(cg.alpha_from_gap(gap)),
                gap=[float(x) for x in gap], num_mean=[float(x) for x in nm], den_mean=[float(x) for x in dm],
                l1run_stock_exposure_mean=float(np.mean(expo)), points=pts)


# ---------------------------------------------------------------- unlink hook
_CUR = {}
_orig_unlink = pathlib.Path.unlink


def _unlink(self, *args, **kw):
    if _CUR.get('final') is not None and self == _CUR['final']:
        r = measure_l1(_CUR['D'], _CUR['a'], _CUR['cond'], self)
        PART.mkdir(parents=True, exist_ok=True)
        tmp = PART / f'{_CUR["tag"]}.json.tmp'; tmp.write_text(json.dumps(r, indent=1)); tmp.rename(PART / f'{_CUR["tag"]}.json')
        print(f'L1 {_CUR["tag"]}: alpha_L1={r["alpha_L1"]} gap_sum={r["gap_sum"]:.4g} degenerate={r["degenerate"]}',
              flush=True)
    return _orig_unlink(self, *args, **kw)


pathlib.Path.unlink = _unlink


def rel_diff(x, y):
    return abs(x - y) / abs(y) if y != 0 else abs(x - y)


def merge(a, s, c, tag, md5):
    b = json.loads((BASE_EVAL / f'{tag}.json').read_text())
    l1 = json.loads((PART / f'{tag}.json').read_text())
    e = json.loads((EXT_OUT / f'{ext_tag(a, MARKET, s, c)}.json').read_text())
    g = dict(alpha_eff_new=b['alpha_eff'], alpha_eff_ext=e['alpha_eff'], alpha_eff_rel=rel_diff(b['alpha_eff'], e['alpha_eff']),
             turnover_new=b['turnover'], turnover_ext=e['turnover'], turnover_rel=rel_diff(b['turnover'], e['turnover']),
             exposure_new=b['mean_exposure'], exposure_ext=e['mean_exposure'])
    g['pass'] = bool(g['alpha_eff_rel'] <= GATE_REL and g['turnover_rel'] <= GATE_REL)
    r = dict(tag=tag, cond=c, arch=a, market=MARKET, seed=s, fee=FEE, episodes=EPISODES, lr=LR, data_md5=md5,
             alpha_eff=b['alpha_eff'], turnover=b['turnover'], mean_exposure=b['mean_exposure'], gate=g, l1=l1,
             base_eval=b)
    tmp = OUT / f'{tag}.json.tmp'; tmp.write_text(json.dumps(r, indent=1)); tmp.rename(OUT / f'{tag}.json')
    print(f'DONE {tag}: gate={"PASS" if g["pass"] else "MISMATCH"} (alpha rel {g["alpha_eff_rel"]:.2e}, '
          f'turnover rel {g["turnover_rel"]:.2e}) alpha_L1={l1["alpha_L1"]}', flush=True)


def cmd_run(args):
    torch.set_num_threads(args.threads)
    assert cg.EPISODES == EPISODES and cg.LR == LR and ext.FEE_OF['O1'] == FEE and ext.FEE_OF['G1'] == FEE
    ext.OUT = BASE_EVAL  # ext.run_setting writes its JSON to its module-level OUT
    cg.ENV_CWD[0] = str(cg.WORK / 'envout' / f'l1_w{args.worker}')
    D, md5 = load_br10()
    for i, (a, m, s, c) in enumerate(CONFIGS):
        if i % args.nworkers != args.worker:
            continue
        tag = tag_of(a, m, s, c)
        if (OUT / f'{tag}.json').exists():
            continue
        final = cg.MDIR / f'{tag}.pt'
        if not ((BASE_EVAL / f'{tag}.json').exists() and (PART / f'{tag}.json').exists() and not final.exists()):
            _CUR.update(final=final, D=D, a=a, cond=c, tag=tag)
            ext.run_setting(D, a, m, s, c, tag, 0.0)  # resumes from WORK/models/<tag>_ckpt.pt if present
            _CUR['final'] = None
        merge(a, s, c, tag, md5)
    print('worker finished', flush=True)


def cmd_status(args):
    done = [tag_of(*c) for c in CONFIGS if (OUT / f'{tag_of(*c)}.json').exists()]
    print(f'{len(done)}/{len(CONFIGS)} finished'); print('\n'.join(done))


# ---------------------------------------------------------------- judge
def cmd_judge(args):
    R = {}
    for c in CONFIGS:
        p = OUT / f'{tag_of(*c)}.json'
        if not p.exists():
            raise SystemExit(f'not finished: {p.name} (judge needs all {len(CONFIGS)} runs)')
        R[c] = json.loads(p.read_text())
        assert R[c]['data_md5'] == LONG_MD5 and R[c]['fee'] == FEE and R[c]['episodes'] == EPISODES
    rows = []
    for a in cg.ARCH:
        for s in cg.SEEDS:
            o, g = R[(a, MARKET, s, 'O1')], R[(a, MARKET, s, 'G1')]
            row = dict(arch=a, seed=s)
            for c, r in (('O1', o), ('G1', g)):
                row.update({f'alpha_L1_{c}': r['l1']['alpha_L1'], f'degenerate_{c}': r['l1']['degenerate'],
                            f'gap_sum_{c}': r['l1']['gap_sum'], f'alpha_eff_{c}': r['alpha_eff'],
                            f'turnover_{c}': r['turnover'], f'test_exposure_{c}': r['mean_exposure'],
                            f'l1run_stock_exposure_{c}': r['l1']['l1run_stock_exposure_mean'],
                            f'gate_pass_{c}': r['gate']['pass'], f'gate_alpha_rel_{c}': r['gate']['alpha_eff_rel'],
                            f'gate_turnover_rel_{c}': r['gate']['turnover_rel']})
            valid = not (o['l1']['degenerate'] or g['l1']['degenerate'])
            row['pair_valid'] = valid
            row['ha2'] = bool(valid and g['l1']['alpha_L1'] < o['l1']['alpha_L1'] - 0.05)
            rows.append(row)
    P = pd.DataFrame(rows)

    def level(c):
        v = P[~P[f'degenerate_{c}']]
        k = int((v[f'alpha_L1_{c}'] < 0.5).sum())
        verdict = '복원판은 자산 사이 관성을 학습했다' if k >= 4 else ('학습하지 않았다' if k <= 1 else '엇갈렸다')
        if c == 'O1':
            verdict = verdict.replace('복원판은', '원본은')
        return dict(count_alpha_L1_lt_0_5=k, n_valid=int(len(v)), of=len(P), verdict=verdict,
                    alpha_L1=[None if x is None or (isinstance(x, float) and math.isnan(x)) else float(x)
                              for x in P[f'alpha_L1_{c}']],
                    alpha_L1_median_valid=float(v[f'alpha_L1_{c}'].median()) if len(v) else None)
    k2 = int(P['ha2'].sum()); nv = int(P['pair_valid'].sum())
    gate_all = bool(P['gate_pass_O1'].all() and P['gate_pass_G1'].all())
    res = {'gate': dict(rule='alpha_eff and turnover equal to extension within relative 1e-6', all_pass=gate_all,
                        mismatches=[f'{c}_{r.arch}_s{r.seed}' for r in P.itertuples() for c in CONDS
                                    if not getattr(r, f'gate_pass_{c}')],
                        max_alpha_rel=float(max(P['gate_alpha_rel_O1'].max(), P['gate_alpha_rel_G1'].max())),
                        max_turnover_rel=float(max(P['gate_turnover_rel_O1'].max(), P['gate_turnover_rel_G1'].max()))),
           'H-A1': level('G1'), 'H-A1_O1_descriptive': level('O1'),
           'H-A2': dict(count=k2, n_valid_pairs=nv, of=len(P),
                        verdict='복원이 자산 사이 관성을 키운다' if k2 >= 5 else ('키우지 않았다' if k2 <= 1 else '엇갈렸다'),
                        note='thresholds >=5 / <=1 of 6 are not rescaled to the valid pairs'),
           'exposure': {c: dict(test_exposure=[float(x) for x in P[f'test_exposure_{c}']],
                                l1run_stock_exposure=[float(x) for x in P[f'l1run_stock_exposure_{c}']])
                        for c in CONDS}}
    P.to_csv(OUT / 'pairs.csv', index=False)
    (OUT / 'judge.json').write_text(json.dumps(res, indent=1, ensure_ascii=False))
    cols = ['arch', 'seed', 'alpha_L1_O1', 'alpha_L1_G1', 'ha2', 'degenerate_O1', 'degenerate_G1', 'alpha_eff_O1',
            'alpha_eff_G1', 'test_exposure_O1', 'test_exposure_G1', 'l1run_stock_exposure_O1', 'l1run_stock_exposure_G1',
            'gate_pass_O1', 'gate_pass_G1']
    print(P[cols].round(4).to_string())
    print(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['run', 'status', 'judge'])
    ap.add_argument('--worker', type=int, default=0)
    ap.add_argument('--nworkers', type=int, default=1)
    ap.add_argument('--threads', type=int, default=1)
    args = ap.parse_args()
    {'run': cmd_run, 'status': cmd_status, 'judge': cmd_judge}[args.cmd](args)
