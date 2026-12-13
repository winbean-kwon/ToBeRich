# Appendix A. A draft evaluation protocol for RL portfolio methods (v0.1)


## A.1 Purpose and status

The protocol asks one question: **on the same assets, dates and costs, does a method exceed a daily-rebalanced equal-weight portfolio (1/N)?** It is a draft evaluation protocol, not a benchmark: it fixes the procedure, the comparators and a decision rule, but not yet a shared dataset or reference results. No method in this thesis is judged by it, and the verdicts of Chapters 4 and 5 are unchanged. A reference implementation of the scorer and of the checks in Section A.3 (version 0.1.0, with synthetic tests) accompanies this appendix (https://github.com/winbean-kwon/ToBeRich/tree/main/tools/rlpf_eval).

## A.2 What is submitted

1. Code and its version, the input data or a script that rebuilds them, all final hyperparameters and seeds, and a command that regenerates the reported table.
2. Daily target weights, including cash, for every seed and test window, with the prices used. For methods that trade shares, the weight is the value of each holding after trading divided by the portfolio value. The conversion is approximate and is reported.
3. The same weights for an untrained policy with the same seeds.
4. The number of configurations tried and the rule that selected the reported configuration, seed and epoch.

If code cannot be released, the weights and prices alone can be scored. Checks that need the code or the input data are then recorded as "not tested".

## A.3 Validity checks before scoring

| Check | Passed when |
|---|---|
| Date alignment | Every input is joined by date, confirmed on the data as loaded |
| Future information | In the raw files, by calendar date, all values after day *t* are changed and the data are reloaded through the method's own loader; with the trained model and random state fixed, the weights of day *t* are unchanged, for a sample of dates specified in advance |
| Scorer cost | Injected trades are charged the amount calculated by hand |

The future-information check does not require training the model again and does not detect leakage during training. A failed check means that no result is reported. A check that could not be run is recorded as "not tested", and the result is provisional. Whether the method's own environment charges the cost is reported separately, because the common scorer recomputes it.

**Worked examples.** Each check was run on correct and deliberately broken synthetic inputs. All ten cases gave the expected outcome. The expected outcomes were written into the test script and were not registered beforehand. This is a software test, not evidence about any method.

| Check | Correct input: passed | Broken input: detected |
|---|---|---|
| Date alignment | Files with the same dates | One file with three days missing |
| Future information | Files joined by date, past returns only; the file with missing days joined by date | Next-day return used as input; the file with missing days joined by row |
| Scorer cost | Cost on drifted turnover | Configured cost never charged; turnover counted at half |

One failure was included because the check cannot detect it: a policy that used future data only during training passed the future-information check. On the 69 public WaveCorr price files, the date-alignment check flagged three files, a case known beforehand. Two of them were among the fifty files in our run. The synthetic examples were constructed by us, and the date-alignment check assumes that most files carry the correct dates.

**Applied to released code (pre-registered).** The future-information check was applied to WaveCorr and to the FinRL A2C and PPO agents (the paper's test year, saved models, ten dates per model). With the original WaveCorr data, the weights of day *t* changed for all five models, from the decision two rows earlier onward, as expected from the misalignment of Section 5.8. With the date-aligned data, all five passed, with no change at or before *t*. All ten FinRL A2C and PPO models passed. The same test detected an injected one-day look-ahead in the FinRL loading step for all ten models (positive control). Per model and date, the injected leak changed the decision at *t* in 12 of 50 cases for A2C and 45 of 50 for PPO, so detection for A2C relies on testing several dates. Shifting only the technical indicators produced practically the same changes, which suggests (exploratory) that a leak confined to the covariance input would be unlikely to be detected at this tolerance. The WaveCorr result serves as a positive control for a known defect, which a comparison of file dates alone also finds, not as evidence of the check's power. Like other perturbation-based look-ahead tests, the check can reveal leakage but not exclude it, and it does not examine leakage during training or values precomputed within a row.

## A.4 Scoring conditions

- **Timing.** Weights decided with data up to the close of day *t* earn the return from the close of *t* to the close of *t*+1. Execution at the decision close is an idealization.
- **Cost.** 0.1% of turnover, measured from drifted holdings: V(t+1) = V(t) · (1 − c·τ) · (1 + w·r). Here w and r cover risky assets only. Cash is 1 − Σw ≥ 0 and earns zero. The turnover τ is the sum of absolute differences between the new weights and the drifted weights w(1 + r)/(1 + w·r), and includes the first purchase.
- **Start.** Cash, for the method and the comparators. A method whose decisions depend on its holdings is also run from 1/N, with separate weights. The decision uses the cash start. The 1/N start is reported beside it.
- **Windows.** At least five consecutive, non-overlapping test windows of 252 trading days, more if feasible. Their number is fixed before any result is seen. Each model is trained only on data before its test window, which may include earlier test windows. Configurations are selected before the first test window.
- **Seeds.** Five per window, by convention. All runs are reported.
- **Comparators.** Daily-rebalanced 1/N (primary); 1/N bought and held; the untrained policy. The last two are reported and do not enter the decision.

## A.5 Decision rule

Let Δ be the daily log return of the method minus that of 1/N, averaged over the five seeds and summed within blocks of 21 trading days. Five windows give 60 blocks.

- **Better:** the two-sided 95% t-interval of the mean block value lies above zero, and the seed-averaged Δ is positive in at least two thirds of the windows (four of five).
- **Undetermined:** otherwise. This is not evidence that no advantage exists. If the mirror-image condition holds, the result is described as below 1/N. This side was not calibrated and is descriptive only.

The difference in annual log growth, its interval and all window values are reported with the decision. The Sharpe ratio is secondary. Results are not combined into one score, and methods evaluated on different assets or dates are not ranked.

## A.6 Calibration (exploratory)

The rule was chosen by criteria fixed before the calculation, after similar behaviour had been seen in synthetic data: at most 5% of portfolios without skill accepted, and at least 80% detection of an advantage of 5 percentage points per year after costs, each in the least favourable class of portfolios. Markets were generated from the daily returns of 28 U.S. stocks (2009–2021) by equalizing mean returns across stocks and resampling dates in blocks of 126 days. Portfolios without skill had random weights, either fixed or redrawn every 21 days.

**Table A.1.** Acceptance of portfolios without skill, and detection of a true advantage (five seeds; least favourable of the classes tested).

| Rule | Windows | Accepted without skill | Detected, 5 pp/yr | Detected, 2.36 pp/yr |
|---|---|---|---|---|
| Four of five seeds, in the last window and in two thirds of windows (rule used in Chapter 5) | 3 | 37.3% | 92.5% | 58.9% |
| Interval and window condition | 3 | 1.9% | 70.5% | 22.7% |
| **Interval and window condition** | **5** | **1.8%** | **87.6%** | **33.7%** |
| Interval and window condition | 8 | 1.6% | 96.1% | 46.5% |

Five was the smallest number of windows that met both criteria among those tested (1, 3, 5, 8 and 12). The interval condition alone performed similarly (1.9% and 88.7% with five windows). The window condition can only lower acceptance, so the criterion of lowest acceptance favoured the combined rule almost by construction. The 37.3% applies when all seeds hold the same portfolio. With fixed portfolios drawn independently for each seed it was 6–7%. The number of seeds was not selected by the calibration: in the least favourable class all seeds are identical, so additional seeds carry no information.

On the actual price path, which was not used for the choice, the largest acceptance of the combined rule was 3.0% with five windows and 5.3% with twelve, above the 5% limit. The stocks were chosen with later information.

**Limits of the calibration.** It covers one universe, chosen with later information, and one cost level. All portfolios in Table A.1 were fully invested and deviated from 1/N less than some learned policies do (WaveCorr, for example). A follow-up stress test of the frozen rule, with portfolios that hold cash, time their exposure or concentrate in a few stocks (mean deviation from 1/N 0.50–0.74, counting cash as a position), found acceptance of at most 1.5% under the same null with a positive equity premium (2.1% with a zero premium), but detection of a 5 pp/yr advantage of only 19% in the least favourable class with five windows. About 15 pp/yr was needed for 80% detection in the classes tested. For such methods an undetermined result says little about advantages below that size. Windows with falling stock prices, in which holding cash alone can exceed 1/N, were not tested, so the rule is only partially calibrated for methods that hold cash. The calibration used one-year windows and does not transfer directly to the longer windows used for Practical DRL and WaveCorr. The advantage added was constant every day, which is easier to detect than most real advantages. The 5-point target is a proposal. Small advantages are often missed.

## A.7 What is needed for version 1.0

1. A fixed public dataset whose asset list is determined at the start of each window, with redistributable prices.
2. Recalibration on that dataset, including methods that hold cash.
3. Publication of the scorer, with tests beyond the examples in Section A.3 written by someone other than its author.
4. Reference results for several methods under identical conditions.
5. A final test on data that arrive after the rules are frozen.
