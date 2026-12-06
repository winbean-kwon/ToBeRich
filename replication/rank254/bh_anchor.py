# -*- coding: utf-8 -*-
"""Rank 254 anchor: DJIA buy-and-hold test-set ASR, computed exactly as src/plot/plot_us_7.py does
(repo file not modified; its functions are imported). Run from the repo's src/plot directory:

    cd <repo>/src/plot && python <this file> <out bh.json>
"""
import json
import os
import sys

sys.path.insert(0, os.getcwd())
import plot_us_7 as P                      # noqa: E402  (repo module, unmodified)
from utils.functions import calculate_metrics   # noqa: E402

full_days, _, _, test_days = P.get_business_day_segments()
df = P.get_djia_data(full_days)            # ^DJI.csv shipped in src/plot
w = P.compute_cumulative_wealth(df.loc[test_days])
s = w.iloc[::P.TRADE_LEN].copy()
s = s / s.iloc[0]
m = calculate_metrics(s.values.reshape(1, -1), P.TRADE_MODE)
asr = float(m['ASR'].ravel()[0]) if hasattr(m['ASR'], 'ravel') else float(m['ASR'])
json.dump({'bh_asr': asr, 'n_points': int(len(s))}, open(sys.argv[1], 'w'), indent=2)
print('bh_asr', asr)
