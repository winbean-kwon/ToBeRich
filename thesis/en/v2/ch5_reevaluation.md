# Chapter 5. Re-evaluation of official code

---

**Summary.** Two of three official environments checked did not charge the transaction cost they were configured with, and in four of thirteen implementations the training signal did not respond to the configured cost. Under a common protocol with costs, a cash start and an equal-weight baseline, none of the four FinRL algorithms retained an advantage: two lost it and two were indeterminate. Exploratory diagnostics showed that the DDPG and TD3 policies had become fixed-weight portfolios and that PPO was effectively untrained, while most of the A2C and PPO deficit was the turnover of stochastic prediction, and that the policies behind the reported curve of Markowitz Meets Bellman bought on the first day and held. The ensemble strategy's advantage over equal weight was matched by equal weight under the same turbulence rule, and WaveCorr's reproduced advantage depended, in our run, on two misaligned price files.

---

## 5.1 Methods

### 5.1.1 Checking the implemented transaction cost

For each official environment, we first predicted from the code whether, and how, the configured cost is charged. We then drove the unmodified environment with injected actions along three paths (holding equal weights, alternating between two disjoint sets of assets, and buying from an all-cash start) and compared the charged cost with the reference model, $c\,\sum_i |w_{t,i} - \tilde w_{t-1,i}|$, where $\tilde w_{t-1}$ is the previous allocation after drifting with prices.

A second, pre-registered check asked whether the training signal responds to the configured cost. For methods trained on a differentiable portfolio loss, we computed the relative difference between parameter gradients at a cost of 0.01 and at zero (above 10⁻³ responds, at most 10⁻⁴ does not, otherwise inconclusive). For methods trained by RL on an environment reward, we compared the rewards received along a fixed path of trades. Thresholds were set after checking control implementations with and without a cost signal and before any target was run. No method was trained, and prices were synthetic.

### 5.1.2 Unified evaluation protocol

Only the pre-selected targets reproduced at least in part with the code as of publication were judged under the unified protocol; in practice, these were the four FinRL algorithms. The protocol was later extended, under a separate pre-registration, to two funnel papers that were reproduced at least in part and could be re-run in other windows (Section 5.3).

- **Cost.** An implementation was kept only if, in the cost check, the configured cost entered both rewards and returns and the ratio of measured to reference cost was within [0.9, 1.1]; otherwise it was replaced by the reference model. The rate was the one configured in each repository (0.1% for FinRL).
- **Start state.** Policy and baselines start from cash and pay for the initial purchase.
- **Windows.** For FinRL, the paper's test year (W0: July 2020–June 2021) and two earlier one-year windows (W1: July 2018–June 2019; W2: July 2019–June 2020), each trained on all data from 2009 up to the day before the window.
- **Seeds.** Five per algorithm and window, as in Chapter 4.
- **Baselines.** The primary baseline is a daily-rebalanced equal-weight portfolio of all assets in the environment under the same cost. Monthly-rebalanced and buy-and-hold equal weight were used as sensitivity analyses.
- **Training conditions.** (a) The original code; (b) retraining with the reference cost at the configured rate (primary); (c) retraining at a higher rate (0.2%). Hyperparameters were not re-tuned.

The primary metric Δ is the difference in annualized log growth between a policy and the primary baseline. A window is classified as *advantage* or *disadvantage* when at least four of five seeds share the sign of Δ, and as *indeterminate* otherwise. A method *retains* its advantage if W0 and at least two of three windows show an advantage, *loses* it if W0 or at least half of the windows show a disadvantage, and is *indeterminate* otherwise. A method is marked as showing a *small difference* if the seed-median |Δ| is below 2 percentage points per year in every window; this label does not affect the classification.

### 5.1.3 Effect sizes

This analysis was specified after the classifications and point estimates were known; it adds interval and power information and does not change the classifications. For the FinRL algorithms under condition (b), we estimated the difference in Sharpe ratio (ΔSR; daily net returns, zero risk-free rate) and in annualized log growth (ΔG) against the daily equal-weight baseline, averaged over three windows and five seeds. Intervals and p-values use a studentized circular block bootstrap in the manner of Ledoit and Wolf (2008), with block length 20 days (sensitivity: 5 and 10) and 4,999 replications. Windows are strata, and within each window the same date blocks are resampled for all seeds and the baseline, so the intervals are conditional on the seeds. Holm's (1979) correction was applied across the four algorithms.

Equivalence margins were taken from the smallest advantage over the index reported in the original FinRL paper: δ_G = ln(1.3601/1.3284) = 2.36 percentage points per year and δ_SR = 0.09. An algorithm was classified as *superior* or *inferior* if the Holm-adjusted p-value was below 0.05, as *equivalent* if two one-sided tests placed the interval within (−δ, δ), and as *undetermined* otherwise. The minimum detectable effect at 80% power is reported for reference. Before the analysis, the size of the tests was checked on synthetic data and on observed returns transformed to satisfy the null hypothesis.

### 5.1.4 Exploratory analyses

Two kinds of analysis were added after the confirmatory results and are labelled exploratory. *Policy diagnostics* describe what trained policies do: the share of actions on the boundary of the action space, day-to-day changes in target weights, and comparisons with untrained policies initialized with the same seeds. For share-based environments we also tested whether the stored account-value curves equal fixed holdings bought on the first day. *Counterfactual code changes* alter one documented element of the released code, such as a hard-coded threshold or the date alignment of an input file, and compare against the unchanged code with the same number of runs, using Welch (1947) intervals.

## 5.2 Do the implementations charge the configured transaction cost?

Table 5.1 summarizes the injected-action check for the official environments of DeepAries, AlphaMix+ and FinRL; MARS was not checked. All outcomes matched the predictions from reading the code, although the prediction for AlphaMix+ was recorded only after test runs of our runner.

**Table 5.1.** Transaction cost charged by the official environments.

| Implementation | Configured cost | Is the cost charged? | Agreement with the reference model |
|---|---|---|---|
| FinRL portfolio environment (T3) | 0.1% | No: rewards and returns are identical to those at zero cost | — |
| AlphaMix+ (T2) | 0.1% | No: the configured rate is read but never enters the return | — |
| DeepAries (T1) | 0.01% | Yes | No: the charge uses the target two steps earlier, and the first purchase is charged one step late |

For DeepAries, the deviation neither systematically under- nor over-charges, and at the paper's fee of 0.01% it changed annualized log growth by less than 0.12 percentage points per year for every seed. We therefore do not attribute the DeepAries reproduction gap to the cost implementation.

**Does the training signal respond to the cost? (pre-registered)** A cost that is charged in evaluation can still be absent from what a method learns from. Thirteen implementations from eight code lineages were assessed. In nine (the Relation-Aware Transformer, the ensemble strategy, WaveCorr, TradeMaster (Sun et al., 2023b), the PGPortfolio code of Jiang et al. (2017) as forked by Li (2024), DeepAries, MARS, Margin Trader and Markowitz Meets Bellman), the training signal responded to the cost. In four it did not: in three (the FinRL portfolio environment, AlphaMix+ and EarnMore) the cost is charged neither in training nor in evaluation, and in one (MASA) it is deducted from the evaluated portfolio value but not from the training reward. The pre-specified criterion for a training–evaluation mismatch recurring across at least two lineages was therefore not met. In the EIIE loss of FinRL's portfolio-optimization environment, a reference case, the cost enters as a constant inside a logarithm, so it has no gradient by construction. The check establishes only whether the training signal responds to the cost, not whether training makes use of it.

## 5.3 FinRL under the unified protocol

Each FinRL algorithm was retrained with five seeds in three one-year windows, starting from cash and charged 0.1% under the reference cost model (Table 5.2, Figure 5.1).

**Table 5.2.** Δ (percentage points per year, seed median) against daily-rebalanced equal weight, 0.1% cost.

| Algorithm | W0 | W1 | W2 | Outcome |
|---|---|---|---|---|
| A2C | −11.63 (disadv.) | −9.79 (disadv.) | −10.98 (disadv.) | Lost |
| PPO | −11.43 (disadv.) | −11.02 (disadv.) | −14.38 (disadv.) | Lost |
| DDPG | +0.36 (indet.) | +0.74 (adv.) | −1.46 (indet.) | Indeterminate; small difference |
| TD3 | +0.88 (indet.) | +0.48 (adv.) | −3.15 (indet.) | Indeterminate |

![Figure 5.1](figures/fig2_finrl_delta.png)

**Figure 5.1.** FinRL under the unified protocol: Δ for each of five seeds (dots) and the seed median (bar), by algorithm and window, against daily-rebalanced equal weight at 0.1% cost. The label at the right of each row is the window classification.

None of the four algorithms retained an advantage over equal weight; two lost it and two were indeterminate. The baseline itself grew at 30.99, 16.33 and 3.31% per year (log) in W0, W1 and W2. The classifications of A2C and PPO did not change under the higher cost, under the original training code or with the alternative equal-weight baselines; those of DDPG and TD3 did not change under the higher cost or the original training code.

**Two further methods.** Under a separate pre-registration, the protocol was extended to Practical DRL and to WaveCorr on date-aligned data (Section 5.8); the other reproduced papers could not be moved to other windows or did not fit the time available. Practical DRL was indeterminate in each of three windows, with differences below 2 percentage points per year. WaveCorr exceeded equal weight in annual log growth in the original test period (four of five seeds, median +2.4 percentage points), with a Sharpe ratio comparable to equal weight, but trailed it in both earlier windows, and was classified as having lost its advantage. The earlier windows have shorter training sets and the hyperparameters were not retuned, so these results cannot separate dependence on the test period from reduced training data (Appendix C.6).

## 5.4 What the FinRL policies do (exploratory)

The following diagnostics were made after the classifications were known; details are given in Appendix C.3.

**Fixed portfolios (DDPG, TD3).** In every stored DDPG and TD3 evaluation run, every action lay on the boundary of the action space, and the target weights were identical on every day after the first. The policies had become fixed-weight portfolios that do not respond to their inputs. Because the environment passes actions in [0, 1] through a softmax, each of 28 weights is confined to [1.34%, 9.15%], so such a portfolio differs only moderately from equal weight. Untrained policies with the same seeds did not show this pattern, so the fixed portfolios arise during training.

**An untrained policy (PPO).** The distribution of PPO actions matched that of the library's initial policy (mean action 0.314 against a theoretical 0.316), and untrained policies with the same seeds gave the same summary statistics to within 10⁻⁶. Training moved the PPO policy negligibly from its initialization.

**Sampling at prediction time (A2C, PPO).** The official tutorial predicts with stochastic actions, which produces an average daily turnover of about 0.40 (A2C) and 0.46 (PPO), against about 0.01 for DDPG and TD3. At 0.1% cost, this turnover costs about 10–11 percentage points per year, most of the A2C and PPO deficit. With deterministic prediction the large deficit disappears, but no advantage appears: A2C becomes indeterminate and PPO remains lost, both with differences below 2 percentage points per year.

**Relation to the reproduced claim.** In the paper's window, a deterministic PPO policy that is in effect daily-rebalanced equal weight earns 36.78% per year at zero cost, above the Dow Jones Industrial Average (34.07%) and within the tolerance band of the reported PPO value. The paper's comparison does not include equal weight. The reproduced advantage over the index is therefore consistent with an allocation close to equal weight having outperformed the index in that year. This is the same model and window, not an independent test.

## 5.5 Effect sizes and detectable differences

**Table 5.3.** FinRL against daily-rebalanced equal weight, 0.1% cost (95% intervals).

| Algorithm | ΔSR | Category | ΔG (pp/yr) | Category |
|---|---|---|---|---|
| A2C | −0.58 (−0.68, −0.48) | Inferior | −10.7 (−11.8, −9.6) | Inferior |
| PPO | −0.66 (−0.77, −0.54) | Inferior | −12.3 (−13.5, −11.1) | Inferior |
| DDPG | +0.02 (−0.04, +0.08) | Undetermined | +0.06 (−0.9, +1.0) | Equivalent |
| TD3 | +0.01 (−0.06, +0.08) | Undetermined | −0.18 (−1.4, +1.0) | Equivalent |

A2C and PPO are inferior to equal weight on both measures (Holm-adjusted p ≤ 0.001). For DDPG and TD3, the difference in log growth lies within the equivalence margin, and the Sharpe difference is undetermined; for DDPG the Sharpe category is sensitive to block length. The minimum detectable effects at 80% power were 0.07–0.19 in Sharpe ratio and 1.1–1.7 percentage points per year in log growth. Daily returns of every FinRL run were highly correlated with those of equal weight (0.982–0.998). DeepAries runs, which were not judged under the protocol, also correlated at 0.976–0.985 with an equal-weight portfolio of the assets they could hold, with a Sharpe difference of −0.04 (−0.13, +0.06).

These intervals condition on the five seeds and the three windows. The equivalence is specific to this setting (28 assets, 0.1% cost) and is what one would expect from the parameterization described in Section 5.4; it is not a general statement that these algorithms equal 1/N.

## 5.6 A policy that holds what it buys on the first day (exploratory)

The same pattern appeared in a stronger form in the reproduction of Markowitz Meets Bellman. Re-evaluating the released checkpoint reproduced the authors' stored account-value curve exactly. Its deterministic actions were saturated at ±1 with a fixed sign for each asset, so after the initial purchases the portfolio was held unchanged. All five stored run outputs averaged into the reported curve were integer-share positions bought at the first day's close and held to the end of the test period (maximum absolute residual below 10⁻¹¹ USD). Their date-wise mean reproduces the reported metrics exactly, and its Sharpe ratio (2.03) exceeds that of every constituent (1.61–1.81) because the averaged holdings are more diversified.

Which of the policy's maximum-purchase candidates were bought, and in what quantity, was set by the environment's tie-breaking order over asset columns and by the cash constraint. Permuting the asset columns while keeping the policy's input and output fixed yielded Sharpe ratios from 1.24 to 1.96 for the released checkpoint, and none of the 120 orderings exceeded equal weight of the same stocks (2.00). Untrained policies with the same architecture were already saturated but traded on 43–382 days; what training produced was the fixed sign per asset. The released code does not include the knowledge-distillation component that the paper proposes, so these results say nothing about that component. The same check on two other share-based environments, the ensemble strategy and Margin Trader, did not find the first-day buy-and-hold pattern.

## 5.7 The ensemble strategy and its turbulence rule (exploratory)

The ensemble strategy moves to cash when a market turbulence index exceeds a threshold. In the released code the threshold is 140 and is overwritten to 100 and then 90 in later trading periods. With five runs per condition, using 140 throughout lowered the mean Sharpe ratio from 1.01 to 0.79 (difference −0.22; Welch 95% interval −0.44 to −0.003), weak evidence of sensitivity to the threshold, and disabling the rule lowered it to 0.27. The authors' later quantile-based rule gave 0.79, not distinguishable from the released code. No variant approached the reported value of 1.30 (Appendix C.8).

Compared with a daily-rebalanced equal-weight portfolio of the same stocks under the same cost, all five runs had a higher Sharpe ratio (mean 1.01 against 0.44). The difference was concentrated in the first months of 2020: between 19 February and 12 May 2020, equal weight lost 17.9% while each run lost less than 0.5%, consistent with the move to cash. Equal weight with the same turbulence rule and thresholds and no RL policy reached a Sharpe ratio of 1.19, at least as high as each run (1.18 at most), and paired block-bootstrap intervals for the difference contained zero for every run. Over this period, the learned policy was not distinguishable from the rule alone. The thresholds are hard-coded by trading period and the paper does not state how they were chosen, so this comparison is not out of sample. In an extension to the five years after the paper's data, no run exceeded equal weight (mean Sharpe −0.02 against 0.85) or equal weight with the same rule (0.36). The code computes the turbulence index from price levels, whereas Kritzman and Li (2010) define it on returns; with a return-based index and a threshold fixed in advance, equal weight with the rule fell below equal weight in the original period (0.40 against 0.44), so the rule's advantage depended on the code's choices.

## 5.8 The source of WaveCorr's advantage (exploratory)

WaveCorr was the one reproduced method outside the FinRL library and its developers' code. After its verdict, we examined the five reproduced runs. Each analysis was specified before it was computed, but the sequence was chosen as earlier results became known, so the whole analysis is exploratory and does not change the verdict.

**Mean allocation.** Following the decomposition of performance into a static and a dynamic part (Lo, 2008), we compared each run with a constant-rebalanced portfolio (Cover, 1991) holding the policy's mean training-period weights under the code's cost formula. This portfolio reproduced only 13–14% of the policy's advantage over equal weight in annual log growth. The policies were far from fixed, and about 80% of the mean daily gross return came from the covariance between weights and returns. Unlike the FinRL agents and Markowitz Meets Bellman, WaveCorr's advantage was not reproduced by its mean allocation.

**A data misalignment.** The released loader joins the fifty price files by row position, not by date. Two of the files in our run lack three trading days in May 2006, so from that point each of their rows carries the values of a date three trading days later than the other 48 files, over the whole test period and most of the training period. Because the input at each decision date ends two rows before the reward row, the inputs for these two stocks contain their returns on the reward date of the other 48 stocks. In the test period, these same-day returns had correlations of 0.47 and 0.55 with the mean return of the other 48 stocks on that date, against 0.01–0.03 under correct alignment. Information from after the decision time entering the inputs is a form of the data leakage that Kapoor and Narayanan (2023) identify as a common source of irreproducible results.

**Evaluation with aligned inputs.** Restoring the trained networks and changing only the inputs of the two misaligned stocks so that they carry the same dates as the others, without retraining, removed the advantage over equal weight (median retained fraction −0.02; Sharpe ratios 0.12–0.23 against 1.39–1.95 with the original inputs and 0.24 for equal weight on the original data). The same shift applied to the two most heavily weighted aligned stocks retained 0.63–0.76 of the advantage, so part of the fall may reflect sensitivity to changed inputs rather than to the leaked information alone.

**Retraining on aligned data.** Under a protocol fixed before the retraining, after the original verdict was known, we retrained from scratch with the released code and hyperparameters on data in which only the two misaligned files were re-joined by date, with the same five seeds and the unchanged verdict criteria. The mean test Sharpe ratio was 0.24 (seeds 0.12–0.32), outside the tolerance band, against 0.23 for equal weight on the aligned data. With date-aligned data, the reported figures were not reproduced. Retuning the hyperparameters on aligned data, which we did not attempt, might recover part of the gap. Whether the authors' runs included these two files is unknown, because the subset of fifty files depends on file-system order; the result concerns the public code and data as we ran them.

Figure 5.2 sets this evaluation beside the corresponding one for Adaptive DDPG (Section 4.5).

![Before and after](figures/fig_before_after_en.png)

**Figure 5.2.** Test Sharpe ratio of the two papers reproduced under the pre-specified criterion, before and after one change (five seeds, same trained models; exploratory). WaveCorr: the inputs of two files aligned by date, without retraining; policies retrained on aligned data had a mean of 0.24. Adaptive DDPG: the hard-coded sales rule switched off; untrained networks with the rule reached 1.50. Dotted: reported value. Dashed: daily-rebalanced 1/N on the same assets.

A pre-registered diagnostic that evaluates each policy at initialization showed that, for the Relation-Aware Transformer and WaveCorr, untrained policies attained almost none of the advantage over equal weight, so the advantage appeared only after training. Because both models output uniform softmax weights at initialization, their untrained returns correlate 1.00 with equal weight, so this diagnostic adds little to the comparison with equal weight and does not identify the source of the advantage (Appendix C.5).

## 5.9 Comparison with 1/N across the twelve papers (exploratory)

Table 5.4 brings together, for all twelve judged papers, the comparison of our runs with an equal-weight portfolio of the same assets in the paper's test period. The grouping was made after all results were known.

**Table 5.4.** Our runs of released code compared with 1/N on the same assets in the paper's test period ("ahead" means at least 80% of runs).

| Paper | Runs ahead of 1/N | Cost; 1/N | Ahead | Question left open |
|---|---|---|---|---|
| WaveCorr | 5/5 | 0.05%; the code's equal weight | Yes | Inputs of two files misaligned by three trading days |
| Adaptive DDPG | 5/5 | None; daily | Yes | Sales rule hard-coded in the test environment |
| Ensemble strategy | 5/5 | 0.1%; daily | Yes | 1/N with the same cash rule did at least as well |
| HARLF (without sentiment) | 5/5 further meta-agent seeds (verdict: one run) | None; the environment's equal weight | Yes | Meta-agent trained on data that include the test period |
| Relation-Aware Transformer | 5/5 | 0.25%; uniform constant-rebalanced portfolio (UCRP) over 11 coins and cash | Yes | Checkpoint selected on the test period; source unknown |
| Practical DRL | 4/5 | None; daily | Yes | Indeterminate with costs and three test periods |
| DeepAries | 4/10 | 0.01%; daily | No | — |
| MARS (code at publication) | 2/10 Sharpe, 3/10 return | 0.1% (configured; charging not checked); daily | No | — |
| Markowitz Meets Bellman | 0/5 | 0.1%; daily, five stocks | No | — |
| Margin Trader | 0/5 | 0.1%; daily, long-only | No | — |
| AlphaMix+ (2021, 2020, 2019) | 1/5, 1/5, 3/5 (authors' 29-stock data: 3/5, 2/5, 2/5) | None; daily | No | — |
| FinRL (A2C, PPO, DDPG, TD3) | 1/5, 2/5, 3/5, 3/5 | None; daily | No | — |

Six papers were not ahead of equal weight in at least 80% of our runs; with a single change of rule this number lies between five and seven: seven if Practical DRL is charged costs; five if AlphaMix+ is compared with 1/N bought and held (seed means), if the authors' later revision of MARS is judged on return, or if FinRL counts as ahead when a majority of runs is ahead for two of its four algorithms. Several changes together could move it further. Each of the other six left a question open that its return alone could not answer. Margin Trader can trade long and short, and the Relation-Aware Transformer can sell short, whereas their 1/N cannot. Costs and metrics differ between papers, so the rows are not a ranking. An open question does not mean that an advantage is spurious, and "No" does not mean that no advantage exists.

## 5.10 Summary

- Two of three official environments did not charge the configured transaction cost, and in four of thirteen implementations the training signal did not respond to it.
- Under a common protocol, none of the four FinRL algorithms retained an advantage over equal weight. In exploratory diagnostics, the two that lost it did so mainly through the turnover of stochastic prediction, and the two that were indeterminate had become fixed-weight portfolios within the equivalence margin.
- Policies obtained from released code were degenerate in identifiable ways that their summary metrics did not reveal: fixed weights, behaviour indistinguishable from initialization, and, for Markowitz Meets Bellman, first-day buy-and-hold behind the reported curve.
- The ensemble strategy's advantage over equal weight was matched by equal weight under the same turbulence rule. WaveCorr's reproduced advantage depended on the inputs of two misaligned price files, and policies retrained on aligned data did not reach the reported level.
