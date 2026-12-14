# Appendix B. Further details of our own system

This appendix gives the details of the system of Chapter 3 on which the main text relies: the system and its design (B.1), where its performance comes from (B.2), the evaluation start state (B.3), statistical uncertainty (B.4), further checks (B.5) and whether policies trained with published code adjust slowly (B.6).

## B.1 The system and its design

**Data.** The universe consists of 44 USDT spot pairs on Binance, chosen from an initial set of 50 after excluding pairs with less than six months of history. Five-minute bars from January 2021 to mid-July 2026 were collected, and the portfolio is rebalanced every 30 minutes (six bars). The pairs were chosen by their trading volume at the time of data collection, not at each historical date, which can introduce survivorship bias (Appendix B.5). Policies are trained on 2025 and tested on the first half of 2026 (9,319 rebalancing steps). The fourth quarter of 2025 (4,416 steps) is the validation period and is also part of the training period. The period from mid-July to late October 2026 was not used for any decision and is used once, in Section 3.4.

**Training period.** Training used 2025 only, although the data begin in 2021. A longer period, January 2021 to September 2025, was also tested with sixteen seeds under a comparison fixed in advance, and it did not improve the test result. The mean test Sharpe ratio was 0.96 against 1.07 for the sixteen seeds of Section 3.2. When each evaluation started after a two-week warm-up (Appendix B.3), it was −0.21 against 0.24. Neither difference could be distinguished (Mann–Whitney p = 0.87 and 0.16). The two groups also differ in the encoder and in the minute at which the 30-minute grid starts, so the comparison does not isolate the length of training.

**State.** Each asset is represented by a 64-dimensional embedding from a fixed encoder that combines a frozen pretrained Chronos encoder (Ansari et al., 2024), applied to the closing-price series, with a small graph encoder in the style of MTGNN (Wu et al., 2020) over 20 input features of the same asset (open, high, low, close, volume and 15 technical indicators). The encoder was trained on data up to June 2025, with its checkpoint chosen on July–December 2025, and used no data from the test period. Each embedding uses data up to the current step only. The encoder is held fixed in all experiments, so differences between designs are not due to the encoder.

**Environment.** At step $t$ the agent observes $s_t = [e_{1,t},\dots,e_{N,t},\tilde w_{t-1}]$, where $e_{i,t}$ is the embedding of asset $i$ and $\tilde w_{t-1}$ is the portfolio actually held, that is, the previous target weights after they have drifted with the previous step's returns $\rho_{t-1}$,

$$\tilde w_{t-1,i} = \frac{w_{t-1,i}(1+\rho_{t-1,i})}{1 + w_{t-1}^\top \rho_{t-1}}.$$

The environment charges a proportional cost on the realized turnover, $c_t = \tau \lVert w_t - \tilde w_{t-1}\rVert_1$ with $\tau = 0.001$ (the standard taker fee on Binance), and the reward is the net portfolio return $r_t = w_t^\top \rho_t - c_t$. Because turnover is measured against drifted holdings, equal weight pays the cost of rebalancing back to its target, as in Jiang et al. (2017). Assets without data at a step receive zero weight. The cost model includes neither slippage nor market impact. All agents are trained with PPO (Schulman et al., 2017; Stable-Baselines3; learning rate $3\times10^{-4}$, 1,024 steps per update, batch size 64, ten epochs, $\gamma=0.99$, GAE $\lambda=0.95$, clip range 0.2, entropy coefficient 0.01) for 100,000 environment steps, with one seed per design. Every evaluation in this appendix starts fully invested in equal weight (Appendix B.3).

**Designs.** Table B.1 lists the designs in the order in which they were tried.

- **Single PPO.** A single PPO policy with a softmax over the 44 assets lost most of its capital.
- **v1.** We ported the hierarchical structure of EarnHFT (Qin et al., 2024): four agents trained under different risk preferences $\beta \in \{-90,-30,30,90\}$ and a DQN router that selects among them once a day. The preference $\beta$ entered training only through which market segments were sampled more often, favouring segments in which a preference of that sign would have done well. The signal before costs was weak and was erased by the cost of rebalancing every 30 minutes. Damping the weights at execution time, $w_t = (1-\alpha)\,w_{t-1} + \alpha\,\mathrm{softmax}(a_t)$, reduced that cost.
- **v2.** Damping inside the training environment instead of at execution did not help.
- **v3.** A closer reimplementation with a cash position and selection on validation did not help either.
- **v4.** The form of the action changed. The policy keeps the ten assets with the highest scores, following FreQuant (Jeon et al., 2024), and a gate adapted from DeepClair (Choi et al., 2024) sets the share invested, the remainder being held in cash.

The router collapsed to choosing the $\beta=30$ agent at every decision, so the final configuration is that agent alone with $\alpha = 0.01$.

**Table B.1.** Designs in the test period (first half of 2026, 9,319 steps). Equal weight is rebalanced every step with costs.

| # | Design | Router | Damping | Net return | Sharpe | Max. drawdown |
|---|---|---|---|---|---|---|
| 0 | Equal weight | — | — | −0.81% | 0.255 | −40.46% |
| 1 | Single PPO | — | — | −79.68% | −4.440 | −82.48% |
| 2 | v1: hierarchy, sampling-priority preferences | DQN | — | −32.88% | −1.071 | −50.68% |
| 3 | v1 with execution-time damping | DQN | $\alpha=0.01$ᵃ | +3.76% | 0.403 | −39.25% |
| 4 | v2: damping during training | DQN | in training | −8.02% | 0.006 | −40.85% |
| 5 | v3: cash, validation-based selection | DQN | $\alpha=0.01$ᵇ | −5.23% | 0.102 | −39.51% |
| 6 | v4: top-10 and exposure gate, no damping | DQN | — | −24.79% | −6.524 | −25.21% |
| 7 | v4 with damping | DQN | $\alpha=0.01$ᵃ | +5.97% | 1.231 | −6.50% |
| 8 | v4, retrained router | DQN, collapsed | $\alpha=0.01$ᵇ | +8.73% | 2.602 | −4.38% |
| 9 | $\beta=30$ alone (final) | none | $\alpha=0.01$ᵇ | +8.73% | 2.602 | −4.38% |

ᵃ Chosen on the test period. ᵇ Chosen on the validation period.

The large gains in net return coincided with execution-time damping, which reduced trading cost (rows 2→3 and 6→7), and the fall in drawdown with the gate of the sparse action (rows 3→7). None came from the router. All rows are single-seed results, and in rows 3 and 7 $\alpha$ was chosen on the test period.

**Choosing an agent.** Table B.2 shows the four agents of v4 run alone with $\alpha = 0.01$. The selection rule was the highest validation Sharpe ratio. The rule uses no test information, but the candidates it chooses among were reached through design choices that did (v4, the top ten assets, and $\alpha$ at earlier stages). It selects $\beta=30$, the only agent with a positive Sharpe ratio in both periods, and choosing $\alpha$ on validation gives the same 0.01. The validation quarter was a crash (equal weight −32.56%) and the test half-year was nearly flat, so most agents improve from one to the other. The selection rests on one validation window and one seed (Section 3.2).

**Table B.2.** Agents of the v4 pool run alone ($\alpha = 0.01$).

| $\beta$ | Validation Sharpe | Test Sharpe | Validation return | Test return | Test max. drawdown |
|---|---|---|---|---|---|
| −90 | −0.111 | 0.743 | −2.70% | +5.51% | −10.80% |
| −30 | −1.155 | 0.448 | −7.39% | +3.09% | −14.06% |
| 30 | 0.653 | 2.602 | +2.98% | +8.73% | −4.38% |
| 90 | −0.971 | −1.065 | −13.41% | −17.17% | −30.41% |
| Equal weight | −0.459 | 0.255 | −32.56% | −0.81% | −40.46% |

## B.2 Where the performance comes from

**Exposure.** Because of the gate and the damping, the policy held on average 20.9% of the portfolio in risky assets in validation and 10.4% in the test period. Two benchmarks with the same accounting separate exposure from asset choice: equal weight scaled to the policy's average exposure, and equal weight scaled to the policy's exposure at every step.

**Table B.3.** The chosen policy against exposure-matched equal weight.

| | Val. return | Val. Sharpe | Val. max. drawdown | Test return | Test Sharpe | Test max. drawdown |
|---|---|---|---|---|---|---|
| Policy ($\beta=30$) | +2.98% | 0.653 | −8.62% | +8.73% | 2.602 | −4.38% |
| Equal weight, fully invested | −32.56% | −0.459 | −43.82% | −0.81% | 0.255 | −40.46% |
| Equal weight × average exposure | −4.41% | −0.483 | −9.97% | +0.54% | 0.203 | −5.06% |
| Equal weight × policy's exposure path | +0.32% | 0.230 | −15.74% | +6.48% | 1.998 | −4.60% |

The low drawdown comes from low exposure. A constant 10.4% in equal weight already has a test drawdown of −5.06%. Most of the test-period performance is reproduced by the exposure path. Equal weight held along it reaches a test Sharpe ratio of 1.998, against 2.602 for the policy, so asset choice adds about 0.6 to the Sharpe ratio and 2.3 percentage points to the return. The exposure path, however, begins at full investment, because every evaluation started fully invested in equal weight, and decays slowly from there. This benchmark therefore contains the start-state effect of Appendix B.3, and the result of this paragraph and that of Appendix B.3 describe largely the same returns and are not two separate sources. In validation, asset choice appears to matter more (0.230 against 0.653), but the main pool was trained on that quarter.

**Costs.** Because the damped policy trades little (0.04% of the portfolio per step in the test period), its result is insensitive to the fee. Between 5 and 20 basis points the test Sharpe ratio ranges from 2.665 to 2.477. What limits this policy is not the fee but its exposure and the start of the evaluation.

**Other baselines.** Among rules that involve no learning, cross-sectional momentum (the ten assets with the highest seven-day return, rebalanced daily) earned +97.41% in the test period but −18.21% in validation. Minimum-variance and inverse-volatility portfolios did worse than equal weight in both periods. Two neural allocation architectures from the literature, EIIE (Jiang et al., 2017) and LSRE-CAAN (Li et al., 2023), trained with the same PPO pipeline on raw price windows, stayed close to the equal weight computed in the same evaluation (test Sharpe 0.148 and 0.193 against 0.214). Learned allocations that end up close to equal weight reappear, in published code, in Chapter 5.

## B.3 The evaluation start state

Every evaluation in Appendix B.1 began fully invested in equal weight. With $\alpha = 0.01$, the policy moves only 1% of the way toward its target at each step, so the initial holding decays slowly and its returns over the first days are attributed to the policy. Starting from cash instead would not remove the problem. The policy would then buy only 1% of its target at each step and remain under-invested for weeks, which lowered the measured result by 0.5–4.0 log percentage points in our periods (H1 below). A warm-up lets the test start from the holdings the policy itself would have had. Starting the same policy instead from its own holdings after a two-week warm-up on the preceding data changes the chosen agent's results as follows.

**Table B.4.** The chosen policy under two evaluation starts.

| Start | Val. return | Test return | Test Sharpe |
|---|---|---|---|
| Fully invested in equal weight (Appendix B.1) | +2.98% | +8.73% | 2.60 |
| Two-week warm-up | −0.08% | +2.86% | 1.03 |

An exact decomposition of the test-period log growth (8.37 log percentage points under the original start) attributes 5.55 points, about two thirds, to the start state, 0.97 to static exposure, 0.41 to the timing of exposure after the start and 1.76 to asset choice, less 0.32 for costs. The decomposition is an accounting identity. Under the warm-up start, the policy still exceeded BTC and equal weight held along its own exposure path, by 5.18 and 3.79 percentage points in validation and by 5.51 and 1.94 points in the test period. That comparison is the one carried into the unseen period (Section 3.4).

**A pre-registered study of the effect.** Whether this was a peculiarity of one window or a general property of slowly adjusting policies was then tested with three pre-specified hypotheses, using only saved models and none of the unseen period.

- **H1 (slow adjustment).** Across the eight combinations of four agents and two periods, the start-state effect at $\alpha = 0.01$ exceeds that at $\alpha = 1$ in magnitude in at least seven. *Supported, 8 of 8.* The effect of the equal-weight start was between −0.08 and −0.10 log percentage points at $\alpha=1$, about the cost of one rebalancing, and between +2.5 and +5.5 at $\alpha=0.01$. Starting from cash instead understated results, by 0.5 to 4.0 points.
- **H2 (timing).** Over 28-day windows moved in steps of seven days, the effect correlates with the equal-weight return of the window's first seven days at $r \geq 0.7$. *Supported, $r = 0.861$ over 34 windows.* The effect averaged −0.88 points (range −8.09 to +5.55) and was positive in 41% of windows.
- **H3 (architecture).** For three policies without damping (single PPO, EIIE, LSRE-CAAN), the effect is smaller than that of the damped agent in at least five of six cases. *Supported, 6 of 6* (−0.05 to −0.10 points).

The start state is therefore not a bias in one direction. It adds variance whose sign follows the market's early movement, and whose size grows the more slowly the policy adjusts. In the two windows used in Appendix B.1, the market rose early enough that the equal-weight start added several points. A closed-form approximation of the effect, derived after these results, matched the 34 windows with a correlation of 0.981, but as a post-hoc derivation it is not a test.

Whether policies trained with published code also adjust slowly is examined in Appendix B.6.

## B.4 Statistical uncertainty

Block-bootstrap 95% intervals (one-day blocks) for the Sharpe ratios of the four agents of Table B.2 all include zero, including the chosen agent's test Sharpe ratio, [−0.95, 5.43], and its validation Sharpe ratio, [−2.80, 4.27]. A block permutation test of the difference between validation and test Sharpe ratios, under the null hypothesis that the two periods are exchangeable, gives $p$ between 0.48 and 0.96 for the four agents (0.50 for the chosen agent). With one quarter and one half-year of data, neither the level of the Sharpe ratio nor the gap between the two periods is distinguishable from zero. The gap therefore cannot serve on its own as a criterion of overfitting in these data, and the selection of Appendix B.1 rests on differences that are within sampling noise.

**Limitations of this work.** Apart from the tests identified as pre-registered, the work on our system was exploratory. Several design choices were made after test-period results had been seen, each design was trained with one seed, the validation and test periods were short, the universe was chosen with information from after the start of the sample, and the cost model has no slippage or market impact.

## B.5 Further checks

**Survivorship (rule fixed in advance, descriptive).** The 44 pairs were chosen by trading volume at the time of collection. To see how much this choice could favor a simple rule, a fixed rule was recorded before it was run: each Monday, hold in equal weight the quarter of assets with the highest return over the previous seven days, with the same fee, and compare with weekly-rebalanced equal weight on the same universe. It was applied to the 44 pairs and to a point-in-time universe of 13 assets that were among the twenty largest by market capitalization on 1 January 2021 and are still traded on Binance. The rule beat equal weight in two of five years (2021–2025) on the 44 pairs and in four of five on the point-in-time universe. This check, which was descriptive and had no decision rule, does not show the selection of the 44 pairs favoring momentum. It does not measure the effect of the universe on the RL policy itself, and the point-in-time universe still excludes four assets that were later delisted.

**The unseen period: data use and one deviation.** The unseen period of Section 3.4 (14 July to 26 October 2026) was not used to train the encoder or the agents, to choose any setting of the policy, or in any check of that policy. Some exploratory experiments on other policies used data that extend into August 2026. A consistency check of the new data, specified in advance, initially failed because the encoder file had been resaved. The file used throughout development, for which the check passed, was substituted before any output for the unseen period was produced. This is a recorded deviation.

## B.6 Do policies trained with published code adjust slowly?

The start state mattered in our system because the policy moved only 1% of the way to its target at each step. This section asks whether policies trained with published code also adjust slowly. All tests in this section were pre-registered.

**Measure.** The same trained policy is run from two different starts, and we follow how quickly the difference between the two runs disappears. If it shrinks by a fraction α at each step, α is the effective adjustment rate α_eff. A value of 1 means that the policy moves fully to its target at each step, and our system corresponds to 0.01. For policies that hold cash, the difference is that in market exposure between a cash start and an equal-weight start, matched over 60 days. For policies that hold no cash, it is the L1 distance between the weights after a start concentrated in one asset and after an equal-weight start (the L1 version of α_eff).

**FinRL's portfolio-optimization environment.** We trained the EIIE and EI3 implementations of this environment in 24 settings and evaluated them from cash, equal-weight and warm-up starts. This code path differs from the FinRL agents A2C, PPO, DDPG and TD3 of Chapters 4 and 5. The hypothesis that these policies adjust slowly was not supported. Their α_eff was between 0.990 and 1.000 in every setting. The pre-registered measure of impact on reported returns, the median change per cell, was 0.00–0.50 log percentage points, below the threshold of 1.0 in all four cells, and the sign of the excess return changed in none of 36 comparisons. Most changes equal the cost of one initial rebalancing. Reading the code after the verdict showed that its loss contains the transaction cost only as a constant factor inside a logarithm. The cost therefore has no gradient with respect to the action, and this implementation cannot learn to trade less. The common protocol of Chapter 5 fixes a cash start for all methods and does not test the effect further.

**Restoring the cost gradient.** To test whether the missing cost gradient explains why these policies do not adjust slowly, we modified only the loss so that the transaction-cost factor is computed inside the computational graph from the policy output, using the environment's own cost formula, and retrained under identical data, settings and seeds (this tests a mechanism of our own modification and does not evaluate the published method). Table B.5 lists the pre-registered tests. Each compares paired runs with the original and the modified loss.

**Table B.5.** Pre-registered tests of restoring the cost gradient in the EIIE implementation of FinRL (paired runs; α_eff = 1 means that the policy moves fully to its target at each step).

| Test | Fee | Episodes; learning rate | Pairs | α_eff lowered by more than 0.05 | Turnover reduced by more than 10% |
|---|---|---|---|---|---|
| Main | 0.25% | 40; 0.01 | 12 | 0 pairs | 1 pair |
| Higher fee | 1% | 40; 0.01 | 12 | 0 pairs | 1 pair |
| Longer training (one market) | 1% | 120; 0.01 | 6 | 0 pairs | 0 pairs |
| Learning rate (same six pairs) | 1% | 40; 0.001 or 0.03 | 6 | 0 pairs at either rate | 0 pairs at 0.001; 1 pair at 0.03ᵃ |
| Slow adjustment among assets (L1 α_eff; one market) | 1% | — | 6 | 2 pairs (one narrowly); raised by more than 0.05 in 2 | — |

ᵃ The original policy of this pair had unusually high turnover.

In no test did restoring the cost gradient make the policies adjust slowly, either in market exposure or among assets. No modified policy had an L1 α_eff below 0.5 (0.63–0.99, against 0.58–1.00 for the originals). At the 0.25% fee the cost term changes the loss gradient only slightly, and α_eff measures only market exposure. The later tests address a higher cost, longer training, other learning rates and the allocation among assets, but other hyperparameters were not varied and convergence was not checked. Because α_eff lay between 0.99 and 1 in every run under both losses, these tests show only that slow adjustment did not emerge. They do not show that the two losses yield the same α_eff.

In exploratory comparisons made after the first verdict, the modified policies had higher turnover than the originals in eleven of twelve pairs and were almost always fully invested (mean exposure 0.91 against 0.61), whereas several original policies had drifted to holding almost only cash. A policy that stays fully invested whatever its start has α_eff close to 1, so the measure may have a ceiling here. With the same seeds, any change to the loss can make the training paths diverge. In the pre-registered extension, a placebo that changed the loss gradient by the same relative amount without any reference to cost also removed the drift to cash (no setting below 0.5 mean exposure, against five of twelve originals), so the change in behaviour is not specific to the cost term. With 120 episodes, the modified policies again stayed fully invested, whereas three of six original policies drifted mostly to cash. Because turnover is measured on asset weights, the lower turnover of those originals partly reflects their small exposure, and among fully invested pairs the modification did not reduce turnover either. Retraining with the same seeds and settings did not reproduce these runs exactly. α_eff agreed to within 0.03%, but two of the six runs with the original loss converged to policies with different market exposure and turnover, so counts based on exposure or turnover may change between training runs, whereas those based on α_eff did not.

**WaveCorr and the original EIIE.** The same question was asked, in a pre-registered test, of a published implementation whose training signal does respond to transaction costs (WaveCorr; Section 5.2). Because its policy holds no cash, we used the L1 version of α_eff. All five trained models gave α_eff above 0.9999. The start's influence on the weights fell below 10⁻⁴ after one decision and to zero within five, so the model did not learn to adjust slowly. Resetting holdings to equal weight four or 64 steps before the test period left the reported Sharpe ratio unchanged (differences below 10⁻⁶). In this architecture the previous weights enter through a single coefficient shared across assets, which training set close to zero. The result concerns one implementation at a fee of 0.05%. Another, the Relation-Aware Transformer, could not be measured within the available computing resources. The same test was applied to the original EIIE implementation (Jiang et al., 2017), whose training signal also responds to the cost (Section 5.2), with its default settings at a 0.25% fee but on 2017 data (about eleven months of training and a one-month test period in December 2017), so the results are not a reproduction of the paper's figures. In all three trained models α_eff was 1, and starting the test from a warm-up holding instead of cash changed the final portfolio value by a median of 0.25%, about the cost of the first purchase, and the Sharpe ratio by less than 10⁻⁴. Because these policies held essentially no cash and both test starts shifted every asset's score equally, that test measured only market exposure. A second pre-registered test of the allocation among assets, comparing a start concentrated in one coin with an equal-weight start, gave an L1 α_eff of 0.81–0.95 in the three models, well above the pre-specified threshold of 0.5, so the models did not learn to adjust slowly among assets either. On average the start's influence was 2–5% at the first decision and vanished within 60 decisions, although at a few starting points it persisted longer.
