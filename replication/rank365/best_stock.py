# -*- coding: utf-8 -*-
"""Rank 365 anchor ("Best stock"): all-in constant weight on each of the 9 products in the repo's DDPG
environment (environment/QF_env.py, Test mode, same window as the QFPIS-1 test), pick the highest final
portfolio value, report its Sharpe via the module's sharpe(). Repo files are not modified.

    cd <repo root> && python <this file> <out best_stock.json>
"""
import json
import os
import sys

sys.path.insert(0, os.getcwd())
import numpy as np                                   # noqa: E402
import pandas as pd                                  # noqa: E402
from utils.qf_data import load_observations          # noqa: E402
import environment.QF_env as Q                       # noqa: E402

product_list = ["AUDCAD", "AUDUSD", "EURAUD", "EURCAD", "EURUSD", "GBPUSD", "NZDCHF", "NZDUSD", "USDCHF"]
market_feature = ['Open', 'High', 'Low', 'Close']
_, ts_d_len = load_observations(1, market_feature, 4, product_list)
train_size = int(0.8 * ts_d_len)
res = {}
for k, name in enumerate(product_list):
    env = Q.envs(product_list, market_feature, 4, 405, 3, "Test", start_index=train_size + 282, start_date='2019-6-25')
    env.reset()
    w = np.zeros(len(product_list) + 1); w[k + 1] = 1.0
    done = False
    while not done:
        _, _, done, _ = env.step(w.copy())
    df = pd.DataFrame(env.infos)
    res[name] = dict(final_value=float(df.portfolio_value.iloc[-1]), sharpe=float(Q.sharpe(df.rate_of_return)),
                     steps=int(len(df)))
best = max(res, key=lambda n: res[n]['final_value'])
out = dict(best_product=best, best_stock_sr=res[best]['sharpe'], per_product=res)
json.dump(out, open(sys.argv[1], 'w'), indent=2)
print('best', best, 'sr', res[best]['sharpe'])
