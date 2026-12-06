# -*- coding: utf-8 -*-
"""Rank 364 (WaveCorr, ORL 2023) executed reproduction: verdict (notes/rank364_repro_prereg.md, frozen before the run).

    python3 replication/rank364/judge.py selftest
    python3 replication/rank364/judge.py judge <dir with log_can.txt, log_us.txt, log_covid.txt> <out.json>   # once

Each log is the stdout of `python wavecorr_run.py --dataset_name X` (10 experiments, 3000 epochs each).
Per experiment we take the metrics block printed after 'epoch:2999': first 'SR' line = WaveCorr, second = EW.
"""
import json
import os
import re
import sys

REPORTED = {'can': (1.73, 0.31), 'us': (1.17, 1.18), 'covid': (2.16, 0.93)}   # (WaveCorr SR, EW SR), Table 2
C1_APPLIES = {'can': True, 'us': False, 'covid': True}
N_EXP, LAST_EPOCH = 10, 2999
DATA_TOL = 0.02
REPRO_TOL, PART_TOL = 0.10, 0.25
SR_RE = re.compile(r'^SR\s*:\s*([-+]?\d*\.?\d+(?:[eE][-+]?\d+)?|nan|inf|-inf)\s*$')


def parse(log):
    """Return list of (wavecorr_sr, ew_sr) for experiments that reached the last epoch."""
    out = []
    for chunk in log.split('Training is over')[:-1]:
        lines = chunk.splitlines()
        idx = [i for i, ln in enumerate(lines) if ln.strip() == 'epoch:%d' % LAST_EPOCH]
        if not idx:
            continue
        srs = [SR_RE.match(ln.strip()) for ln in lines[idx[-1]:]]
        srs = [float(m.group(1)) for m in srs if m]
        if len(srs) >= 2:
            out.append((srs[0], srs[1]))
    return out


def judge_one(name, log):
    rep, rep_ew = REPORTED[name]
    res = dict(reported=rep, reported_ew=rep_ew)
    if log is None:
        res.update(cls='U', reason='no log')
        return res
    exps = parse(log)
    res['n_complete'] = len(exps)
    if len(exps) != N_EXP or any(x != x for e in exps for x in e):     # NaN check
        res.update(cls='U', reason='incomplete: %d of %d experiments with final metrics' % (len(exps), N_EXP))
        return res
    mean = sum(e[0] for e in exps) / N_EXP
    ew = exps[0][1]
    res.update(sr_by_exp=[e[0] for e in exps], mean_sr=round(mean, 4), ew_sr=ew,
               ew_constant=all(abs(e[1] - ew) < 1e-9 for e in exps))
    d = mean - rep
    res['cls'] = 'reproduced' if abs(d) <= REPRO_TOL else ('partial' if abs(d) <= PART_TOL else 'not_reproduced')
    res['diff'] = round(d, 4)
    da = ew - rep_ew
    res['anchor'] = dict(diff=round(da, 4), cls='data_match' if abs(da) <= DATA_TOL else 'data_mismatch')
    res['C1_ours'] = (mean > ew) if C1_APPLIES[name] else 'not_applicable'
    return res


def judge(logs):
    per = {k: judge_one(k, logs.get(k)) for k in ('can', 'us', 'covid')}
    cls = [v['cls'] for v in per.values()]
    c1 = [v['C1_ours'] for k, v in per.items() if C1_APPLIES[k] and 'C1_ours' in v]
    if 'U' in cls:
        overall = 'U'
    elif all(c == 'reproduced' for c in cls) and all(c is True for c in c1):
        overall = 'R'
    elif all(c == 'not_reproduced' for c in cls):
        overall = 'N'
    else:
        overall = 'P'
    return dict(per_dataset=per, overall=overall)


def _exp(sr, ew, last=LAST_EPOCH):
    blk = 'SR              :%s\nSR              :%s\n' % (sr, ew)
    return ('epoch:1000\nAnnual return   :0.1\n' + blk + 'epoch:%d\n---------test APV      : 1.5\n' % last +
            'Annual return   :0.2\nAnnual return EW:0.05\n' + blk + 'MDD             :-0.1\n'
            '------------------------------------\nTraining is over\n------------------------------------\n')


def selftest():
    logs = {'can': _exp(1.70, 0.31) * 10, 'us': _exp(1.20, 1.18) * 10, 'covid': _exp(2.10, 0.93) * 10}
    j = judge(logs); assert j['overall'] == 'R', j
    assert j['per_dataset']['us']['C1_ours'] == 'not_applicable' and j['per_dataset']['can']['anchor']['cls'] == 'data_match'
    logs2 = dict(logs, us=_exp(0.9, 1.18) * 10); j = judge(logs2); assert j['overall'] == 'P', j
    logs3 = {'can': _exp(0.5, 0.31) * 10, 'us': _exp(0.3, 1.18) * 10, 'covid': _exp(0.2, 0.93) * 10}
    assert judge(logs3)['overall'] == 'N'
    logs4 = dict(logs, covid=_exp(2.1, 0.93) * 9 + _exp(2.1, 0.93, last=1999)); j = judge(logs4)
    assert j['overall'] == 'U' and j['per_dataset']['covid']['n_complete'] == 9, j
    logs5 = dict(logs, can=_exp(1.73, 1.80) * 10); j = judge(logs5)       # reproduced number, C1 fails on Can
    assert j['overall'] == 'P' and j['per_dataset']['can']['C1_ours'] is False, j
    logs6 = dict(logs, us=None); assert judge(logs6)['overall'] == 'U'
    logs7 = dict(logs, can=_exp('nan', 0.31) * 10); assert judge(logs7)['overall'] == 'U'
    # the early-return path (zero turnover) prints no final block and no 'Training is over'
    logs8 = dict(logs, can=_exp(1.7, 0.31) * 9 + 'epoch:12\n---------test turnover : 0.0\n'); assert judge(logs8)['overall'] == 'U'
    print('selftest ok')


def main():
    if sys.argv[1] == 'selftest':
        selftest()
        return
    d, out = sys.argv[2], sys.argv[3]
    if os.path.exists(out):
        sys.exit('refusing to overwrite an existing verdict: %s' % out)
    logs = {}
    for k in ('can', 'us', 'covid'):
        p = os.path.join(d, 'log_%s.txt' % k)
        logs[k] = open(p, encoding='utf-8', errors='replace').read() if os.path.exists(p) else None
    res = judge(logs)
    json.dump(res, open(out, 'w'), indent=2)
    print(json.dumps(res, indent=2))


if __name__ == '__main__':
    main()
