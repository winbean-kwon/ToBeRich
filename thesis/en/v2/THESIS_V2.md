# Beyond the Reported Sharpe Ratio: Reproducing Reinforcement-Learning Portfolio Methods from Their Official Code

## Abstract

Reinforcement-learning (RL) portfolio methods are often reported to outperform market indices. We ask whether the official code of published methods regenerates the reported result, whether the result exceeds an equal-weight (1/N) portfolio of the same assets under the same conditions, and, in exploratory analyses, whether any remaining advantage comes from learned decisions. The question was motivated by the author's own RL allocation system for 44 cryptocurrency pairs, whose test Sharpe ratio of 2.60 against 0.26 for equal weight did not survive further checks: thirteen of sixteen training seeds had a negative Sharpe ratio in validation, about two thirds of the test log growth came from the portfolio held at the start of the evaluation, and in a held-out period evaluated once under a pre-registered rule the policy fell behind equal weight held along its own exposure path.

We followed 69 papers through fixed stages from eligibility to a reproduction verdict and ran the official code of four pre-selected methods and of the eight papers that reached the last stage. In the main sample, 31 of 52 papers exited at the code-availability stage. Of the twelve papers judged, two were reproduced, six partially reproduced and four not reproduced. In a further sample from a recorded literature search, 435 records screened in random order yielded seven papers with linked author code (one borderline); three reached a verdict within a fixed budget, and none of the three was reproduced (one to three seeds each). Both reproductions carry a qualification: in our runs, one advantage depended on two price files misaligned by three trading days, and the other level was also reached by untrained networks under a sales rule hard-coded in the test environment. Two of three official environments did not charge their configured transaction cost. Under a common protocol with costs, several test windows and seeds, none of the re-evaluated methods (for WaveCorr, on date-aligned data) retained an advantage over equal weight. Exploratory diagnostics showed fixed-weight policies, a policy indistinguishable from its initialization, and first-day buy-and-hold positions behind one reported result, none of which the reported summary metrics revealed.

In the code we ran, neither a reproduced number nor a higher return was sufficient evidence of learned allocation. These findings concern the code bases examined, several of which share one code lineage; they show that such failure modes occur in released code, not how often. We propose a minimum checklist ordered by the three levels, derived from these cases, which has not been validated on others.

# Chapter 1. Introduction

## 1.1 Motivation

A reported result may come from a single training run, with the seed and final settings that produced it not stated. Because reinforcement-learning (RL) results can change with the seed and with implementation and evaluation choices (Henderson et al., 2018), such a result shows what one run produced, not how typical that run is. For RL portfolio methods, this thesis asks whether the authors' released code yields the reported values, whether the reported advantage remains when transaction costs are charged and equal weight is included as a baseline, and, descriptively, whether a remaining advantage comes from learned decisions.

Deep RL has become a common approach to portfolio allocation. A typical paper trains a policy that maps recent market data to portfolio weights, evaluates it on a held-out period, and reports that it outperforms a market index and a set of baselines (e.g., Jiang et al., 2017; Liu et al., 2021; Sun et al., 2023; Kim et al., 2025; Chen et al., 2026). Such reports are difficult to assess from the papers alone. Results may be given for a single test period and a single training run, without the seed or the final settings that produced them; transaction costs are described in the text, but whether the code charges them is not usually shown; and the comparison set often omits the equal-weight (1/N) portfolio, which is hard to beat out of sample (DeMiguel et al., 2009).

The author met these difficulties first as a developer. An RL allocation system built for this thesis on 44 cryptocurrency pairs earned a test Sharpe ratio of 2.60 against 0.26 for equal weight. Further checks showed that the chosen seed was the second-best of sixteen, thirteen of which had a negative Sharpe ratio in validation; that equal weight held along the policy's exposure path reproduced most of the test result; and that about two thirds of the test log growth came from the portfolio held at the start of the evaluation. In a period not used for any decision, evaluated once under a rule fixed beforehand, the policy fell behind both benchmarks with the same exposure (Chapter 3). None of these problems was visible in the headline comparison, which raised the question of how published methods would fare under the same scrutiny.

Studies of reproducibility in machine learning have shown that RL results are sensitive to seeds, implementation details and evaluation choices (Henderson et al., 2018), and in finance large-scale replications of return anomalies have reached different conclusions depending on their criteria (Hou et al., 2020; Jensen et al., 2023). For RL trading, surveys have found source code for few papers (Felizardo et al., 2022; and, for machine-learning stock prediction more broadly, Srikantha et al., 2026), and benchmarks have re-run generic agents under common conditions (Velay et al., 2023; Kruthof and Müller, 2025). We are not aware of independent re-runs of the official code of RL portfolio papers, with criteria fixed in advance, that ask whether the code yields the reported values and whether any advantage remains once transaction costs are charged and equal weight is included as a baseline. This study addresses that gap.

## 1.2 Research questions

For papers that propose an RL method for multi-asset portfolio allocation, we ask three research questions. We read a reported advantage at three levels of evidence: whether the authors' code regenerates it, whether it exceeds equal weight under the same conditions, and whether it comes from learned decisions. RQ1 asks how often the first level can be attempted at all, RQ2 and RQ3 address the first two levels, and the third level is addressed descriptively (below).

- **RQ1 (availability).** For how many papers can a reproduction from the authors' code be attempted at all, and at which stage do the others drop out?
- **RQ2 (reproduction).** When the authors' code is run under its own procedure, does it yield the reported values and support the paper's comparative claim?
- **RQ3 (robustness).** For methods whose results are reproduced at least in part, does the advantage remain under a common protocol with correctly charged transaction costs, several test windows and seeds, and an equal-weight baseline?

After the confirmatory results, we also describe what the policies behind observed results do, for example whether their weights change over time or differ from those of an untrained network with the same seed. These descriptions were designed after the first results were known and are exploratory.

The answers to RQ2 and RQ3 are case-level. They can show that particular failure modes occur in released code and that the summary metrics reported for those methods do not reveal them; they cannot show how often such failure modes occur in the literature, because the code bases examined are a selected group, several of which share the FinRL code lineage. Proportions for RQ1 describe our samples, not the literature.

## 1.3 Approach

For RQ1, we followed papers from three samples through a fixed sequence of stages (the reproduction funnel): eligibility, availability of official code, completeness of the code, availability of reported values, availability of data, execution, compute budget and, finally, a reproduction verdict. Each paper is counted once, at the first stage it does not pass. Exits at the execution and compute stages are outcomes under our environment and limits, not reproduction failures.

For RQ2, we ran the official code of four methods selected in advance for in-depth study (DeepAries, AlphaMix+, the FinRL portfolio agents and MARS) and of every paper that reached the last stage of the funnel. For each, the reported value, the aggregation over runs and two criteria were fixed before any performance output was inspected: whether our aggregate lies within a tolerance band around the reported value (R1), and whether the paper's comparative claim holds in our runs (R2). Code was modified only within a pre-specified set of permitted changes, and every change is reported.

For RQ3, we checked whether three official environments charge the transaction cost they are configured with, by driving them with injected actions, and whether the training signals of thirteen implementations respond to the configured cost. The FinRL agents, the pre-selected method reproduced at least in part, were then retrained and evaluated under a unified protocol against a daily-rebalanced equal-weight portfolio of the same assets, with pre-specified classification rules; the protocol was later extended to two further reproduced methods. Diagnostics of what the trained policies do were added afterwards and are labelled exploratory.

## 1.4 Summary of findings

**Availability.** Of the 52 papers in our main sample, 31 exited at the code-availability stage, 25 of them because no official code could be found. A human check of these judgments located official code for a few papers only through authors' personal accounts, so "no official code found" is an upper bound on the number of papers without code.

**Reproduction.** Of the twelve papers judged, two were reproduced, six partially reproduced and four not reproduced (two, seven and three if AlphaMix+ is judged on the 29-stock price files distributed by its authors). In a further sample from a recorded literature search, 435 records screened in random order yielded seven papers with linked author code (one borderline); three reached a verdict within a fixed budget, and none of the three was reproduced (one to three seeds each). These are reported separately (Section 4.7) and not added to the counts above. None of the four pre-selected methods was fully reproduced under the pre-specified criterion: FinRL was partially reproduced (and reproduced under each of three alternative value criteria), and DeepAries, AlphaMix+ and MARS were not reproduced. Both full reproductions carry a qualification. WaveCorr's advantage, in our run, depended on two price files that the loader misaligns by three trading days; retrained on date-aligned data with the released hyperparameters, it did not reach the reported level. Adaptive DDPG reached its reported level only in a test environment that replaces all actions with sales during two hard-coded windows, under which untrained networks reached the same level.

**Costs.** Two of three official environments did not charge the transaction cost they were configured with. In four of thirteen implementations, the training signal did not respond to the configured cost.

**Robustness.** Under the unified protocol, none of the four FinRL algorithms retained an advantage over equal weight: two lost it (for A2C, under the stochastic prediction of the official tutorial) and two were indeterminate, inside an equivalence margin. Exploratory diagnostics showed that the two indeterminate agents had become fixed-weight portfolios, and that PPO behaved like its untrained initialization; the summary metrics did not reveal this. Under the same protocol, Practical DRL was indeterminate in each of three test windows, and WaveCorr on date-aligned data exceeded equal weight only in its original test period and was classified as having lost its advantage.

**Taken together.** Where the source of an apparent advantage could be traced, in the author's system, the FinRL agents and code of the FinRL developers or extending it, it lay mainly in fixed allocations, exposure and the evaluation's initial holding rather than in period-by-period decisions (largely exploratory). These results do not show that reported numbers are wrong or that RL cannot outperform equal weight.

## 1.5 Contributions

1. **Regeneration.** A reproduction funnel over RL portfolio papers with fixed stages and a human-checked code-availability stage, which separates papers that could not be attempted from those that were attempted and failed; and pre-registered verdicts from the authors' own code, with tolerance bands and comparative criteria fixed before results were seen, and with verdicts that depend on unspecified choices reported under each reading.
2. **Comparison under the same conditions.** A check of whether official portfolio environments charge their configured transaction costs and whether the training signals of official code bases respond to them, and a re-evaluation of reproduced methods against equal weight under a common protocol.
3. **What the policies do (exploratory).** Descriptions of how policies obtained from released code degenerate (fixed weights, behaviour indistinguishable from initialization, first-day buy-and-hold), and a minimum checklist ordered by the three levels and derived from these cases.

The motivating case of Chapter 3 also contributes a pre-registered test of how the evaluation's initial holding affects the measured performance of policies with inertia. Our literature search was not exhaustive, and we do not claim priority for these items or their combination.

## 1.6 Scope and outline

The verdicts concern the released code run under the stated definitions. They do not show that any paper's reported numbers are wrong, since our runs differ from the authors' in hardware, library versions and nondeterminism, and several papers do not specify the procedure behind the reported value. The papers studied in depth are a selected group, so we do not report a single reproduction rate. The author's system was developed before pre-registration was adopted and is reported as a motivating case; only the tests identified as pre-registered are confirmatory.

Chapter 2 reviews related work. Chapter 3 presents the motivating case. Chapter 4 describes the design of the reproduction study and reports the funnel and the verdicts. Chapter 5 reports the cost checks, the unified-protocol re-evaluation and the diagnostics. Chapter 6 discusses the results and their limitations, and Chapter 7 concludes. Appendix A gives a draft evaluation protocol, Appendix B the development and further checks of the author's system, and Appendix C further details of the reproduction study.

# Chapter 2. Related work

## 2.1 Reproducibility in machine learning and finance

Concerns about reproducibility in machine learning have been documented at several levels. Gundersen and Kjensmo (2018) analysed 325 empirical papers from IJCAI and AAAI and found that only 20–30% of the variables needed to reproduce them were documented. Raff (2019) reimplemented 255 machine-learning papers without the authors' code and succeeded for 162 (63.5%). For deep RL, Henderson et al. (2018) showed that reported performance depends on hyperparameters, reward scale, random seeds, environment details and the code base; two groups of five runs of the same algorithm, differing only in seed, produced significantly different learning curves. A single run, or one chosen from several without a stated rule, may therefore not represent an algorithm's behaviour, which applies directly to RL methods evaluated on a single financial test period.

In finance, Pérignon et al. (2024) ran the code of 168 research teams on the same raw data and regenerated the same results in about half of more than 1,000 tests. Replications of published return anomalies have reached different conclusions: Hou et al. (2020) found that 65% of 452 anomalies had |t| < 1.96 once the influence of microcaps was mitigated, whereas Jensen et al. (2023), with a different design, concluded that most factors replicate. The contrast shows that a replication verdict depends on its criteria, which is why we fix ours in advance and report verdicts under alternative readings where a paper leaves a choice open.

## 2.2 Reinforcement learning for portfolio allocation

RL methods for multi-asset allocation map market observations to portfolio weights or trades and are trained to maximize a return-based reward. Early influential work includes EIIE (Jiang et al., 2017), which outputs weights directly through a softmax, and the stock-trading agents of Xiong et al. (2018). Several lines followed.

- **The FinRL lineage.** The FinRL library (Liu et al., 2020, 2021) provides environments and agents built on Stable-Baselines3 (Raffin et al., 2021), including a portfolio-allocation environment whose agents (A2C, PPO, DDPG and TD3) we study in depth. FinRL-Meta (Liu et al., 2022) adds market environments and benchmarks. The ensemble strategy of Yang et al. (2020), Margin Trader (Gu et al., 2023) and Markowitz Meets Bellman (Hu and Gu, 2024) share code with these environments, and the AlphaMix+ environment of PRUDEX-Compass (Sun et al., 2023) derives from the FinRL portfolio environment.
- **Architectures for cross-asset structure.** The Relation-Aware Transformer (Xu et al., 2020), WaveCorr (Marzban et al., 2021) and EarnMore (Zhang et al., 2024) model relations among assets or allow the asset pool to change.
- **Cost-aware and adaptive methods.** The Portfolio Policy Network (Zhang et al., 2020) builds transaction costs into its objective; DeepAries (Kim et al., 2025) learns when to rebalance as well as the weights; MARS (Chen et al., 2026) coordinates agents with different risk profiles through a meta-adaptive controller.
- **Hybrid methods.** Pretorius and van Zyl (2022) combine deep RL with mean–variance optimization, and HARLF (Coriat and Benhamou, 2025) combines hierarchical RL with language-model sentiment.

Many of these papers evaluate on a single test period, compare with a market index and other learned or classical strategies, and configure transaction costs as a fixed proportional rate. They are the objects of our study.

## 2.3 Code availability and re-runs in financial machine learning

Felizardo et al. (2022) surveyed 29 papers on RL for trading and found source code for one. Srikantha et al. (2026), in a preprint, audited 685 stock-prediction studies, 176 of them using deep RL, and found released code for 7.6%. Neither study re-ran code. PRUDEX-Compass (Sun et al., 2023) proposes a multi-axis evaluation of RL methods in finance, and FinRL-Meta reproduces papers, mostly from the same group, as tutorials within its framework.

Re-runs of published code exist outside RL. Prata et al. (2024) re-ran 15 deep-learning models for price-trend prediction from limit-order-book data and found performance on new data markedly lower, with 11 of the 15 below their reported values on the original benchmark. Within RL for portfolio management, Velay et al. (2023) evaluated classical deep RL algorithms under a common procedure and found most of them not robust, without comparing against the reported numbers of specific papers, and Li (2024) reproduced EIIE alone. We did not find an independent study that re-runs the official code of a sample of RL portfolio papers against their reported values under criteria fixed in advance; our search was not exhaustive.

## 2.4 The equal-weight benchmark and degenerate learned allocations

DeMiguel et al. (2009) showed that none of fourteen optimized allocation models was consistently better than the 1/N portfolio out of sample, and attributed this to estimation error. Of six methods whose comparisons we examine closely (DeepAries, AlphaMix+, FinRL, MARS, the ensemble strategy and the Relation-Aware Transformer), four (DeepAries, FinRL, the ensemble strategy and MARS) do not include 1/N among their comparators. Kruthof and Müller (2025) found that Soft Actor-Critic did not systematically outperform 1/N on seven equity datasets even without frictions, and that its turnover produced negative net returns at a cost of 0.1%.

Learned allocations are also known to degenerate. André and Coqueret (2020) found RL factor portfolios with Dirichlet policies very close to equal weight across a wide range of settings, and Li (2024) found that EIIE's learned portfolio on stock data stayed nearly uniform, so that it behaved like a uniform constant-rebalanced portfolio. Users of the FinRL portfolio environment have reported that its performance changed little when the inputs were altered.¹ In continuous control, Seyde et al. (2021) documented that trained agents often prefer actions at the boundaries of the action space. Fixed-weight and near-equal-weight policies are therefore not new as phenomena. What we add is that they occur in the official code of published methods, that the range of weights is bounded by the parameterization in the code, and that these observations are linked to the reproduction and re-evaluation verdicts of the same methods.

¹ FinRL repository, issues #340 (2021) and #968 (2023). These are user reports, not peer-reviewed results. https://github.com/AI4Finance-Foundation/FinRL/issues/340, https://github.com/AI4Finance-Foundation/FinRL/issues/968.

## 2.5 Backtest overfitting and the start of an evaluation

A backtest that is the best of several trials overstates what can be expected. The Deflated Sharpe Ratio (Bailey and López de Prado, 2014) corrects an observed Sharpe ratio for the number of trials and for non-normal returns, and the probability of backtest overfitting (Bailey et al., 2017) estimates how often the configuration chosen in sample underperforms out of sample. Gort et al. (2022) apply a test of this kind to deep RL in cryptocurrency trading.

Measured performance also depends on when an evaluation starts and on the portfolio it starts from. Anderson et al. (2012) found that the start and end dates of a backtest can materially affect the results of static allocation strategies even over decades, and Hoffstein et al. (2019) showed that shifting only the rebalancing dates of an otherwise identical strategy changes its performance. For a policy whose next weights depend on its current holdings, the initial holding is part of the state, so a fixed choice such as cash or equal weight can affect the result for as long as the policy takes to move away from it. Chapter 3 reports a pre-registered test of this effect.

## 2.6 Transaction costs in RL environments

RL portfolio environments commonly charge a proportional cost on the change in weights or on traded value, and some methods model costs in the objective (Zhang et al., 2020). Abbade and Costa (2026) note that most open-source backtesting environments assume negligible or fixed costs, and add nonlinear market-impact models to RL trading environments. Whether an environment's code actually charges the configured cost has, to our knowledge, not been checked systematically, although isolated fixes to cost handling appear in the FinRL repository. Some methods also react to market regimes: the ensemble strategy of Yang et al. (2020) moves to cash when a turbulence index, following Kritzman and Li (2010), exceeds a threshold.

## 2.7 Position of this study

Relative to this work, the study (i) follows a sample of RL portfolio papers through fixed stages from eligibility to a reproduction verdict, (ii) runs the authors' official code against the reported values with criteria fixed in advance, (iii) checks whether official environments charge the costs they are configured with, and (iv) re-evaluates reproduced methods against equal weight under a common protocol. Each element has precedents: documentation and code-availability audits, re-runs of prediction models, benchmarks of generic RL agents and reports of degenerate allocations. To our knowledge, this combination has not been applied to the official code of published RL portfolio methods. Related work on hierarchical RL and time-series encoders, which concerns only the author's system, is reviewed in Appendix B.1.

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

# Chapter 4. The reproduction study: design, funnel and verdicts

---

**Summary.** We followed 69 papers that propose an RL method for multi-asset portfolio allocation through fixed stages from eligibility to a reproduction verdict, and ran the official code of four methods selected in advance and of the eight papers that reached the last stage. In the main sample, 31 of 52 papers exited at the code-availability stage. Of the twelve papers judged, two were reproduced, six partially reproduced and four not reproduced, under criteria fixed before any output was seen; none of the four pre-selected methods was fully reproduced under the main criterion. Both reproductions carry a qualification. A further sample drawn from a recorded search frame is reported separately.

---

## 4.1 Design and pre-registration

The study has two parts. The first follows a sample of papers through a sequence of stages, from eligibility to an attempted reproduction (the reproduction funnel). The second re-runs the official code of selected methods and asks whether the reported values and claims are reproduced (this chapter) and whether a reproduced advantage survives a common evaluation protocol (Chapter 5).

For every reproduction, the targets, reported values, aggregation over runs and decision rules were fixed before the corresponding performance outputs were produced or opened. Outputs of runs in progress were not inspected. Deviations were recorded with their reasons; deviations that could change a verdict led to the verdict being reported as exploratory. Analyses conceived after a result was known are labelled exploratory throughout.

Runs were carried out on laptop CPUs (macOS, and Linux under WSL), a consumer GPU (GTX 1650) and a cloud GPU (Colab T4), depending on the target. Library versions follow each repository where it pins them. Bitwise reproducibility across devices was not established; in one DeepAries comparison, the same seed differed by 3.4 percentage points between environments.

## 4.2 The reproduction funnel

### 4.2.1 Samples

We assembled three samples of papers that propose an RL method for multi-asset portfolio allocation and report out-of-sample performance.

- **S56.** A collection of 56 papers (2017–2026) compiled earlier for a different purpose. Its search strings and selection rules were not recorded, so we treat it as a convenience sample. Four of these papers (T1–T4) were selected for in-depth reproduction, three before the funnel protocol was fixed and one later under its own pre-registration, and are reported separately, leaving 52.
- **S-Q.** A documented title search (Semantic Scholar, titles containing both "portfolio" and "reinforcement learning", 2017–2026, eleven machine-learning and AI venues), yielding 12 papers not already in S56. It was run after S56 was known and is not a systematic review.
- **Supplementary.** Five papers added because code was known to exist. They are excluded from any code-availability rate.

The unit of analysis is the paper; papers that share a code lineage are counted separately.

### 4.2.2 Stages

Each paper passes through the stages of Table 4.1 in order and is counted once, at the first stage it does not pass.

**Table 4.1.** Stages of the reproduction funnel.

| Stage | Question | Pass criterion |
|---|---|---|
| F0 Eligibility | Does the paper propose a multi-asset RL method and report out-of-sample results? | Both hold; platforms and surveys are excluded |
| F1 Official code | Is the authors' code publicly available? | The paper or an author page points to the repository, or it is on an author's or the authors' organization's account, and it opens on the check date |
| F2 Code completeness | Are training and evaluation entry points present? | Training and evaluation scripts plus environment and reward code |
| F6 Comparison target | Are reported values available? | An evaluation period and values in a table or the text |
| F3 Data | Can the original data be obtained without author request or paid subscription? | Bundled, same public snapshot, or re-collectable with the asset list and inputs fixed by the paper or code |
| F4 Execution | Does a minimal training-and-evaluation path run with permitted modifications only? | Judged by actual execution, with performance outputs left unopened |
| F5 Compute | Does one seed fit the budget? | ≤ 10 hours per seed, extrapolated from a short run by a formula fixed in advance |
| F7 Verdict | Are the reported values reproduced? | Per-target criteria fixed in advance (Section 4.3) |

F6 precedes F3 because it is a static judgment. The protocol first limited the verdict stage to two papers; this limit was later removed, and every paper that completed the execution stages received a verdict under criteria fixed before its own run. For four of them, the compute stage was not measured separately because their full runs completed on our hardware. "Not executable" and "over budget" are outcomes under our environment and limits, not reproduction failures.

### 4.2.3 Checking the code-availability judgments

Most papers exited at F1, and its initial judgments were made with the assistance of a large language model. We therefore re-checked them under a pre-registered procedure. Every paper that had not passed F1 was re-judged (44, excluding two whose full text could not be obtained), together with a random sample of 10 papers that had passed. For each paper, we searched the full text, the venue's supplementary material, the first and corresponding authors' GitHub accounts and home pages, and the Hugging Face paper page. The check was not blind to the original judgments.

Official code was located for 4 of the 44 papers (9%; 95% Wilson (1927) interval 4–21%), in every case only through an author's personal GitHub account and never through a link in the paper. None of the 10 sampled passes was overturned. A further search of first- and last-author accounts located one more repository (5 of 44). Because the same search found only 2 of 5 repositories already known to us, "no official code found" is an upper bound on the number of papers without code. The five papers were taken through the later stages. Details are given in Appendix C.1.

## 4.3 Targets and verdict criteria

**Official code.** A repository was treated as official if the paper or a repository owned by the authors states that it implements the paper; a framework that is itself the contribution of the paper also counts. Forks, mirrors and third-party implementations were excluded. Each repository was used at a fixed commit, at the version closest to publication where one could be identified, and the first-downloaded data snapshot was frozen.

**Pre-selected targets.** Four methods were studied in depth: DeepAries (T1; Kim et al., 2025), AlphaMix+ from PRUDEX-Compass (T2; Sun et al., 2023), the FinRL portfolio-allocation agents A2C, PPO, DDPG and TD3 (T3; Liu et al., 2021), and MARS (T4; Chen et al., 2026). T1–T3 were fixed before the funnel protocol; T4 was added later under its own pre-registration.

**Permitted modifications.** We modified the official code only by (i) compatibility shims that restore deprecated library interfaces with the same meaning, (ii) date and split arguments, or truncation of the input data where no argument exists, (iii) replacing the cost function, only in the unified protocol of Chapter 5, and (iv) logging. Algorithms, rewards, observations and hyperparameters were not changed. For MARS, its own pre-registration also permitted an execution wrapper setting the seed, output directory and device, and behaviour-preserving acceleration accepted only after an equality test against the original code. Every change is listed in the supplementary material.

**Criteria.** For each target we fixed, before running anything, the reported value, the aggregation over runs and two criteria.

- **R1 (value).** Our aggregate lies within a tolerance band around the reported value. The half-width of the band is half the gap between the reported value and a comparator from the same table fixed in advance, usually the market index against which the paper states its advantage. A result therefore counts as reproduced only if it is closer to the reported value than to the comparator. For AlphaMix+, which reports no comparator, the band was ±2σ/√n from the reported standard deviation. There is no field-wide definition of a reproduced result, and large replication projects define their own (Open Science Collaboration, 2015; Raff, 2019); we report the effect of three alternatives in Section 4.6.
- **R2 (claim).** A comparative claim, that the method outperforms a pre-specified comparator (usually the index or a reported baseline), holds in a minimum number of our runs specified per target.

A target is *reproduced* if both criteria hold, *partially reproduced* if exactly one holds and *not reproduced* if neither holds. Each target was run under the paper's own procedure, with unstated settings taken from the code's defaults and costs left as implemented. Aggregation follows the paper where stated and was otherwise fixed in advance: the seed with the lowest validation loss among ten for DeepAries (the paper's rule), the mean of five seeds per test year for AlphaMix+, the median of five seeds per algorithm for FinRL, and the median of ten seeds for MARS. For FinRL, each algorithm received its own verdict and the paper counted as reproduced if at least three of four were.

## 4.4 Results of the funnel

Table 4.2 and Figure 4.1 give the first stage at which each paper exited.

**Table 4.2.** Reproduction funnel: first stage at which each paper exited, by sample.

| Exit stage / outcome | S56 (n = 52) | S-Q (n = 12) | Suppl. (n = 5) | T1–T4 (n = 4) |
|---|---:|---:|---:|---:|
| F0 not eligible | 4 | 0 | 1 | 0 |
| F1 no official code found (authors not contacted)ᵃ | 25 | 9 | 0 | 0 |
| F1 link dead | 2 | 0 | 1 | 0 |
| F1 third-party code only | 2 | 0 | 0 | 0 |
| F1 full text unavailable | 2 | 0 | 0 | 0 |
| F2 incomplete code | 0 | 0 | 2 | 0 |
| F6 reported values not comparable | 1 | 0 | 0 | 0 |
| F3 data not obtainable as specified | 4 | 0 | 0 | 0 |
| F4 not executable | 2 | 1 | 1 | 0 |
| F4 not tested (input construction out of scope) | 0 | 1 | 0 | 0 |
| F5 over compute budgetᵇ | 3 | 0 | 0 | 0 |
| F7 verdict reached | 7 | 1 | 0 | 4 |

ᵃ An upper bound on papers without code (Section 4.2.3).
ᵇ Includes FRONTIER (128 hours per seed under the paper's procedure), of which a reduced scope was run (Section 4.5); it is not counted as a verdict.

![Figure 4.1](../figures/fig1_funnel.png)

**Figure 4.1.** Reproduction funnel: number of papers by the first stage at which they exited, stacked by sample (the four pre-selected methods are not included).

Of the 52 S56 papers, 4 were not eligible and 31 exited at F1: 25 with no official code found, 2 with a dead link, 2 with third-party code only and 2 with full text unavailable. Of the 17 that passed F1, 1 exited at F6, 4 at F3, 2 at F4 and 3 at F5, and 7 reached a verdict. In S-Q, 9 of 12 papers exited at F1 with no official code found; of the remaining three, one was not executable, one was not tested because its inputs would have to be constructed by new collection code, and one (Margin Trader) reached a verdict. Among the five supplementary papers, one was not eligible, one had a dead official link, two had incomplete code and one was not executable.

Side by side, 31 of 52 S56 papers (60%; 95% Wilson interval 46–72%) and 9 of 12 S-Q papers (75%; 47–91%) exited at F1. Twelve papers are too few for this comparison to bear on whether S56 is representative of the literature.

## 4.5 Reproduction verdicts

**Table 4.3.** Reproduction verdicts against reported values.

| Paper (target) | Metric | Reported | Tolerance | Ours | Runs in band | R1 | R2 | Verdict |
|---|---|---:|---:|---:|---:|:-:|:-:|---|
| DeepAries (T1) | CAGR (%) | 7.90 | ±0.87 | 5.04ᵃ | 2/10 | ✗ | ✗ | Not reproduced |
| AlphaMix+ (T2), US 2021 | TR (%) | 20.7 | ±1.61 | 18.47 | 1/5 | ✗ | ✗ | Not reproducedᵇ |
| AlphaMix+ (T2), US 2020 | TR (%) | 12.7 | ±1.52 | 9.42 | 1/5 | ✗ | ✗ | |
| AlphaMix+ (T2), US 2019 | TR (%) | 25.1 | ±1.27 | 26.09 | 3/5 | ✓ | ✗ | |
| FinRL (T3), A2C | Ann. return (%) | 42.57 | ±4.87 | 35.36 | 0/5 | ✗ | ✓ | Partially reproduced |
| FinRL (T3), PPO | Ann. return (%) | 36.17 | ±1.67 | 36.41 | 3/5 | ✓ | ✓ | Reproduced |
| FinRL (T3), DDPG | Ann. return (%) | 36.01 | ±1.59 | 37.60 | 2/5 | ✗ᶜ | ✓ | Partially reproduced |
| FinRL (T3), TD3 | Ann. return (%) | 39.38 | ±3.27 | 37.99 | 3/5 | ✓ | ✓ | Reproduced |
| MARS (T4), code at publication | CR (%) | 29.50 | ±7.07 | 15.26 | 1/10 | ✗ | ✗ | Not reproduced |
| MARS (T4), later author revision | CR (%) | 29.50 | ±7.07 | 26.41 | 7/10 | ✓ | ✓ | Reproducedᵈ |
| Ensemble strategy | Sharpe | 1.30 | ±0.415 | 1.01 | 4/5 | ✓ | ✗ | Partially reproduced |
| Relation-Aware Transformer | fAPV | 156.53 | ±68.42 | 378.35 | 0/5 | ✗ (above) | ✓ | Partially reproduced |
| WaveCorr, Canadian data | Sharpe | 1.73 | ±0.295 | 1.75 | 4/5 | ✓ | ✓ | Reproduced |
| Adaptive DDPG | Sharpe | 1.63 | ±0.36 | 1.49 | 5/5 | ✓ | ✓ | Reproduced |
| Markowitz Meets Bellman, five tickers | Sharpe of mean curve | 2.03 | ±0.525 | 1.81 | 4/5 | ✓ | ✗ | Partially reproduced |
| Practical DRL, DDPG | Sharpe | 1.77 | ±0.25 | 1.49 | 3/5 | ✗ | ✓ | Partially reproduced |
| HARLF, meta-agent | Sharpe | 0.80 | ±0.085 | 0.60 | 0/1 | ✗ | ✓ | Partially reproduced |
| Margin Trader, A2C long–short | Sharpe | 0.793 | ±0.0545 | 0.26 | 0/5 | ✗ | ✗ | Not reproduced |

ᵃ Seed selected by the paper's rule (lowest validation loss among ten seeds).
ᵇ Judged over three test years (R1 and R2 each need at least two of three). The verdict depends on two choices the paper leaves unspecified: under validation-based epoch selection it becomes *reproduced*, and under a buy-and-hold market average *partially reproduced*. On the authors' 29-stock data (sensitivity analysis): partially reproduced.
ᶜ Outside the band by less than 0.01 percentage points.
ᵈ Reported alongside, not as the MARS verdict; the revision also widened the range of episodes from which a checkpoint is selected.

CAGR, compound annual growth rate; TR, total return; CR, cumulative return; fAPV, final accumulated portfolio value (portfolio value relative to its initial value).

Twelve papers received a verdict: four selected in advance and eight that reached the last stage of the funnel.

**DeepAries (T1).** Under the paper's rule of reporting the seed with the lowest validation loss among ten, our compound annual growth rate was 5.04% against a reported 7.90%; two of ten seeds fell inside the band, and the claimed advantage over the index did not hold. Verdict: not reproduced.

**AlphaMix+ (T2).** The reported total return was matched in one of three test years, and the claimed advantage over the market average did not hold. One of 29 stocks could not be downloaded, so our runs used 28; adding the authors' price file for it moves the market average by more than the margins by which the comparative criterion failed. In an exploratory recomputation, fixing the epoch that maximizes the seed-mean test return placed the result inside the band in all three years, which is compatible with, but does not show, test-based selection of the reported epoch. Verdict under the pre-specified definitions: not reproduced. As a sensitivity analysis specified after this verdict was known, we retrained the same code and seeds on the 29-stock price files distributed with the authors' repository and applied the same rule against 1/N over 29 stocks. Mean total returns were 19.28%, 8.79% and 24.11% for 2021, 2020 and 2019 (1/N: 19.05%, 9.31% and 24.70%); the value criterion held in 2021 and 2019 and the comparative criterion in 2021 only, so this run is partially reproduced. These files also differ from our download in adjusted closing prices, which enter the model's inputs, and the runs used two GPU environments with different library versions; the difference from the 28-stock verdict therefore combines these factors with run-to-run variation and is not attributed to the missing stock. The margins that kept this grade from falling were below 0.3 percentage points.

**FinRL (T3).** Using 28 of the paper's 30 stocks, PPO and TD3 were reproduced; A2C (35.36% against 42.57%) and DDPG (outside the band by less than 0.01 percentage points) were partially reproduced. The claimed advantage over the Dow Jones Industrial Average and the minimum-variance portfolio held for all four, for A2C in exactly the required four of five runs. Verdict: partially reproduced.

**MARS (T4).** With the code as of publication, the median cumulative return over ten seeds was 15.26% against a reported 29.50%, close to the index. The comparative criterion depends on the evaluation window, which we inferred from the index row of the paper's table; over an alternative 251-day window the verdict would be partially reproduced. A later revision of the repository by the authors meets both criteria under the pre-specified window. Verdict: not reproduced.

**Ensemble strategy (Yang et al., 2020).** The mean Sharpe ratio over five runs was 1.01 against a reported 1.30, within the band, but only one of five runs exceeded the strongest reported baseline. Verdict: partially reproduced.

**Relation-Aware Transformer (Xu et al., 2020).** The mean final portfolio value was 378.35 against a reported 156.53, outside the band on the high side, while the claimed ranking against baselines held in all runs. A value far above the reported one is not evidence of a stronger method. The code selects its checkpoint on test-period portfolio value and permits leverage, and the authors state that the released code differs from the version used in the paper; we could not isolate the cause. Verdict: partially reproduced.

**WaveCorr (Marzban et al., 2021).** The latest public commit, run unchanged for five of the authors' seeds on the Canadian dataset, gave a mean test Sharpe ratio of 1.75 against a reported 1.73, and all five seeds exceeded the strongest reported benchmark. Verdict: reproduced, limited to the statement that the public code yields the reported figure. The released hyperparameters differ from those in the paper; the code trains on the paper's validation years and computes test-period performance at every epoch; and the loader joins price files by row position rather than by date. In our run, two of the fifty files are offset by three trading days over the whole test period. With only these inputs date-aligned at evaluation, the trained policies' advantage over equal weight disappeared, and retraining on date-aligned data with the released hyperparameters gave a mean Sharpe ratio of 0.24 (exploratory; Section 5.8).

**Adaptive DDPG (Li et al., 2019).** The public code reached the reported Sharpe level (mean 1.49 against 1.63), and every seed exceeded the index. However, the test environment replaces all actions with sales during two hard-coded windows of the test period, a rule the paper does not mention. With the rule disabled, the same models averaged 0.82, below an equal-weight portfolio of the same stocks (1.02) in every seed, and untrained networks evaluated with the rule averaged 1.50. The asset path stored in the authors' repository, examined after the verdict, does not stay in cash throughout these windows as our runs do, so this does not show how the reported value arose. The paper's main claim, an advantage over standard DDPG, was not tested. Verdict: reproduced, with the level reached in our runs not distinguishable from the effect of the hard-coded sales.

**Markowitz Meets Bellman (Hu and Gu, 2024).** The script that produces the reported curve uses five tickers, whereas the paper describes a Dow Jones 30 universe, and the knowledge-distillation component is disabled. Retraining with five seeds gave an averaged-curve Sharpe ratio of 1.81 against a reported 2.03, but no seed exceeded an equal-weight portfolio of the same five stocks (2.00 at a 0.1% cost), the comparator fixed in advance for R2. This comparator is not among the rows of the paper's table; against the table's comparators (DDPG at 0.98 and the index at 1.21), every seed would pass and the paper would count as reproduced (computed after the verdict). Every policy, including those behind the reported curve, bought on the first day and held (Section 5.6). In an exploratory run with all 29 constituents in the authors' data file, the Sharpe ratio was 1.31 and no seed exceeded equal weight. Verdict: partially reproduced.

**Practical DRL (Xiong et al., 2018).** The mean Sharpe ratio of DDPG over five seeds was 1.49 against 1.77 reported. Every seed exceeded the reported index value (1.27), but only three of five exceeded the paper's minimum-variance portfolio (1.45), and equal weight of the same 28 stocks reached 1.30. The code charges no transaction cost. Verdict: partially reproduced.

**HARLF (Coriat and Benhamou, 2025).** The public notebook simulates the sentiment scores with random numbers, so only the sentiment-independent meta-agent row could be compared. It gave a Sharpe ratio of 0.60 against 0.80 reported (five further seeds 0.60–0.68). It exceeded the S&P 500 under the same accounting only narrowly (0.59), and the meta-agent is trained on data that include the test period. Verdict: partially reproduced.

**Margin Trader (Gu et al., 2023).** Compared with the paper's A2C long–short row, the mean Sharpe ratio over five seeds was 0.26 against 0.793 reported, and no seed exceeded the index (0.790), whose value in our data matched the reported one. A long-only equal-weight portfolio of the same 28 stocks reached 0.92. Verdict: not reproduced.

**FRONTIER (Pretorius and van Zyl, 2022), reduced scope.** FRONTIER exceeded the compute budget and is not counted as a verdict. In a reduced scope fixed in advance (one market, one model, five of ten seeds), our mean Pareto frontier matched values read from the paper's figure (11.71% against 11.79% at the same excess risk) and lay above the equal-weight point in all five seeds. The frontier is formed from parameter pairs evaluated on the test period, as in the paper, so the match reproduces the procedure but is not out-of-sample evidence.

**Static reading for leakage.** We also read the public code of ten of these code bases against eight pre-specified leakage items. Paths found include checkpoint selection on test-period value (Relation-Aware Transformer), logging of test performance at every epoch (WaveCorr) and same-day information in the state (FRONTIER). The reading was static and did not detect the row-position join in WaveCorr. It is reported in Appendix C.2.

## 4.6 What the verdicts do and do not show

At the paper level, two of the twelve papers were reproduced (WaveCorr and Adaptive DDPG), six were partially reproduced (FinRL, the ensemble strategy, the Relation-Aware Transformer, Markowitz Meets Bellman, Practical DRL and HARLF) and four were not reproduced (DeepAries, AlphaMix+, MARS and Margin Trader); with AlphaMix+ judged on the authors' 29-stock data, the counts would be two, seven and three. Under the main criterion, none of the four pre-selected methods was fully reproduced. Both reproductions are qualified, and a reproduction shows that the public code yields the reported figure, not that the method has the advantage the paper attributes to it. We do not aggregate these verdicts into a rate for the literature: the twelve papers are not a random sample, three were chosen before the protocol and one under its own pre-registration, the funnel favours code that is light to run, and the verdicts for AlphaMix+ and MARS change with choices the papers leave unspecified, the data snapshot, or the code version.

**Alternative value criteria (exploratory).** After the verdicts were known, we re-judged the twelve papers with three alternative value criteria, keeping R2 and the family rules: the reported value lies inside the 95% t-interval of the mean of our runs (B) or inside the range of our runs (C), or our aggregate lies within 10% of the reported value (D). Table 4.4 gives the results. WaveCorr and Adaptive DDPG were reproduced, and MARS and Margin Trader not reproduced, under every criterion. FinRL was reproduced under all three alternatives, so the statement that no pre-selected method was fully reproduced holds only under the main criterion. The ensemble strategy, which meets the main band, is not reproduced under any alternative, because the reported value lies above all our runs. The main criterion has a weakness of its own: because the band depends on the gap to the comparator, its half-width ranges from 4% of the reported value (FinRL DDPG) to 44% (Relation-Aware Transformer), so the verdicts are not equally strict across papers.

**Table 4.4.** Verdicts under alternative value criteria (exploratory). R: reproduced; P: partially reproduced; N: not reproduced.

| Paper | A (main) | B | C | D |
|---|:-:|:-:|:-:|:-:|
| DeepAries (T1) | N | N | P | N |
| AlphaMix+ (T2) | N | P | P | N |
| FinRL (T3) | P | R | R | R |
| MARS (T4) | N | N | N | N |
| Ensemble strategy | P | N | N | N |
| Relation-Aware Transformer | P | P | P | P |
| WaveCorr | R | R | R | R |
| Adaptive DDPG | R | R | R | R |
| Practical DRL | P | P | P | P |
| Markowitz Meets Bellman | P | N | N | N |
| HARLF | P | P | P | P |
| Margin Trader | N | N | N | N |
| Reproduced / partially / not | 2 / 6 / 4 | 3 / 4 / 5 | 3 / 5 / 4 | 3 / 3 / 6 |

For Markowitz Meets Bellman, B and C compare per-seed Sharpe ratios with a value computed from an averaged curve, which exceeds that of every constituent run, and are not suited to this target.

**A continuous view (descriptive).** Figure 4.2 shows our aggregate relative to the reported value for each judged unit. The verdict boundaries cut through a continuum: several partial or negative verdicts lie 10–25% below the reported value (FinRL's A2C, the ensemble strategy, Practical DRL and HARLF), while the two reproductions lie within 10% of it. The largest deviations are MARS and Margin Trader below the reported value (−48% and −67%) and the Relation-Aware Transformer far above it (+142%). Re-scoring the existing runs under every combination of value criterion, comparator and run-count rule (exploratory) gave the same verdict for five papers under every combination; for FinRL and AlphaMix+, the registered verdict was not the most frequent one.

![Figure 4.2](../figures/fig_r1_continuous.png)

**Figure 4.2.** Our aggregate relative to the reported value for each judged unit (dot), with the 95% t-interval of the mean of our runs (solid line) and the range of the runs (dotted line), as a percentage of the reported value; colour gives the verdict under the main criterion. The shaded band marks ±10%. The Relation-Aware Transformer (+142%) lies off the scale.

## 4.7 A further sample drawn from a fixed search frame

The twelve papers come from a convenience sample whose search was not recorded. To see whether the same kind of result appears outside it, we drew a further sample from a recorded search, screened it with criteria fixed in advance and executed the code of the papers it included. This sample is reported separately, and its verdicts are not added to the counts above.

**Frame and screening.** The frame is a Semantic Scholar search, retrieved once, for publications from 2017 to 2026 whose titles contain both "portfolio" and "reinforcement learning" (494 records), less the records already in the samples above (435 remain). The records were put in random order with a fixed seed and screened in that order (Table 4.5). A record is included if it proposes or evaluates an RL allocation over two or more risky assets with out-of-sample results on market data (S1), has a free full text (S2) and links an author repository with training or evaluation code that opens at the time of screening (S3). Whether the repository builds on the FinRL library is recorded; this was an exclusion criterion in the first screening round, introduced after problems had been found in FinRL-based code, and became a recorded variable before the second round (no record had been excluded by it). The frame was built after the convenience sample was known and the criteria were written after the twelve verdicts, so this is not a systematic review. There was no second screener, and author web pages, one of the routes registered for S2, were not searched.

**Table 4.5.** Screening flow in the fixed search frame (format of the PRISMA 2020 flow diagram; Page et al., 2021).

| Stage | Records 1–120 | Records 121–435 |
|---|---|---|
| Screened | 120 | 315 |
| Excluded at S1 (scope) | 14 (1 borderline) | 36 (1 borderline) |
| Undetermined at S1 | 1 | 0 |
| No free full text found (S2) | 57 | 134 |
| Full text not accessible (S2) | 1 | 23 |
| No linked author repository with code (S3) | 45 (1 borderline) | 117 (2 borderline) |
| **Included** | **2** | **5 (1 borderline)** |

Of the 169 records that passed S1 and whose full text we could read, 7 linked an author repository with training or evaluation code (one of them a borderline case; Wilson 95% interval about 2–8%). The sample favours papers with free full texts and comes from a single title search, so this describes the sample, not code availability in the field.

**Execution rules.** For each included paper, the target was fixed before running: the proposed method's Sharpe ratio in the first out-of-sample performance table, and one benchmark without learning as a data anchor. A result is reproduced if the Sharpe ratio is within 0.10 of the reported value, partially reproduced if within 0.25, and not reproduced otherwise; the anchor matches if it is within 0.02. These are conventional thresholds, not derived from a noise model. Only changes needed to run the code (paths, data download, device, library versions) were allowed. Each paper had a budget of 48 hours of compute, 8 hours of human time and 20 GB of disk; a paper that exceeds it, or cannot be run without changing the method, is reported as having no verdict, not as not reproduced. Papers were started strictly in their random order. These rules follow the choices made for the first executed paper, which had its own time limit, and were fixed for all later papers. Human time was to be recorded per paper but was not, so only compute time is reported.

**Table 4.6.** Final status of the included papers (7 December 2026).

| Paper | Status | Note | Compute |
|---|---|---|---|
| Gurgul et al. (2026), quantum RL | Not reproduced | Sharpe −0.41 and −0.27 against 0.73 and 0.65 reported; equal-weight anchor matches | About 9 h (one seed, sum over models, CPU) |
| Pavithra and Vijayashree (2026a), event-driven graph RL | No verdict (not executable) | The training script stops before training with an error that every library version tried reproduces; passing it requires a code change outside the permitted list | About 1.5 h of data preparation; stopped before training |
| Espiga-Fernández et al. (2025), gymfolio (environment software) | No verdict (no reported value) | The paper reports no out-of-sample value of its own | Not run |
| Chuang et al. (2026), VisionTrader | No verdict (over budget on our hardware) | Memory exceeded on the available hardware; a rough extrapolation put one run far beyond the budget | Minutes (timing run stopped by memory) |
| Pavithra and Vijayashree (2026b), memory-augmented SAC | Not reproduced | Mean Sharpe over three seeds 0.28 (0.64, 0.01 and 0.18) against 0.86 reported; the equal-weight anchor does not match (1.63 against 1.54), and the reported benchmark rows and the stated test period differ from those in the public code | About 6 h (three seeds, GPU) |
| Marzban et al. (2023), WaveCorr journal version | No verdict (over budget) | Estimated about 180 hours by the pre-specified formula (about 70–90 hours from epoch times alone); same method as WaveCorr above, not an independent case | 36 s (timing run) |
| Qiu et al. (2021), quantum finance system | Not reproduced | Sharpe 3.92 against 1.61 reported under the pre-specified definition of the current public code; rescaled after the verdict to the annualisation used at publication, 1.35, just outside the tolerance, and the best-stock anchor then matches exactly | About 45 min (CPU) |

Compute times are wall-clock times on shared hardware and partly overlap between papers.

**The first executed paper.** Gurgul et al. (2026) compare agents based on variational quantum circuits with classical agents over seven expanding-window folds. We executed the public code with its seed, the statevector simulator and data from the same source for the stated period. The quantum agents' seven-fold mean Sharpe ratios were −0.41 and −0.27, against 0.73 and 0.65 reported, and neither exceeded our mean–variance benchmark. The equal-weight anchor matched (0.457 against 0.438) but the mean–variance anchor did not (0.558 against 0.592). The paper states a cost of 0.15% per trade, which the public code does not charge. Over further seeds run after the verdict, the quantum agents' mean Sharpe ratios ranged from −0.41 to 0.75, so a single run, ours or the authors', is weak evidence in either direction. The paper also reports deploying the trained circuits on quantum hardware and does not state whether its Sharpe ratios come from that deployment or from simulation, so the difference between hardware and simulator remains the largest unresolved factor.

**What this sample shows.** Of the seven included papers (Table 4.6), three reached a verdict within the budget, and none of the three was reproduced; the other four reached no verdict, for reasons of execution, compute or the absence of a reported value, and one of them (the WaveCorr journal version) is not an independent case. Three verdicts are too few to estimate a reproduction rate. Each execution needed its own environment and data sources. Screening of further records and execution continue under the same rules beyond this thesis (Section 7.2).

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

**Does the training signal respond to the cost? (pre-registered)** A cost that is charged in evaluation can still be absent from what a method learns from. Thirteen implementations from eight code lineages were assessed. In nine (the Relation-Aware Transformer, the ensemble strategy, WaveCorr, TradeMaster, the PGPortfolio fork used by Li (2024), DeepAries, MARS, Margin Trader and Markowitz Meets Bellman), the training signal responded to the cost. In four it did not: in three (the FinRL portfolio environment, AlphaMix+ and EarnMore) the cost is charged neither in training nor in evaluation, and in one (MASA) it is deducted from the evaluated portfolio value but not from the training reward. The pre-specified criterion for a training–evaluation mismatch recurring across at least two lineages was therefore not met. In the EIIE loss of FinRL's portfolio-optimization environment, a reference case, the cost enters as a constant inside a logarithm, so it has no gradient by construction. The check establishes only whether the training signal responds to the cost, not whether training makes use of it.

## 5.3 FinRL under the unified protocol

Each FinRL algorithm was retrained with five seeds in three one-year windows, starting from cash and charged 0.1% under the reference cost model (Table 5.2, Figure 5.1).

**Table 5.2.** Δ (percentage points per year, seed median) against daily-rebalanced equal weight, 0.1% cost.

| Algorithm | W0 | W1 | W2 | Outcome |
|---|---|---|---|---|
| A2C | −11.63 (disadv.) | −9.79 (disadv.) | −10.98 (disadv.) | Lost |
| PPO | −11.43 (disadv.) | −11.02 (disadv.) | −14.38 (disadv.) | Lost |
| DDPG | +0.36 (indet.) | +0.74 (adv.) | −1.46 (indet.) | Indeterminate; small difference |
| TD3 | +0.88 (indet.) | +0.48 (adv.) | −3.15 (indet.) | Indeterminate |

![Figure 5.1](../figures/fig2_finrl_delta.png)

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

![Before and after](../figures/fig_before_after_en.png)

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

# Chapter 6. Discussion and limitations

## 6.1 What the results show

**Advantages over an index or the reported baselines that could be traced lay mainly in fixed allocations, exposure and the initial holding (largely exploratory).** In the author's system, most of the test result was reproduced by equal weight held along the policy's exposure path, and about two thirds of its test log growth came from the evaluation's initial holding (Chapter 3). Under the unified protocol, two FinRL agents had become fixed-weight portfolios and one was indistinguishable from its untrained initialization; the stored runs behind the reported curve of Markowitz Meets Bellman were first-day buy-and-hold positions; the ensemble strategy's advantage over equal weight was matched by equal weight under the same turbulence rule; and Adaptive DDPG reached its reported level in our runs only with sales hard-coded in the test environment, as did untrained networks (Chapters 4 and 5). For the ensemble strategy the source of its gap to the reported value, and for the Relation-Aware Transformer the source of its deviation, were not identified, and where the reported value was not reproduced there was no advantage to explain.

**These cases come mainly from one code lineage.** Apart from the author's system, every case in which an advantage was traced to fixed allocations, exposure or a hard-coded rule occurred in the FinRL library (the FinRL agents and Markowitz Meets Bellman) or in code of its developers or extending it (the ensemble strategy and Adaptive DDPG; Table 6.3). For the last two, the link rests on the hosting repository and the research group rather than on recorded code derivation, and for Adaptive DDPG the finding concerns our runs. The diagnostics that revealed these properties were also applied mainly to that code, so the concentration reflects in part where we looked. The one independent code base examined in the same way, WaveCorr, showed a different problem: its advantage was not explained by its mean allocation and, in our run, depended on two misaligned input files. Near-equal-weight behaviour was not confined to the FinRL group (DeepAries' daily returns were highly correlated with equal weight), but there it had no reproduced advantage to explain. The initial holding was material in the author's system; in the three published code bases tested (four implementations), the policies had no learned inertia and it was not material, and the others were not tested.

**Summary metrics did not reveal these properties.** In every case above, the cumulative return and Sharpe ratio that a paper would report looked like evidence of a learned allocation, and PPO and TD3 met the reproduction criterion. What revealed the behaviour were simple checks, mostly comparisons with portfolios that need no learning: equal weight on the same assets and exposure path, an untrained policy with the same seed, a check for unchanged holdings, the environment's fixed rules applied to equal weight, a second initial holding and a date check of the inputs.

**For most papers, no reproduction could be attempted.** In the main sample, the most common outcome was that no official code could be found from the paper and public sources, and several repositories were reachable only through an author's personal account. Because our search was not exhaustive and authors were not contacted, this describes what a reader can find, not what exists.

**Verdicts depended on procedures the papers do not specify.** The AlphaMix+ verdict changes with the reported epoch, the definition of the market average and the data snapshot (partially reproduced on the authors' 29-stock files), and the MARS verdict with the code version and evaluation window. The released script of Markowitz Meets Bellman uses five stocks where the paper describes thirty. We report both readings where a choice is open and do not attribute the failed verdicts to these choices.

**For FinRL, the reproduced advantage over the index did not extend to equal weight.** The claim against the Dow Jones Industrial Average held for all four algorithms, yet none retained an advantage over daily-rebalanced equal weight of the same assets. The protocol changed several things at once (costs, a cash start, additional windows and the comparator), so this does not isolate the effect of the comparator. In an exploratory analysis of the paper's test year, a deterministic PPO policy whose weights stayed within 0.001 of 1/N earned, at zero cost, a return within the tolerance band of the reported value, so the reproduced advantage is consistent with equal weight having outperformed the index in that year.

**Configured costs were not always charged.** Two of three official environments did not charge the configured cost, so their results are zero-cost results whatever rate is configured. A configuration value or a sentence in a paper was therefore not sufficient to establish that a cost was applied; injecting trades settled the question in each runnable case. These failures were concentrated in one lineage: both environments that did not charge the cost, and three of the four implementations whose training signal did not respond to it (FinRL itself, AlphaMix+ and MASA; Li, Tam and Yeung, 2024), derive from the FinRL stock-portfolio environment by our reading of their code.

These results do not show that RL allocation cannot outperform simple allocation, and they do not show that any paper's reported numbers are wrong.

## 6.2 Relation to prior work

Near-equal-weight behaviour has been reported for EIIE with modified public code (Li, 2024) and for RL factor portfolios (André and Coqueret, 2020), and boundary-seeking actions are known in continuous control (Seyde et al., 2021). Our results add that such behaviour occurs in the official code of a published method, that a related degeneracy, first-day buy-and-hold, underlies the stored runs behind a reported result (exploratory), that in the FinRL portfolio environment the softmax over actions in [0, 1] bounds every weight to [1.34%, 9.15%] with 28 assets, and that the same methods' reproduced claims are consistent with this behaviour. Kruthof and Müller (2025) ask whether deep RL can beat 1/N with agents they implement; our unit of analysis is the published method and its released code. The low availability of code agrees with Felizardo et al. (2022) and Srikantha et al. (2026), and the dependence of verdicts on unspecified procedures and seeds echoes Henderson et al. (2018). The seed dependence of the author's system is an instance of the same sensitivity, and the start-state study adds, for RL policies with inertia, a test of how the initial holding interacts with damping and the market's first days, beyond the known sensitivity of backtests to their start dates (Anderson et al., 2012).

## 6.3 A proposed minimum checklist

The failures found in this study suggest what a reader would need in order to judge an RL portfolio result. We propose a short checklist, ordered by the claim a paper makes (Table 6.1).

**Status of the proposal.** This is neither a validated standard nor a benchmark. The items were derived after the results were known, from the same cases that illustrate them, many from one code lineage, and they have not been validated on an independent sample (an application to two further papers is described below). Passing every item does not establish skill; failing one limits the claim that can be made. Many items are not new: REFORMS (Kapoor et al., 2024) covers computational reproducibility and data leakage for machine-learning-based science, and PRUDEX-Compass (Sun et al., 2023) evaluates financial RL with several seeds, rolling test periods and an equal-investment market average. Our contribution is narrower: checks that are mostly carried out by running code, each tied to a case observed in released code or in the author's system.

**Table 6.1.** Proposed minimum checklist. A claim at one level presupposes the levels above it.

| | Item | Case in this study |
|---|---|---|
| **A** | **Can the result be regenerated?** | |
| A1 | Link from the paper to the code, and the version used | 31 of 52 papers in the main sample exited at the code-availability stage; the MARS verdict differs between code versions |
| A2 | Assets and dates actually used by the released scripts, with the data or a script that rebuilds them | The released Markowitz Meets Bellman script uses five stocks; the paper describes thirty |
| A3 | Number of runs and configurations tried, and the rule that selects the reported configuration, seed or epoch | The AlphaMix+ verdict changes with the epoch; the author's seed was second-best of sixteen |
| A4 | Initial holding, and any rule in the environment that overrides the policy | Adaptive DDPG's test environment replaces all actions with sales in two hard-coded windows |
| A5 | All final hyperparameters and seeds, and a command that regenerates the reported table | WaveCorr's released hyperparameters differ from the paper's; the ensemble strategy's thresholds are hard-coded |
| **B** | **Is it better than simple allocation?** | |
| B1 | An executed check that all inputs are joined by date and contain nothing from after the decision | WaveCorr: Sharpe ratio 1.39–1.95 with the original inputs, 0.12–0.23 with two files date-aligned |
| B2 | Injected trades, with the charged cost compared with a hand calculation | Two of three environments did not charge the configured cost |
| B3 | Daily-rebalanced 1/N on the same assets and dates at the same cost | FinRL exceeded the index, but no algorithm retained an advantage over 1/N |
| B4 | Several seeds and non-overlapping test windows, all reported, with intervals | WaveCorr on aligned data exceeded 1/N in log growth in one of three windows |
| B5 | If decisions depend on previous holdings, a second initial holding | The author's system: +8.73% fully invested at the start, +2.86% after a warm-up |
| **C** | **Does the advantage come from learned decisions?** | |
| C1 | Untrained policy with the same seeds in the same environment | Adaptive DDPG: mean Sharpe ratio 1.50 untrained, 1.49 trained, both with the sales rule |
| C2 | The environment's fixed rules applied to 1/N | Ensemble strategy: 1/N with the turbulence rule 1.19; best RL run 1.18 |
| C3 | 1/N held along the policy's exposure path, and the policy's mean weights held fixed | The author's system: 2.60, against 2.00 for 1/N on the same exposure path |

Four points govern its use. First, B1 has to be run, not read: our own static reading for leakage did not detect the WaveCorr misalignment, because it examined the code and not the data that the code loads. Second, the items under C can weaken a claim but not prove it: WaveCorr's advantage appeared only after training, yet depended on misaligned inputs, and an untrained policy that outputs uniform weights, as for WaveCorr and the Relation-Aware Transformer, adds little to B3 and should be reported as uninformative. Third, B4 has no validated threshold. Our rule of four out of five seeds measures consistency across training runs, not significance, and in an exploratory calibration it accepted up to 37% of portfolios without skill with five seeds and three one-year windows; Appendix A outlines a draft rule with at least five windows and an interval condition. Fourth, released code is not sufficient for A. Where code cannot be released, daily weights and the prices used allow returns and costs to be recomputed, but not training or the absence of future information. Links also change: near the end of the study, 29 of 32 official repositories still resolved, and of the 21 for which we had recorded the commit we ran, the files we ran had since changed in five.

**A report card.** We recommend reporting the items side by side, without combining them into one score; "not tested" is a valid entry and not a failure. Table 6.2 fills in the card for the FinRL agents from results already reported.

**Table 6.2.** Example report card: FinRL agents (28 assets, three one-year windows, five seeds, start from cash, cost 0.1%).

| Field | A2C | PPO | DDPG | TD3 |
|---|---|---|---|---|
| A. Reproduction of the paper's value and claim | Partial | Reproduced | Partial | Reproduced |
| B1. Inputs joined by date (exploratory) | Passed | Passed | Passed | Passed |
| B1. Executed test for future information (paper's test year) | Passed | Passed | Not tested | Not tested |
| B2. Cost charged by the original environment | Failed | Failed | Failed | Failed |
| B3–B4. Difference from 1/N in log growth, pp per year (95% interval) | −10.7 (−11.8, −9.6) | −12.3 (−13.5, −11.1) | +0.06 (−0.9, +1.0) | −0.18 (−1.4, +1.0) |
| B4. Classification under the unified protocol | Lost | Lost | Indeterminate | Indeterminate |
| B5. Second initial holding | Not applicable | Not applicable | Not applicable | Not applicable |
| C1. Behaviour against untrained policies (exploratory) | Distinguishable | Not distinguishable by the measure used | Fixed weights arise in training | Fixed weights arise in training |

*Notes.* The B3–B4 rows use the reference cost model, because the original environment did not charge the configured cost. The executed test for future information covers inference only, on ten dates of the paper's test year; leakage during training and precomputed indicators were not tested. Its sensitivity for A2C is low: an injected one-day look-ahead changed the decision on only 12 of 50 model–date pairs (45 of 50 for PPO), so a pass for A2C cannot be told apart from insensitivity to the inputs. The A2C and PPO rows of B3–B4 use the stochastic prediction of the official tutorial; with deterministic prediction A2C is indeterminate and PPO lost, both with differences below 2 percentage points per year. C1 compares behaviour, not returns, and uses policies trained with the original code and, for A2C and PPO, deterministic prediction, whereas B3–B4 use policies retrained with costs. B5 does not apply because these policies do not observe their holdings. The card is not a ranking.

**Applying the checklist to papers outside these cases.** Under a pre-registered procedure, we applied the checklist to the first two papers included from the fixed search frame of Section 4.7 (Gurgul et al., 2026; Pavithra and Vijayashree, 2026a), neither of which was among the cases from which it was derived. Items were coded from the paper and repository only, without running code. For both papers every item could be coded, in under an hour each (none was coded as undeterminable; two items were not applicable to one paper). Both papers met A2 and, for the parts of the code read, B1; both partly met A1, B3 and B4; neither met C1 or C3. For Gurgul et al., reading found, before the code was executed, that the public code does not charge the transaction cost stated in the paper (B2; Section 4.7). A reading-based B1 code is weak evidence, since in this study a date misalignment was found only by execution (WaveCorr). The pre-registered procedure planned a second rater; with two included papers it was not used, so a single rater, involved in deriving the checklist, coded both papers and agreement was not assessed. The sample is too small to estimate how often items are met. For these two papers every item could be coded by reading; this does not show that the items are valid or that they predict reproduction.

## 6.4 Limitations

**What the verdicts can support.** The verdicts state whether the released code, run under definitions fixed in advance, yields the reported values and claims. They do not show that a paper's numbers are wrong: there is no record linking the reported numbers to a specific run of the released code, and our runs differ from the authors' in hardware, library versions and nondeterminism. An indeterminate classification is not evidence of no advantage, and the equivalences of Section 5.5 hold for the configuration tested. We contacted the authors of two pre-selected methods with questions about unstated settings and received no reply, so the verdicts do not incorporate author input.

**Sample and selection.** The methods studied in depth are those with official code that we could run, and several share a code lineage (Table 6.3). The funnel samples were not drawn by a systematic search, S-Q was run after S56 was known, and papers over the compute budget were not run, so the judged papers favour code that is light to run. The further sample of Section 4.7 comes from a recorded frame but was screened by a single screener after the main verdicts were known. No rate of reproduction is computed from these papers; the claims concern the code bases examined.

**Table 6.3.** Code lineage and source-of-advantage diagnostics for the judged code bases.

| Code base | Lineage | Verdict | Source-of-advantage diagnostics |
|---|---|---|---|
| DeepAries | Independent | Not reproduced | No reproduced advantage; returns correlated 0.98 with 1/N |
| AlphaMix+ | Derived from the FinRL stock-portfolio environment | Not reproduced (partially reproduced on the authors' 29-stock data) | Not applied |
| FinRL A2C, PPO, DDPG, TD3 | FinRL library | Partially reproduced | Fixed weights (DDPG, TD3); untrained behaviour (PPO); turnover of stochastic prediction (A2C, PPO) |
| MARS | Independent | Not reproduced | No reproduced advantage |
| Ensemble strategy | Repository of the FinRL developers | Partially reproduced | Advantage matched by 1/N with the same turbulence rule |
| Relation-Aware Transformer | PGPortfolio environment | Partially reproduced | Source not identified |
| Margin Trader | FinRL data pipeline, own margin environment | Not reproduced | No reproduced advantage |
| Markowitz Meets Bellman | FinRL library | Partially reproduced | First-day buy-and-hold behind the reported curve |
| WaveCorr | Independent | Reproduced | Not explained by mean allocation; depended on two misaligned input files |
| Practical DRL | Own environment; repository now hosted by the FinRL developers | Partially reproduced | Contribution of training not resolved |
| Adaptive DDPG | Extends the Practical DRL environment | Reproduced | Level reached with hard-coded sales; untrained networks reached it too |
| HARLF | Independent | Partially reproduced | Not applied |

Lineage is assigned from the code (imports, environment classes and stated derivation); where only the hosting repository or research group links a code base to the FinRL developers, the table says so.

**The funnel.** "No official code found" includes the limits of our search. The check of the code-availability stage was carried out by a single rater who was not blind to the original judgments; as a partial substitute, a language-model agent, not an independent human rater, re-searched a pre-specified sample of 15 papers and agreed with the rater on whether official code existed in all 15. Execution outcomes depend on our hardware, software and time budget.

**Data and universes.** Several targets use asset lists chosen with information from after the start of their data, and two (FinRL and AlphaMix+) were run with 28 of their stocks because others had no data or could not be downloaded. Because our primary baselines use the same assets, relative comparisons are not affected, but absolute performance may be overstated for policy and baseline alike. For AlphaMix+, a sensitivity run on the authors' 29-stock files was partially reproduced; because those files also differ in adjusted prices, it does not isolate the effect of the missing stock. For WaveCorr, the released code reads the first 50 files in directory order, which need not match the paper's selection.

**Runs, seeds and power.** Most targets were run with five or ten seeds. The four-of-five rule is a consistency criterion, not a significance test (a one-sided sign test of four of five positive seeds has p ≈ 0.19). The minimum detectable effects for FinRL were 0.07–0.19 in Sharpe ratio and 1.1–1.7 percentage points per year in log growth, so smaller differences cannot be excluded. Resampling the runs behind each verdict with replacement left the verdicts of MARS, the ensemble strategy and the Relation-Aware Transformer unchanged in at least 94% of resamples, but the FinRL and the 28-stock AlphaMix+ verdicts in only 68–87%, because their aggregates lie close to the tolerance boundaries; the 29-stock AlphaMix+ grade is likewise kept by margins below 0.3 percentage points.

**Protocol choices.** Retraining with costs used the original hyperparameters without re-tuning. The equivalence margins were derived from one paper and applied against equal weight. The A2C classification depends on stochastic prediction. Where the released code and the paper differ, we followed the code and report the difference.

**Exploratory findings.** The diagnostics of Chapter 5 were motivated by earlier results and describe particular code under particular settings. Some released repositories omit components that the papers propose, such as knowledge distillation in Markowitz Meets Bellman, and those components were not evaluated.

**The author's system.** Apart from the tests identified as pre-registered, the work of Chapter 3 was exploratory; several design choices were made after test-period results had been seen, each design was trained with one seed, and the validation and test periods were short. The universe was chosen with information from after the start of the sample, and the cost model has no slippage or market impact. The work was designed, run and interpreted by one researcher. Further limitations are given in Appendix B.

**Use of generative AI.** Generative AI tools, mainly Claude (Anthropic), were used to write and run analysis code, to search and screen the literature, to read code, to carry out partial re-checks, to check drafts against the recorded outputs and to edit the English text. Verdict rules were fixed in advance and numerical verdicts were computed by scripts; the author is responsible for all content.

# Chapter 7. Conclusion

## 7.1 Summary

This thesis asked, for published reinforcement-learning portfolio methods, whether the authors' official code regenerates the reported result, whether the result exceeds equal weight on the same assets under the same conditions, and, in exploratory analyses, whether any remaining advantage comes from learned decisions. The question was motivated by a system the author built, which did not pass checks at the second and third levels.

**Across the twelve papers (post hoc).** In our runs of the released code of twelve papers, six were not ahead of equal weight on the same assets in at least 80% of runs in the paper's test period (five to seven under single changes of rule). Each of the other six left a question open that its return alone could not answer (Table 5.4 and Figure 7.1; this grouping was made after all results were known). In the RL portfolio code we ran, neither a reproduced number nor a higher return than a market index was sufficient evidence that a method had learned to allocate.

![Figure 7.1](../figures/fig_three_levels.png)

**Figure 7.1.** The twelve judged papers at three levels of evidence. Level 1 is the pre-specified verdict (Table 4.3). Level 2 compares our runs of the released code with 1/N on the same assets in the paper's test period, at each code's own cost (Table 5.4), not under the common protocol. Level 3 gives the question left open (Tables 5.4 and 6.3). The grouping at levels 2 and 3 was made after all results were known, and level 3 is exploratory.

**What was found.** Of the twelve papers judged under criteria fixed in advance, two were reproduced, six partially reproduced and four not reproduced (two, seven and three if AlphaMix+ is judged on the authors' 29-stock data, a sensitivity analysis); none of the four pre-selected methods was fully reproduced under the main criterion, although FinRL was under each of three alternatives. In the main sample, 31 of 52 papers exited at the code-availability stage. Under a common protocol with costs, several test windows and five seeds, none of the methods re-evaluated retained an advantage over equal weight; two FinRL algorithms and WaveCorr on date-aligned data lost it, and two FinRL algorithms and Practical DRL were indeterminate, which is not evidence that no advantage exists. Two of three official environments did not charge the configured cost.

The author's system had a Sharpe ratio of 2.60 in its test period, against 0.26 for equal weight, but in a held-out period evaluated once under rules fixed in advance it returned −0.32%, against +2.03% for equal weight held along its exposure path. Thirteen of its sixteen seeds had a negative Sharpe ratio in validation, and about two thirds of its test log growth came from the evaluation's initial holding.

**What it means.** Both reproductions carry a qualification: WaveCorr's advantage, in our run, depended on two price files misaligned by three trading days, and Adaptive DDPG's reported level was also reached by untrained networks under a sales rule hard-coded in the test environment. Where the source of an advantage over an index or the reported baselines could be traced, it lay mainly in properties that need no learning: in the author's system, the exposure path and the initial holding; in FinRL's agents, fixed allocations; behind the reported curve of Markowitz Meets Bellman, first-day buy-and-hold; and in the ensemble strategy and Adaptive DDPG, rules hard-coded in the code. Apart from the author's system, all of these cases come from the FinRL library or code linked to it, for two only through the hosting repository or research group (Section 6.1). The reported return and Sharpe ratio did not reveal these properties; reading the code, checking the data, injecting trades and comparing with portfolios that need no learning did.

**Limits.** These results do not show that any paper's numbers are wrong or that RL cannot outperform equal weight. They show that certain failure modes occur in released code, not how often. The papers are not a random sample, several share a code lineage, hyperparameters were not retuned, and most analyses of causes are exploratory.

**What readers and authors can use.** We propose that an RL portfolio result be read through three questions, in order: can it be regenerated, is it better than equal weight under the same conditions, and does the advantage come from learned decisions? The checklist of Section 6.3 turns these questions into checks that authors can apply before submission and reviewers can use to judge how strong a claim the evidence supports. It was derived from the cases studied here and has not been validated on others; applied by reading to two papers outside these cases, all its items could be coded (Section 6.3). As first reported, with one seed and one initial holding, the author's own system would not have passed the checks at the second level.

## 7.2 Towards a systematic reproduction study

The verdicts in this thesis come from a convenience sample and from a small sample drawn from a frame built after the convenience sample was known (Section 4.7). Neither supports a statement about how often published RL allocation results can be reproduced. A study that could support such a statement would need the following.

- **A protocol registered before searching.** The protocol would be registered with a public registry such as OSF and would cover the question, the databases and full queries, the inclusion criteria, the verdict rules, a resource budget per paper and stopping rules, followed by a new search run after registration.
- **More than one database and more than one screener.** At least a random part of the records would be screened independently by a second person, and agreement would be reported.
- **Execution of every included paper within a fixed budget.** Papers that exceed the budget or cannot be run without changing the method would be counted as such, not dropped.
- **Reporting.** Search and screening would follow the PRISMA 2020 flow diagram (Page et al., 2021), and the execution and verdicts would be reported against a consensus checklist for machine-learning-based science such as REFORMS (Kapoor et al., 2024).

The sample of Section 4.7 serves as a pilot for such a study. In it, few screened records led to linked author code, and each execution required its own environment and data sources, so the budget and stopping rules matter as much as the search. Applying the checklist, registered in advance, to code outside the FinRL lineage with a second independent rater is the first step. Developing it into a benchmark would further require a fixed public dataset with a rule against repeated tuning on the test period, a common scoring program, recalibration of the draft decision rule of Appendix A, and reference results obtained under identical conditions.

**Outlook.** A future paper on RL portfolio management could report, beside its return and Sharpe ratio, whether the result can be regenerated, how it compares with equal weight under the same conditions, and what remains when learning is removed. Readers could then judge the strength of a claim from the paper itself, rather than by reconstructing it afterwards as this thesis had to do.

# Appendix A. A draft evaluation protocol for RL portfolio methods (v0.1)


## A.1 Purpose and status

The protocol asks one question: **on the same assets, dates and costs, does a method exceed a daily-rebalanced equal-weight portfolio (1/N)?** It is a draft evaluation protocol, not a benchmark: it fixes the procedure, the comparators and a decision rule, but not yet a shared dataset or reference results. No method in this thesis is judged by it, and the verdicts of Chapters 4 and 5 are unchanged. A reference implementation of the scorer and of the checks in Section A.3 (version 0.1.0, with synthetic tests) accompanies this appendix (https://github.com/winbean-kwon/ToBeRich/tree/main/tools/rlpf_eval).

## A.2 What is submitted

1. Code and its version, the input data or a script that rebuilds them, all final hyperparameters and seeds, and a command that regenerates the reported table.
2. Daily target weights, including cash, for every seed and test window, with the prices used. For methods that trade shares, the weight is the value of each holding after trading divided by the portfolio value; the conversion is approximate and is reported.
3. The same weights for an untrained policy with the same seeds.
4. The number of configurations tried and the rule that selected the reported configuration, seed and epoch.

If code cannot be released, the weights and prices alone can be scored; checks that need the code or the input data are then recorded as "not tested".

## A.3 Validity checks before scoring

| Check | Passed when |
|---|---|
| Date alignment | Every input is joined by date, confirmed on the data as loaded |
| Future information | In the raw files, by calendar date, all values after day *t* are changed and the data are reloaded through the method's own loader; with the trained model and random state fixed, the weights of day *t* are unchanged, for a sample of dates specified in advance |
| Scorer cost | Injected trades are charged the amount calculated by hand |

The future-information check needs no retraining and does not detect leakage during training. A failed check means that no result is reported. A check that could not be run is recorded as "not tested", and the result is provisional. Whether the method's own environment charges the cost is reported separately, because the common scorer recomputes it.

**Worked examples.** Each check was run on correct and deliberately broken synthetic inputs. All ten cases gave the expected outcome. The expected outcomes were written into the test script and were not registered beforehand; this is a software test, not evidence about any method.

| Check | Correct input: passed | Broken input: detected |
|---|---|---|
| Date alignment | Files with the same dates | One file with three days missing |
| Future information | Files joined by date, past returns only; the file with missing days joined by date | Next-day return used as input; the file with missing days joined by row |
| Scorer cost | Cost on drifted turnover | Configured cost never charged; turnover counted at half |

One failure was included because the check cannot detect it: a policy that used future data only during training passed the future-information check. On the 69 public WaveCorr price files, the date-alignment check flagged three files, a case known beforehand; two of them were among the fifty files in our run. The synthetic examples were constructed by us, and the date-alignment check assumes that most files carry the correct dates.

**Applied to released code (pre-registered).** The future-information check was applied to WaveCorr and to the FinRL A2C and PPO agents (the paper's test year, saved models, ten dates per model). With the original WaveCorr data, the weights of day *t* changed for all five models, from the decision two rows earlier onward, as expected from the misalignment of Section 5.8; with the date-aligned data, all five passed, with no change at or before *t*. All ten FinRL A2C and PPO models passed. The same test detected an injected one-day look-ahead in the FinRL loading step for all ten models (positive control); per model and date, the injected leak changed the decision at *t* in 12 of 50 cases for A2C and 45 of 50 for PPO, so detection for A2C relies on testing several dates. Shifting only the technical indicators produced practically the same changes, which suggests (exploratory) that a leak confined to the covariance input would be unlikely to be detected at this tolerance. The WaveCorr result serves as a positive control for a known defect, which a comparison of file dates alone also finds, not as evidence of the check's power. Like other perturbation-based look-ahead tests, the check can reveal leakage but not exclude it, and it does not examine leakage during training or values precomputed within a row.

## A.4 Scoring conditions

- **Timing.** Weights decided with data up to the close of day *t* earn the return from the close of *t* to the close of *t*+1. Execution at the decision close is an idealization.
- **Cost.** 0.1% of turnover, measured from drifted holdings: V(t+1) = V(t) · (1 − c·τ) · (1 + w·r). Here w and r cover risky assets only; cash is 1 − Σw ≥ 0 and earns zero; τ is the sum of absolute differences between the new weights and the drifted weights w(1 + r)/(1 + w·r), and includes the first purchase.
- **Start.** Cash, for the method and the comparators. A method whose decisions depend on its holdings is also run from 1/N, with separate weights. The decision uses the cash start; the 1/N start is reported beside it.
- **Windows.** At least five consecutive, non-overlapping test windows of 252 trading days, more if feasible. Their number is fixed before any result is seen. Each model is trained only on data before its test window, which may include earlier test windows; configurations are selected before the first test window.
- **Seeds.** Five per window, by convention. All runs are reported.
- **Comparators.** Daily-rebalanced 1/N (primary); 1/N bought and held; the untrained policy. The last two are reported and do not enter the decision.

## A.5 Decision rule

Let Δ be the daily log return of the method minus that of 1/N, averaged over the five seeds and summed within blocks of 21 trading days. Five windows give 60 blocks.

- **Better:** the two-sided 95% t-interval of the mean block value lies above zero, and the seed-averaged Δ is positive in at least two thirds of the windows (four of five).
- **Undetermined:** otherwise. This is not evidence that no advantage exists. If the mirror-image condition holds, the result is described as below 1/N; this side was not calibrated and is descriptive only.

The difference in annual log growth, its interval and all window values are reported with the decision; the Sharpe ratio is secondary. Results are not combined into one score, and methods evaluated on different assets or dates are not ranked.

## A.6 Calibration (exploratory)

The rule was chosen by criteria fixed before the calculation, after similar behaviour had been seen in synthetic data: at most 5% of portfolios without skill accepted, and at least 80% detection of an advantage of 5 percentage points per year after costs, each in the least favourable class of portfolios. Markets were generated from the daily returns of 28 U.S. stocks (2009–2021) by equalizing mean returns across stocks and resampling dates in blocks of 126 days. Portfolios without skill had random weights, either fixed or redrawn every 21 days.

**Table A.1.** Acceptance of portfolios without skill, and detection of a true advantage (five seeds; least favourable of the classes tested).

| Rule | Windows | Accepted without skill | Detected, 5 pp/yr | Detected, 2.36 pp/yr |
|---|---|---|---|---|
| Four of five seeds, in the last window and in two thirds of windows (rule used in Chapter 5) | 3 | 37.3% | 92.5% | 58.9% |
| Interval and window condition | 3 | 1.9% | 70.5% | 22.7% |
| **Interval and window condition** | **5** | **1.8%** | **87.6%** | **33.7%** |
| Interval and window condition | 8 | 1.6% | 96.1% | 46.5% |

Five was the smallest number of windows that met both criteria among those tested (1, 3, 5, 8 and 12). The interval condition alone performed similarly (1.9% and 88.7% with five windows). The window condition can only lower acceptance, so the criterion of lowest acceptance favoured the combined rule almost by construction. The 37.3% applies when all seeds hold the same portfolio; with fixed portfolios drawn independently for each seed it was 6–7%. The number of seeds was not selected by the calibration: in the least favourable class all seeds are identical, so additional seeds carry no information.

On the actual price path, which was not used for the choice, the largest acceptance of the combined rule was 3.0% with five windows and 5.3% with twelve, above the 5% limit; the stocks were chosen with later information.

**Limits of the calibration.** It covers one universe, chosen with later information, and one cost level. All portfolios in Table A.1 were fully invested and deviated from 1/N less than some learned policies do (WaveCorr, for example). A follow-up stress test of the frozen rule, with portfolios that hold cash, time their exposure or concentrate in a few stocks (mean deviation from 1/N 0.50–0.74, counting cash as a position), found acceptance of at most 1.5% under the same null with a positive equity premium (2.1% with a zero premium), but detection of a 5 pp/yr advantage of only 19% in the least favourable class with five windows; about 15 pp/yr was needed for 80% detection in the classes tested. For such methods an undetermined result says little about advantages below that size. Windows with falling stock prices, in which holding cash alone can exceed 1/N, were not tested, so the rule is only partially calibrated for methods that hold cash. The calibration used one-year windows and does not transfer directly to the longer windows used for Practical DRL and WaveCorr. The advantage added was constant every day, which is easier to detect than most real advantages. The 5-point target is a proposal. Small advantages are often missed.

## A.7 What is needed for version 1.0

1. A fixed public dataset whose asset list is determined at the start of each window, with redistributable prices.
2. Recalibration on that dataset, including methods that hold cash.
3. Publication of the scorer, with tests beyond the examples in Section A.3 written by someone other than its author.
4. Reference results for several methods under identical conditions.
5. A final test on data that arrive after the rules are frozen.

# Appendix B. Development and further checks of the author's system

This appendix reports the development of the author's system (Appendices B.1–B.3) and further checks of it (Appendices B.4–B.11). Chapter 3 summarises the parts on which the main text relies.

## B.1 Hierarchical RL, structured actions and time-series encoders

The author's own system (Appendix B.3) ports a hierarchical method from high-frequency trading. EarnHFT (Qin et al., 2024) trades a single cryptocurrency with discrete positions at second-level frequency in three stages: a dynamic-programming teacher supplies optimal action values under different risk preferences and is used to train a large pool of agents; a validation stage keeps a small, diverse subset for each market regime; and a router selects among them. Its authors report that single PPO and DQN agents underperform the hierarchy on four cryptocurrency datasets. Hierarchical RL has also been applied to multi-asset portfolios with other splits of the problem: between allocation and order execution (HRPM; Wang et al., 2021) and between stock selection and weighting (Zha et al., 2022). More generally, a fixed set of sub-policies with a policy that switches among them is an instance of the options framework (Sutton et al., 1999).

Two recent portfolio methods inspired the action design used in Appendix B.3: FreQuant (Jeon et al., 2024), which assigns weight only to the assets with the highest learned scores, and DeepClair (Choi et al., 2024), which takes long positions in the highest-scored and short positions in the lowest-scored assets and uses a separate market module to set the ratio between them. Damping weight changes, used at execution time in Appendix B.3, relates to smoothness regularization of RL controllers in robotics (CAPS; Mysore et al., 2021), where the smoothing enters training rather than execution.

The state of the author's policies is produced by time-series encoders. Recent forecasting backbones include patch-based and inverted Transformers (PatchTST, Nie et al., 2023; iTransformer, Liu et al., 2024), an MLP-based stock model (StockMixer, Fan and Shen, 2024), a graph network that learns relations among variables (MTGNN, Wu et al., 2020), state-space models (Mamba, Gu and Dao, 2023), and Chronos (Ansari et al., 2024), a language-model architecture pretrained on many time series and usable without further training; reversible instance normalization (Kim et al., 2022) addresses distribution shift, changes in the mean and variance of a series over time. Appendix B.2 compares several of these on Korean stocks and uses a combination of Chronos and MTGNN as the encoder for RL.

## B.2 Forecasting and RL allocation on equities

---

**Summary.** The project began with a different question: can deep time-series models forecast Korean stock returns well enough to drive a portfolio? Across eight forecasting backbones, directional accuracy on the held-out test sequences lay between 0.496 and 0.515, around the share of up-moves (0.505). The forecasting signal was weak at best. An encoder built from these backbones then served as the state of a PPO agent allocating among five clusters of stocks. The first result, +0.28% against +34.33% for equal weight over two test years, was unreliable: the same code with a different encoder gave +137.22%, and inspection of the pipeline revealed four defects, including overlaps between the periods used to build the clusters and the encoder and the test period. After these and the cost accounting were corrected, the agent beat equal weight in nine of ten runs, but a static portfolio holding its average training-period weights performed almost identically: it had learned a fixed tilt, not a timing rule. A hierarchical variant chosen on validation failed in the test period. On U.S. large-capitalization stocks, single runs found a raw-price PPO agent tied with equal weight, an embedding-based agent behind it, and a hierarchical variant close to it. None of these equity experiments found an RL allocation that beat equal weight through decisions made period by period.

---

### B.2.1 Data

The Korean universe consists of stocks listed on the KOSPI market at the time of data collection. Of 837 stocks, those with fewer than 500 trading days or more than 10% missing volume over 2020–2026 were removed, leaving 781. Because the universe consists of currently listed stocks and the filters use the whole sample, delisted stocks are excluded and the universe is subject to survivorship bias, which favors equal weight and any static tilt as much as it favors a learned policy. Daily data from January 2020 to May 2026 (about 1.18 million stock-days) provide twenty input features per stock: adjusted close, open, high, low and volume, and fifteen technical indicators (5-, 20- and 60-day simple and 12- and 26-day exponential moving averages, MACD with its signal and histogram, 14-day RSI, Bollinger band width, volume ratio, one- and five-day returns, 20-day volatility and 14-day ATR). Each input is a 60-day window normalized per window with reversible instance normalization (RevIN; Kim et al., 2022) and split into twelve five-day patches; the forecasting target is the direction of the five-day forward return.

For the forecasting experiments, the sequences were split by date into training (to June 2024), validation (second half of 2024) and test (January 2025 to May 2026). These splits differ from the RL periods of Section B.2.3, and the forecasting test period overlaps the RL test period (2024–2025). The share of up-moves is 0.505 in the forecasting test split and 0.450 in validation, so directional accuracy has to be read against the share of the majority direction in the same split.

### B.2.2 Forecasting

**Frequency-domain features.** A gradient-boosting classifier (LightGBM; Ke et al., 2017) on 40 summary statistics of the features reached an area under the ROC curve of 0.512 on the validation split, which also served for early stopping. Adding sixteen discrete-wavelet features raised it to 0.523, and adding thirteen Fourier features as well to 0.525; Fourier features alone lowered it to 0.509. These are single-split results without intervals. One possible reading is that wavelet features help because they retain when a frequency component occurs, but differences of about 0.01 in this range do not establish it; the level of predictability stays close to chance.

**Clustering.** To give an allocation policy a small action space, stocks were grouped by the shape of their price paths rather than by industry. K-means with the soft dynamic-time-warping distance (Cuturi and Blondel, 2017; implemented in tslearn, Tavenard et al., 2020) was applied to standardized monthly cumulative returns of the 757 stocks with at least 700 trading days in 2022–2024. Over $K$ from 5 to 20, the Euclidean silhouette score was highest at $K = 5$, the smallest value tried; one cluster held 299 of the 757 stocks. The clustering window overlapped the later RL test period, one of the defects of Section B.2.4.

**Forecasting backbones.** Eight backbones were compared: StockMixer (Fan and Shen, 2024), PatchTST (Nie et al., 2023), iTransformer (Liu et al., 2024), Chronos without further training (Ansari et al., 2024), Chronos fine-tuned with low-rank adaptation (LoRA; Hu et al., 2022), MTGNN (Wu et al., 2020), a bidirectional GRU in place of Mamba (Gu and Dao, 2023), which could not be installed in the available environment, and a hybrid of Chronos and MTGNN. All were evaluated on the same test sequences; the learned models were trained on subsamples of 80,000 to 100,000 training sequences.

**Table B.1.** Forecasting backbones on the KOSPI test sequences (January 2025 to May 2026; single runs).

| Backbone | Directional accuracy | Spearman correlation |
|---|---|---|
| MTGNN | 0.5145 | 0.0356 |
| Chronos (no further training) | 0.5096 | 0.0192 |
| iTransformer | 0.5057 | 0.0056 |
| Chronos + MTGNN (hybrid) | 0.5056 | 0.0259 |
| Chronos with LoRA | 0.5038 | −0.0079 |
| StockMixer | 0.5033 | 0.0072 |
| Bidirectional GRU | 0.4987 | 0.0001 |
| PatchTST | 0.4960 | 0.0096 |
| Share of up-moves | 0.505 | — |

All directional accuracies lie within about one percentage point of the share of up-moves. Each backbone was run once, so the ranking cannot be distinguished from run-to-run variation. Fine-tuning Chronos with LoRA lowered its rank correlation below that of the untrained model. The backbones were compared on the test split, and the encoder chosen from them was later used in an RL test period that overlaps it, so the choice of encoder used information from the RL test period.

**The encoder.** The encoder concatenates a frozen Chronos encoder, applied to the closing-price series, with an MTGNN-style graph encoder over the twenty features of the same stock, fused into a 64-dimensional embedding. The graph connects features of one stock, not different stocks. It was chosen to combine the two strongest backbones of Table B.1, although its own accuracy (0.506) was below that of MTGNN alone. An earlier hybrid of Chronos and iTransformer (test accuracy 0.508) was also built and is used in Section B.2.4. The same Chronos–MTGNN architecture was later trained separately on cryptocurrency data for Appendix B.3.

### B.2.3 From forecasting to allocation

The first plan was to add news text to the price series. Sufficient Korean news data aligned to 781 stocks over several years could not be obtained, so the project turned to reinforcement learning: rather than forecasting returns and building a portfolio from the forecasts, a policy would learn to allocate directly from the encoder's representation. The state is the mean embedding of each of the five clusters (5 × 64) together with the current cluster weights, 325 dimensions in all; the action is a softmax over the five clusters; the reward is the daily portfolio return less a proportional cost of 0.1% of turnover. The policy is trained with PPO (Schulman et al., 2017) on 2021–2023 and tested on 2024–2025.

### B.2.4 The first result and its correction

The first agent returned +0.28% over the two test years (Sharpe 0.100, maximum drawdown −27.21%), against +34.33% for equal weight (Sharpe 1.043). An initial interpretation attributed this to the size of the state relative to the training data and to the noise of a daily-return reward.

The result was not reliable. With the same code and seed, replacing only the encoder with the Chronos–iTransformer hybrid gave +137.22%. Inspection of the pipeline revealed four defects: the embeddings were extracted without the RevIN normalization used in training; the extracted features did not match those used in training (two indicators, the 5-day moving average and the 5-day return, were replaced by the upper and lower Bollinger bands); the clustering window (2022–2024) overlapped the test period; and the encoders had been trained on data up to June 2024, also inside the test period. The four defects were not removed one at a time, so their separate contributions are unknown. With all four corrected (clusters built on 2021–2023, both encoders retrained on data to June 2023, normalization applied, feature order matched) and the cost measured against drifted holdings as in Appendix B.3, the agent was retrained with each of the two encoders and five seeds.

**Table B.2.** Corrected single-policy PPO on KOSPI clusters, test period 2024–2025.

| | Return | Sharpe | Runs above equal weight (Sharpe) |
|---|---|---|---|
| Chronos + iTransformer encoder (5 seeds) | +44.2% ± 9.3% | 1.09 ± 0.22 | 4 of 5 |
| Chronos + MTGNN encoder (5 seeds) | +41.7% ± 2.6% | 1.07 ± 0.09 | 5 of 5 |
| Equal weight (corrected accounting) | +31.0% | 0.943 | — |

The corrected agent beat equal weight in nine of ten runs by Sharpe ratio and in all ten by return, although seven of ten had a deeper maximum drawdown than equal weight (−16.1%). The source of the advantage, checked for one seed per encoder, was not timing. Holding the agent's average training-period cluster weights fixed throughout the test period gave almost the same Sharpe ratio (1.108 against 1.134 for the agent with the Chronos–iTransformer encoder, 1.099 against 1.168 with Chronos–MTGNN), and holding the test-period average weights closed the gap to within 0.01. The agent with the Chronos–MTGNN encoder kept about 96% of the portfolio in one cluster throughout the test period, with almost no variation over time; holding that cluster alone, a choice made with knowledge of the test period, gave a Sharpe ratio of 1.185. On their own validation period (the second half of 2023), the directional accuracy of the two retrained encoders (0.495 and 0.515) was below the share of the majority direction in that period (0.533). In the two runs checked, the corrected agent therefore beat equal weight through a tilt toward one group of stocks fixed during training, which an investor could hold without RL, and the embeddings appear to carry almost no timing information.

### B.2.5 A hierarchical variant on KOSPI

Before the corrections of Section B.2.4, the final recipe of Appendix B.3 without its sparse action, a pool of four agents trained under different risk preferences $\beta$ with execution-time damping and no router, was ported to the five-cluster environment. The agents were trained on 2021–2022, 2023 served as validation, and the test period was 2024–2025. This experiment used the uncorrected embeddings and clusters and was re-evaluated, but not retrained, after the accounting correction.

The agents were partly distinct: $\beta = 30$ differed from the others (correlations of weight paths 0.22–0.51), while $\beta = \pm 90$ behaved almost identically (0.955); with two years of daily data, the regime segmentation produced only seven chunks for training. Damping helped only one agent in validation, possibly because daily decisions leave little high-frequency trading for damping to remove; this was not tested. The candidate chosen on validation Sharpe ($\beta = 90$, $\alpha = 0.3$) beat equal weight in validation (1.477 against 1.302) and failed in the test period (0.137 against 1.038). Because the embeddings had the defects of Section B.2.4, part of this failure may be due to them.

### B.2.6 U.S. large-capitalization stocks

Three single-run checks were made on 44 large-capitalization U.S. stocks from ten sectors, chosen by hand among current S&P 500 members listed before 2015, so this universe too favors any long-only strategy that holds it. The agents rebalance daily with a cost of 0.1%, are trained on 2015–2022 for 100,000 steps, use 2023 for validation and are tested on 2024–2025, with the corrected accounting.

- **Raw-price state.** A single PPO agent whose state is a 50-day window of close, high and low price ratios, processed by an EIIE-style convolutional feature extractor (Jiang et al., 2017), with a cash position, finished close to equal weight (+45.58%, Sharpe 1.482, against +45.00%, 1.454).
- **Embedding state.** A PPO agent whose state is instead built from Chronos embeddings, reduced to 64 dimensions by principal components fitted on all dates including the test period, had a lower test Sharpe ratio (1.251 against 1.458 for the equal weight computed in the same evaluation), and its average turnover rose from 1.22% to about 9.2–9.5% per step. The two agents differ in network and state, not only in the embeddings. With one run per arm, the change in Sharpe ratio may be partly run-to-run noise; the eightfold rise in turnover is large enough that noise is an unlikely explanation for it.
- **Hierarchical variant.** The pool-and-damping recipe of Section B.2.5 on the raw-price state produced agents with highly similar weight paths (correlations 0.86–0.98), and damping did not help any agent in validation. The candidate chosen on validation ($\beta = -90$, no damping) had a test Sharpe ratio of 1.465, within 0.03 of equal weight (1.454) and of the single raw-price agent (1.482) in a single run. Its gap between validation and test Sharpe ratios was small (0.074), but it had no advantage to be consistent about: a small gap does not by itself indicate a good policy.

### B.2.7 What carried forward

Three observations from the equity work recur in the rest of the thesis. First, the forecasting signal available to these models was close to zero, so any advantage of an RL allocation built on them had to come from somewhere other than prediction. Second, the one advantage that did appear, on KOSPI, was reproduced by a simple fixed allocation, a static cluster tilt; on U.S. stocks the agents finished close to or below equal weight. Third, results could be produced by defects in the pipeline and by overlaps between the periods used for building the model and the periods used for testing it, and these were found only by inspecting the pipeline after the fact. Appendix B.3 moved to cryptocurrency, where intraday data and execution were available, and Chapter 3 shows that the same observations applied there.

## B.3 A hierarchical RL allocation system for cryptocurrency

---

**Summary.** This appendix describes the reinforcement-learning allocation system developed before the reproduction study, and the sequence of designs that led to it. A single-policy PPO agent over 44 cryptocurrency pairs lost most of its capital in the test period. Porting the hierarchical structure of EarnHFT (Qin et al., 2024), a pool of agents trained under different risk preferences and a router that selects among them, did not by itself fix this: the pre-cost signal was weak and was erased by the cost of rebalancing every 30 minutes. Two changes produced most of the later improvement: damping the policy's weight changes at execution time, and replacing the dense allocation over all assets with a top-10 selection and a separate exposure gate. The router contributed nothing; it collapsed to always choosing one agent. The configuration finally selected, one agent ($\beta=30$) without a router, earned +8.73% with a Sharpe ratio of 2.60 in the test period, against −0.81% and 0.26 for equal weight. These figures are development results from a single seed. All design choices in this appendix were made before pre-registration was adopted, and several were made after seeing test-period results. Chapter 3 shows that the evaluation convention used here raised the result in these windows, that most seeds of the same configuration lost money in validation, and that the advantage did not hold in an unseen period.

---

### B.3.1 Why the study moved to cryptocurrency

The Korean-equity experiments of Appendix B.2 used daily bars. A study of intraday rebalancing and live execution in that market required historical minute bars and a brokerage interface that were not available in the computing environment used for this project. Binance provides both historical intraday bars and an execution API, so the allocation problem was moved to cryptocurrency spot pairs.

### B.3.2 Data and state representation

**Universe and bars.** The universe consists of 44 USDT spot pairs on Binance, chosen from an initial set of 50 after excluding pairs with less than six months of history. Five-minute bars from January 2021 to mid-July 2026 were collected; the portfolio is rebalanced every 30 minutes (six bars). The pairs were chosen by their trading volume at the time of data collection, not at each historical date, which can introduce survivorship bias; Appendix B.8 reports a check of this.

**Periods.** Unless stated otherwise, policies are trained on calendar year 2025 and tested on the first half of 2026 (9,319 rebalancing steps). The fourth quarter of 2025 (4,416 steps) serves as the validation period. In the main pool this quarter is also part of the training period; Appendix B.6 reports a retraining that removes this overlap. The period from mid-July to late October 2026 was not used for any decision in this appendix and is used once, in Chapter 3, as an unseen period.

**State.** Each asset is represented by a 64-dimensional embedding produced by a fixed encoder that concatenates a frozen pretrained Chronos encoder (Ansari et al., 2024) applied to the closing-price series with a small graph encoder over the 20 input features of the same asset (open, high, low, close, volume and 15 technical indicators on the 5-minute grid), in the style of MTGNN (Wu et al., 2020), and fuses the two with a multilayer perceptron. The architecture is that of Appendix B.2, trained separately on cryptocurrency data. The graph connects features of one asset, not different assets. The architecture was adopted after the comparison of forecasting backbones on Korean stocks in Appendix B.2, where every backbone's directional accuracy was close to the share of up-moves and the hybrid's was below that of MTGNN alone, so it should be regarded as a representation with weak predictive content rather than as a forecaster. The encoder was trained on data up to June 2025 and its checkpoint chosen on July–December 2025; the test period is therefore unseen by the encoder, but the validation quarter was used in choosing it. Each embedding uses data up to and including the current step only. The encoder is held fixed in all experiments of this appendix, so differences between designs are not due to the encoder.

### B.3.3 Environment

At step $t$ the agent observes $s_t = [e_{1,t},\dots,e_{N,t},\tilde w_{t-1}]$, where $e_{i,t}$ is the embedding of asset $i$ and $\tilde w_{t-1}$ is the portfolio actually held: the previous target weights after they have drifted with the previous step's returns $\rho_{t-1}$,

$$\tilde w_{t-1,i} = \frac{w_{t-1,i}(1+\rho_{t-1,i})}{1 + w_{t-1}^\top \rho_{t-1}}.$$

The policy's action is mapped to target weights $w_t$, and the environment charges a proportional cost on the realized turnover, $c_t = \tau \lVert w_t - \tilde w_{t-1}\rVert_1$ with $\tau = 0.001$ (the standard taker fee on Binance). The reward is the net portfolio return $r_t = w_t^\top \rho_t - c_t$. Because turnover is measured against drifted holdings, a strategy with a constant target, such as equal weight, pays the cost of rebalancing back to its target, as in the formulation of Jiang et al. (2017). Assets without data at a step (before listing or after delisting) receive zero weight. The cost model is linear and includes neither slippage nor market impact.

The first implementation of this environment measured turnover against the previous target rather than the drifted holding, so that rebalancing was free, and allowed assets without data to be held at zero return. All policies in this appendix were retrained after this was corrected. The correction changed which agent appeared best in validation (Section B.3.8), so accounting errors in the reward can alter conclusions drawn from model comparisons, not only the reported levels.

**Training.** All agents are trained with PPO (Stable-Baselines3) using one fixed set of hyperparameters (learning rate $3\times10^{-4}$, 1,024 steps per update, batch size 64, ten epochs, $\gamma=0.99$, GAE $\lambda=0.95$, clip range 0.2, entropy coefficient 0.01) and 100,000 environment steps per agent. Routers are DQNs (learning rate $10^{-3}$, replay buffer 20,000, $\gamma=0.95$, $\epsilon$ annealed from 0.3 to 0.05) trained for 20,000 steps. These budgets are the same for every design, so that the comparisons below are not confounded by unequal compute. Each design was trained with a single seed; the seed-to-seed variation of the final configuration is reported in Chapter 3.

**Benchmark.** Equal weight over the tradable assets, rebalanced to its target every step with the same cost, returns −0.81% in the test period (Sharpe 0.255, maximum drawdown −40.46%) and −32.56% in the validation period (Sharpe −0.459).

**Evaluation convention.** Every evaluation in this appendix starts the portfolio fully invested in equal weight on the first day. For policies that adjust their weights slowly (Section B.3.5), this initial holding persists for some time and affects the result. Chapter 3 shows that, for the final configuration, starting instead from the policy's own holdings after a two-week warm-up lowers the test return from +8.73% to +2.86% (Sharpe 2.60 to 1.03) and the validation return from +2.98% to −0.08%. Across many shorter windows the start-state effect was positive in fewer than half (41%) and averaged −0.88 log percentage points, so it adds variance rather than a consistent upward bias, but in the two windows used for selection and testing here it raised the results. The figures in this appendix, including the validation figures used to choose an agent in Section B.3.8, should be read with that in mind.

### B.3.4 A single policy and the motivation for a hierarchy

The first design was a single PPO policy whose action is a softmax over the 44 assets. In the test period it lost 79.68% (Sharpe −4.44, maximum drawdown −82.48%), against −0.81% for equal weight. (A later single-run check on U.S. large-capitalization stocks, reported in Appendix B.2, is consistent with the state design playing a part: an agent with a pretrained-embedding state and a different network had about eight times the turnover and a lower test Sharpe ratio than a raw-price agent, 1.25 against 1.48, with equal weight at about 1.46.)

EarnHFT (Qin et al., 2024) reports that its hierarchical method achieved the highest total return on all four of its cryptocurrency datasets and the highest risk-adjusted return on three, against baselines that include single-policy PPO and DQN agents. Its authors attribute the weakness of policy-based agents to convergence, under the commission fee, to a "dummy" policy that keeps its current position, and note that value-based agents perform well only when the validation and test periods share a stable market trend. EarnHFT first uses a dynamic-programming teacher, which provides optimal action values under different risk preferences $\beta$, to train many agents biased toward those preferences; a second stage selects a small pool of them by their profitability in each market regime; in a third stage, a router selects among them according to the market state. EarnHFT was designed for a single asset, discrete positions and second-level decisions. We ported its second and third stages to a continuous allocation over 44 assets with 30-minute decisions; the router was trained on regime chunks and, at test time, chose an agent once a day. The first stage, which presupposes a small discrete action space, was not ported. The port therefore changes the number of assets, the form of the action, the decision frequency and the state together, and the results below describe the ported structure as a whole.

### B.3.5 The ported hierarchy and the cost of trading

**Direct port (v1).** The 2025 equal-weight price path was segmented into 123 chunks of about three days, each labeled with one of five regimes (bear, pullback, sideways, rally, bull) from smoothed local extrema. Four agents were trained with $\beta\in\{-90,-30,30,90\}$. Without the teacher, $\beta$ entered only through the sampling priority of training chunks, favoring regimes in which a preference of that sign would have done well; the PPO objective was the same for all four. A DQN router chose an agent at each chunk boundary from market features.

The system lost 32.88% in the test period (Sharpe −1.07, maximum drawdown −50.68%). Without costs it would have gained 3.54%, against 2.71% for equal weight without costs. Average turnover was 4.65% of portfolio value per step, which compounded into a cost of 35.17% over the period. The hierarchy produced, at best, a weak signal, and 30-minute rebalancing cost far more than that signal earned.

**Damping at execution time.** The direct remedy is to trade less. An exponential filter applied only when the trained policy is executed,

$$w_t = (1-\alpha)\,w_{t-1} + \alpha\,\mathrm{softmax}(a_t),$$

moves the portfolio only a fraction $\alpha$ of the way toward the policy's target at each step. As $\alpha$ decreased from 1 to 0.01, the net test return of the same v1 policy rose monotonically from −32.88% to +3.76% (Sharpe 0.403), while the cost-free return stayed between +1.53% and +4.97%. This is consistent with damping mainly protecting an existing weak signal from costs. It did not change the risk profile: the maximum drawdown stayed at −39.25%, close to equal weight. The value $\alpha=0.01$ was chosen on the test period in this experiment and is not an out-of-sample result; in later designs it was chosen on the validation period, which selected the same value.

At the same stage, eight further execution-time overlays (a cash gate, averaging over the pool, top-10 concentration and volatility targeting, in combinations) were tried on the v1 pool. The best reached +28.43% net in the test period. These overlays were compared on test results, so the figure carries selection bias, and none was carried forward.

**Damping during training (v2).** If damping helps at execution, training the policy inside a damped environment might teach it to trade less from the start. With $\alpha = 0.03$ inside the training environment, the net test return was −8.02% (Sharpe 0.006), worse than the −0.62% of the same $\alpha$ applied at execution only, and the cost-free return fell from +3.54% to −2.84%. A plausible explanation is that damping inside the environment weakens the link between the action the policy emits and the reward that follows, which makes credit assignment harder; this was not measured. In the remaining designs, agents were trained without damping and damping was applied only at execution.

### B.3.6 A closer reimplementation (v3)

v1 differs from EarnHFT in more than the missing teacher: it has no cash position, and its agent selection was not separated from the test period. v3 added a 45th action component for cash and split 2025 into nine months of training and three months of validation. Twenty candidates (four $\beta$ values by five checkpoints) were scored per regime on validation, the best candidate was kept for each regime, and the router and $\alpha$ were also chosen on validation, as in the original procedure.

v3 returned −5.23% net in the test period (Sharpe 0.102; cost-free −2.89%), below equal weight. The selected agents differed by regime, but in the same design trained in the uncorrected environment the cash weight stayed at $1/45$, its value at initialization, for almost the entire test period, and validation scores of the twenty candidates were within one percentage point of each other: agents trained under four different preferences behaved almost identically. One reading is that a preference expressed only through which data are sampled does not move a 45-dimensional continuous policy away from a near-uniform allocation, and that EarnHFT's teacher is what supplies preference-specific behavior. A minimal test of this reading added a reward term pushing the cash weight in a direction set by the sign of $\beta$. The rank correlation between $\beta$ and the mean cash weight was −0.40 without the term and −0.80 and −0.60 with two strengths of it; with four $\beta$ values this statistic moves in steps of 0.2, and even at the stronger setting the mean cash weights remained between 0.9% and 4.3%. The test does not support the reading, which remains a hypothesis. A separate single-asset branch of the project, which included a teacher and discrete positions, showed position differences across $\beta$ that were neither large nor monotone in $\beta$, and is at most weak qualitative evidence.

### B.3.7 A sparse action with an exposure gate (v4) and the router collapse

**Design.** Instead of reintroducing a teacher, v4 changed the form of the action. The policy emits 44 asset scores and one gate value. The ten assets with the highest scores are kept and weighted by a softmax over their scores; restricting the portfolio to the highest-scoring assets follows FreQuant (Jeon et al., 2024), while the softmax weighting is our choice; the resulting portfolio is scaled by $\sigma(\text{gate}) \in (0,1)$ and the remainder is held in cash. The gate is the author's adaptation of the market module of DeepClair (Choi et al., 2024), which sets the ratio between long and short positions rather than the share held in cash. The regime chunks, sampling priorities and training budgets were those of v1, so the form of the action was the only change.

**Diversity.** The agents of v4 behaved differently from one another. Run alone over the test period, their mean exposures were 0.256 ($\beta=-90$), 0.265 ($\beta=-30$), 0.093 ($\beta=30$) and 0.446 ($\beta=90$), and their top-10 holdings rotated through 20 to 31 of the 44 assets. Exposure was not monotone in $\beta$; the most conservative agent was $\beta=30$.

**Performance.** Without damping, the v4 router and pool had essentially no cost-free return (−0.81%) and lost 24.79% net. With execution-time damping ($\alpha=0.01$, chosen on the test period) it returned +5.97% (Sharpe 1.231, maximum drawdown −6.50%), better than damped v1 in both return and drawdown. In v4, unlike v1, damping also raised the cost-free return, from −0.81% at $\alpha=1$ to +6.65% at $\alpha=0.01$: the filter changed which positions were held, not only how much trading cost was paid. Why it had this effect was not established. Turnover remained positive at every step, so the policy was not static, but returns were concentrated in the first half of the test period (+5.36% against +0.57% in the second half).

**Router collapse.** The router observed, among other features, the fraction of the current chunk that had elapsed, a quantity with no counterpart in live execution, where it had been set to 0.5. Retraining only the router with this input fixed at 0.5 during training (the "matched" router) appeared to improve results to +8.73% (Sharpe 2.602, maximum drawdown −4.38%). Running the $\beta=30$ agent alone, with no router, gave exactly the same figures. The router had ignored its inputs and chosen $\beta=30$ at every daily decision of the validation and test periods (92 of 92 and 195 of 195). A router retrained with double DQN collapsed in the same way, onto the worst agent ($\beta=90$, −17.17% in the test period). In a later ablation that varied only the number of assets from 1 to 44 (three seeds each), the router used a single agent in 13 of 15 test runs, including with one asset, so collapse is not caused by the move to many assets. Collapse also occurred at decision intervals of 4 hours and 1 day. It did not occur with a pool of factor-based agents and a router given informative features, nor in a controlled experiment designed to diagnose it in advance (0 of 32 cases), so its cause was not identified.

### B.3.8 Choosing an agent

With the router contributing nothing, the remaining question was which agent to run. Table B.3 shows the four agents alone, with $\alpha=0.01$, in the validation and test periods.

**Table B.3.** Agents of the v4 pool run alone ($\alpha = 0.01$).

| $\beta$ | Validation Sharpe | Test Sharpe | Validation return | Test return | Test max. drawdown |
|---|---|---|---|---|---|
| −90 | −0.111 | 0.743 | −2.70% | +5.51% | −10.80% |
| −30 | −1.155 | 0.448 | −7.39% | +3.09% | −14.06% |
| 30 | 0.653 | 2.602 | +2.98% | +8.73% | −4.38% |
| 90 | −0.971 | −1.065 | −13.41% | −17.17% | −30.41% |
| Equal weight | −0.459 | 0.255 | −32.56% | −0.81% | −40.46% |

The selection rule was the highest validation Sharpe ratio. The rule itself uses no test information, but the candidates it chooses among were reached through design choices that did (v4, $K=10$, and $\alpha$ at earlier stages). It selects $\beta=30$, the only agent with a positive Sharpe ratio in both periods; choosing $\alpha$ on validation gives the same 0.01. The final configuration is therefore the $\beta=30$ agent alone with execution-time damping, which is what the collapsed router was doing.

Two features of this selection limit what it shows. First, before the environment correction of Section B.3.3, the same comparison pointed the other way: $\beta=30$ had a validation Sharpe of 0.189 and a test Sharpe of 3.033, $\beta=-30$ had the highest validation Sharpe (0.914), and the gap between validation and test was read as overfitting of $\beta=30$. After retraining, $\beta=-30$ loses 7.39% in validation. Which agent looked overfit was determined by an accounting error in the reward. Second, the gap between validation and test Sharpe is largest for the selected agent (1.950; 0.094 to 1.603 for the others). The validation quarter was a crash (equal weight −32.56%) and the test half-year was nearly flat, so most agents improve from one to the other, and the size of the gap reflects the difference between the two periods at least as much as overfitting. The smallest gap belongs to $\beta=90$, which loses in both. The selection also rests on one validation window and one seed, and that seed is favorable: among sixteen seeds of the same configuration (Chapter 3) it has the second-highest test Sharpe ratio, and thirteen of the sixteen have a negative validation Sharpe ratio. The block-bootstrap 95% interval of its test Sharpe ratio, [−0.95, 5.43], includes zero.

### B.3.9 Summary of the designs

Table B.4 collects the designs on the same test period.

**Table B.4.** Designs in the test period (first half of 2026, 9,319 steps). Equal weight is rebalanced every step with costs.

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
| 8 | v4, matched router | DQN, collapsed | $\alpha=0.01$ᵇ | +8.73% | 2.602 | −4.38% |
| 9 | $\beta=30$ alone (final) | none | $\alpha=0.01$ᵇ | +8.73% | 2.602 | −4.38% |

ᵃ Chosen on the test period. ᵇ Chosen on the validation period.

Along this sequence, the large gains in net return coincided with execution-time damping, which reduced trading cost (rows 2→3 and 6→7), and the fall in drawdown coincided with the exposure gate of the sparse action (rows 3→7). None came from the router; rows 8 and 9 are identical. All rows are single-seed results. The final configuration's low drawdown went with low exposure: in the test period the $\beta=30$ agent held on average about a tenth of the portfolio in risky assets (about a fifth in validation), and equal weight held along the same exposure path reaches a test Sharpe ratio of 2.00 and a maximum drawdown of −4.60% (Chapter 3). Much of the result therefore comes from the exposure path, which contains the effect of the evaluation's initial holding (Chapter 3), rather than from asset selection.

On the figures of this appendix, the system appeared to beat equal weight by a wide margin on a risk-adjusted basis. A policy from this line of work was also run on a small live account; the account was too small to follow the policy's weights, and the live run is reported in Appendix B.10 as an operational record, not as evidence about performance. Three questions remained open: whether the result depended on the seed and on the overlap of validation with training, whether it depended on how the evaluation was set up, and whether it would hold in a period not used for any decision. Chapter 3 addresses them.

## B.4 Where the performance comes from

**Exposure.** Because of the gate and the damping, the policy held on average 20.9% of the portfolio in risky assets in validation and 10.4% in the test period. Two benchmarks with the same accounting separate exposure from asset choice: equal weight scaled to the policy's average exposure, and equal weight scaled to the policy's exposure at every step.

**Table B.5.** The chosen policy against exposure-matched equal weight.

| | Val. return | Val. Sharpe | Val. max. drawdown | Test return | Test Sharpe | Test max. drawdown |
|---|---|---|---|---|---|---|
| Policy ($\beta=30$) | +2.98% | 0.653 | −8.62% | +8.73% | 2.602 | −4.38% |
| Equal weight, fully invested | −32.56% | −0.459 | −43.82% | −0.81% | 0.255 | −40.46% |
| Equal weight × average exposure | −4.41% | −0.483 | −9.97% | +0.54% | 0.203 | −5.06% |
| Equal weight × policy's exposure path | +0.32% | 0.230 | −15.74% | +6.48% | 1.998 | −4.60% |

The low drawdown comes from low exposure: a constant 10.4% in equal weight already has a test drawdown of −5.06%. Most of the test-period performance is reproduced by the exposure path: equal weight held along it reaches a test Sharpe ratio of 1.998, against 2.602 for the policy, so asset choice adds about 0.6 to the Sharpe ratio and 2.3 percentage points to the return. The exposure path, however, begins at full investment, because every evaluation started fully invested in equal weight, and decays slowly from there. This benchmark therefore contains the start-state effect of Section B.5, and the result of this paragraph and that of Section B.5 describe largely the same returns, not two separate sources. In validation, asset choice appears to matter more (0.230 against 0.653), but the main pool was trained on that quarter.

**Asset scores.** The scores the policy uses to pick its ten assets have a mean rank correlation with the next period's asset returns between 0.0014 and 0.0046 across the four agents, and the share of steps with a positive rank correlation is 50.5–51.3%. There is little evidence that the policy ranks assets well, which is consistent with the small contribution of asset choice above. Why the damped policy nonetheless has a positive cost-free return was not established.

**Costs.** Because the damped policy trades little (0.04% of the portfolio per step in the test period), its result is insensitive to the fee: between 5 and 20 basis points the test Sharpe ratio ranges from 2.665 to 2.477. The fee is not what limits this policy; exposure and the start of the evaluation are.

**Other baselines.** Among rules that involve no learning, cross-sectional momentum (the ten assets with the highest seven-day return, rebalanced daily) earned +97.41% in the test period but −18.21% in validation; minimum-variance and inverse-volatility portfolios did worse than equal weight in both periods. Two neural allocation architectures from the literature, EIIE (Jiang et al., 2017) and LSRE-CAAN (Li et al., 2023), trained with the same PPO pipeline on raw price windows, stayed close to the equal weight computed in the same evaluation (test Sharpe 0.148 and 0.193 against 0.214). Learned allocations that end up close to equal weight reappear, in published code, in Chapter 5.

## B.5 The evaluation start state

Every evaluation in Appendix B.3 began fully invested in equal weight. With $\alpha = 0.01$, the policy moves only 1% of the way toward its target at each step, so the initial holding decays slowly and its returns over the first days are attributed to the policy. Starting the same policy instead from its own holdings after a two-week warm-up on the preceding data changes the chosen agent's results as follows.

**Table B.6.** The chosen policy under two evaluation starts.

| Start | Val. return | Test return | Test Sharpe |
|---|---|---|---|
| Fully invested in equal weight (Appendix B.3) | +2.98% | +8.73% | 2.60 |
| Two-week warm-up | −0.08% | +2.86% | 1.03 |

An exact decomposition of the test-period log growth (8.37 log percentage points under the original start) attributes 5.55 points, about two thirds, to the start state, 0.97 to static exposure, 0.41 to the timing of exposure after the start and 1.76 to asset choice, less 0.32 for costs. The decomposition is an accounting identity; the inference built on it is discussed in Section B.9. Under the warm-up start, the policy still exceeded BTC and equal weight held along its own exposure path, by 5.18 and 3.79 percentage points in validation and by 5.51 and 1.94 points in the test period. That comparison is the one carried into the unseen period (Section 3.5).

**A pre-registered study of the effect.** Whether this was a peculiarity of one window or a general property of slowly adjusting policies was then tested with three hypotheses fixed in advance, using only saved models and none of the unseen period.

- **H1 (inertia).** Across the eight combinations of four agents and two periods, the start-state effect at $\alpha = 0.01$ exceeds that at $\alpha = 1$ in magnitude in at least seven. *Supported, 8 of 8.* The effect of the equal-weight start was between −0.08 and −0.10 log percentage points at $\alpha=1$, about the cost of one rebalancing, and between +2.5 and +5.5 at $\alpha=0.01$. Starting from cash instead understated results, by 0.5 to 4.0 points.
- **H2 (timing).** Over 28-day windows moved in steps of seven days, the effect correlates with the equal-weight return of the window's first seven days at $r \geq 0.7$. *Supported, $r = 0.861$ over 34 windows.* The effect averaged −0.88 points (range −8.09 to +5.55) and was positive in 41% of windows.
- **H3 (architecture).** For three policies without explicit inertia (single PPO, EIIE, LSRE-CAAN), the effect is smaller than that of the damped agent in at least five of six cases. *Supported, 6 of 6* (−0.05 to −0.10 points).

The start state is therefore not a bias in one direction. It adds variance whose sign follows the market's early movement, and whose size grows with the policy's inertia. In the two windows used in Appendix B.3, the market rose early enough that the equal-weight start added several points. A closed-form approximation of the effect, derived after these results, matched the 34 windows with a correlation of 0.981; as a post-hoc derivation it is not a test.

**How often published work could be affected (exploratory).** In a reading of 56 multi-asset RL portfolio papers published between 2017 and 2026, 32 used a policy that takes the previous holding as input or applies explicit inertia. Fourteen of these 32 stated the initial holding of the evaluation; across all 56 papers, the stated initial holdings were cash in eleven and equal weight in six. None of the 56 used a warm-up before evaluation or reported sensitivity to the initial holding. Among the 49 papers that state the length of their test period, the median was 394 days. Coding was by one reader. As a partial check, a pre-specified random sample of 15 papers was re-coded from the full texts by a language-model agent that did not see the original coding: it agreed on whether the policy has state and whether the initial holding is stated in 14 of 15 papers each, and it likewise found no paper with a warm-up before evaluation or a sensitivity analysis of the initial holding. The agent is not an independent human coder. The size of the reported excess returns was not tabulated systematically. Among the papers examined more closely, those in the EIIE line on 30-minute cryptocurrency data report excess returns far too large to be explained by the start state, while a few others report excess returns of one to a few percentage points with an arbitrary initial holding, where an effect of this size could be of the same order. 

**In published code (pre-registered).** The same question was then asked of published code: the EIIE and EI3 implementations of FinRL's portfolio-optimization environment (a code path different from the FinRL agents A2C, PPO, DDPG and TD3 evaluated in Chapters 4 and 5; the test is reported here because it asks the question of this section), trained and evaluated in 24 settings with cash, equal-weight and warm-up starts. The hypothesis that these policies learn inertia was not supported: their effective adjustment rate α_eff (the per-step rate α of a geometric decay that matches the cumulative difference in exposure between cash and equal-weight starts over 60 days; 1 means no inertia) was between 0.990 and 1.000 in every setting, meaning they moved almost fully to their target at each step. The pre-registered measure of impact on reported returns, the median change per cell, was 0.00–0.50 log percentage points, below the threshold of 1.0 in all four cells, and the sign of the excess return changed in none of 36 comparisons. Most changes equal the cost of one initial rebalancing. Reading the code after the verdict showed that its loss contains the transaction cost only as a constant factor inside a logarithm, so the cost has no gradient with respect to the action and this implementation cannot learn to trade less. In these implementations the effect was absent, consistent with their lack of inertia; the unified protocol of Chapter 5 fixes a cash start for all methods and does not test the effect further.

To test whether the missing cost gradient explains the lack of learned inertia, we modified only the loss so that the transaction-cost factor is computed inside the computational graph from the policy output, using the environment's own cost formula, and retrained under identical data, settings and seeds at the 0.25% fee (pre-registered; a mechanism test of our own modification, not an evaluation of the published method). Across twelve paired runs, the modification did not lower α_eff by more than 0.05 in any pair and reduced turnover by more than 10% in only one. At this fee the cost term changes the loss gradient only slightly, and α_eff measures inertia in market exposure only, so the experiment does not rule out an effect at higher costs, with longer training, or in the allocation among assets. In this implementation and setting, restoring the cost gradient was not sufficient to induce inertia. In exploratory comparisons made after the verdict, the modified policies had higher turnover than the originals in eleven of twelve pairs and were almost always fully invested (mean exposure 0.91 against 0.61), whereas several original policies had drifted to holding almost only cash; because α_eff measures inertia in exposure, a policy that stays fully invested whatever its start has α_eff close to 1, so the measure may have a ceiling here. With the same seeds, any change to the loss can make the training paths diverge. A pre-registered extension tested both points. At a 1% fee, restoring the cost gradient again did not lower α_eff in any of twelve pairs and reduced turnover by more than 10% in only one. A placebo that changed the loss gradient by the same relative amount without any reference to cost also removed the drift to cash (no setting below 0.5 mean exposure, against five of twelve originals), so the change in behaviour is not specific to the cost term. Both tests used the demonstration hyperparameters (40 episodes, learning rate 0.01). In a further pre-registered test at the 1% fee, tripling training to 120 episodes in six paired runs on one market lowered α_eff by more than 0.05 in no pair and reduced turnover by more than 10% in none; the modified policies again stayed fully invested, whereas three of six original policies drifted mostly to cash. Because turnover is measured on asset weights, the lower turnover of those original policies partly reflects their small exposure, so the turnover comparison is informative mainly for the fully invested pairs, where the modification did not reduce turnover either. In a further pre-registered test on the same six pairs at the 1% fee and 40 episodes, setting the learning rate to 0.001 or 0.03 instead of 0.01 lowered α_eff by more than 0.05 in no pair and reduced turnover by more than 10% in no pair at 0.001 and in one pair at 0.03, in which the original policy had unusually high turnover. Because α_eff lay between 0.99 and 1 in every run under both losses, these tests can show only that no inertia emerged, not that the two losses yield the same α_eff; other hyperparameters were not varied, and convergence was not checked. In a further pre-registered test on one market at the 1% fee, the six pairs were retrained and inertia among assets was measured with the L1 analogue of α_eff, comparing a start concentrated in one stock with an equal-weight start; no modified policy had a value below 0.5 (0.63–0.99, against 0.58–1.00 for the originals), and the modification lowered it by more than 0.05 in two pairs, one of them narrowly, and raised it by more than 0.05 in two others. Restoring the cost gradient therefore did not induce inertia in the allocation among assets either. Retraining with the same seeds and settings did not reproduce these runs exactly: α_eff agreed to within 0.03%, but two of the six original-loss runs converged to policies with different market exposure and turnover, so counts based on exposure or turnover may change between training runs, whereas those based on α_eff did not.

The same question was asked, in a pre-registered test, of a published implementation whose training signal does respond to transaction costs (WaveCorr; Section 5.2). Because its policy holds no cash, inertia was measured with the L1 analogue of α_eff, comparing a start concentrated in one asset with an equal-weight start. All five trained models gave α_eff above 0.9999: the start's influence on the weights fell below 10⁻⁴ after one decision and to zero within five, so the model did not learn inertia. Resetting holdings to equal weight four or 64 steps before the test period left the reported Sharpe ratio unchanged (differences below 10⁻⁶). In this architecture the previous weights enter through a single coefficient shared across assets, which training set close to zero. The result concerns one implementation at a fee of 0.05%; another, the Relation-Aware Transformer, could not be measured within the available computing resources. The same test was applied to the original EIIE implementation (Jiang et al., 2017), whose training signal also responds to the cost (Section 5.2), with its default settings at a 0.25% fee but on 2017 data (about eleven months of training and a one-month test period in December 2017), so the results are not a reproduction of the paper's figures. In all three trained models α_eff was 1, and starting the test from a warm-up holding instead of cash changed the final portfolio value by a median of 0.25%, about the cost of the first purchase, and the Sharpe ratio by less than 10⁻⁴. Because these policies held essentially no cash and both test starts shifted every asset's score equally, that test measured inertia only in market exposure. A second pre-registered test of the allocation among assets, comparing a start concentrated in one coin with an equal-weight start, gave an L1 α_eff of 0.81–0.95 in the three models, well above the pre-specified threshold of 0.5, so no inertia among assets was learned either; on average the start's influence was 2–5% at the first decision and vanished within 60 decisions, although at a few starting points it persisted longer.

## B.6 Overlap of validation with training

The validation quarter used to choose the agent and $\alpha$ was part of the training year. The $\beta=30$ agent was therefore retrained on January–September 2025 only, $\alpha$ was chosen on the unseen fourth quarter, and the result was run once on the test period. It returned +2.30% in validation (Sharpe 0.939) and +5.40% in the test period (Sharpe 1.907, maximum drawdown −4.05%), and the chosen $\alpha$ was again 0.01. A clean retraining with the same seed was thus also positive in validation, although it is a different model from the one chosen in Appendix B.3. This is a single seed, however, and Section 3.2 shows that most seeds of the configuration are negative in validation; the difference in test Sharpe ratio (1.907 against 2.602) cannot be divided between the shorter training period and training noise. The clean retraining also leaves the evaluation convention of Section B.5 unchanged.

## B.7 Statistical uncertainty

Block-bootstrap 95% intervals (one-day blocks) for the Sharpe ratios of the four agents of Table B.3 all include zero, including the chosen agent's test Sharpe ratio, [−0.95, 5.43], and its validation Sharpe ratio, [−2.80, 4.27]. A block permutation test of the difference between validation and test Sharpe ratios, under the null hypothesis that the two periods are exchangeable, gives $p$ between 0.48 and 0.96 for the four agents (0.50 for the chosen agent). With one quarter and one half-year of data, neither the level of the Sharpe ratio nor the gap between the two periods is distinguishable from zero. The gap therefore cannot serve on its own as a criterion of overfitting in these data, and the selection of Section B.3.8 rests on differences that are within sampling noise.

## B.8 Further checks

**Decision interval (pre-registered).** If 30-minute decisions were too noisy, slower decisions might help. The same hierarchy was retrained for decisions every 4 hours and every day, on January 2021 to September 2025, with the fourth quarter of 2025 held out for validation, a two-week warm-up in every evaluation, and an encoder trained on 2021–2023. The pre-registered questions were whether the agents' asset scores would show a positive rank correlation with returns, and whether the router would avoid collapse. With the agent and $\alpha$ chosen on validation, the test returns were +2.58% (Sharpe 0.55) at 4 hours and −0.42% at one day, not better than the 30-minute policy under a warm-up (+2.86%); the comparison is only indicative, because the training period, the validation design and the encoder all differ. The router collapsed at both intervals. At one day, the scores of one agent ($\beta=-90$) did have a significant rank correlation with next-day returns in both periods (about 0.04–0.06, $t \approx 4$), but the gate and damping kept it from producing returns. A separate pre-registered test that traded this ranking directly, choosing the signal on validation and judging it on the test period, failed: the signal chosen on validation had essentially no rank correlation in the test period (0.001), and a simple low-volatility rule ranked better.

**Fee assumption.** EarnHFT reports results with fees of 0% to 0.02% of traded value, depending on the dataset; this study used 0.1%, the standard taker fee. The two studies therefore do not test the same thing. The damped policy is insensitive to the fee (Section B.4). Without damping, the $\beta=30$ agents of the 4-hour and daily pools were not profitable in the test period even at zero fee (−0.10% and −0.35%); at 30 minutes, the undamped v1 system had a small positive cost-free return (+3.54%, Section B.3.5).

**Survivorship (rule fixed in advance, descriptive).** The 44 pairs were chosen by trading volume at the time of collection. To see how much this choice could favor a simple rule, a fixed rule was recorded before it was run: each Monday, hold in equal weight the quarter of assets with the highest return over the previous seven days, with the same fee, and compare with weekly-rebalanced equal weight on the same universe. It was applied to the 44 pairs and to a point-in-time universe of 13 assets that were among the twenty largest by market capitalization on 1 January 2021 and are still traded on Binance. The rule beat equal weight in two of five years (2021–2025) on the 44 pairs and in four of five on the point-in-time universe. This check, which was descriptive and had no decision rule, does not show the selection of the 44 pairs favoring momentum. It does not measure the effect of the universe on the RL policy itself, and the point-in-time universe still excludes four assets that were later delisted.

**A longer horizon on the point-in-time universe (exploratory).** On the 13-asset universe, a pool trained on 2021–2023 was selected on 2024, a strong rising year (equal weight +90.7%), and run once on 2025 through mid-2026, a falling period (equal weight −61.0%). It returned −52.10% (Sharpe −0.417), better than equal weight (−60.98%, −0.497) but with a gap of 1.87 between validation and test Sharpe ratios. Repeating the select-then-test procedure over four consecutive half-years with the same frozen agents gave gaps of 0.784, 2.526, 0.220 and 2.184; the one small gap came with Sharpe ratios of 0.01 and 0.23. In none of five pairs of periods was a small gap combined with positive performance. These agents were trained before the environment correction of Section B.3.3 and re-evaluated after it.

## B.9 Diagnostic tools that did not work

Two tools were developed to turn the problems met above into general checks. Neither passed the tests set for it.

**Decomposing reported returns.** The decomposition of Section B.5 splits a policy's log growth exactly into start state, static exposure, timing of exposure, asset choice and cost. To use it for inference, each layer was compared with a null distribution generated by placebo policies, and the procedure was first calibrated on synthetic policies with known properties. The pre-registered requirements were that the null be rejected at close to the nominal rate when a layer has no effect (validity) and that an effect in one layer not produce rejections in another (separation). The null design was revised after failed calibrations, each revision registered before it was run. In the final version, the timing layer met the validity requirement (rejection rates 0.03 and 0.02 for three- and six-month windows), but over three months the asset-choice layer rejected a true null at a rate of 0.13, and policies with an effect only in timing produced rejections in the asset-choice layer at rates of up to 0.12 (0.03–0.12 across effect sizes), so both requirements failed for three-month windows. As fixed in advance, the procedure was not adjusted further. A pre-registered main test applied to the chosen agent in the test period distinguished the timing layer from placebo policies (Holm-adjusted $p = 0.010$, although a bootstrap interval included zero) but not the asset-choice layer ($p = 0.103$); since the procedure failed its calibration, these $p$-values cannot be read at their nominal level and are not used as evidence. The identity itself remains valid as a description.

**Diagnosing router collapse in advance.** A proposed diagnostic, the separation of the agents' behavior relative to their differences in return, was examined first on eight existing cases, without a decision rule fixed in advance (exploratory). It did not separate collapsed from non-collapsed routers: of seven collapsed cases, two had higher separation than the single case that did not collapse. A pre-registered controlled experiment then defined 32 cases, sixteen agent pools crossed with two kinds of router input, each averaged over three seeds, with collapse to be predicted at an area under the curve of at least 0.8, provided that at least four cases collapsed and four did not. No case collapsed, so the test could not be judged. A pre-registered follow-up that transplanted the components of the original router setting into the controlled environment reproduced collapse in only one of six runs, which under its rule means that the router components alone do not reproduce it.

A related experiment with factor-based agents (seven-day momentum, low volatility, equal weight and cash) on the point-in-time universe, and a router given the agents' recent performance and market features, had its criteria written into the script before it was run, but the criteria were not recorded separately before the results, so their registration cannot be verified. The criterion was a mean Sharpe ratio over five seeds above both the best single agent chosen on validation and a rule that switches to the agent with the best recent 30 days, in both validation and test, with no agent chosen more than 90% of the time. The router avoided collapse (the most frequent agent was chosen 40–46% of the time) but its mean Sharpe ratio was below that of the fixed low-volatility agent in both periods, although two of five seeds exceeded it in the test period, so it failed. Its test period had been partly seen when the factors were chosen.

## B.10 The live account

A policy from Appendix B.3 was run on a Binance account of about 330 USDT from late July 2026, first in a version trained in the uncorrected environment and later the chosen $\beta=30$ agent. This is reported as an operational record, not as evidence about performance, for three reasons. First, at this size the policy's target holdings were 2–3 USDT per asset, below the exchange's minimum order of 5 USDT. For about twelve weeks, mostly under the earlier policy, the minimum order size and a clock error together resulted in no executed orders. After these were fixed, under the $\beta=30$ agent, new purchases were still never executed while sales of whole positions were, so the actual exposure only fell. Following the policy's weights would require roughly 2,000 USDT. Second, the execution rule was later changed to concentrate the target exposure in a few assets, so the live portfolio no longer corresponds to the backtested policy. Third, the log of the account does not record a fill price for each order, so the difference between backtested and realized execution cannot be measured. The one thing the live run showed is that the practical gap between a backtested allocation and a small real account can be large enough to make the allocation impossible to follow.

## B.11 What this led to

By the end of these checks, most elements of the result of Appendix B.3 had a reading other than a learned advantage: the chosen seed was favorable, the selection was within sampling noise, most of the test result was reproduced by equal weight held along the policy's small and slowly decaying exposure, and about two thirds of the reported log growth came from the evaluation's initial holding, an effect that overlaps with that exposure path. The residual attributed to asset choice (Section B.4) did not carry into the one period that played no part in development, where the advantage over the same exposure did not hold. These problems need not be specific to cryptocurrency or to hierarchical RL. In the survey of Section B.5, most papers used a policy with state, none examined the initial holding, and the median test period, about one year, was only about twice the half-year over which this appendix found Sharpe ratios indistinguishable from zero. Whether the cost models and results of published methods hold up when their code is run is not something a reading of the papers can establish. This raised the question to which the rest of the thesis is devoted: when published RL portfolio methods are run from their own official code, are their reported results reproduced, and do their advantages over simple allocation survive a common, fair evaluation? Chapters 4 and 5 describe how that question was studied and report the answers.

# Appendix C. Details of the reproduction study

Further details of the reproduction study. Section C.6 gives the eligibility and exclusions for the extension of the unified protocol reported in Chapter 5.

## C.1 Check of the code-availability judgments

**Results.** Among the 44 papers that had not passed F1, official code was located for 4 (9.1%; 95% Wilson interval 4–21%). If only first- or corresponding-author accounts are accepted, the count is 2 of 44. In all four cases the paper itself contained no link, and the repository could be identified only through an author's personal GitHub account. None of the 10 sampled passes was overturned (0/10; 95% interval 0–28%). Binary agreement over the 54 checked papers was 0.926 (Cohen's κ 0.787 (Cohen, 1960); because the sample is stratified, this is not a population agreement rate). Before disagreements were resolved, the rater's own initial labels differed more: the rater had initially labelled 2 of the 44 papers as having official code, both of which proved incorrect on inspection, had found none of the four repositories identified in the final labels, and had labelled 7 of the 10 sampled passes as having no official code; on inspection, all 7 had an open official repository, mostly on an author's GitHub account that the rater had not checked (agreement 0.833, κ 0.315). The final labels above therefore rely on the resolution step.

**Author-account search.** Because every missed repository sat on an author's personal account, we additionally searched the GitHub accounts of the first and last authors of the remaining papers. The search was exploratory and its procedure was fixed before it was run. It covered 30 of the 40 remaining papers (for the others the authors could not be identified or the account search returned nothing) and located one more official repository, confirmed by the rater (5 of 44 in total; 95% interval 5–24%). Applied to papers whose author repositories were already known, the same search found 2 of 5, so its sensitivity is low and the absence of a candidate is weak evidence that no code exists. The figures above are lower bounds on official code that our F1 stage missed.

**Consequence for Table 4.2.** The five papers whose code was located were taken through the later stages: one exited at F6 (the evaluation period is not reported), one at F3 (the dataset link given in the paper is not public and the news source is unspecified), one at F4 (the legacy exchange API used by the code no longer serves data), one (FRONTIER) at F5, and one reached F7 (Table 4.3).

## C.2 Static reading for leakage (pre-registered, descriptive)

We read the public code of nine of the twelve judged papers (all except Practical DRL, Adaptive DDPG and HARLF) and of FRONTIER against eight pre-specified leakage items: normalization statistics computed over a span that includes test data, features computed with data after the decision time, overlap of training, validation and test periods, model or epoch selection on test-period performance, logging of test metrics during training, a universe chosen with information from after the test start, misaligned targets, and any other look-ahead. Each code was recorded as yes, no, not applicable or undetermined, with file and line evidence. The reading was static, performed by a single rater, a language model, that was not blind to our other results, and no effect on performance was measured. Paths found include checkpoint selection on test-period portfolio value (Relation-Aware Transformer), training on the paper's validation years together with logging of test performance at every epoch (WaveCorr), volatility and volume estimates that include the same day's open-to-close range in the state used to choose that day's weights (FRONTIER), and, in an author notebook for a market we did not evaluate (SZ50), selection of the model configuration by test-period performance (AlphaMix+); for the DJ30 data we evaluated, no rule for choosing the epoch is given. Several paths are confined to the first rows of training, such as a missing-value fill in the AlphaMix+ environment that is not grouped by asset (and, in the same way, the FinRL preprocessing used by Margin Trader), or are not triggered in the configuration we ran. Universes were fixed with later information in most targets. The reading covered code only and did not verify the temporal alignment of the data that the code loads; it did not detect the row-position join in WaveCorr (Section 5.8). A separate, exploratory check found that the other eleven judged code bases and FRONTIER join assets by date in code. For nine of them the data used in our runs were available, and on every date they contained the same assets in the same order where this applies; for AlphaMix+ only test-period price snapshots were examined, and for Margin Trader and HARLF the run data were not retained. Fills with later values occurred only in training data in the ensemble strategy (indicator warm-up) and the Relation-Aware Transformer (before late listings), with none in their test periods; for Markowitz Meets Bellman the files were already filled, so the number of filled cells could not be counted; the cross-asset fills in AlphaMix+ and Margin Trader are confined to the first rows of training. In HARLF every missing price, including a holiday in one market, is filled with the next available price, an effect we could not quantify. The table is descriptive: it implies no verdict on any paper and no estimate of prevalence.

## C.3 Why the outcomes look as they do (exploratory)

The following diagnostics were carried out after the outcomes above were known and are reported as exploratory.

**Fixed portfolios (DDPG, TD3).** In every stored DDPG and TD3 evaluation run, every action lay on the boundary of the action space, and the target weights were identical on every day after the first. The policies therefore ended as fixed-weight portfolios that do not respond to their inputs. Which assets received the higher weight depended mainly on the seed and was largely unchanged across training windows and training conditions. Because the environment passes actions in [0, 1] through a softmax, any weight is confined to [1.34%, 9.15%] with 28 assets, so a fixed portfolio of this kind differs only moderately from equal weight. Untrained DDPG and TD3 policies initialized with the same seeds did not show this pattern (about a quarter of actions on the boundary, and target weights that changed every day), so the fixed portfolios arise during training.

**An untrained policy (PPO).** The distribution of PPO actions matched the distribution implied by the initial policy of the library (a zero-mean Gaussian with unit standard deviation, clipped to [0, 1]): for example, the mean action was 0.314 against a theoretical 0.316, and the statistics were the same in every window. Under deterministic prediction, PPO weights stayed within 0.001 of 1/28 on every day in all 15 runs. Untrained policies initialized with the same seeds gave the same summary statistics to within 1e-6 under both stochastic and deterministic prediction, so training moved the PPO policy negligibly from its initialization.

**Sampling at prediction time (A2C, PPO).** The official tutorial predicts with stochastic actions. This produces an average daily turnover of about 0.40 (A2C) and 0.46 (PPO), against about 0.01 for DDPG and TD3. At 0.1% cost, turnover of this size costs about 10–11 percentage points per year, which accounts for most of the A2C and PPO deficit. When the same trained models predict deterministically, the large deficit disappears, but no advantage appears: deterministic A2C is indeterminate and deterministic PPO is classified as lost, both with differences below 2 percentage points per year. The classification of A2C as lost therefore depends on the prediction setting; neither setting gives an advantage over equal weight.

**Relation to the reproduced claim.** In the paper's window, a deterministic PPO policy that is in effect a daily-rebalanced equal-weight portfolio earns 36.78% per year at zero cost, above the Dow Jones Industrial Average (34.07% in our computation over the same window) and within the tolerance band of the reported PPO value. The paper's comparison does not include an equal-weight baseline. The reproduced advantage over the index is therefore consistent with an allocation close to equal weight having outperformed the index in that period. This is the same model and window, not an independent test.

## C.4 Equal weight for the other judged methods (exploratory)

Under the eligibility rule of Section 5.1.2, the unified protocol was first applied only to FinRL, the one pre-selected method that was at least partially reproduced (it is extended to two further methods in Section C.6). After its result was known, we compared the stored test outputs of three further judged methods whose papers do not include equal weight with a daily-rebalanced equal-weight portfolio of the same assets over the same dates, charged at the rate the method's environment implements or is configured with, starting from cash. The rule and its wording were fixed before the comparison. The comparison is exploratory and does not enter the verdicts.

- **DeepAries.** Four of ten seeds exceeded equal weight in compound annual growth; the seed selected by the paper's rule was 0.13 percentage points below it. The outcome was mixed.
- **MARS.** With the code as of publication, two of ten seeds exceeded equal weight in Sharpe ratio and three of ten in cumulative return; most did not exceed it. With the authors' later revision, reported alongside, seven and eight of ten did.
- **Ensemble strategy.** All five runs exceeded equal weight in Sharpe ratio (mean 1.01 against 0.44). The difference was concentrated in the first months of 2020: before 2020, equal weight had a Sharpe ratio of 1.02 against a mean of about 1.07 for the runs, and between 19 February and 12 May 2020 equal weight lost 17.9% while each run lost less than 0.5%, consistent with the strategy's move to cash when its turbulence index exceeded the threshold. With the turbulence rule disabled (Section 5.7), its Sharpe ratio was below that of equal weight. Conversely, equal weight with the same turbulence rule and thresholds and no RL policy reached a Sharpe ratio of 1.19 over the same period, at least as high as each of the five runs (1.18 at most); the thresholds are hard-coded by trading period and the paper does not state how they were chosen, so this comparison cannot be treated as out of sample.

These comparisons involve five or ten runs and a single test period each. For the ensemble strategy, paired circular block bootstrap intervals (20-day blocks) for the difference in Sharpe ratio between each run and equal weight with the turbulence rule all contained zero (point estimates −0.01 to −0.34), so over this period the learned policy was not distinguishable from the rule alone; the period and the thresholds were not held out. In an exploratory extension to the period after the paper's data (29 of the 30 original constituents, because one has since been delisted; trading from 6 October 2020 to 10 October 2025; five runs), no run exceeded the Sharpe ratio of equal weight under the same cost (mean −0.02 against 0.85), nor that of equal weight with the same turbulence rule (0.36). The code's turbulence index is computed from price levels and exceeded the hard-coded thresholds on about half of the trading days of this period, so the result mainly reflects how the rule behaves outside the original test period rather than the learned policy alone. The extension required changing the number of assets in the code and uses a single data source; it is exploratory and does not estimate a decline after publication. The code computes its turbulence index from price levels rather than from returns as in Kritzman and Li (2010). With the index computed from returns and the threshold fixed beforehand at the 90% quantile of its 2009–2015 values, equal weight with the cash rule had a Sharpe ratio of 0.40 in the original test period, below equal weight (0.44) and well below the same rule with the code's price-level index (1.19), and −0.07 after publication against 0.85. Because both the definition of the index and the way the threshold is set differ from the code, this does not isolate which of the two produced the rule's advantage; it indicates that the advantage depends on these choices. Keeping the code's price-level index but fixing the threshold beforehand in the same way gave 0.62 in the original test period (0.88 with the 95% quantile), between equal weight and the code's rule, and values well below equal weight after publication, when the growing price-level index kept the portfolio in cash on most days. The rule's advantage in the original period therefore depended on both the price-level index and the code's hard-coded thresholds (exploratory; the two are not separated), in proportions that the choice of quantile changes.

## C.5 Untrained policies for three further code bases (pre-registered)

For three code bases to which no untrained-policy comparison had been applied, we fixed in advance a diagnostic in which each policy is evaluated at initialization, with no parameter updates, on the same data and test path as the trained runs, and the share of the trained advantage over equal weight that it attains is computed. Each target first had to show such an advantage in a majority of its trained runs, and all three did (against UCRP for the Relation-Aware Transformer, daily-rebalanced equal weight for Practical DRL and the code's equal weight for WaveCorr).

For the Relation-Aware Transformer and WaveCorr, the untrained policies attained almost none of the advantage (median share 0.01 and −0.01), so under the pre-specified rule the advantage came from the trained policies. Their daily returns, however, had a correlation of 1.00 with those of equal weight: both models output softmax weights that are uniform at initialization, so for these two code bases the diagnostic adds little to the comparison with equal weight and shows only that the advantage appeared after training. It does not show that what was learned would hold out of sample, because the Relation-Aware Transformer selects checkpoints on test-period value and WaveCorr's inputs are misaligned (Section 5.8); the conclusion for the Relation-Aware Transformer does not change if the checkpoint selection is removed (exploratory check). For Practical DRL, the advantage over equal weight was small (about 0.02 in annual log growth), and the untrained share varied widely across seeds (−1.6 to 1.3; median 0.35, classified as partial), so the contribution of training could not be resolved. In the two code bases outside the FinRL group where it could be resolved, the advantage appeared only after training, but this diagnostic does not identify its source.

## C.6 The unified protocol for two further methods

The unified protocol had been applied only to FinRL. As for FinRL, only methods whose reported figures were reproduced or partially reproduced were eligible; under this rule, the four papers that were not reproduced were not considered. Of the seven eligible papers other than FinRL, we extended the protocol, under classification rules fixed in advance and identical to those for FinRL, to two: Practical DRL and WaveCorr (the latter on date-aligned data, Section 5.8). The other five were excluded before any run of the extension, for the following reasons. The Relation-Aware Transformer would have required about 4.5 GPU hours per run for 15 runs, which did not fit the time available. The ensemble strategy retrains every quarter, which makes the computation large, and its turbulence thresholds are hard-coded for the trading periods of the original study. In Adaptive DDPG, the forced-sale windows are hard-coded as row positions of the original test period, so the method cannot be moved to other windows. For HARLF, the data needed for the runs were not available, and its meta-agent is trained on data that include the test period. Markowitz Meets Bellman was to be registered separately if time allowed, and time did not allow.

**Practical DRL.** A proportional transaction cost of 0.1% was added to the original environment, which models no costs. Both the policy and the benchmark start from cash, and the benchmark is a daily-rebalanced equal-weight portfolio of the same 28 stocks under the same cost. Three test windows of 686 trading days were used: the original test period and the two preceding periods, each preceded by 1,762 training days, with five seeds per window. Under the primary condition (trained and evaluated with costs), no window met the 4-of-5 seed criterion in either direction, so the method is classified as indeterminate, and the median difference in annualized log growth was below 2 percentage points in every window (+0.7, +0.4 and −1.3). When trained without costs, as in the original code, and evaluated with costs, the policy exceeded the benchmark in all five seeds in the original test period but not in the earlier periods (indeterminate in the window immediately before it, and below the benchmark in all five seeds in the earliest window); this secondary condition is also classified as indeterminate. An indeterminate classification is not evidence of no advantage, and the 4-of-5 criterion is loose with five seeds (Appendix A). With three windows, untuned hyperparameters, a short training budget and a cost model absent from the original environment, these results cannot establish whether the original-period advantage generalizes.

**WaveCorr.** The code's own proportional cost formula (fee 0.05%) was kept, and the benchmark is the code's equal-weight portfolio under the same formula. The code has no cash asset, so both the policy and the benchmark start fully invested in equal weight. The original test period (January 2014 to October 2019) used the five runs retrained on date-aligned data in Section 5.8; the two earlier windows cover approximately 2010–2011 and 2012–2013, each of 504 trading days and trained on all preceding data, with five seeds per window and the released hyperparameters. In the original test period, annual log growth exceeded that of equal weight in four of five seeds (median +2.4 percentage points), which meets the pre-specified criterion for an advantage; in risk-adjusted terms the policy was comparable to equal weight (Sharpe ratios 0.12–0.32 against 0.23) and well below the reported level. In the two earlier windows the policy trailed equal weight in four and five of five seeds respectively (medians −8.8 and −6.8 percentage points per year). Under the pre-specified rule, WaveCorr is therefore classified as having lost its advantage; this classification follows from the two earlier windows and does not mean that the original period showed no advantage in log growth. The earlier windows also have shorter training sets with an unchanged number of gradient updates, and the hyperparameters were not retuned, so these results cannot separate dependence on the test period from reduced training data, overfitting, or settings fitted to the original period. With three windows, two of them two years long, and five seeds that share data and initial state, the 4-of-5 criterion is a loose one (Appendix A).

## C.7 Contact with authors

We contacted the authors of DeepAries and PRUDEX-Compass (AlphaMix+) by e-mail in early November 2026 with questions about settings not stated in the papers. No reply had been received at the time of writing (December 2026). The verdicts therefore do not incorporate author input.

## C.8 Sensitivity of the ensemble strategy to its turbulence threshold (exploratory)

The ensemble strategy moves to cash when a market turbulence index exceeds a threshold. In the released code the threshold is 140, described as based on the in-sample data, and is overwritten to 100 and then 90 in later trading periods. We compared, with five runs per condition, the released code (P) against three counterfactuals: the initial value of 140 throughout (C, pre-specified as the primary contrast), the quantile-based rule that the authors later added to the same repository (T), and no turbulence rule (O). The metric is the ensemble Sharpe ratio on the test period used for our reproduction verdict; contrasts are mean differences with Welch 95% intervals.

**Table C.1.** Ensemble Sharpe ratio under alternative turbulence thresholds (five runs each).

| Condition | Mean Sharpe | Difference from P | 95% interval |
|---|---|---|---|
| P: released code (140 → 100 → 90) | 1.01 | — | — |
| C: 140 throughout (primary) | 0.79 | −0.22 | (−0.44, −0.003) |
| T: authors' later quantile rule | 0.79 | −0.22 | (−0.57, +0.14) |
| O: no turbulence rule | 0.27 | −0.74 | (−0.95, −0.52) |

Using 140 throughout lowered the Sharpe ratio by 0.22. The interval barely excludes zero, and the difference is below the minimum detectable effect of the design (about 0.24), so we treat it as weak evidence of sensitivity to the threshold choice. Under the constant threshold, the number of zero-return days fell from 375 to 138 of 1,097, and annualized volatility (+3.6 percentage points) and maximum drawdown were larger in every run, whereas cumulative return did not differ distinguishably. Because the threshold also enters the validation environment used for model selection, these differences cannot be attributed to a single mechanism. The authors' later rule did not yield a distinguishable difference, although differences below roughly 0.5 cannot be excluded given its higher run-to-run variance (SD 0.29). In this code, disabling the rule (an ablation that also changes model selection) lowered the Sharpe ratio by 0.74; the test period includes the market fall of March 2020. None of the variants approached the reported Sharpe ratio of 1.30; this experiment does not account for the gap between the reported value and ours. The authors' later rule was published after the end of the test period.

These comparisons do not show whether the thresholds used in the paper were chosen with knowledge of the test period. The code computes the turbulence index from price levels, whereas the paper defines it on returns; we kept the code's definition.

# References

- Abbade & Costa 2026. Abbade, Costa. Realistic market impact modeling for reinforcement learning trading environments. arXiv 2603.29086
- Anderson 2012. Anderson, Bianchi, Goldberg. Will my risk parity strategy outperform? FAJ 68(6):75–93. 10.2469/faj.v68.n6.7
- André & Coqueret 2020. André, Coqueret. Dirichlet policies for reinforced factor portfolios. arXiv 2011.05381
- Ansari 2024. Ansari, Stella, Turkmen et al. Chronos: Learning the language of time series. TMLR 2024. ArXiv 2403.07815; OpenReview gerNCVqqtR
- Bailey & López de Prado 2014. The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality. JPM 40(5):94–107. 10.3905/jpm.2014.40.5.094
- Bailey et al. 2017. Bailey, Borwein, López de Prado, Zhu. The probability of backtest overfitting. Journal of Computational Finance 20(4). 10.21314/JCF.2016.322
- Chen 2026. Chen, Li, Wang. MARS: A meta-adaptive reinforcement learning framework for risk-aware multi-agent portfolio management. AAAI 2026, 40(24):20092–20099. ArXiv 2508.01173
- Choi 2024. Choi, Kim, Gim, Lee, Kang. DeepClair: Utilizing market forecasts for effective portfolio selection. CIKM 2024, 4414–4422. 10.1145/3627673.3680008; arXiv 2407.13427
- Chuang et al. 2026. Chuang, Lin, Chen, Yeh, Huang, Jang. VisionTrader: Portfolio optimization with deep reinforcement learning and vision transformer. IEEE Access 14:175172–175205. 10.1109/ACCESS.2026.3749024
- Cohen 1960. A coefficient of agreement for nominal scales. EPM 20(1):37–46. 10.1177/001316446002000104
- Coriat & Benhamou 2025. HARLF: Hierarchical reinforcement learning and lightweight LLM-driven sentiment integration for financial portfolio optimization. arXiv 2507.18560
- Cover 1991. Universal portfolios. Mathematical Finance 1(1):1–29. 10.1111/j.1467-9965.1991.tb00002.x
- Cuturi & Blondel 2017. Soft-DTW: A differentiable loss function for time-series. ICML 2017, PMLR 70:894–903. arXiv 1703.01541
- DeMiguel, Garlappi, Uppal 2009. Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy? RFS 22(5):1915–1953. 10.1093/rfs/hhm075
- Espiga-Fernández et al. 2025. Espiga-Fernández, García-Sánchez, Ordieres Meré. gymfolio: A reinforcement learning environment for portfolio optimization in Python. SoftwareX, 102106. 10.1016/j.softx.2025.102106
- Fan & Shen 2024. Jinyong Fan, Yanyan Shen. StockMixer: A simple yet strong MLP-based architecture for stock price forecasting. AAAI 2024, 38(8):8389–8397. 10.1609/aaai.v38i8.28681
- Felizardo et al. 2022. Reinforcement learning applied to trading systems: A survey. arXiv 2212.06064
- Gort 2022. Gort, Liu, Sun, Gao, Chen, Wang. Deep reinforcement learning for cryptocurrency trading: Practical approach to address backtest overfitting. arXiv 2209.05559
- Gu & Dao 2023. Albert Gu, Tri Dao. Mamba: Linear-time sequence modeling with selective state spaces. arXiv 2312.00752
- Gu 2023. Gu, Du, Rahman, Wang. Margin Trader: A reinforcement learning framework for portfolio management with margin and constraints. ICAIF 2023, 610–618. 10.1145/3604237.3626906
- Gundersen & Kjensmo 2018. State of the art: Reproducibility in artificial intelligence. AAAI 32(1). 10.1609/aaai.v32i1.11503
- Gurgul et al. 2026. Gurgul, Chen, Lessmann. Variational quantum circuit-based reinforcement learning for dynamic portfolio optimization. arXiv 2601.18811
- Henderson et al. 2018. Deep reinforcement learning that matters. AAAI 32(1). 10.1609/aaai.v32i1.11694
- Hoffstein 2019. Hoffstein, Sibears, Faber. Rebalance timing luck: The difference between hired and fired. Journal of Index Investing 10(1):27–36. 10.3905/jii.2019.1.070; SSRN 10.2139/ssrn.3319045
- Holm 1979. A simple sequentially rejective multiple test procedure. Scand. J. Stat. 6(2):65–70. JSTOR 4615733
- Hou, Xue, Zhang 2020. Replicating anomalies. RFS 33(5):2019–2133. 10.1093/rfs/hhy131
- Hu & Gu 2024. Markowitz Meets Bellman: Knowledge-distilled reinforcement learning for portfolio management. arXiv 2405.05449
- Hu 2022. Hu, Shen, Wallis, Allen-Zhu, Li, Wang, Wang, Chen. LoRA: Low-rank adaptation of large language models. ICLR 2022. ArXiv 2106.09685; OpenReview nZeVKeeFYf9
- Jensen, Kelly, Pedersen 2023. Is there a replication crisis in finance? JF 78(5):2465–2518. 10.1111/jofi.13249
- Jeon 2024. Jeon, Park, Park, Kang. FreQuant: A reinforcement-learning based adaptive portfolio optimization with multi-frequency decomposition. KDD 2024, 1211–1221. 10.1145/3637528.3671668
- Jiang 2017. Jiang, Xu, Liang. A deep reinforcement learning framework for the financial portfolio management problem. arXiv 1706.10059
- Kapoor and Narayanan 2023. Kapoor, Narayanan. Leakage and the reproducibility crisis in machine-learning-based science. Patterns 4(9):100804. 10.1016/j.patter.2023.100804
- Kapoor et al. 2024. Kapoor, Cantrell, Peng, Pham, Bail, Gundersen, Hofman, Hullman, Lones, Malik, Nanayakkara, Poldrack, Raji, Roberts, Salganik, Serra-Garcia, Stewart, Vandewiele, Narayanan. REFORMS: Consensus-based recommendations for machine-learning-based science. Science Advances 10(18):eadk3452. 10.1126/sciadv.adk3452
- Ke 2017. Ke, Meng, Finley, Wang, Chen, Ma, Ye, Liu. LightGBM: A highly efficient gradient boosting decision tree. NeurIPS 30, 2017. NeurIPS proceedings 6449f44a…
- Kim 2022. Taesung Kim, Jinhee Kim, Tae, Park, Choi, Choo. Reversible instance normalization for accurate time-series forecasting against distribution shift. ICLR 2022. OpenReview cGDAkQo1C0p
- Kim 2025. Kim, Yi, Gim, Choi, Kang. DeepAries: Adaptive rebalancing interval selection for enhanced portfolio selection. CIKM 2025, 5780–5787. 10.1145/3746252.3761572; arXiv 2510.14985
- Kritzman & Li 2010. Skulls, financial turbulence, and risk management. FAJ 66(5):30–41. 10.2469/faj.v66.n5.3
- Kruthof & Müller 2025. Can deep reinforcement learning beat 1/N? Finance Research Letters 75:106866. 10.1016/j.frl.2025.106866
- Ledoit & Wolf 2008. Robust performance hypothesis testing with the Sharpe ratio. JEF 15(5):850–859. 10.1016/j.jempfin.2008.03.002
- Li 2019. Li, Li, Zhan et al. Optimistic bull or pessimistic bear. arXiv 1907.01503
- Li 2023. Jiahao Li, Yong Zhang, Xingyu Yang, Liangwei Chen. Online portfolio management via deep reinforcement learning with high-frequency data. Information Processing & Management 60(3):103247, 2023. 10.1016/j.ipm.2022.103247
- Li 2024. A deep reinforcement learning framework for financial portfolio management (master's thesis). arXiv 2409.08426
- Li, Tam & Yeung 2024. Li, Tam, Yeung. Developing a multi-agent and self-adaptive framework with deep reinforcement learning for dynamic portfolio risk management. AAMAS 2024. arXiv 2402.00515
- Liu 2020. Liu et al. FinRL: A deep reinforcement learning library for automated stock trading in quantitative finance. NeurIPS 2020 Deep reinforcement learning Workshop. arXiv 2011.09607
- Liu 2021. Liu, Yang, Gao, Wang. FinRL: Deep reinforcement learning framework to automate trading in quantitative finance. ICAIF 2021, 1–9. 10.1145/3490354.3494366; arXiv 2111.09395
- Liu 2024. Liu, Hu, Zhang, Wu, Wang, Ma, Long. iTransformer: Inverted transformers are effective for time series forecasting. ICLR 2024. ArXiv 2310.06625
- Liu et al. 2022. FinRL-Meta: Market environments and benchmarks for data-driven financial reinforcement learning. NeurIPS 2022 D&B. arXiv 2211.03107
- Lo 2008. Where do alphas come from? A measure of the value of active investment management. Journal of Investment Management 6(3):1–29
- Marzban 2021. Marzban, Delage, Li et al. WaveCorr: Correlation-savvy deep reinforcement learning for portfolio management. arXiv 2109.07005
- Marzban et al. 2023. Marzban, Delage, Li, Desgagne-Bouchard, Dussault. WaveCorr: Deep reinforcement learning with permutation invariant convolutional policy networks for portfolio management. Operations Research Letters 51(6):680–686. 10.1016/j.orl.2023.10.011
- Mysore 2021. Mysore, Mabsout, Mancuso, Saenko. Regularizing action policies for smooth control with reinforcement learning. ICRA 2021, 1810–1816. 10.1109/ICRA48506.2021.9561138; arXiv 2012.06644
- Nie 2023. Nie, Nguyen, Sinthong, Kalagnanam. A time series is worth 64 words: Long-term forecasting with transformers. ICLR 2023. ArXiv 2211.14730
- Open Science Collaboration 2015. Open Science Collaboration. Estimating the reproducibility of psychological science. Science 349(6251):aac4716, 2015. 10.1126/science.aac4716
- Page et al. 2021. Page, McKenzie, Bossuyt et al. The PRISMA 2020 statement: An updated guideline for reporting systematic reviews. BMJ 372:n71. 10.1136/bmj.n71
- Pavithra & Vijayashree 2026a. Event-driven graph reinforcement learning for risk-aware portfolio optimization. Machine Learning with Applications 26, 101018. 10.1016/j.mlwa.2026.101018
- Pavithra & Vijayashree 2026b. Memory-augmented deep reinforcement learning framework for portfolio optimization with path-dependent transaction costs. Array 31, 100991. 10.1016/j.array.2026.100991
- Prata et al. 2024. LOB-based deep learning models for stock price trend prediction: A benchmark study. Artificial Intelligence Review 57(5). 10.1007/s10462-024-10715-4
- Pretorius & van Zyl 2022. Deep reinforcement learning and convex mean-variance optimisation for portfolio management. arXiv 2203.11318
- Pérignon et al. 2024. Pérignon, Akmansoy, Hurlin, Dreber, Holzmeister, Huber, Johannesson, Kirchler, Menkveld, Razen, Weitzel. Computational reproducibility in finance: Evidence from 1,000 tests. Review of Financial Studies 37(11):3558–3593. 10.1093/rfs/hhae029
- Qin 2024. Qin, Sun, Zhang, Xia, Wang, An. EarnHFT: Efficient hierarchical reinforcement learning for high frequency trading. AAAI 2024, 38(13):14669–14676. 10.1609/aaai.v38i13.29384; arXiv 2309.12891
- Qiu et al. 2021. Qiu, Liu, Lee. The design and implementation of quantum finance-based hybrid deep reinforcement learning portfolio investment system. Journal of Physics: Conference Series 1828, 012011. 10.1088/1742-6596/1828/1/012011
- Raff 2019. A step toward quantifying independently reproducible machine learning research. NeurIPS 2019. ArXiv 1909.06674
- Raffin et al. 2021. Stable-Baselines3: Reliable reinforcement learning implementations. JMLR 22(268):1–8. jmlr.org v22/20-1364
- Schulman et al. 2017. Proximal policy optimization algorithms. arXiv 1707.06347
- Seyde et al. 2021. Is bang-bang control all you need? Solving continuous control with Bernoulli policies. NeurIPS 34, 27209–. arXiv 2111.02552
- Srikantha et al. 2026. Srikantha, Singh, Joshi, Singh, Pinsky. Artificial intelligence and machine learning for stock market prediction: A systematic literature review of methods, emerging paradigms, reproducibility, and evaluation gaps (2016–2026). Research Square preprint. 10.21203/rs.3.rs-11084191/v1
- Sun 2023. Sun, Qin, Wang, An. PRUDEX-Compass: Towards systematic evaluation of reinforcement learning in financial markets. TMLR 2023. ArXiv 2302.00586
- Sutton 1999. Sutton, Precup, Singh. Between MDPs and semi-MDPs: A framework for temporal abstraction in reinforcement learning. Artificial Intelligence 112(1–2):181–211. 10.1016/S0004-3702(99)00052-1
- Tavenard 2020. Tavenard, Faouzi, Vandewiele et al. Tslearn, a machine learning toolkit for time series data. JMLR 21(118):1–6, 2020. Jmlr.org/papers/v21/20-091
- Velay et al. 2023. Benchmarking robustness of deep reinforcement learning approaches to online portfolio management. INISTA 2023, 1–6. 10.1109/INISTA59065.2023.10310402; arXiv 2306.10950
- Wang et al. 2021. Rundong Wang, Hongxin Wei, Bo An, Zhouyan Feng, Jun Yao. Commission fee is not enough: A hierarchical reinforced framework for portfolio management. AAAI 2021, 35(1):626–633. 10.1609/aaai.v35i1.16142
- Welch 1947. The generalization of 'Student's' problem when several different population variances are involved. Biometrika 34(1–2):28–35. 10.1093/biomet/34.1-2.28
- Wilson 1927. Probable inference, the law of succession, and statistical inference. JASA 22(158):209–212. 10.1080/01621459.1927.10502953
- Wu 2020. Zonghan Wu, Pan, Long, Jiang, Chang, Zhang. Connecting the dots: Multivariate time series forecasting with graph neural networks. KDD 2020, 753–763. 10.1145/3394486.3403118
- Xiong et al. 2018. Xiong, Liu, Zhong, Yang, Walid. Practical deep reinforcement learning approach for stock trading. NeurIPS 2018 workshop. arXiv 1811.07522
- Xu 2020. Xu, Zhang, Ye, Zhao, Tan. Relation-Aware Transformer for Portfolio Policy Learning. IJCAI 2020, 4647–4653. 10.24963/ijcai.2020/641
- Yang 2020. Yang, Liu, Zhong, Walid. Deep reinforcement learning for automated stock trading: An ensemble strategy. ICAIF 2020, 1–8. 10.1145/3383455.3422540; SSRN 10.2139/ssrn.3690996
- Zha 2022. Zha, Dai, Xu, Wu. A hierarchical reinforcement learning framework for stock selection and portfolio. IJCNN 2022, 1–7. 10.1109/IJCNN55064.2022.9892378
- Zhang 2020. Zhang, Zhao, Li, Wu et al. Cost-sensitive portfolio selection via deep reinforcement learning. IEEE TKDE. 10.1109/TKDE.2020.2979700
- Zhang 2024. Reinforcement learning with maskable stock representation for portfolio management in customizable stock pools. WWW 2024. arXiv 2311.10801
