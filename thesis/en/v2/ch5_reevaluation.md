# Chapter 5. Reevaluation of official code

---

Two of three official environments did not charge their configured transaction cost. Under a common protocol, none of the four FinRL algorithms retained an advantage over equal weight. Exploratory diagnostics found policies with fixed weights or with the behaviour of an untrained policy, a policy that bought on the first day and held behind one reported curve, an advantage matched by equal weight under the same turbulence rule, and an advantage that depended on misaligned inputs. Sections 5.2 and 5.8 concern step B of the checklist (is the evaluation valid), Sections 5.3, 5.5 and 5.9 step C (is it better than 1/N), and Sections 5.4, 5.6 and 5.7 step D (is the advantage due to training).

---

## 5.1 Methods

### 5.1.1 Checking the transaction cost

The cost check asks two questions. (1) In evaluation, is the configured cost actually deducted from returns? If not, the reported figures are zero-cost results whatever rate was configured. (2) In training, does the learning signal (reward or loss) change with the cost? If not, the policy learns as though trading were free, even when evaluation charges the cost, and may trade too often. The two answers can differ (MASA in Section 5.2 is such a case).

For (1), we first predicted from the code whether, and how, each official environment charges the cost. We then fed the unmodified environment three fixed sequences of trades (holding equal weights, switching back and forth between two non-overlapping sets of assets, and buying everything when starting from cash) and compared the cost actually deducted with a hand calculation, $c\,\sum_i |w_{t,i} - \tilde w_{t-1,i}|$, that is, the rate times the total change between the new weights and the previous weights after price movements ($\tilde w_{t-1}$).

For (2), which was pre-registered, we compared the learning signal at a cost of 0.01 and at zero, on synthetic prices and without training (thresholds in Appendix C.12).

### 5.1.2 The common protocol

To see whether reproduced methods exceed equal weight under fair conditions, the same conditions were applied to every method. The targets were the four FinRL algorithms. The protocol was later extended, under a separate pre-registration, to Practical DRL and WaveCorr (Section 5.3).

- **Cost.** An environment that charges its configured cost correctly (in the checks of Section 5.1.1, the cost enters both rewards and returns, and the charge is 90–110% of the hand calculation) was left as it is. Otherwise its cost calculation was replaced by the formula of the hand calculation. FinRL, which does not charge its cost, was replaced. The rate is the one configured in each repository (0.1% for FinRL).
- **Start.** Policy and baselines start from cash and pay for the first purchase.
- **Test windows.** For FinRL, the paper's test year (W0: July 2020–June 2021) and the two years before it (W1: July 2018–June 2019; W2: July 2019–June 2020), each trained on all data from 2009 to the day before the window.
- **Seeds.** Five per algorithm and window.
- **Baseline.** A daily-rebalanced equal-weight portfolio of all assets in the environment under the same cost. Monthly-rebalanced and buy-and-hold equal weight were used as sensitivity analyses.
- **Training conditions.** (a) The original code; (b) retraining with the corrected cost at the configured rate (primary); (c) retraining at a higher rate (0.2%). Hyperparameters were not retuned.

The measure Δ is the difference in annualized log growth between a policy and the baseline. A window counts as an *advantage* or a *disadvantage* when at least four of five seeds have Δ of the same sign, and as *indeterminate* otherwise. A method *retains* its advantage if W0 and at least two of the three windows are advantages, *loses* it if W0 or at least half of the windows are disadvantages, and is *indeterminate* otherwise. A method whose median |Δ| across seeds is below 2 percentage points per year in every window is also marked *small difference*. This label does not affect the classification. In a calibration (Appendix A.5), the rule requiring four of five seeds accepted up to 37% of portfolios without skill. A stricter rule could only make an advantage harder to establish, so it would not turn any result below into a retained advantage.

### 5.1.3 Effect sizes

After the classifications were known, we added 95% intervals for the FinRL differences from daily equal weight in Sharpe ratio (ΔSR) and annualized log growth (ΔG), averaged over windows and seeds. As an equivalence margin we used the smallest advantage over the index that the original FinRL paper presents (δ_G = 2.36 percentage points per year, δ_SR = 0.09). A difference smaller than this is treated as no difference. A result is *superior* or *inferior* if the adjusted p-value is below 0.05, *equivalent* if the interval lies within the margin, and *undetermined* otherwise (method in Appendix C.12).

### 5.1.4 Exploratory analyses

Two further analyses were made after the confirmatory results. First, we examined what the trained policies do: whether actions are stuck at the ends of the allowed range, how much the weights change from day to day, and how the policy differs from an untrained one with the same seed. Second, we changed one documented element of the released code (such as a hard-coded threshold or the date alignment of an input file) and compared it with the unchanged code using Welch (1947) intervals.

## 5.2 Do the implementations charge the configured transaction cost?

Table 5.1 gives the result of question (1) for the official environments of DeepAries, AlphaMix+ and FinRL. MARS was not checked.

**Table 5.1.** Transaction cost charged by the official environments.

| Implementation | Configured cost | Is the cost charged? | Agreement with the hand calculation |
|---|---|---|---|
| FinRL portfolio environment | 0.1% | No: rewards and returns are identical to those at zero cost | — |
| AlphaMix+ | 0.1% | No: the configured rate is read but never enters the return | — |
| DeepAries | 0.01% | Yes | No: the charge uses the target of two steps earlier, and the first purchase is charged one step late |

The DeepAries deviation changed annual log growth by less than 0.12 percentage points for every seed, so it does not explain the DeepAries reproduction gap.

**Does the training signal respond to the cost? (pre-registered)** We checked the nine judged code bases that configure a transaction cost. Adaptive DDPG, Practical DRL and HARLF configure none. Because the check needs no training, we added four further official implementations: TradeMaster, the PGPortfolio fork of Li (2024), EarnMore and MASA. Of the nine judged code bases, seven had a training signal that responded to the cost, and two, the FinRL portfolio environment and AlphaMix+, did not. Of the four added implementations, TradeMaster and the PGPortfolio fork responded, and EarnMore (Zhang et al., 2024) and MASA did not. FinRL, AlphaMix+ and EarnMore deduct the cost neither in training nor in evaluation. MASA deducts it in evaluation only. The implementations that responded are listed in Appendix C.12. The check shows whether the training signal responds to the cost. Whether the trained policy trades less is a separate question.

## 5.3 FinRL under the common protocol

Each FinRL algorithm was retrained with five seeds in three one-year windows, starting from cash and charged 0.1% under the corrected cost calculation (Table 5.2, Figure 5.1).

**Table 5.2.** Δ (percentage points per year, seed median) against daily-rebalanced equal weight, 0.1% cost.

| Algorithm | W0 | W1 | W2 | Outcome |
|---|---|---|---|---|
| A2C | −11.63 (disadv.) | −9.79 (disadv.) | −10.98 (disadv.) | Lost |
| PPO | −11.43 (disadv.) | −11.02 (disadv.) | −14.38 (disadv.) | Lost |
| DDPG | +0.36 (indet.) | +0.74 (adv.) | −1.46 (indet.) | Indeterminate; small difference |
| TD3 | +0.88 (indet.) | +0.48 (adv.) | −3.15 (indet.) | Indeterminate |

![Figure 5.1](figures/fig2_finrl_delta.png)

**Figure 5.1.** FinRL under the common protocol: Δ for each of five seeds (dots) and the seed median (bar), by algorithm and window, against daily-rebalanced equal weight at 0.1% cost. The label at the right of each row is the window classification.

None of the four algorithms retained an advantage over equal weight. Two lost it and two were indeterminate. The classifications did not change under the higher cost or the original training code, nor, for A2C and PPO, with the alternative equal-weight baselines.

**Two further methods.** Under a separate pre-registration, the protocol was extended to Practical DRL and to WaveCorr on date-aligned data (Appendix C.6). Practical DRL was indeterminate in each of three windows, with differences below 2 percentage points per year. WaveCorr exceeded equal weight only in the original test period and fell behind it in the two earlier windows (about 2010–2011 and 2012–2013), so it was classified as having lost its advantage. Each window is trained only on data before it, so the earlier windows have less training data, and the result cannot separate dependence on the original test period from the shorter training data.

## 5.4 What the FinRL policies do (exploratory)

**Fixed portfolios (DDPG, TD3).** In every stored DDPG and TD3 evaluation run, every action lay on the boundary of the action space, and the target weights were identical on every day after the first. The policies had become fixed-weight portfolios that do not respond to their inputs. Because the environment passes actions in [0, 1] through a softmax, each of 28 weights is confined to [1.34%, 9.15%], so such a portfolio differs only moderately from equal weight. Untrained policies with the same seeds did not show this pattern, so the fixed portfolios arise during training. Further details of these diagnostics are given in Appendix C.3.

**An untrained policy (PPO).** The distribution of PPO actions matched that of the library's initial policy (mean action 0.314 against a theoretical 0.316), and untrained policies with the same seeds gave the same summary statistics to within 10⁻⁶. Training moved the PPO policy negligibly from its initialization.

**Sampling at prediction time (A2C, PPO).** The official tutorial predicts with stochastic actions, which produces an average daily turnover of about 0.40 (A2C) and 0.46 (PPO), against about 0.01 for DDPG and TD3. At 0.1% cost, this turnover costs about 10–11 percentage points per year, most of the A2C and PPO deficit. With deterministic prediction the large deficit disappears, but no advantage appears. A2C becomes indeterminate and PPO remains lost, both with differences below 2 percentage points per year.

**Relation to the reproduced claim.** In the paper's window, a deterministic PPO policy that is in effect daily-rebalanced equal weight earns 36.78% per year at zero cost, above the Dow Jones Industrial Average (34.07%) and within the tolerance band of the reported PPO value. The paper's comparison does not include equal weight. The reproduced advantage over the index is therefore consistent with an allocation close to equal weight having outperformed the index in that year. This uses the same model and window and so is not an independent test.

## 5.5 Effect sizes and detectable differences

**Table 5.3.** FinRL against daily-rebalanced equal weight, 0.1% cost (95% intervals).

| Algorithm | ΔSR | Category | ΔG (pp/yr) | Category |
|---|---|---|---|---|
| A2C | −0.58 (−0.68, −0.48) | Inferior | −10.7 (−11.8, −9.6) | Inferior |
| PPO | −0.66 (−0.77, −0.54) | Inferior | −12.3 (−13.5, −11.1) | Inferior |
| DDPG | +0.02 (−0.04, +0.08) | Undetermined | +0.06 (−0.9, +1.0) | Equivalent |
| TD3 | +0.01 (−0.06, +0.08) | Undetermined | −0.18 (−1.4, +1.0) | Equivalent |

A2C and PPO are inferior to equal weight on both measures. For DDPG and TD3, the difference in log growth lies within the equivalence margin and the Sharpe difference is undetermined. Daily returns of every FinRL run correlated 0.982–0.998 with those of equal weight.

The equivalence holds only for this setting (28 assets, 0.1% cost), where it follows from the weight range described in Section 5.4.

## 5.6 A policy that holds what it buys on the first day (exploratory)

The same pattern appeared in a stronger form in Markowitz Meets Bellman. No rule in its code forces purchases or sales. The pattern comes from what the policy learned and from how the environment trades. The environment trades whole shares. An action of +1 for a stock means "buy as many shares as allowed" and −1 means "sell all shares held". The trained policy gave the same action every day whatever its input, +1 for some stocks and −1 for the others. On the first day it therefore bought the "+1" stocks, in the order of the environment's columns, until the cash ran out. From then on there was no cash left to buy more, and the "−1" stocks were never held, so every later action left the portfolio unchanged. In effect, the policy bought on the first day and held.

Reevaluating the released checkpoint reproduced exactly the curve of account value stored by the authors. All five stored runs averaged into the reported curve were such purchases on the first day, held to the end of the test period (maximum absolute residual below 10⁻¹¹ USD). The reported Sharpe ratio (2.03) is that of their mean on each date, which is higher than that of each run (1.61–1.81) because the averaged holdings are more diversified.

Which stocks were bought, and how many shares, was thus set by the column order and the remaining cash. Market data played no part. Reordering the columns alone gave Sharpe ratios from 1.24 to 1.96, and none of the 120 orderings exceeded equal weight of the same stocks (2.00). Training produced only a fixed sign, buy or sell, for each stock. Untrained policies of the same architecture also gave actions of ±1 but kept trading for 43 to 382 days (Appendix C.12). The ensemble strategy and Margin Trader, which also trade in shares, did not show this pattern.

## 5.7 The ensemble strategy and its turbulence rule (exploratory)

The ensemble strategy moves to cash when a market turbulence index exceeds a threshold. In the released code the threshold is 140 and is overwritten to 100 and then 90 in later trading periods. With five runs per condition, using 140 throughout lowered the mean Sharpe ratio from 1.01 to 0.79 (difference −0.22; Welch 95% interval −0.44 to −0.003), weak evidence of sensitivity to the threshold, and disabling the rule lowered it to 0.27. The quantile-based rule that the authors added later gave 0.79, which could not be distinguished from the released code. No variant approached the reported value of 1.30 (Appendix C.8).

Against daily-rebalanced equal weight of the same stocks under the same cost, all five runs had a higher Sharpe ratio (mean 1.01 against 0.44). The difference came from early 2020. Between 19 February and 12 May 2020, equal weight lost 17.9% while each run lost less than 0.5%, consistent with the move to cash. Equal weight with the same turbulence rule and no RL policy reached 1.19, at least as high as every run (1.18 at most). Over this period, the learned policy was not distinguishable from the rule alone. The thresholds are hard-coded and the paper does not say how they were chosen, so this is not an out-of-sample comparison. Further checks are in Appendix C.8.

## 5.8 The source of WaveCorr's advantage (exploratory)

After WaveCorr's verdict we examined its five runs. The order of analyses was chosen as results became known.

**Mean allocation.** Following the decomposition of performance into a static and a dynamic part (Lo, 2008), we compared each run with a constant-rebalanced portfolio (Cover, 1991) holding the policy's mean training-period weights under the code's cost formula. This portfolio reproduced only 13–14% of the policy's advantage over equal weight in annual log growth. The policies were far from fixed, and about 80% of the mean daily gross return came from the covariance between weights and returns. Unlike the FinRL agents and Markowitz Meets Bellman, WaveCorr's advantage was not reproduced by its mean allocation.

**A data misalignment.** The released loader joins the fifty price files by row position and does not match their dates. Two files in our run lack three trading days in May 2006, so from then on their rows carry dates three trading days later than the other 48. As a result, the inputs for these two stocks contain their returns on the very day the other 48 stocks' rewards are earned (correlation with the other stocks' mean return 0.47 and 0.55, against 0.01–0.03 when aligned). This is a form of data leakage, information from after the decision entering the inputs (Kapoor and Narayanan, 2023).

**Evaluation with aligned inputs.** Restoring the trained networks and changing only the inputs of the two misaligned stocks so that they carry the same dates as the others, without retraining, removed the advantage over equal weight (median retained fraction −0.02, where the retained fraction is the advantage over equal weight in annual log growth with aligned inputs divided by that with the original inputs; Sharpe ratios 0.12–0.23 against 1.39–1.95 with the original inputs and 0.24 for equal weight on the original data). The same shift applied to the two most heavily weighted aligned stocks retained 0.63–0.76 of the advantage, so part of the fall may reflect sensitivity to changed inputs rather than to the leaked information alone.

**Retraining on aligned data.** Under a pre-specified protocol, we retrained with the released code and hyperparameters on data in which only the two files were aligned by date. The mean test Sharpe ratio was 0.24 (seeds 0.12–0.32), outside the tolerance band, against 0.23 for equal weight. The reported figures were not reproduced. Whether the original runs included these two files is unknown, because the choice of fifty files depends on file-system order.

Figure 5.2 sets this evaluation beside the corresponding one for Adaptive DDPG (Section 4.5).

![Before and after](figures/fig_before_after_en.png)

**Figure 5.2.** Test Sharpe ratio of the two papers reproduced under the pre-specified criterion, before and after one change (five seeds, same trained models). WaveCorr: the inputs of two files aligned by date, without retraining. Policies retrained on aligned data had a mean of 0.24. Adaptive DDPG: the hard-coded sales rule switched off. Untrained networks with the rule reached 1.50. Dotted: reported value. Dashed: daily-rebalanced 1/N on the same assets.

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
| AlphaMix+ (2021, 2020, 2019) | 1/5, 1/5, 3/5 | None; daily | No | — |
| FinRL (A2C, PPO, DDPG, TD3) | 1/5, 2/5, 3/5, 3/5 | None; daily | No | — |

ᵃ Seven if Practical DRL is charged costs. Five if AlphaMix+ is compared with 1/N bought and held (seed means), if the later revision of MARS by its authors is judged on return, or if FinRL counts as ahead when a majority of runs is ahead for two of its four algorithms. Several changes together could move it further.

Six papers were not ahead of equal weight in at least 80% of our runs. With any single change of rule, this number lies between five and seven.ᵃ Each of the other six left a question open that its return alone could not answer. Margin Trader can trade long and short, and the Relation-Aware Transformer can sell short, whereas their 1/N cannot. Costs and metrics differ between papers, so the rows are not a ranking. An open question does not mean that an advantage is spurious, and "No" does not mean that no advantage exists.
