# Chapter 3. A motivating case: checking the author's own system

---

**Summary.** Before the reproduction study, the author built a reinforcement-learning allocation system for 44 cryptocurrency pairs. Its final configuration earned +8.73% with a Sharpe ratio of 2.60 in the test period, against −0.81% and 0.26 for equal weight. This chapter reports the checks that this result did not survive. The training seed mattered more than the design; most of the test result was reproduced by equal weight held along the policy's exposure path; about two thirds of the reported log growth came from the portfolio held at the start of the evaluation; and in a period not used for any decision, evaluated once under a rule fixed beforehand, the policy fell behind both benchmarks with the same exposure. These are the problems that the reproduction study of Chapters 4 and 5 looks for in published work. The development of the system and the remaining checks are given in Appendix B.

---

## 3.1 The system and its result

**Data and environment.** The universe consists of 44 USDT spot pairs on Binance, chosen by trading volume at the time of data collection. Five-minute bars from January 2021 to mid-July 2026 were collected and the portfolio is rebalanced every 30 minutes. Policies were trained on calendar year 2025, with its fourth quarter used for validation, and tested on the first half of 2026 (9,319 rebalancing steps). Each asset is represented by a 64-dimensional embedding from a fixed encoder that combines a frozen Chronos encoder (Ansari et al., 2024) with a small graph encoder over the asset's own features. The environment charges a proportional cost of 0.1% on turnover measured against the drifted holdings, so that equal weight pays to rebalance back to its target, as in Jiang et al. (2017). Agents are trained with PPO (Stable-Baselines3) under one fixed set of hyperparameters.

**Design.** The starting point was a hierarchical structure ported from EarnHFT (Qin et al., 2024): a pool of agents trained under different risk preferences $\beta$ and a router that chooses among them. Two later changes produced most of the improvement. The first was damping at execution time, $w_t = (1-\alpha)\,w_{t-1} + \alpha\,\mathrm{softmax}(a_t)$ with $\alpha = 0.01$, which reduced turnover and hence cost. The second was a sparse action: the policy keeps the ten assets with the highest scores and scales the portfolio by an exposure gate, holding the remainder in cash. The router contributed nothing; it collapsed onto one agent in every decision of the validation and test periods. The configuration finally selected, by the highest validation Sharpe ratio, was the $\beta=30$ agent alone with damping.

**Result.** In the test period this configuration returned +8.73% (Sharpe 2.602, maximum drawdown −4.38%), against −0.81% (Sharpe 0.255, maximum drawdown −40.46%) for equal weight rebalanced every step with the same cost. In validation it returned +2.98% (Sharpe 0.653) against −32.56% for equal weight. These are single-seed development results. Several design choices along the way were made after test-period results had been seen (Appendix B.3), and every evaluation started fully invested in equal weight. The sections below examine what this result rests on.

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

The sign of the test result was fairly stable across seeds; its size and the validation result were not. Thirteen of the sixteen seeds had a negative validation Sharpe ratio, so the property that made the chosen seed stand out, being positive in both periods, held for three seeds. The chosen seed was the second-best of the sixteen in both periods, and the correlation between validation and test Sharpe ratios across seeds was 0.36. The Deflated Sharpe Ratio (Bailey and López de Prado, 2014) of the chosen seed, which corrects for the sixteen trials, was 0.707, below the conventional threshold of 0.95. A block-bootstrap 95% interval for its test Sharpe ratio, [−0.95, 5.43], includes zero, as do the intervals of the other agents in the pool, so the selection among agents rested on differences within sampling noise (Appendix B.7).

## 3.3 Exposure and asset choice

Because of the gate and the damping, the policy held on average 10.4% of the portfolio in risky assets in the test period and 20.9% in validation. Two benchmarks with the same accounting separate exposure from asset choice: equal weight scaled to the policy's average exposure, and equal weight scaled to the policy's exposure at every step (Table 3.2).

**Table 3.2.** The chosen policy against exposure-matched equal weight.

| | Val. return | Val. Sharpe | Test return | Test Sharpe | Test max. drawdown |
|---|---|---|---|---|---|
| Policy ($\beta=30$) | +2.98% | 0.653 | +8.73% | 2.602 | −4.38% |
| Equal weight, fully invested | −32.56% | −0.459 | −0.81% | 0.255 | −40.46% |
| Equal weight × average exposure | −4.41% | −0.483 | +0.54% | 0.203 | −5.06% |
| Equal weight × policy's exposure path | +0.32% | 0.230 | +6.48% | 1.998 | −4.60% |

The low drawdown came from low exposure: a constant 10.4% in equal weight already has a test drawdown of −5.06%. Equal weight held along the policy's exposure path reached a test Sharpe ratio of 1.998, against 2.602 for the policy, so asset choice added about 0.6 to the Sharpe ratio and 2.3 percentage points to the return. The scores the policy used to choose its ten assets had a mean rank correlation with next-period returns between 0.001 and 0.005 across the four agents of the pool, which is consistent with a small contribution from asset choice. Further baselines, the fee sensitivity and a survivorship check are reported in Appendices B.4 and B.8.

## 3.4 The evaluation start state

Every evaluation above began fully invested in equal weight. With $\alpha = 0.01$ the policy moves only 1% of the way toward its target at each step, so the initial holding decays slowly and its returns over the first days are credited to the policy. Starting the same policy from its own holdings after a two-week warm-up on the preceding data lowered the test return from +8.73% to +2.86% (Sharpe 2.60 to 1.03) and the validation return from +2.98% to −0.08%. An exact decomposition of the test-period log growth, 8.37 log percentage points under the original start, attributes 5.55 points, about two thirds, to the start state, 0.97 to static exposure, 0.41 to the timing of exposure, 1.76 to asset choice and −0.32 to costs. The exposure path of Table 3.2 itself begins at full investment, so this effect and the exposure-path result describe largely the same returns rather than two separate sources.

Whether this was a peculiarity of one window was then tested with three hypotheses fixed in advance, using only saved models and none of the unseen period:

- **H1 (inertia).** Across the eight combinations of four agents and two periods, the start-state effect at $\alpha = 0.01$ exceeds that at $\alpha = 1$ in magnitude in at least seven. *Supported, 8 of 8.* At $\alpha = 1$ the effect was about the cost of one rebalancing (−0.08 to −0.10 log percentage points); at $\alpha = 0.01$ it was +2.5 to +5.5.
- **H2 (timing).** Over 28-day windows moved in steps of seven days, the effect correlates with the equal-weight return of the window's first seven days at $r \geq 0.7$. *Supported, $r = 0.861$ over 34 windows.* The effect averaged −0.88 points and was positive in 41% of windows.
- **H3 (architecture).** For three policies without explicit inertia (single PPO, EIIE and LSRE-CAAN), the effect is smaller than that of the damped agent in at least five of six cases. *Supported, 6 of 6.*

The start state is therefore not a bias in one direction. It adds variance whose sign follows the market's early movement and whose size grows with the policy's inertia; in the two windows used for selection and testing, the market rose early enough that the equal-weight start added several points. The same test was applied to three published code bases (four implementations): the EIIE and EI3 agents of FinRL's portfolio-optimization environment, a code path different from the FinRL agents evaluated in Chapter 5, WaveCorr and the original EIIE code. Their trained policies showed no learned inertia, and the effect was about the cost of one initial rebalancing (Appendix B.5). The Relation-Aware Transformer could not be measured, and the other published code bases were not tested.

## 3.5 The unseen period

The data used in development end in mid-July 2026. The period from 14 July to 26 October 2026 had not been used to train the encoder or the agents, to choose any setting of this policy, or in any of the checks of this policy above; some exploratory experiments on other policies (Appendix B.8) used data that extend into August 2026. A pre-specified consistency check of the new data initially failed because of a re-saved encoder file; the file used throughout development, for which the check passed, was substituted before any held-out output was produced, a recorded deviation. It was evaluated once under rules registered before the data were processed: the chosen agent with $\alpha = 0.01$, the top-10 action, a fee of 0.1% and a two-week warm-up; comparisons with (a) BTC and (b) equal weight over the 44 pairs, each held along the policy's own exposure path; and the decision rule that the policy's advantage over the same exposure is reported as maintained only if its total return exceeds both (a) and (b).

BTC rose by about 28% over the period. The policy returned −0.32%, against +2.47% for (a) and +2.03% for (b). Under the pre-registered rule, the advantage over the same exposure was not maintained. Among the four agents of the pool, $\beta=30$ ranked last in this period. This is a single period of about three months, so it does not show that the policy has no value under all conditions. It does show that the comparison that had looked favorable in development did not hold in the first period that played no part in building or choosing the policy.

## 3.6 What this case motivates

By the end of these checks, each element of the original result had a reading other than a learned advantage. The chosen seed was favorable. The selection among agents was within sampling noise. Most of the test result was reproduced by equal weight held along the policy's small, slowly decaying exposure. About two thirds of the reported log growth came from the initial holding. The residual attributed to asset choice did not carry into the unseen period. None of these problems was visible in the headline comparison with fully invested equal weight, and each was found only by running the system again under changed conditions: other seeds, other benchmarks, another start and another period.

A reader of a published paper usually has only the headline comparison. These problems need not be specific to cryptocurrency or to the author's design, and whether they affect published results cannot be settled by reading the papers. The rest of the thesis therefore asks two questions of published reinforcement-learning portfolio methods. When their official code is run, are the reported results reproduced (Chapter 4)? And do their advantages over simple allocation survive a common evaluation with the same data, costs and benchmarks for every method (Chapter 5)?
