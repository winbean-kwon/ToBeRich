# Chapter 3. A motivating case: checking our own system

---

Before the reproduction study, we built an RL allocation system for 44 cryptocurrency pairs. Its final configuration earned +8.73% with a Sharpe ratio of 2.60 in the test period, against −0.81% and 0.26 for equal weight. The result did not survive the checks reported below. The result depended strongly on the training seed, about two thirds of the log growth came from the portfolio held at the start of the evaluation, and in a period not used in development the policy did not keep its advantage. Chapters 4 and 5 look for these problems in published work. Further details of the system are given in Appendix B.

---

## 3.1 The system and its result

**System.** The system allocates across 44 cryptocurrency pairs on Binance and rebalances every 30 minutes, at a cost of 0.1% on turnover that equal weight also pays when it rebalances. Policies were trained with PPO on 2025, with its fourth quarter used for validation, and tested on the first half of 2026 (9,319 rebalancing steps). At each step the policy keeps the ten assets with the highest scores and moves only a small step toward its target, $w_t = (1-\alpha)\,w_{t-1} + \alpha\,\mathrm{softmax}(a_t)$ with $\alpha = 0.01$, which reduced turnover and cost. Of four agents trained under different risk preferences $\beta$, the one with the highest validation Sharpe ratio ($\beta=30$) was selected. The data, the state representation and the sequence of designs are described in Appendix B.1.

**Result.** In the test period this configuration returned +8.73% (Sharpe 2.602, maximum drawdown −4.38%), against −0.81% (Sharpe 0.255, maximum drawdown −40.46%) for equal weight rebalanced every step with the same cost. In validation it returned +2.98% (Sharpe 0.653) against −32.56% for equal weight. These are single-seed development results. Several design choices were made after test-period results had been seen (Appendix B.1), and every evaluation started fully invested in equal weight. The sections below examine what this result rests on.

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

The sign of the test result mostly held across seeds, but its size and the validation result did not. Thirteen of the sixteen seeds had a negative validation Sharpe ratio, so the property that made the chosen seed stand out, being positive in both periods, held for three seeds. The chosen seed was the second-best of the sixteen in both periods, and the correlation between validation and test Sharpe ratios across seeds was 0.36. Its Deflated Sharpe Ratio (Bailey and López de Prado, 2014), which corrects for the sixteen trials, was 0.707, below the conventional threshold of 0.95. A block-bootstrap 95% interval for its test Sharpe ratio, [−0.95, 5.43], includes zero, as do the intervals of the other agents, so the selection among agents rested on differences within sampling noise (Appendix B.4).

## 3.3 The evaluation start state

Every evaluation above began fully invested in equal weight. With $\alpha = 0.01$ the policy moves only 1% of the way toward its target at each step, so the equal-weight portfolio held on the first day remains largely in place for weeks, and if the market rises in that time the gain is credited to the policy.

To measure this effect, we ran the same policy on the two weeks before the test period (a warm-up) so that it started the test from its own holdings. The test return fell from +8.73% to +2.86% (Sharpe 2.60 to 1.03) and the validation return from +2.98% to −0.08%. Of the test-period log growth under the original start, 8.37 log percentage points, 5.55 points (about two thirds) came from the start state (Appendix B.3).

Whether this was a coincidence of one period was then tested with three pre-specified hypotheses, using saved models and none of the unseen period:

- **H1 (larger for slower policies).** Comparing each agent run with $\alpha = 0.01$ and with $\alpha = 1$ (moving straight to the target each time), the effect is larger at $\alpha = 0.01$ in at least seven of the eight combinations of four agents and two periods. *Supported, 8 of 8.* At $\alpha = 1$ the effect was about the cost of one rebalancing (−0.08 to −0.10 log percentage points). At $\alpha = 0.01$ it was +2.5 to +5.5.
- **H2 (follows the market just after the start).** The effect follows the equal-weight return of the first days of the evaluation. *Supported, $r = 0.861$ over 34 four-week windows* (details in Appendix B.3).
- **H3 (small without inertia).** For three policies without damping (single PPO, EIIE and LSRE-CAAN), the effect is smaller than for the damped agent in at least five of six comparisons. *Supported, 6 of 6.*

The start-state effect therefore does not always favour the policy. It raises performance when the market rises just after the start and lowers it when the market falls, and it grows the more slowly the policy moves. In our validation and test periods the market rose early, which added several percentage points.

Published policies could have the same problem if they also move slowly towards their targets. We tested three code bases: FinRL's portfolio-optimization environment with its EIIE and EI3 agents (a different code path from the FinRL agents of Chapter 5), WaveCorr, and the original EIIE code. None of the trained policies moved slowly, and the start changed their results by about the cost of the first rebalancing (Appendix B.3). The Relation-Aware Transformer could not be measured within the available compute. The other judged code bases were not tested, because each would need its own retraining or saved models. The effect can be large only for policies that move slowly towards their targets.

## 3.4 The unseen period

All the results above come from periods used to build and choose this policy. To see whether the advantage holds in a period unconnected to that process, the period from 14 July to 26 October 2026 was kept out of development entirely (the unseen period). The evaluation method and decision rule were fixed before the data were processed, and the evaluation was run once (one recorded deviation is described in Appendix B.5). The chosen agent was run with $\alpha = 0.01$, the top-10 action, a fee of 0.1% and a two-week warm-up, and compared with two benchmarks fixed in advance, (a) BTC and (b) equal weight over the 44 pairs, each holding the same amount of cash as the policy at every step. The advantage would count as maintained only if the policy's total return exceeded both (a) and (b).

BTC rose by about 28% over the period. The policy returned −0.32%, against +2.47% for (a) and +2.03% for (b). Under the pre-specified rule, the advantage was not maintained. One period of about three months cannot show that the policy has no value in other conditions, but the comparison that had looked favourable in development did not hold in the first period unconnected to development.

## 3.5 The questions this case leaves

No part of the original result could be shown to be due to training, and none of these problems was visible in the headline comparison of the policy with fully invested equal weight. Each appeared only when the system was run again with another seed, benchmark, start or period.

These problems need not be specific to cryptocurrency or to our design. The remaining chapters therefore put the three questions of Section 1.2 to published RL portfolio methods. Does their official code regenerate the reported result (Chapter 4)? Do they exceed equal weight with the same data, costs and benchmarks (Chapter 5)? Is any remaining advantage due to training (Chapter 5, exploratory)?
