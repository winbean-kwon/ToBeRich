# Chapter 3. A motivating case: checking the author's own system

---

Before the reproduction study, the author built an RL allocation system for 44 cryptocurrency pairs. Its final configuration earned +8.73% with a Sharpe ratio of 2.60 in the test period, against −0.81% and 0.26 for equal weight. This chapter reports the checks that this result did not survive. The training seed affected the result more than the design did. Most of the test result was also obtained by equal weight held along the policy's exposure path, and about two thirds of the log growth came from the portfolio held at the start of the evaluation. In a period not used in development, the policy fell behind both benchmarks with the same exposure. Chapters 4 and 5 look for these problems in published work. The development of the system and the remaining checks are given in Appendix B.

---

## 3.1 The system and its result

**Data and environment.** The universe consists of 44 USDT spot pairs on Binance, chosen by trading volume at the time of data collection. Five-minute bars from January 2021 to mid-July 2026 were collected, and the portfolio is rebalanced every 30 minutes. Policies were trained on calendar year 2025, with its fourth quarter used for validation, and tested on the first half of 2026 (9,319 rebalancing steps). Each asset is represented by a 64-dimensional vector from a fixed encoder that combines a frozen pretrained Chronos encoder (Ansari et al., 2024) with a small graph encoder over that asset's own features. The environment charges a cost of 0.1% on turnover measured against the holdings after price changes, so that equal weight also pays each time it rebalances back to its target, as in Jiang et al. (2017). Agents are trained with PPO (Stable-Baselines3) under one fixed set of hyperparameters.

**Design.** The starting point was a hierarchical structure taken from EarnHFT (Qin et al., 2024), with several agents trained under different risk preferences $\beta$ and a router that chooses among them. Two later changes produced most of the improvement. The first was damping at execution time, $w_t = (1-\alpha)\,w_{t-1} + \alpha\,\mathrm{softmax}(a_t)$ with $\alpha = 0.01$, which makes the policy move only a small step toward its target each time and so reduced turnover and cost. The second was a sparse action, in which the policy keeps the ten assets with the highest scores, an exposure gate sets the share invested, and the remainder is held in cash. The router contributed nothing. It chose the same agent in every decision of the validation and test periods. The configuration finally selected, by the highest validation Sharpe ratio, was the $\beta=30$ agent alone with damping.

**Result.** In the test period this configuration returned +8.73% (Sharpe 2.602, maximum drawdown −4.38%), against −0.81% (Sharpe 0.255, maximum drawdown −40.46%) for equal weight rebalanced every step with the same cost. In validation it returned +2.98% (Sharpe 0.653) against −32.56% for equal weight. These are single-seed development results. Several design choices were made after test-period results had been seen (Appendix B.3), and every evaluation started fully invested in equal weight. The sections below examine what this result rests on.

## 3.2 Training seeds and statistical uncertainty

The final configuration was retrained with fifteen further seeds, with the architecture, training budget and $\alpha$ held fixed (Table 3.1).

**Table 3.1.** The final configuration under sixteen training seeds (Sharpe ratios).

| | Validation | Test |
|---|---|---|
| Chosen seed | 0.653 | 2.602 |
| Seeds with positive Sharpe ratio | 3 of 16 | 13 of 16 |
| Seeds above equal weight | 4 of 16 | 12 of 16 |
| Mean (16 seeds) | −0.651 | 1.073 |
| Equal weight | −0.459 | 0.255 |

The sign of the test result mostly held across seeds, but its size and the validation result did not. Thirteen of the sixteen seeds had a negative validation Sharpe ratio, so the property that made the chosen seed stand out, being positive in both periods, held for three seeds. The chosen seed was the second-best of the sixteen in both periods, and the correlation between validation and test Sharpe ratios across seeds was 0.36. Its Deflated Sharpe Ratio (Bailey and López de Prado, 2014), which corrects for the sixteen trials, was 0.707, below the conventional threshold of 0.95. A block-bootstrap 95% interval for its test Sharpe ratio, [−0.95, 5.43], includes zero, as do the intervals of the other agents, so the selection among agents rested on differences within sampling noise (Appendix B.7).

## 3.3 Exposure and asset choice

Because of the gate and the damping, the policy invested on average only 10.4% of the portfolio in risky assets in the test period and 20.9% in validation. With so little invested, a comparison with fully invested equal weight cannot tell whether the result came from the choice of assets or from the share invested. We therefore built two benchmarks with the same accounting: equal weight held at the policy's average share invested, and equal weight held at the policy's share invested at every step (Table 3.2).

**Table 3.2.** The chosen policy against equal weight with the same share invested.

| | Val. return | Val. Sharpe | Test return | Test Sharpe | Test max. drawdown |
|---|---|---|---|---|---|
| Policy ($\beta=30$) | +2.98% | 0.653 | +8.73% | 2.602 | −4.38% |
| Equal weight, fully invested | −32.56% | −0.459 | −0.81% | 0.255 | −40.46% |
| Equal weight × average share invested | −4.41% | −0.483 | +0.54% | 0.203 | −5.06% |
| Equal weight × policy's exposure path | +0.32% | 0.230 | +6.48% | 1.998 | −4.60% |

Equal weight held along the policy's exposure path reached a test Sharpe ratio of 1.998, against the policy's 2.602, so the choice of assets added about 0.6 to the Sharpe ratio and 2.3 percentage points to the return, and the low drawdown came mostly from the low share invested (−5.06% for equal weight held at a constant 10.4%). The headline comparison with fully invested equal weight does not show this. The comparison becomes item D3 of the checklist in Chapter 7. Further baselines, the fee sensitivity and a survivorship check are reported in Appendices B.4 and B.8.

## 3.4 The evaluation start state

Every evaluation above began fully invested in equal weight. With $\alpha = 0.01$ the policy moves only 1% of the way toward its target at each step, so the equal-weight portfolio held on the first day remains largely in place for weeks, and if the market rises in that time the gain is credited to the policy.

To measure this effect, we ran the same policy on the two weeks before the test period (a warm-up) so that it started the test from holdings of its own making. Starting the test from cash instead would not remove the problem. The policy would then buy only 1% of its target at each step and stay under-invested for weeks, which lowered the measured result by 0.5–4.0 log percentage points in our periods (Appendix B.5). A warm-up lets the test start from the holdings the policy itself would have had. The test return then fell from +8.73% to +2.86% (Sharpe 2.60 to 1.03) and the validation return from +2.98% to −0.08%. Of the test-period log growth under the original start, 8.37 log percentage points, 5.55 points (about two thirds) came from the start state, 0.97 from the average share invested, 0.41 from the timing of changes in the share invested, 1.76 from asset choice and −0.32 from costs. The exposure-path benchmark of Table 3.2 also starts fully invested, so this effect and the exposure-path result account for largely the same returns in two different ways.

Whether this was a coincidence of one period was then tested with three hypotheses fixed in advance, using saved models and none of the unseen period:

- **H1 (larger for slower policies).** Comparing each agent run with $\alpha = 0.01$ and with $\alpha = 1$ (moving straight to the target each time), the effect is larger at $\alpha = 0.01$ in at least seven of the eight combinations of four agents and two periods. *Supported, 8 of 8.* At $\alpha = 1$ the effect was about the cost of one rebalancing (−0.08 to −0.10 log percentage points). At $\alpha = 0.01$ it was +2.5 to +5.5.
- **H2 (follows the market just after the start).** Over 28-day evaluation windows moved in steps of seven days, the size of the effect correlates with the equal-weight return of the window's first seven days at $r \geq 0.7$. *Supported, $r = 0.861$ over 34 windows.* The effect averaged −0.88 points and was positive in only 41% of windows.
- **H3 (small without inertia).** For three policies without damping (single PPO, EIIE and LSRE-CAAN), the effect is smaller than for the damped agent in at least five of six comparisons. *Supported, 6 of 6.*

The start-state effect therefore does not always favour the policy. It raises performance when the market rises just after the start and lowers it when the market falls, and it grows the more slowly the policy moves. In our validation and test periods the market rose early, which added several percentage points. The same test was applied to three published code bases (four implementations): the EIIE and EI3 agents of FinRL's portfolio-optimization environment (code different from the FinRL agents of Chapter 5), WaveCorr and the original EIIE code. Their trained policies had no inertia, and the effect was about the cost of the first rebalancing (Appendix B.5). The Relation-Aware Transformer could not be measured within the available compute. The other judged code bases were not tested, because each would need its own retraining or saved models. The effect can be large only for policies that move slowly towards their targets.

## 3.5 The unseen period

All the results above come from periods used to build and choose this policy. To see whether the advantage holds in a period unconnected to that process, the period from 14 July to 26 October 2026 was kept out of development entirely (the unseen period). The evaluation method and decision rule were fixed before the data were processed, and the evaluation was run once (one recorded deviation is described in Appendix B.8). The chosen agent was run with $\alpha = 0.01$, the top-10 action, a fee of 0.1% and a two-week warm-up, and compared with (a) BTC and (b) equal weight over the 44 pairs, each held along the policy's own exposure path. The advantage over the same exposure would count as maintained only if the policy's total return exceeded both (a) and (b).

BTC rose by about 28% over the period. The policy returned −0.32%, against +2.47% for (a) and +2.03% for (b). Under the rule fixed in advance, the advantage over the same exposure was not maintained. Among the four agents, $\beta=30$ ranked last in this period. This is a single period of about three months, so it does not show that the policy has no value under all conditions. Still, the comparison that had looked favourable in development did not hold in the first period unconnected to development.

## 3.6 The questions this case leaves

No part of the original result could be shown to be due to training, and none of these problems was visible in the headline comparison of the policy with fully invested equal weight. Each appeared only when the system was run again with another seed, benchmark, start or period.

These problems need not be specific to cryptocurrency or to the author's design. The remaining chapters therefore put the three questions of Section 1.2 to published RL portfolio methods. Does their official code regenerate the reported result (Chapter 4)? Do they exceed equal weight with the same data, costs and benchmarks (Chapter 5)? Is any remaining advantage due to training (Chapter 5, exploratory)?
