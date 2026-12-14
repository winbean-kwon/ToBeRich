# -*- coding: utf-8 -*-
"""Continuous view of the reproduction verdicts (notes/r1_continuous_figure_spec.md). Descriptive only.
python3 replication/r1_continuous_figure.py
"""
import json
import math
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy import stats

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = json.load(open(os.path.join(ROOT, 'replication', 'r1_criterion_sensitivity.json')))
units, papers = src['units'], src['papers']
COL = {'reproduced': '#2e7d32', 'partially reproduced': '#f9a825', 'not reproduced': '#c62828'}
XMIN, XMAX = -100, 60

rows = []
for u in units:
    r = u['reported']
    rel = lambda v: (v - r) / abs(r) * 100
    lo, hi = u['ci']
    mean = (lo + hi) / 2
    t = stats.t.ppf(0.975, u['n'] - 1)
    sd = (hi - lo) / 2 / t * math.sqrt(u['n'])
    label = u['paper'] + (' ' + u['unit'].upper() if u['unit'] and u['paper'] == 'FinRL' else (' ' + u['unit'] if u['unit'] else ''))
    rows.append({'label': label, 'paper': u['paper'], 'verdict_A': papers[u['paper']]['A'], 'reported': r, 'agg': u['agg'],
                 'rel_agg_pct': rel(u['agg']), 'rel_ci_pct': [rel(lo), rel(hi)], 'rel_range_pct': [rel(u['min']), rel(u['max'])],
                 'standardized_mean_diff': (mean - r) / sd if sd > 0 else None, 'n': u['n']})

fig, ax = plt.subplots(figsize=(7.2, 6.4))
ax.axvspan(-10, 10, color='0.92', zorder=0)
ax.axvline(0, color='0.3', lw=0.8)
for i, w in enumerate(rows):
    y = len(rows) - 1 - i
    c = COL[w['verdict_A']]
    a, b = [max(XMIN, min(XMAX, v)) for v in w['rel_range_pct']]
    ax.plot([a, b], [y, y], ls=':', color=c, lw=1)
    a, b = [max(XMIN, min(XMAX, v)) for v in w['rel_ci_pct']]
    ax.plot([a, b], [y, y], color=c, lw=2.2)
    x = w['rel_agg_pct']
    if x > XMAX:
        ax.annotate('%+.0f%% →' % x, (XMAX, y), xytext=(XMAX - 2, y), ha='right', va='center', fontsize=8, color=c)
    else:
        ax.plot(x, y, 'o', color=c, ms=5)
ax.set_yticks(range(len(rows)))
NAME = {'AlphaMix+ S2021': 'AlphaMix+ 2021', 'AlphaMix+ S2020': 'AlphaMix+ 2020', 'AlphaMix+ S2019': 'AlphaMix+ 2019',
        'MARS L': 'MARS (code at publication)', 'Ensemble': 'Ensemble strategy', 'RAT': 'Relation-Aware Transformer'}
ax.set_yticklabels([NAME.get(w['label'], w['label']) for w in rows][::-1], fontsize=8)
ax.set_xlim(XMIN, XMAX)
ax.set_xlabel('Our aggregate relative to the reported value (%)')
for k, c in COL.items():
    ax.plot([], [], 'o', color=c, label=k)
ax.legend(loc='upper right', fontsize=8, frameon=False)
fig.tight_layout()
out = os.path.join(ROOT, 'thesis', 'en', 'figures', 'fig_r1_continuous')
fig.savefig(out + '.pdf'); fig.savefig(out + '.png', dpi=200)
json.dump(rows, open(os.path.join(ROOT, 'replication', 'r1_continuous_figure.json'), 'w'), indent=1)
for w in rows:
    print('%-28s %-21s rel %+7.1f%%  ci [%+.1f, %+.1f]  smd %s' % (w['label'], w['verdict_A'], w['rel_agg_pct'], *w['rel_ci_pct'],
          '%.2f' % w['standardized_mean_diff'] if w['standardized_mean_diff'] is not None else '-'))
