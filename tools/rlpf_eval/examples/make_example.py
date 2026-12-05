"""Write a synthetic example (prices, 5 windows x 3 seeds of random weights, manifest) and score it.
    cd tools/rlpf_eval && python3 examples/make_example.py && python3 -m rlpf_eval score examples/out/manifest.json
The weights are random: the expected decision is "undetermined". No real method or market is involved."""
import json
import os

import numpy as np
import pandas as pd

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(out, exist_ok=True)
rng = np.random.default_rng(0)
d = pd.bdate_range("2015-01-01", periods=5 * 252 + 1).strftime("%Y-%m-%d")
assets = ["A%d" % i for i in range(8)]
px = pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(2e-4, .01, (len(d), 8)), 0)), index=d, columns=assets)
px.index.name = "date"
px.to_csv(os.path.join(out, "prices.csv"))
wins = []
for k in range(5):
    s, e = d[k * 252], d[(k + 1) * 252]
    runs = []
    for seed in range(3):
        w = pd.DataFrame(rng.dirichlet(np.ones(9), 253)[:, :8], index=d[k * 252:(k + 1) * 252 + 1], columns=assets)
        w.index.name = "date"
        p = "w%d_seed%d.csv" % (k, seed); w.to_csv(os.path.join(out, p)); runs.append(p)
    wins.append({"name": "W%d" % k, "start": s, "end": e, "runs": runs})
json.dump({"prices": "prices.csv", "cost": 0.001, "label": "decision", "windows": wins},
          open(os.path.join(out, "manifest.json"), "w"), indent=1)
print("written", out)
