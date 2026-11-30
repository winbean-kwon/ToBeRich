# -*- coding: utf-8 -*-
"""Population coverage check (notes/population_coverage_prereg.md). Exploratory.
  python3 replication/population_coverage.py sample        # build P, overlap, draw R, fetch abstracts -> notes/lit/population/
  (Claude codes F0 for R from abstracts -> notes/lit/population/R_f0.csv, committed before the next step)
  python3 replication/population_coverage.py measure       # tool A on S56 and on R(F0 pass) -> replication/population_coverage.json
"""
import csv
import json
import math
import os
import re
import sys
import time
import urllib.parse
import urllib.request

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'notes', 'lit', 'population')
UA = {'User-Agent': 'research-audit-script/1.0'}


def norm(t):
    return re.sub(r'[^a-z0-9]', '', (t or '').lower())


def get(url, tries=4):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read().decode('utf-8', 'replace')
        except urllib.error.HTTPError as e:
            if e.code in (403, 429) and k < tries - 1:
                time.sleep(30 * (k + 1)); continue
            if e.code == 422:
                return ''
            raise
        except Exception:
            if k < tries - 1:
                time.sleep(10); continue
            raise


def s56():
    lit = {r['﻿id']: r for r in csv.DictReader(open(os.path.join(ROOT, 'notes/lit/lit_survey_merged.csv')))}
    f1 = [r for r in csv.DictReader(open(os.path.join(ROOT, 'notes/lit/f1/funnel_table.csv'))) if r['group'] == 'S56']
    out = []
    for r in f1:
        L = lit.get(r['id'], {})
        arx = re.search(r'(\d{4}\.\d{4,5})', L.get('doi_or_arxiv', '') or '')
        out.append({'id': r['id'], 'title': L.get('title', r['paper']), 'year': L.get('year'), 'arxiv': arx.group(1) if arx else None,
                    'human_official': r['F1'] in ('pass', 'pass_tutorial'), 'F1': r['F1']})
    return out


def sample():
    os.makedirs(OUT, exist_ok=True)
    raw = json.load(open(os.path.join(ROOT, 'notes/lit/s_q/s2_raw.json')))['results']
    P = [p for p in raw if 'portfolio' in (p.get('title') or '').lower() and 'reinforcement learning' in (p.get('title') or '').lower()]
    S = s56()
    sq_ids = {r['s2'] for r in csv.DictReader(open(os.path.join(ROOT, 'notes/lit/s_q/s_q_venue_filtered.csv')))}

    def match(a, b):
        return a and b and (a == b or a in b or b in a)
    in_s56, s56_hit = set(), []
    for s in S:
        n = norm(s['title'])
        hits = [p['paperId'] for p in P if match(n, norm(p['title']))]
        if hits:
            s56_hit.append(s['id']); in_s56.update(hits)
    in_sq = {p['paperId'] for p in P if p['paperId'] in sq_ids}
    pool = sorted([p for p in P if p['paperId'] not in in_s56 and p['paperId'] not in in_sq], key=lambda p: p['paperId'])
    idx = np.random.RandomState(20261130).choice(len(pool), 40, replace=False)
    R = [pool[i] for i in idx]
    ids = [p['paperId'] for p in R]
    for k in range(8):  # retry on rate limit (operational only)
        try:
            meta = json.loads(urllib.request.urlopen(urllib.request.Request(
                'https://api.semanticscholar.org/graph/v1/paper/batch?fields=title,abstract,externalIds,venue,year,publicationTypes',
                data=json.dumps({'ids': ids}).encode(), headers=dict(UA, **{'Content-Type': 'application/json'})), timeout=60).read())
            break
        except urllib.error.HTTPError as e:
            if e.code != 429 or k == 7:
                raise
            time.sleep(20 * (k + 1))
    rows = []
    for p, m in zip(R, meta):
        m = m or {}
        rows.append({'paperId': p['paperId'], 'title': p['title'], 'year': p.get('year'), 'venue': p.get('venue'),
                     'arxiv': (m.get('externalIds') or {}).get('ArXiv'), 'abstract': m.get('abstract')})
    json.dump(rows, open(os.path.join(OUT, 'R_sample.json'), 'w'), indent=1, ensure_ascii=False)
    yr = lambda xs: {str(k): int(v) for k, v in zip(*np.unique([str(x) for x in xs], return_counts=True))}
    types = {}
    for p in P:
        t = 'arXiv only' if (p.get('venue') or '').lower().startswith('arxiv') or not p.get('venue') else \
            ((p.get('publicationVenue') or {}).get('type') or 'other')
        types[t] = types.get(t, 0) + 1
    summ = {'P': len(P), 'S56_in_P': len(s56_hit), 'S56_total': len(S), 'S56_ids_in_P': s56_hit, 'P_ids_matched_by_S56': len(in_s56),
            'SQ_in_P': len(in_sq), 'pool': len(pool), 'R': len(R), 'R_with_abstract': sum(1 for r in rows if r['abstract']),
            'P_year': yr([p.get('year') for p in P]), 'S56_year': yr([s['year'] for s in S]), 'P_venue_type': types}
    json.dump(summ, open(os.path.join(OUT, 'coverage_summary.json'), 'w'), indent=1)
    print(json.dumps(summ, indent=1))


def tool_a(title, arxiv, abstract):
    ev = []
    txt = abstract or ''
    if arxiv:
        a = get('http://export.arxiv.org/api/query?id_list=' + arxiv)
        txt += ' ' + a
        time.sleep(3)
    if re.search(r'(github\.com|gitlab\.com|bitbucket\.org)/', txt, re.I):
        ev.append('a_link')
    def gh(q):
        s = get('https://api.github.com/search/repositories?q=' + urllib.parse.quote(q) + '&per_page=5')
        time.sleep(7)
        return json.loads(s).get('total_count', 0) if s else 0
    if arxiv and gh('"%s" in:readme' % arxiv) > 0:
        ev.append('b_arxiv_readme')
    t = re.sub(r'["\']', '', title or '').strip()
    if t and gh('"%s" in:readme,description' % t) > 0:
        ev.append('c_title')
    return ev


def wilson(k, n, z=1.96):
    if n == 0:
        return (float('nan'),) * 2
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def newcombe(k1, n1, k2, n2):
    p1, p2 = k1 / n1, k2 / n2
    l1, u1 = wilson(k1, n1); l2, u2 = wilson(k2, n2)
    d = p1 - p2
    return d, d - math.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2), d + math.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2)


def measure():
    S = s56()
    R = json.load(open(os.path.join(OUT, 'R_sample.json')))
    f0 = {r['paperId']: r['F0'] for r in csv.DictReader(open(os.path.join(OUT, 'R_f0.csv')))}
    res = {'S56': [], 'R': []}
    for s in S:
        ev = tool_a(s['title'], s['arxiv'], None)
        res['S56'].append(dict(s, tool=ev, found=bool(ev)))
        print('S56', s['id'], ev, flush=True)
    for r in R:
        if f0.get(r['paperId']) != 'pass':
            continue
        ev = tool_a(r['title'], r['arxiv'], r['abstract'])
        res['R'].append({'paperId': r['paperId'], 'title': r['title'], 'tool': ev, 'found': bool(ev)})
        print('R', r['paperId'], ev, flush=True)
    s = res['S56']
    tp = sum(1 for x in s if x['found'] and x['human_official']); fn = sum(1 for x in s if not x['found'] and x['human_official'])
    fp = sum(1 for x in s if x['found'] and not x['human_official']); tn = sum(1 for x in s if not x['found'] and not x['human_official'])
    cal = {'tp': tp, 'fn': fn, 'fp': fp, 'tn': tn, 'sensitivity': tp / (tp + fn) if tp + fn else None,
           'specificity': tn / (tn + fp) if tn + fp else None, 'agreement': (tp + tn) / len(s)}
    k1, n1 = sum(x['found'] for x in res['R']), len(res['R'])
    k2, n2 = sum(x['found'] for x in s), len(s)
    out = {'calibration_on_S56': cal, 'R_f0_counts': {v: list(f0.values()).count(v) for v in set(f0.values())},
           'R_found': [k1, n1], 'S56_found': [k2, n2]}
    if n1 < 15:
        out['class'] = 'undetermined'
    else:
        d, lo, hi = newcombe(k1, n1, k2, n2)
        out.update({'diff_R_minus_S56': d, 'ci95': [lo, hi],
                    'class': 'indistinguishable' if lo <= 0 <= hi else ('R_higher' if lo > 0 else 'R_lower'),
                    'weak_tool': bool((cal['sensitivity'] or 0) < 0.6 or (cal['specificity'] or 0) < 0.6)})
    out['detail'] = res
    json.dump(out, open(os.path.join(ROOT, 'replication', 'population_coverage.json'), 'w'), indent=1, ensure_ascii=False)
    print(json.dumps({k: v for k, v in out.items() if k != 'detail'}, indent=1))


if __name__ == '__main__':
    {'sample': sample, 'measure': measure}[sys.argv[1]]()
