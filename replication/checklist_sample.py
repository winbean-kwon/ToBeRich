# -*- coding: utf-8 -*-
"""New-sample checklist application: sampling frame and screening order (notes/checklist_newsample_prereg.md).

Offline: uses only the stored Semantic Scholar search (notes/lit/s_q/s2_raw.json); no network, no results.
    python3 replication/checklist_sample.py order      # -> notes/lit/checklist_sample/order.csv (once)
    python3 replication/checklist_sample.py agree      # after both raters: agreement table (descriptive)
The frame is the pool of notes/population_coverage_prereg.md (P minus the S56 overlap minus S-Q, 435 papers),
rebuilt with the same functions. The twelve papers judged in Chapters 6-7 belong to S56 and are already excluded.
"""
import csv
import json
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'replication'))
import population_coverage as pc  # noqa: E402  (frozen, not modified)

OUT = os.path.join(ROOT, 'notes', 'lit', 'checklist_sample')
ORDER_SEED = 20261208
ITEMS = ['A1', 'A2', 'A3', 'A4', 'A5', 'B1', 'B2', 'B3', 'B4', 'B5', 'C1', 'C2', 'C3']
CODES = {'Y', 'P', 'N', 'NA', 'U'}


def frame():
    raw = json.load(open(os.path.join(ROOT, 'notes/lit/s_q/s2_raw.json')))['results']
    P = [p for p in raw if 'portfolio' in (p.get('title') or '').lower()
         and 'reinforcement learning' in (p.get('title') or '').lower()]
    S = pc.s56()
    sq = {r['s2'] for r in csv.DictReader(open(os.path.join(ROOT, 'notes/lit/s_q/s_q_venue_filtered.csv')))}
    match = lambda a, b: a and b and (a == b or a in b or b in a)
    in_s56 = set()
    for s in S:
        n = pc.norm(s['title'])
        in_s56.update(p['paperId'] for p in P if match(n, pc.norm(p['title'])))
    pool = sorted([p for p in P if p['paperId'] not in in_s56 and p['paperId'] not in sq], key=lambda p: p['paperId'])
    assert len(P) == 494 and len(pool) == 435, (len(P), len(pool))     # same frame as the coverage check
    return pool


def order():
    out = os.path.join(OUT, 'order.csv')
    assert not os.path.exists(out), 'order already drawn'
    pool = frame()
    perm = np.random.RandomState(ORDER_SEED).permutation(len(pool))
    os.makedirs(OUT, exist_ok=True)
    with open(out, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['rank', 'paperId', 'title', 'year', 'venue', 'arxiv', 'doi'])
        for k, i in enumerate(perm):
            p = pool[i]
            ex = p.get('externalIds') or {}
            w.writerow([k, p['paperId'], p['title'], p.get('year'), p.get('venue'), ex.get('ArXiv'), ex.get('DOI')])
    print('frame', len(pool), '->', out)


def read_codes(path):
    rows = {r['paper']: r for r in csv.DictReader(open(path))}
    for r in rows.values():
        for it in ITEMS:
            assert r[it] in CODES, (path, r['paper'], it, r[it])
    return rows


def agree():
    a = read_codes(os.path.join(OUT, 'codes_rater_A.csv'))
    b = read_codes(os.path.join(OUT, 'codes_rater_B.csv'))
    assert set(a) == set(b), 'raters coded different papers'
    res = {}
    for it in ITEMS:
        same = sum(a[p][it] == b[p][it] for p in a)
        unclear = sum(a[p][it] == 'U' or b[p][it] == 'U' for p in a)
        n = len(a)
        res[it] = dict(n=n, agree=same, unclear_any=unclear,
                       hard=bool(2 * (n - same) >= n or 2 * unclear >= n))   # pre-registered flag, section 5
    json.dump(res, open(os.path.join(OUT, 'agreement.json'), 'w'), indent=1)
    for it, r in res.items():
        print(it, r)


if __name__ == '__main__':
    {'order': order, 'agree': agree}[sys.argv[1]]()
