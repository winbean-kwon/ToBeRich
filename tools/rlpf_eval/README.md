# rlpf_eval 0.1.0

Reference scorer and validity checks for the **draft evaluation protocol v0.1** for reinforcement-learning portfolio methods (thesis, Appendix B). It answers one question: on the same assets, dates and costs, does a method exceed a daily-rebalanced equal-weight portfolio (1/N)?

**Status.** This is a draft protocol, not a benchmark. It provides no fixed dataset and no reference results. The decision rule was calibrated in an exploratory way on one universe of 28 U.S. stocks, for fully invested portfolios only (Appendix B.6). The tests were written by the same author as the code.

Requires Python ≥ 3.7, numpy, pandas and scipy.

## Use

```
cd tools/rlpf_eval
python3 -m rlpf_eval selftest                       # 27 synthetic cases
python3 examples/make_example.py                    # synthetic prices and random weights
python3 -m rlpf_eval score examples/out/manifest.json --out report.json
python3 -m rlpf_eval alignment path/to/raw_csv_dir  # date alignment of files joined by row
```

## Inputs

- **Prices:** a CSV with a date column, then one close-price column per asset. No missing values.
- **Weights:** one CSV per seed and window, with a date column, then one column per asset (risky assets only). Cash is 1 − Σw ≥ 0 and earns zero. Long-only and no leverage.
- **Label convention:**
  - `"label": "decision"` (default): the row dated *t* holds the weights decided with data up to the close of *t*, and earns the return from *t* to *t*+1.
  - `"return_end"`: for code that labels a row by the date its return ends. The FinRL portfolio environment, for example, stores the action chosen at *t*−1 under date *t*.
  - The wrong label shifts every decision by one day. The future-information check must use the matching `lag`.
- **Manifest:** see the docstring of `rlpf_eval/__main__.py`.

## What is computed (B.4–B.5)

- **Cost model:** V(t+1) = V(t) · (1 − c·τ) · (1 + w·r).
  - τ is the turnover against the drifted holdings and includes the first purchase from cash.
  - The default c is 0.1%.
- **Δ:** the daily log return of the method minus that of daily 1/N, averaged over seeds and summed in 12 blocks per window.
- **Decision:**
  - **"better"** when the two-sided 95% t-interval of the mean block value is above zero *and* the seed-averaged Δ is positive in at least two thirds of the windows.
  - **"undetermined"** otherwise. This is not evidence of no advantage.
  - With fewer than five windows, no decision is given.
- **Reported beside the decision:** every window and seed, 1/N bought and held, Sharpe ratios and turnover. Nothing is combined into one score.
- **Not computed:** methods on different assets or dates are not ranked.

## Validity checks (B.3), in `rlpf_eval.checks`

| Function | Passed when | Limit |
|---|---|---|
| `check_alignment(files)` | every row of the files joined by row carries the majority date | assumes most files are correct |
| `check_future(raw, load, policy, days, rng, lag)` | changing all values after *t* and reloading through the method's own loader leaves the decision made at the close of *t* unchanged | does not detect leakage during training; treats each file's date column as true |
| `check_cost(env)` | the method's own environment charges injected trades the hand-calculated amount | one probe sequence |
| `perturb_csv_lines(...)` | text-level perturbation for raw CSV files; rows dated ≤ *t* stay byte-identical | — |

The report records each check as given in the manifest (`"validity_checks"`); a check that was not run is "not tested", and the result is then provisional.

## Version

0.1.0 matches Appendix B of the thesis. Changes to the scoring or the decision rule require a new version.
