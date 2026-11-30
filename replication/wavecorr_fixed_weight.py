# -*- coding: utf-8 -*-
"""WaveCorr fixed-weight decomposition (notes/wavecorr_fixed_weight_prereg.md). Exploratory.

Runs on the server under the F7x WaveCorr environment (p37 python, repo @20ff832), cwd = repo/src:
    cd ~/f4work/wavecorr/repo/src && ~/f4work/wavecorr/p37/bin/python ~/ToBeRich/replication/wavecorr_fixed_weight.py OUT_JSON
    python3 wavecorr_fixed_weight.py --selftest        (synthetic data only; no real files read)

Accounting uses the repository's own functions (agent_manager.calculateMu, the equally_weighted formula with 1/N
replaced by a constant vector). Python 3.7 compatible.
"""
import json
import math
import os
import sys
import types

import numpy as np

SEEDS = [1112, 1113, 1114, 1115, 1116]
TRAIN_LEN = 2766
LOOKBACK = 32
FEE = 0.0005
N_STOCKS = 50
DELTA_FLOOR = 0.01          # prereg 4: seeds with g_pol - g_EW <= 0.01 are not decomposed
S_HI, S_LO = 0.8, 0.2
G1_TOL = 1e-8


# ---------------------------------------------------------------- accounting
def drift(w, r):
    x = w * r
    return x / x.sum(axis=-1, keepdims=True)


def apv_constant(wbar, rates, calc_mu):
    """Code's equally_weighted formula with 1/N replaced by wbar: reward_t = (wbar.r_t) * mu(drift(wbar, r_t), wbar)."""
    A = np.tile(np.asarray(wbar, float)[None, :], (rates.shape[0], 1))
    wp = drift(A[None], rates[None])
    mu = calc_mu(wp, A[None])[0]
    reward = np.sum(A * rates, axis=1) * mu
    return np.cumprod(reward)


def apv_policy(w_all, rates_all, start, calc_mu):
    """Policy formula (trainOnMinibatch_PG): reward_j = (w_j.r_j) * mu(drift(w_{j-1}, r_{j-1}), w_j), j >= start."""
    w = w_all[start:]
    wp = drift(w_all[start - 1:-1], rates_all[start - 1:-1])
    mu = calc_mu(wp[None], w[None])[0]
    reward = np.sum(w * rates_all[start:], axis=1) * mu
    return np.cumprod(reward)


def metrics(v):
    """Same as funnel_f7x_wavecorr_judge.metrics, plus annual log growth g."""
    v = [float(x) for x in v]
    n = len(v)
    ar = v[-1] ** (252.0 / n) - 1
    lr = [math.log(v[i + 1]) - math.log(v[i]) for i in range(n - 1)]
    m = sum(lr) / len(lr)
    vol = math.sqrt(sum((x - m) ** 2 for x in lr) / len(lr)) * math.sqrt(252)
    peak, mdd = v[0], 0.0
    for i in range(1, n):
        peak = max(peak, v[i - 1])
        mdd = min(mdd, v[i] / peak - 1)
    return {'g': math.log(v[-1]) * 252.0 / n, 'AR': ar, 'vol': vol, 'SR': ar / vol, 'MDD': mdd, 'n': n}


def classify(s):
    if s is None:
        return None
    if s >= S_HI:
        return 'mostly_reproduced_by_fixed_weight'
    if s <= S_LO:
        return 'not_reproduced_by_fixed_weight'
    return 'partial'


def share(g_x, g_ew, g_pol):
    d = g_pol - g_ew
    if d <= DELTA_FLOOR:
        return None
    return (g_x - g_ew) / d


def target_class(per_seed):
    cls = [p['class'] for p in per_seed.values() if p.get('classifiable')]
    if len(cls) < 4:
        return 'undetermined', cls
    for c in set(cls):
        if cls.count(c) >= 4:
            return c, cls
    return 'mixed', cls


def logret(v):
    v = np.asarray(v, float)
    return np.diff(np.log(np.concatenate([[1.0], v])))


def turnover(w, rates, calc_mu):
    """Repository compute_portfolio_turnover."""
    w_prime = (rates * w) / np.sum(rates * w, 1, keepdims=True)
    mu = calc_mu(np.expand_dims(w_prime, 0), np.expand_dims(w, 0))
    return float(np.sum(np.linalg.norm(np.subtract(w_prime[0:-1, :], w[1:, :] * np.expand_dims(mu[0, 1:], 1)),
                                       ord=1, axis=1)) / (2 * (len(w[1:, :]) - 1)))


# ---------------------------------------------------------------- analysis of one seed
def s_block(g_pol, g_ew, g_x):
    sv = share(g_x, g_ew, g_pol)
    return {'s': sv, 'class': classify(sv)}


def renorm_drop(w, cols):
    w = np.array(w, float).copy()
    w[cols] = 0.0
    return w / w.sum()


def lo_decomp(w, rates):
    """Lo (2008), pre-fee, ddof 0: mean_t sum_i w_it x_it = sum_i mean(w_i) mean(x_i) + sum_i cov(w_i, x_i), x = r - 1."""
    x = rates - 1.0
    static = float(np.sum(w.mean(0) * x.mean(0)))
    dynamic = float(np.sum(((w - w.mean(0)) * (x - x.mean(0))).mean(0)))
    total = float(np.mean(np.sum(w * x, 1)))
    return {'total': total, 'static': static, 'dynamic': dynamic, 'identity_err': total - static - dynamic}


def analyse_seed(apv_rows, wm_rows, pvm, rates_all, calc_mu, bad_cols):
    n_test = rates_all.shape[0] - TRAIN_LEN
    pol_saved = np.array([float(r[1]) for r in apv_rows])
    ew_saved = np.array([float(r[2]) for r in apv_rows])
    w_test = np.array([[float(x) for x in r[1:]] for r in wm_rows])
    assert pol_saved.shape[0] == n_test and w_test.shape == (n_test, N_STOCKS), (pol_saved.shape, w_test.shape)
    assert pvm.shape == (rates_all.shape[0], N_STOCKS)
    out = {'pvm_test_equals_weightsMatrix_maxabs': float(np.max(np.abs(pvm[TRAIN_LEN:] - w_test)))}
    rates = rates_all[TRAIN_LEN:]

    # G1 (required)
    ew = apv_constant(np.full(N_STOCKS, 1.0 / N_STOCKS), rates, calc_mu)
    out['G1_max_rel_diff'] = float(np.max(np.abs(ew / ew_saved - 1)))
    out['G1_pass'] = out['G1_max_rel_diff'] <= G1_TOL

    # G2 (descriptive only)
    pol_re = apv_policy(pvm, rates_all, TRAIN_LEN, calc_mu)
    out['G2_final_rel_diff'] = float(abs(pol_re[-1] / pol_saved[-1] - 1))
    out['G2_max_daily_rel_diff'] = float(np.max(np.abs(pol_re / pol_saved - 1)))

    tr = pvm[LOOKBACK:TRAIN_LEN]
    out['train_rows'] = int(tr.shape[0])
    out['train_rows_equal_to_init'] = int(np.sum(np.all(np.abs(tr - 1.0 / N_STOCKS) < 1e-12, axis=1)))
    wbar_train, wbar_test = tr.mean(0), w_test.mean(0)

    m_pol, m_ew, m_re = metrics(pol_saved), metrics(ew_saved), metrics(pol_re)
    crp_train = apv_constant(wbar_train, rates, calc_mu)
    crp_test = apv_constant(wbar_test, rates, calc_mu)
    m_tr, m_te = metrics(crp_train), metrics(crp_test)
    out['metrics'] = {'policy_saved': m_pol, 'EW_saved': m_ew, 'policy_recomputed': m_re,
                      'CRP_train': m_tr, 'CRP_test': m_te}
    out['Delta_g'] = m_pol['g'] - m_ew['g']
    out['decomposable'] = out['Delta_g'] > DELTA_FLOOR
    out['classifiable'] = bool(out['decomposable'] and out['G1_pass'])

    # primary: CRP-train
    out['CRP_train'] = s_block(m_pol['g'], m_ew['g'], m_tr['g'])
    out['class'] = out['CRP_train']['class'] if out['classifiable'] else None
    # split half
    h = n_test // 2
    wbar_first = w_test[:h].mean(0)
    crp_half = apv_constant(wbar_first, rates[h:2 * h], calc_mu)
    pol_half = pol_saved[h:2 * h] / pol_saved[h - 1]
    ew_half = ew_saved[h:2 * h] / ew_saved[h - 1]
    mh = {'policy': metrics(pol_half), 'EW': metrics(ew_half), 'CRP_firsthalf': metrics(crp_half)}
    out['split_half'] = dict(s_block(mh['policy']['g'], mh['EW']['g'], mh['CRP_firsthalf']['g']), rows=h, metrics=mh)
    # descriptive
    out['CRP_test'] = s_block(m_pol['g'], m_ew['g'], m_te['g'])
    out['on_recomputed_policy'] = {'CRP_train': s_block(m_re['g'], m_ew['g'], m_tr['g']),
                                   'CRP_test': s_block(m_re['g'], m_ew['g'], m_te['g'])}
    d_sr = m_pol['SR'] - m_ew['SR']
    out['SR_share'] = {'CRP_train': (m_tr['SR'] - m_ew['SR']) / d_sr if d_sr > 0 else None,
                       'CRP_test': (m_te['SR'] - m_ew['SR']) / d_sr if d_sr > 0 else None}
    out['drop_MRU_SJRB'] = {
        'CRP_train': s_block(m_pol['g'], m_ew['g'], metrics(apv_constant(renorm_drop(wbar_train, bad_cols), rates, calc_mu))['g']),
        'CRP_test': s_block(m_pol['g'], m_ew['g'], metrics(apv_constant(renorm_drop(wbar_test, bad_cols), rates, calc_mu))['g']),
        'mean_weight_test': [float(wbar_test[c]) for c in bad_cols],
        'mean_weight_train': [float(wbar_train[c]) for c in bad_cols]}
    act = 0.5 * np.abs(w_test - 1.0 / N_STOCKS).sum(1)
    dev = 0.5 * np.abs(w_test - wbar_test).sum(1)
    top = np.argsort(-wbar_test)
    lp, le, lf = logret(pol_saved), logret(ew_saved), logret(crp_test)
    out['describe'] = {
        'active_share_mean': float(act.mean()),
        'self_mean_deviation_mean': float(dev.mean()),
        'max_mean_weight': float(wbar_test[top[0]]), 'max_mean_weight_col': int(top[0]),
        'top5_mean_weight_sum': float(wbar_test[top[:5]].sum()), 'top5_cols': [int(i) for i in top[:5]],
        'turnover_policy': turnover(w_test, rates, calc_mu),
        'corr_policy_EW_daily_logret': float(np.corrcoef(lp, le)[0, 1]),
        'corr_policy_CRPtest_daily_logret': float(np.corrcoef(lp, lf)[0, 1]),
        'L1_wbar_test_vs_train': float(np.abs(wbar_test - wbar_train).sum()),
        'lo2008_policy': lo_decomp(w_test, rates),
        'lo2008_EW': lo_decomp(np.full_like(w_test, 1.0 / N_STOCKS), rates),
    }
    out['wbar_test'] = [float(x) for x in wbar_test]
    out['wbar_train'] = [float(x) for x in wbar_train]
    return out


# ---------------------------------------------------------------- real run
def real(out_json):
    import csv
    sys.path.insert(0, os.getcwd())
    from wavecorr_agent import agent_manager
    from wavecorr_input import loadInput
    from wavecorr_enum import normalization_mode

    fee_obj = types.SimpleNamespace(tradeFee=FEE)
    calc_mu = lambda wp, w: agent_manager.calculateMu(fee_obj, wp, w)

    files = os.listdir('data/can/')
    lj = json.load(open(os.path.expanduser('~/ToBeRich/data/funnel/wavecorr_f7x/loaded_stocks.json')))
    assert files[:50] == lj['listdir_order_first50'], 'listdir order differs from the F7x run'
    data = loadInput('can', normalization_mode.capped_norm, N_STOCKS)
    rates_all = np.asarray(data.y, float)
    assert rates_all.shape == (4220, N_STOCKS), rates_all.shape

    names = [f.split('.')[0] for f in files[:50]]
    bad_cols = [i for i, nm in enumerate(names) if nm.upper().startswith('MRU') or nm.upper().startswith('SJR')]
    assert len(bad_cols) == 2, names
    res = {'prereg': 'notes/wavecorr_fixed_weight_prereg.md', 'stocks_first50': files[:50], 'bad_cols': bad_cols,
           'per_seed': {}}
    for s in SEEDS:
        d = 'results/can_waveCorr_50stocks_seed%d_permutation1' % s
        apv = [r for r in csv.reader(open(d + '/APV_.csv')) if r]
        wm = [r for r in csv.reader(open(d + '/weightsMatrix_.csv')) if r]
        pvm = np.loadtxt(d + '/pvm.csv', delimiter=',')
        res['per_seed'][str(s)] = analyse_seed(apv, wm, pvm, rates_all, calc_mu, bad_cols)
    res['G1_all_pass'] = all(p['G1_pass'] for p in res['per_seed'].values())
    res['target_class_CRP_train(primary)'], res['classes'] = target_class(res['per_seed'])
    for key in ('split_half', 'CRP_test'):
        sub = {k: {'classifiable': p['classifiable'], 'class': p[key]['class']} for k, p in res['per_seed'].items()}
        res['target_class_' + key] = target_class(sub)[0]
    devs = sorted(p['describe']['self_mean_deviation_mean'] for p in res['per_seed'].values())
    md = devs[len(devs) // 2]
    res['self_mean_deviation_median'] = md
    res['behaviour_label'] = 'effectively_fixed' if md < 0.05 else ('moves_a_lot' if md > 0.15 else 'value_only')
    for p in res['per_seed'].values():
        p['describe']['max_mean_weight_stock'] = names[p['describe']['max_mean_weight_col']]
        p['describe']['top5_stocks'] = [names[i] for i in p['describe']['top5_cols']]
    ws = [np.array(p['wbar_test']) for p in res['per_seed'].values()]
    res['pairwise_L1_wbar_test'] = [float(np.abs(ws[i] - ws[j]).sum()) for i in range(len(ws)) for j in range(i + 1, len(ws))]
    wt = [np.array(p['wbar_train']) for p in res['per_seed'].values()]
    res['pairwise_L1_wbar_train'] = [float(np.abs(wt[i] - wt[j]).sum()) for i in range(len(wt)) for j in range(i + 1, len(wt))]
    json.dump(res, open(out_json, 'w'), indent=1)
    print('written', out_json)


# ---------------------------------------------------------------- selftest
def selftest():
    def calc_mu_ref(wPrime, w, fee=FEE):        # copy of the repository's calculateMu, for synthetic data only
        mu_1 = np.zeros(shape=[w.shape[0], w.shape[1], 1])
        mu_2 = np.ones(shape=[w.shape[0], w.shape[1], 1])
        while np.max(mu_2 - mu_1) > 1e-10:
            mu = (mu_1 + mu_2) / 2
            f = 1 - (fee * np.sum(np.maximum(wPrime - mu * w, 0), axis=2)) - fee * np.sum(np.maximum(mu * w - wPrime, 0), axis=2)
            f = mu - np.expand_dims(f, axis=2)
            mu_1 = np.multiply((f > 0), mu_1) + np.multiply((f <= 0), mu)
            mu_2 = np.multiply(mu_2, (f <= 0)) + np.multiply((f > 0), mu)
        return np.squeeze(mu, axis=2)

    rng = np.random.RandomState(0)
    T, N = 400, N_STOCKS
    rates = np.exp(rng.normal(0.0003, 0.01, size=(T, N)))
    # constant weights: policy formula vs constant formula differ only by drift alignment
    w = rng.dirichlet(np.ones(N))
    W = np.tile(w, (T, 1))
    a = apv_constant(w, rates[100:], calc_mu_ref)
    b = apv_policy(W, rates, 100, calc_mu_ref)
    align = float(abs(a[-1] / b[-1] - 1))
    # EW formula equals the code's equally_weighted written out
    A = np.full((T - 100, N), 1.0 / N)
    wp = drift(A[None], rates[100:][None])
    ref = np.cumprod(np.sum(A * rates[100:], 1) * calc_mu_ref(wp, A[None])[0])
    g1 = float(np.max(np.abs(apv_constant(np.full(N, 1.0 / N), rates[100:], calc_mu_ref) / ref - 1)))
    # share / classification
    assert share(0.10, 0.0, 0.005) is None
    assert classify(share(0.09, 0.0, 0.10)) == 'mostly_reproduced_by_fixed_weight'
    assert classify(share(0.15, 0.0, 0.10)) == 'mostly_reproduced_by_fixed_weight'
    assert classify(share(0.01, 0.0, 0.10)) == 'not_reproduced_by_fixed_weight'
    assert classify(share(0.05, 0.0, 0.10)) == 'partial'
    tc = target_class({str(i): {'classifiable': True, 'class': c} for i, c in enumerate(['partial'] + ['mostly_reproduced_by_fixed_weight'] * 4)})
    ld = lo_decomp(rng.dirichlet(np.ones(N), size=T), rates)
    assert abs(ld['identity_err']) < 1e-12
    assert tc[0] == 'mostly_reproduced_by_fixed_weight'
    assert target_class({'1': {'classifiable': True, 'class': 'partial'}})[0] == 'undetermined'
    assert g1 < 1e-12
    print(json.dumps({'selftest': 'ok', 'G1_formula_diff': g1, 'constant_w_policy_vs_constant_formula_final_rel_diff': align}))


if __name__ == '__main__':
    if '--selftest' in sys.argv:
        selftest()
    else:
        real(sys.argv[1])
