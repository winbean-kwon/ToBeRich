# Appendix A. A draft evaluation protocol for RL portfolio methods (v0.1)

## A.1 Purpose

The protocol asks one question: **on the same assets, dates and costs, does a method exceed a daily-rebalanced equal-weight portfolio (1/N)?**

## A.2 What is submitted

1. Code and its version, the input data or a script that rebuilds them, all final hyperparameters and seeds, and a command that regenerates the reported table.
2. Daily target weights, including cash, for every seed and test window, with the prices used. For methods that trade shares, the weight is the value of each holding after trading divided by the portfolio value. The conversion is approximate and is reported.
3. The same weights for an untrained policy with the same seeds.
4. The number of configurations tried and the rule that selected the reported configuration, seed and epoch.

If code cannot be released, the weights and prices alone can be scored. Checks that need the code or the input data are then recorded as "not tested".

## A.3 Checks before scoring

A comparison with 1/N means little if the inputs contain information from the future or the cost is charged wrongly, as happened in Sections 5.2 and 5.8. Three checks are therefore run first, and a method that fails any of them is not scored. A check that could not be run is recorded as "not tested".

| Check | What it asks | Passed when |
|---|---|---|
| Date alignment | Are all input files matched by date rather than by row position? | Every input is joined by date in the data as loaded |
| Future information | Does the decision on day *t* use any data from after day *t*? | Changing all values after day *t* in the raw files and reloading them through the method's own loader leaves the weights of day *t* unchanged, with the trained model and random state fixed, on dates chosen in advance |
| Cost | Does the scorer charge the cost it should? | Trades fed into the scorer are charged the amount calculated by hand |

The future-information check needs no retraining, but because it examines only the decisions of the trained model, it cannot detect future data used during training. Whether the method's own environment charges its cost is reported separately, because the scorer computes the cost itself.

**Testing the checks.** To confirm that the checks work, each was run on correct synthetic inputs and on inputs broken on purpose. Every correct input passed and every broken input was caught (ten cases). These tests concern the checking software, not any method.

| Check | Correct input: passed | Broken input: detected |
|---|---|---|
| Date alignment | Files with the same dates | One file with three days missing |
| Future information | Files joined by date, past returns only; the file with missing days joined by date | Next-day return used as input; the file with missing days joined by row |
| Scorer cost | Cost on drifted turnover | Configured cost never charged; turnover counted at half |

On the 69 public WaveCorr price files, the date-alignment check flagged the three files with missing days, two of which were among the fifty files in our run (Section 5.8).

**Applied to released code (pre-registered).** The future-information check was run on the saved models of WaveCorr and of the FinRL A2C and PPO agents, on ten dates of each paper's test year. With the original WaveCorr data, the decisions of all five models changed when later data were altered, which is the misalignment of Section 5.8. With date-aligned data, all five passed. All ten FinRL models passed, and a one-day look-ahead that we inserted into FinRL's data loading was caught for all ten. For A2C the inserted look-ahead changed the decision on only 12 of 50 model–date pairs, so the check needs several dates. The WaveCorr defect was known beforehand, so this shows that the check works, not how sensitive it is. Like other tests of this kind, it can reveal leakage but cannot prove its absence.

## A.4 Scoring conditions

- **Timing.** Weights decided with data up to the close of day *t* earn the return from the close of *t* to the close of *t*+1. Execution at the decision close is an idealization.
- **Cost.** 0.1% of turnover, measured from drifted holdings: V(t+1) = V(t) · (1 − c·τ) · (1 + w·r). Here w and r cover risky assets only. Cash is 1 − Σw ≥ 0 and earns zero. The turnover τ is the sum of absolute differences between the new weights and the drifted weights w(1 + r)/(1 + w·r), and includes the first purchase.
- **Start.** Cash, for the method and the comparators. A method whose decisions depend on its holdings is also run from 1/N, with separate weights. The decision uses the cash start. The 1/N start is reported beside it.
- **Windows.** At least five consecutive, non-overlapping test windows of 252 trading days, more if feasible. Their number is fixed before any result is seen. Each model is trained only on data before its test window, which may include earlier test windows. Configurations are selected before the first test window.
- **Seeds.** Five per window, by convention. All runs are reported.
- **Comparators.** Daily-rebalanced 1/N (primary); 1/N bought and held; the untrained policy. The last two are reported and do not enter the decision.

## A.5 Decision rule

For each trading day, take the log return of the portfolio produced by the method under evaluation minus that of 1/N, and average it over the five seeds. These daily differences are added up within blocks of 21 trading days (about one month), so five one-year windows give 60 monthly values, Δ.

- **Better:** the two-sided 95% t-interval of the mean block value lies above zero, and Δ averaged over seeds is positive in at least two thirds of the windows (four of five).
- **Undetermined:** otherwise. This is not evidence that no advantage exists. If the mirror-image condition holds, the result is described as below 1/N. This side was not calibrated and is descriptive only.

The difference in annual log growth, its interval and all window values are reported with the decision. The Sharpe ratio is secondary. Results are not combined into one score, and methods evaluated on different assets or dates are not ranked.

## A.6 How often the rule errs (exploratory)

A decision rule can go wrong in two ways: it can declare a method better than 1/N when the method has no skill, or it can miss a real advantage. We measured both on simulated markets in which, by construction, no allocation has skill. The markets were built from the daily returns of 28 U.S. stocks (2009–2021): the mean return of every stock was made equal, so that no allocation beats another on average, and dates were resampled in blocks of 126 days. Portfolios without skill held random weights, fixed or redrawn every 21 days. To measure detection, a constant advantage of 5 (or 2.36) percentage points per year was added to such a portfolio. The targets, fixed before the calculation, were to accept at most 5% of portfolios without skill and to detect at least 80% of advantages of 5 percentage points per year, in the least favourable class of portfolios.

**Table A.1.** Acceptance of portfolios without skill, and detection of a true advantage (five seeds; least favourable of the classes tested).

| Rule | Windows | Accepted without skill | Detected, 5 pp/yr | Detected, 2.36 pp/yr |
|---|---|---|---|---|
| Four of five seeds, in the last window and in two thirds of windows (rule used in Chapter 5) | 3 | 37.3% | 92.5% | 58.9% |
| Interval and window condition | 3 | 1.9% | 70.5% | 22.7% |
| **Interval and window condition** | **5** | **1.8%** | **87.6%** | **33.7%** |
| Interval and window condition | 8 | 1.6% | 96.1% | 46.5% |

The rule used in Chapter 5 (four of five seeds) accepted up to 37.3% of portfolios without skill, far above 5%. This happens when all seeds hold the same portfolio; with a different portfolio for each seed it was 6–7%. The rule of Section A.5 with five windows accepted 1.8% and detected 87.6% of 5-point advantages, and five was the smallest number of windows tested (1, 3, 5, 8 and 12) that met both targets. On the actual price path, whose mean returns were not equalized, its acceptance was 3.0%.

**Limits.** The simulation used one set of stocks, chosen with later information, one cost level and fully invested portfolios, and the added advantage was the same every day, which is easier to detect than most real advantages. For portfolios that hold cash or concentrate in a few stocks, acceptance stayed low (at most 2.1%), but a 5-point advantage was detected only 19% of the time with five windows. About 15 points per year was needed for 80% detection, so for such methods an undetermined result says little about smaller advantages.

## A.7 What is needed for version 1.0

1. A fixed public dataset whose asset list is determined at the start of each window, with redistributable prices.
2. Recalibration on that dataset, including methods that hold cash.
3. A public implementation of the scoring and the checks, tested by people other than those who wrote it.
4. Reference results for several methods under identical conditions.
5. A final test on data that arrive after the rules are frozen.
