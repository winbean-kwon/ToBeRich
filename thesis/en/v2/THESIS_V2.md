# Beyond the Reported Sharpe Ratio: Reproducing Reinforcement-Learning Portfolio Methods from Their Official Code

## Abstract

Reinforcement-learning (RL) portfolio methods are often reported to outperform market indices. We ask three questions of such reports: does the official code regenerate the reported result, does the result exceed an equal-weight (1/N) portfolio of the same assets under the same conditions, and is any remaining advantage due to training? The questions arose from our own RL system for 44 cryptocurrency pairs, whose test Sharpe ratio of 2.60 (0.26 for equal weight) did not survive further checks, including a pre-registered held-out period.

We followed 73 papers that propose RL methods for multi-asset portfolio allocation through fixed stages from eligibility to a reproduction verdict, and ran the official code of twelve under criteria fixed in advance. Of the 73, 41 exited at the code-availability stage. Of the twelve, two were reproduced, six partially reproduced and four not reproduced. Six were ahead of 1/N on the same assets in at least 80% of our runs. For three of these six, the advantage came from sources other than training: two price files misaligned by three trading days, a sales rule hard-coded in the test environment that untrained networks also exploited, and a rule-based move to cash with which 1/N did as well. For the other three, the source was not identified. Two of three official environments did not charge their configured transaction cost, and under a common protocol none of the reevaluated methods retained an advantage over 1/N.

In none of the twelve was an advantage shown to be due to training, and a reproduced number was not sufficient evidence. These cases show that such failures occur in released code, but they cannot tell how common the failures are. From these cases we propose a minimum checklist in four steps (can the result be regenerated, is the evaluation valid, is it better than 1/N, is the advantage due to training). Applied to two papers not used in its derivation, it took under an hour per paper and found that one paper's code does not charge the transaction cost stated in the paper.

# Chapter 1. Introduction

## 1.1 Motivation

Deep reinforcement learning (RL) is widely used for portfolio allocation. A typical paper trains a policy that maps recent market data to portfolio weights, evaluates it on a held-out period, and reports that it outperforms a market index and a set of baselines. How far such reports can be trusted is hard to judge from the papers alone. A result may come from a single training run on a single test period, without the seed or the final settings that produced it. Because RL results vary considerably with the seed and with implementation details (Henderson et al., 2018), one run does not show how well the method typically performs. Transaction costs are described in the text, but the paper does not show whether the code charges them. The comparison set also often omits the equal-weight (1/N) portfolio, which is hard to beat out of sample (DeMiguel et al., 2009).

These problems first arose in our own development work. An RL allocation system built for this thesis on 44 cryptocurrency pairs earned a test Sharpe ratio of 2.60 against 0.26 for equal weight, yet the chosen seed was the second-best of sixteen, about two thirds of the result came from the portfolio held when the evaluation started, and in a period not used in development the system did not keep its advantage (Chapter 3). None of this was visible in the headline comparison, which raised the question of how published methods would fare under the same checks.

Surveys have found source code for few papers on RL for trading (Felizardo et al., 2022; and, for machine-learning stock prediction more broadly, Srikantha et al., 2026), and benchmarks have rerun generic RL agents under common conditions (Velay et al., 2023; Kruthof and Müller, 2025). We did not find a study that reruns the official code of RL portfolio papers under criteria fixed in advance and asks both whether the reported values are obtained and whether any advantage remains once transaction costs and equal weight are included. This thesis sets out to provide one.

## 1.2 Research questions

For papers that propose an RL method for multi-asset portfolio allocation, we ask three questions of a reported advantage. The research questions are:

- **RQ1 (regeneration).** Does the code released by the authors regenerate the reported result? This includes how many papers can be attempted at all, and at which stage the others drop out.
- **RQ2 (comparison with 1/N).** Does the result exceed an equal-weight portfolio of the same assets under the same conditions, with the cost charged correctly and with several test windows and seeds?
- **RQ3 (source).** Is any remaining advantage due to training?

RQ3 is addressed with diagnostics chosen after earlier results were known, so it is exploratory. We ask, for example, whether a policy's weights change over time, and whether an untrained network with the same seed does as well.

Answering these questions in order yields the main practical result of the thesis. Before a method can be compared with 1/N, the evaluation itself has to be valid. Costs must be charged as configured, the inputs must contain nothing from after each decision, and any rule in the environment that overrides the policy must be known. Adding this as a separate step gives a minimum checklist in four steps, proposed in Chapter 7: **(A)** can the result be regenerated, **(B)** is the evaluation valid, **(C)** is the method better than 1/N, and **(D)** is the advantage due to training.

## 1.3 Approach

For RQ1, we collected 73 papers and followed each through fixed stages, from eligibility and code availability to execution and a reproduction verdict (the reproduction funnel; Section 4.2). Exits at the execution and compute stages are outcomes under our environment and time limits and are not counted as reproduction failures. We then ran the official code of the twelve papers that reached the last stage (Table 4.3). What would count as a reproduction was fixed for each paper before its code was run (Section 4.3), and the code was changed only as far as needed to run it.

For RQ2, we first checked, by injecting trades, whether three official environments charge the cost they are configured with, and whether the training signals of thirteen implementations (nine of them among the code bases we ran, and four others) respond to that cost. The FinRL agents were then retrained under a common protocol and compared with a daily-rebalanced equal-weight portfolio of the same assets. The protocol was later extended to two further reproduced methods.

For RQ3, we examined what the trained policies do, for example whether their weights change over time, whether an untrained network with the same seed does as well, and whether a rule in the environment explains the result.

## 1.4 Summary of findings

Six of the twelve code bases we ran were ahead of equal weight on the same assets in at least 80% of our runs. For three of these six, the advantage came from sources other than training: a data misalignment, a sales rule hard-coded in the test environment, and a rule-based move to cash that equal weight matched. For the other three, the source was not identified. In none was an advantage shown to be due to training. Most of these problems were found by simple checks that run the released code without training a model again, and these checks form the four-step checklist of Chapter 7.

Of the 73 papers, 41 exited at the code-availability stage, 34 of them because no official code could be found. Rechecking found code for a few on personal accounts of the authors, so this is an upper bound.

Of the twelve papers judged, two were reproduced, six partially reproduced and four not reproduced. Both full reproductions are among the cases whose advantage came from a source other than training (WaveCorr and Adaptive DDPG). In a separate sample from a recorded search, the three papers that reached a verdict were all not reproduced (Section 4.7).

Two of three official environments did not charge the transaction cost they were configured with. In four of thirteen implementations, the training signal did not respond to the configured cost.

Under the common protocol, none of the four FinRL algorithms retained an advantage over equal weight. Two had become fixed-weight portfolios and PPO behaved like its untrained initialization, which the summary metrics did not show. Practical DRL was indeterminate, and WaveCorr on date-aligned data lost its advantage.

## 1.5 Contributions

1. **Regeneration.** A reproduction funnel that follows RL portfolio papers through fixed stages and separates papers that could not be attempted from those that were attempted and not reproduced, together with reproduction verdicts from the code released by the authors under criteria fixed before results were seen.
2. **Comparison under the same conditions.** A check of whether official portfolio environments charge their configured transaction costs and whether training signals respond to them, and a reevaluation of reproduced methods against equal weight under a common protocol.
3. **What the policies do, and a checklist.** Descriptions of how policies obtained from released code degenerate (fixed weights, behaviour indistinguishable from initialization, buying on the first day and holding; exploratory), and a minimum checklist in four steps derived from these cases (Chapter 7).

Chapter 3 also shows, with pre-specified hypotheses, that for a policy that moves only slowly towards its target weights, the portfolio held when the evaluation starts can change the measured result by several percentage points.

## 1.6 Scope and outline

The verdicts concern the released code run under the stated definitions and do not show that a paper's reported numbers are wrong, and the papers studied are a selected group, so we report no single reproduction rate (Section 6.3).

Chapter 2 reviews related work. Chapter 3 presents the motivating case, Chapter 4 the design of the reproduction study with the funnel and the verdicts (step A of the checklist), and Chapter 5 the cost checks, the reevaluation under a common protocol and the diagnostics (steps B to D, with the items named in each section heading). Chapter 6 discusses the results and their limitations. Chapter 7 states the conclusions and proposes a minimum checklist. Appendix A gives a draft evaluation protocol, Appendix B further details of our own system, and Appendix C further details of the reproduction study.

# Chapter 2. Related work

Applications of RL to asset allocation and trading date back to the 1990s (Neuneier, 1996; Moody and Saffell, 1999, 2001). With deep RL, EIIE (Jiang et al., 2017) and the FinRL library (Liu et al., 2020, 2021), built on Stable-Baselines3 (Raffin et al., 2021), became common starting points. The individual methods we study are introduced with their reproductions in Chapter 4. This chapter reviews studies of reproducibility and what evaluations of RL portfolio methods can miss.

## 2.1 Studies of reproducibility

**Machine learning.** Gundersen and Kjensmo (2018) found that only 20–30% of the variables needed for reproduction were documented in 325 empirical papers from IJCAI and AAAI. Raff (2019) reimplemented 255 machine-learning papers without the original code and succeeded for 162 (63.5%). For deep RL, Henderson et al. (2018) showed that reported performance depends on hyperparameters, reward scale, random seeds, environment details and the code base. Two groups of five runs of the same algorithm, differing only in seed, produced significantly different learning curves. A single run, or one chosen from several without a stated rule, may therefore not represent an algorithm's performance, which applies directly to financial RL methods evaluated on a single test period.

**Finance.** Pérignon et al. (2024) ran the code of 168 research teams on the same raw data and regenerated the same results in about half of more than 1,000 tests. Replications of return anomalies have reached different conclusions: Hou et al. (2020) found that 65% of 452 anomalies had |t| < 1.96 once the influence of microcaps was reduced, whereas Jensen et al. (2023), with a different design, concluded that most factors replicate. A replication verdict depends on its criteria, which is why we fix ours in advance and report verdicts under each reading where a paper leaves a choice open.

**Code availability and reruns in financial machine learning.** Felizardo et al. (2022) found source code for one of 29 papers on RL for trading. Srikantha et al. (2026), in a preprint, examined 685 stock-prediction studies, 176 of them using deep RL, and found released code for 7.6%. Neither study reran code. Prata et al. (2024) reran 15 deep-learning models for price-trend prediction from limit-order-book data and found performance on new data markedly lower, with 11 of the 15 below their reported values even on the original benchmark. For portfolio RL, Velay et al. (2023) evaluated classical deep RL algorithms under a common procedure and found most of them not robust, without comparing against the reported numbers of specific papers, and Li (2024) reproduced EIIE. PRUDEX-Compass (Sun et al., 2023a) proposes a multi-axis evaluation of RL methods in finance, and FinRL-Meta (Liu et al., 2022) reproduces papers, mostly from the same group, as tutorials within its framework.

## 2.2 What evaluations can miss

**The equal-weight benchmark.** DeMiguel et al. (2009) showed that none of fourteen optimized allocation models was consistently better than 1/N out of sample, and attributed this to estimation error. Of six methods whose comparators we examined closely (DeepAries, AlphaMix+, FinRL, MARS, the ensemble strategy and the Relation-Aware Transformer), four (DeepAries, FinRL, the ensemble strategy and MARS) do not include 1/N. Kruthof and Müller (2025) found that Soft Actor-Critic did not systematically outperform 1/N on seven equity datasets even without frictions, and that its turnover produced negative net returns at a cost of 0.1%.

**Learned portfolios that stay fixed or close to equal weight.** André and Coqueret (2020) found RL factor portfolios with Dirichlet policies very close to equal weight across a wide range of settings, and Li (2024) found that EIIE's learned portfolio on stock data stayed nearly uniform, behaving like a uniform constant-rebalanced portfolio. In other RL tasks with continuous actions, such as robot control, trained agents are known to often choose only the largest or smallest action allowed (Seyde et al., 2021). Policies with fixed weights or weights close to equal weight are therefore not new phenomena.

**Backtest overfitting and the start of an evaluation.** A backtest that is the best of several trials overstates what can be expected. The Deflated Sharpe Ratio (Bailey and López de Prado, 2014) corrects a Sharpe ratio for the number of trials and for non-normal returns, and the probability of backtest overfitting (Bailey et al., 2017) estimates how often the configuration chosen in sample underperforms out of sample. Gort et al. (2022) apply such a test to deep RL in cryptocurrency trading. Performance also depends on when an evaluation starts and on the portfolio it starts from. Anderson et al. (2012) showed that the start and end dates of a backtest can materially change the results of static allocation strategies even over decades, and Hoffstein et al. (2019) that shifting only the rebalancing dates changes performance. For a policy whose next weights depend on its current holdings, the initial holding persists longer in the result. Chapter 3 tests this effect.

**Transaction costs.** RL portfolio environments commonly charge a proportional cost on the change in weights or on traded value, and some methods put costs into the objective (Zhang et al., 2020). Abbade and Costa (2026) note that most open-source backtesting environments assume negligible or fixed costs, and add nonlinear market-impact models to RL trading environments. Whether an environment's code actually charges the configured cost has not been checked systematically, although isolated fixes to cost handling appear in the FinRL repository.

## 2.3 Position of this study

This study (i) follows a sample of RL portfolio papers through fixed stages from eligibility to a reproduction verdict, (ii) runs the official code against the reported values under pre-specified criteria, (iii) checks whether official environments charge the costs they are configured with, and (iv) reevaluates reproduced methods against equal weight under a common protocol. Earlier work has done parts of this: surveys of documentation and code availability, reruns of prediction models, benchmarks of generic RL agents, and reports of learned portfolios that stay close to equal weight. We did not find a study that does all four for the official code of published RL portfolio methods.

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
- **H3 (small without damping).** For three policies without damping (single PPO, EIIE and LSRE-CAAN), the effect is smaller than for the damped agent in at least five of six comparisons. *Supported, 6 of 6.*

The start-state effect therefore does not always favour the policy. It raises performance when the market rises just after the start and lowers it when the market falls, and it grows the more slowly the policy moves. In our validation and test periods the market rose early, which added several percentage points.

Published policies could have the same problem if they also move slowly towards their targets. We tested three code bases: FinRL's portfolio-optimization environment with its EIIE and EI3 agents (a different code path from the FinRL agents of Chapter 5), WaveCorr, and the original EIIE code. None of the trained policies moved slowly, and the start changed their results by about the cost of the first rebalancing (Appendix B.6). The Relation-Aware Transformer could not be measured within the available compute. The other judged code bases were not tested, because each would need its own retraining or saved models. The effect can be large only for policies that move slowly towards their targets.

## 3.4 The unseen period

All the results above come from periods used to build and choose this policy. To see whether the advantage holds in a period unconnected to that process, the period from 14 July to 26 October 2026 was kept out of development entirely (the unseen period). The evaluation method and decision rule were fixed before the data were processed, and the evaluation was run once (one recorded deviation is described in Appendix B.5). The chosen agent was run with $\alpha = 0.01$, the top-10 action, a fee of 0.1% and a two-week warm-up, and compared with two benchmarks fixed in advance, (a) BTC and (b) equal weight over the 44 pairs, each holding the same amount of cash as the policy at every step. The advantage would count as maintained only if the policy's total return exceeded both (a) and (b).

BTC rose by about 28% over the period. The policy returned −0.32%, against +2.47% for (a) and +2.03% for (b). Under the pre-specified rule, the advantage was not maintained. One period of about three months cannot show that the policy has no value in other conditions, but the comparison that had looked favourable in development did not hold in the first period unconnected to development.

## 3.5 The questions this case leaves

No part of the original result could be shown to be due to training, and none of these problems was visible in the headline comparison of the policy with fully invested equal weight. Each appeared only when the system was run again with another seed, benchmark, start or period.

These problems need not be specific to cryptocurrency or to our design. The remaining chapters therefore put the three questions of Section 1.2 to published RL portfolio methods. Does their official code regenerate the reported result (Chapter 4)? Do they exceed equal weight with the same data, costs and benchmarks (Chapter 5)? Is any remaining advantage due to training (Chapter 5, exploratory)?

# Chapter 4. The reproduction study: design, funnel and verdicts

---

We followed 73 papers through fixed stages from eligibility to a reproduction verdict and ran the official code of twelve. Of the 73, 41 exited at the code-availability stage. Of the twelve judged under criteria fixed before results were seen, two were reproduced, six partially reproduced and four not reproduced, and both reproductions carry a qualification. The chapter addresses whether the result can be regenerated from the released code (step A of the checklist in Chapter 7).

---

## 4.1 Design

The study has two parts. The first follows a sample of papers through a sequence of stages, from eligibility to an attempted reproduction (the reproduction funnel). The second reruns the official code of selected methods and asks whether the reported values and claims are reproduced (this chapter) and whether a reproduced advantage remains under a common evaluation protocol (Chapter 5).

For every reproduction, the value to compare with and the decision rule were fixed before any performance output was seen. Deviations were recorded with their reasons. Analyses added after a result was known are marked as exploratory in their headings and do not change the verdicts. Hardware and software are described in Appendix C.10.

## 4.2 The reproduction funnel

### 4.2.1 Samples

We collected 73 papers, published from 2017 to 2026, that propose an RL method for multi-asset portfolio allocation and report out-of-sample performance. They were found by literature search, including a title search on Semantic Scholar (titles containing both "portfolio" and "reinforcement learning", eleven machine-learning and AI venues). Five papers were added because their code was known to exist and are excluded from the code-availability rate.

The unit of analysis is the paper. Papers that share a code lineage are counted separately.

### 4.2.2 Stages

Each paper passes through the stages of Table 4.1 in order and is counted once, at the first stage it does not pass.

**Table 4.1.** Stages of the reproduction funnel.

| Stage | Question | Pass criterion |
|---|---|---|
| F0 Eligibility | Does the paper propose a multi-asset RL method and report out-of-sample results? | Both hold; platforms and surveys are excluded |
| F1 Official code | Is the official code publicly available? | The paper or an author page points to the repository, or it is on the account of an author or of the organization the authors belong to, and it opens on the day of checking |
| F2 Code completeness | Is there code to run training and evaluation? | Training and evaluation scripts plus environment and reward code |
| F3 Comparison target | Are there reported values to compare with? | An evaluation period and values in a table or the text |
| F4 Data | Can the original data be obtained without asking the authors or paying for a subscription? | The data are in the repository, the same public data can be downloaded, or they can be downloaded again with the assets and period stated in the paper or code |
| F5 Execution | Do training and evaluation run to completion with permitted changes only? | Judged by a short actual run, without looking at performance figures |
| F6 Compute | Does one seed fit the compute budget? | ≤ 10 hours per seed, scaled up from a short run by a formula fixed in advance |
| F7 Verdict | Are the reported values reproduced? | Per-paper criteria fixed in advance (Section 4.3) |

"Not executable" and "over budget" are outcomes under our environment and time limits and are not counted as reproduction failures.

## 4.3 Targets and verdict criteria

**Official code.** A repository is official if the paper or the authors state that it implements the paper. Forks and third-party implementations are excluded. Each repository was used at a fixed commit, where possible the one closest to publication.

**Targets.** Code was run for twelve papers (Table 4.3), among them DeepAries (Kim et al., 2025), AlphaMix+ from PRUDEX-Compass (Sun et al., 2023a), the FinRL portfolio-allocation agents A2C, PPO, DDPG and TD3 (Liu et al., 2021), and MARS (Chen et al., 2026). The other eight are cited in Section 4.5.

**Permitted changes.** The official code was changed only as far as needed to run it: compatibility fixes for library versions, setting the periods, logging and, only in the common protocol of Chapter 5, the cost calculation. Algorithms, rewards, observations and hyperparameters were not changed.

**Verdict criteria.** For each paper, three things were fixed before its code was run: the reported value to compare with, how the results of several seeds are combined into one, and what counts as a reproduction. Reproduction was judged on two criteria.

- **R1 (value).** Is our value close enough to the reported value? "Close enough" means closer to the reported value than to the comparator over which the paper claims its advantage in the same table, usually a market index. If the reported value is 10% and the index 6%, for example, the tolerance band is 10% ± 2%, that is, 8–12%. For AlphaMix+, which reports no comparator, the band was ±2σ/√n from the reported standard deviation. Results under three alternative definitions are given in Section 4.6.
- **R2 (claim).** Does the paper's comparative claim (for example, that the method exceeds the index) hold in at least a pre-specified number of our runs?

A target is *reproduced* if both hold, *partially reproduced* if one holds and *not reproduced* if neither holds. Each target was run under the paper's own procedure, with unstated settings taken from the code's defaults. How the seeds are combined follows the paper where stated and was otherwise set before the runs (Appendix C.10).

## 4.4 Results of the funnel

Table 4.2 and Figure 4.1 give the first stage at which each paper exited.

**Table 4.2.** Reproduction funnel: first stage at which each paper exited.

| Exit stage / outcome | Papers (n = 73) |
|---|---:|
| F0 not eligible | 5 |
| F1 no official code foundᵃ | 34 |
| F1 link dead | 3 |
| F1 third-party code only | 2 |
| F1 full text unavailable | 2 |
| F2 incomplete code | 2 |
| F3 reported values not comparable | 1 |
| F4 data not obtainable as specified | 4 |
| F5 not executable | 4 |
| F5 not tested (input construction out of scope) | 1 |
| F6 over compute budgetᵇ | 3 |
| F7 verdict reached | 12 |

ᵃ An upper bound on papers without code (Appendix C.1).
ᵇ Includes FRONTIER (128 hours per seed under the paper's procedure), of which a reduced scope was run (Section 4.5). It is not counted as a verdict.

![Figure 4.1](../figures/fig1_funnel.png)

**Figure 4.1.** Reproduction funnel: number of papers by the first stage at which they exited (n = 73).

The most common outcome was that no official code was found. Of all 73 papers, 41 exited at F1. The rate below leaves out the five papers added because their code was already known. Of the other 68, 40 (59%; 95% Wilson (1927) interval 47–70%) exited at F1, 34 of them because no official code was found. Of the 27 papers that passed F1, 12 reached a verdict. A second search of the papers that had not passed F1 found code for five more, none linked from its paper. They were taken through the later stages and are included in the table (Appendix C.1). "No official code found" is therefore an upper bound.

## 4.5 Reproduction verdicts

**Table 4.3.** Reproduction verdicts against reported values.

| Paper (target) | Metric | Reported | Tolerance | Ours | Runs in band | R1 | R2 | Verdict |
|---|---|---:|---:|---:|---:|:-:|:-:|---|
| DeepAries | CAGR (%) | 7.90 | ±0.87 | 5.04ᵃ | 2/10 | ✗ | ✗ | Not reproduced |
| AlphaMix+, US 2021 | TR (%) | 20.7 | ±1.61 | 18.47 | 1/5 | ✗ | ✗ | Not reproducedᵇ |
| AlphaMix+, US 2020 | TR (%) | 12.7 | ±1.52 | 9.42 | 1/5 | ✗ | ✗ | |
| AlphaMix+, US 2019 | TR (%) | 25.1 | ±1.27 | 26.09 | 3/5 | ✓ | ✗ | |
| FinRL, A2C | Ann. return (%) | 42.57 | ±4.87 | 35.36 | 0/5 | ✗ | ✓ | Partially reproduced |
| FinRL, PPO | Ann. return (%) | 36.17 | ±1.67 | 36.41 | 3/5 | ✓ | ✓ | Reproduced |
| FinRL, DDPG | Ann. return (%) | 36.01 | ±1.59 | 37.60 | 2/5 | ✗ᶜ | ✓ | Partially reproduced |
| FinRL, TD3 | Ann. return (%) | 39.38 | ±3.27 | 37.99 | 3/5 | ✓ | ✓ | Reproduced |
| MARS, code at publication | CR (%) | 29.50 | ±7.07 | 15.26 | 1/10 | ✗ | ✗ | Not reproduced |
| MARS, later author revision | CR (%) | 29.50 | ±7.07 | 26.41 | 7/10 | ✓ | ✓ | Reproducedᵈ |
| Ensemble strategy | Sharpe | 1.30 | ±0.415 | 1.01 | 4/5 | ✓ | ✗ | Partially reproduced |
| Relation-Aware Transformer | fAPV | 156.53 | ±68.42 | 378.35 | 0/5 | ✗ (above) | ✓ | Partially reproduced |
| WaveCorr, Canadian data | Sharpe | 1.73 | ±0.295 | 1.75 | 4/5 | ✓ | ✓ | Reproduced |
| Adaptive DDPG | Sharpe | 1.63 | ±0.36 | 1.49 | 5/5 | ✓ | ✓ | Reproduced |
| Markowitz Meets Bellman, five tickers | Sharpe of mean curve | 2.03 | ±0.525 | 1.81 | 4/5 | ✓ | ✗ | Partially reproducedᵉ |
| Practical DRL, DDPG | Sharpe | 1.77 | ±0.25 | 1.49 | 3/5 | ✗ | ✓ | Partially reproduced |
| HARLF, meta-agent | Sharpe | 0.80 | ±0.085 | 0.60 | 0/1 | ✗ | ✓ | Partially reproduced |
| Margin Trader, A2C long–short | Sharpe | 0.793 | ±0.0545 | 0.26 | 0/5 | ✗ | ✗ | Not reproduced |

ᵃ Seed selected by the paper's rule (lowest validation loss among ten seeds).
ᵇ Judged over three test years (R1 and R2 each need at least two of three). The verdict depends on two choices the paper leaves unspecified: under validation-based epoch selection it becomes *reproduced*, and under a buy-and-hold market average *partially reproduced*. On the 29-stock price files distributed by the authors, it is partially reproduced.
ᶜ Outside the band by less than 0.01 percentage points.
ᵈ Reported alongside, not as the MARS verdict. The revision also widened the range of episodes from which a checkpoint is selected.
ᵉ Exploratory, because the code was found only in the second search for code (Appendix C.1), after the funnel had been fixed, and the later stages for this paper were run outside the pre-registered funnel.

CAGR, compound annual growth rate; TR, total return; CR, cumulative return; fAPV, final portfolio value relative to the initial value.

**DeepAries** was not reproduced. Under the paper's rule of reporting the seed with the lowest validation loss among ten, our compound annual growth rate was 5.04% (reported 7.90%). Only two of ten seeds fell inside the band, and the advantage over the index did not hold.

**AlphaMix+** was not reproduced either. The reported total return was matched in only one of three test years, and the advantage over the market average did not hold. One of 29 stocks could not be downloaded, so our runs used 28. Choosing the epoch with the best test return placed the result inside the band in all three years, a pattern that epoch selection on the test period would produce, although other causes cannot be ruled out.

**FinRL.** Using 28 of the paper's 30 stocks, PPO and TD3 were reproduced. A2C (35.36% against 42.57%) and DDPG (outside the band by less than 0.01 percentage points) were partially reproduced. The advantage over the Dow Jones Industrial Average and the minimum-variance portfolio held for all four (for A2C in exactly the required four of five runs). Because the paper counts as reproduced only if at least three of the four algorithms are, the verdict is partially reproduced.

**MARS** was not reproduced. With the code released at publication, the median cumulative return over ten seeds was 15.26%, below the reported 29.50% and close to the index. The evaluation period had to be inferred from the paper's index value. Over an alternative 251-day period the verdict would be partially reproduced. After publication the authors updated the public code. The update also widened the range of episodes from which the checkpoint is selected. With the updated code the median was 26.41%, which meets both criteria (Table 4.3). The verdict refers to the code released with the paper.

**The ensemble strategy (Yang et al., 2020)** was partially reproduced. The mean Sharpe ratio over five runs was 1.01, within the band around the reported 1.30, but only one of five runs exceeded the paper's strongest baseline.

**The Relation-Aware Transformer (Xu et al., 2020)** was partially reproduced. The mean final portfolio value was 378.35, far above the reported 156.53 and outside the band, while the ranking against baselines held in all runs. The code selects its checkpoint on test-period performance and permits leverage, and the authors state that the released code differs from the paper's version. Which of these caused the difference could not be determined.

**WaveCorr (Marzban et al., 2021).** The latest public commit, run unchanged for the five seeds used by the authors on the Canadian dataset, gave a mean test Sharpe ratio of 1.75 (reported 1.73), and all five seeds exceeded the paper's strongest baseline, so it counts as reproduced. However, the code joins price files by row position rather than by date, and in our run two of the fifty files were offset by three trading days. With these two files aligned by date, the advantage over equal weight disappeared, and retraining on aligned data gave a mean Sharpe ratio of 0.24 (Section 5.8).

**Adaptive DDPG (Li et al., 2019).** The public code reached the reported Sharpe level (mean 1.49 against 1.63), and every seed exceeded the index. However, the test environment replaces all actions with sales during two hard-coded windows of the test period, a rule the paper does not mention. With the rule disabled, the same models averaged 0.82, below equal weight of the same stocks (1.02) in every seed. Untrained networks with the rule enabled averaged 1.50. The asset path stored by the authors does not stay in cash throughout these windows, so this does not show how the reported value arose. It counts as reproduced, but the level reached cannot be told apart from the effect of the hard-coded sales.

**Markowitz Meets Bellman (Hu and Gu, 2024)** was partially reproduced (exploratory; Table 4.3, note e). The paper proposes teaching an RL agent (FinRL's DDPG), by knowledge distillation, portfolio weights from Markowitz optimization, and reports a Sharpe ratio of 2.03 on the Dow Jones 30 stocks, above DDPG and the index. The public script that produces the reported curve, however, uses only five stocks, and the distillation component is switched off in the public code. Whether it was on for the reported run cannot be determined. Retraining with five seeds gave 1.81, within the band, but no seed exceeded equal weight of the same five stocks (2.00), the pre-specified comparator. Against the paper's own comparators (DDPG 0.98, index 1.21) every seed would pass. Every policy, including those behind the reported curve, bought on the first day and held (Section 5.6).

**Practical DRL (Xiong et al., 2018)** was partially reproduced. The mean Sharpe ratio of DDPG over five seeds was 1.49 (reported 1.77). Every seed exceeded the reported index value (1.27), but only three of five exceeded the paper's minimum-variance portfolio (1.45), and equal weight of the same 28 stocks reached 1.30. The code charges no transaction cost.

**HARLF (Coriat and Benhamou, 2025)** was partially reproduced. The public notebook simulates the sentiment scores with random numbers, so only the row of the meta-agent without sentiment could be compared. Its Sharpe ratio was 0.60 (reported 0.80; five further seeds 0.60–0.68). It exceeded the S&P 500 only narrowly (0.59), and the meta-agent is trained on data that include the test period.

**Margin Trader (Gu et al., 2023)** was not reproduced. Compared with the paper's A2C long–short row, the mean Sharpe ratio over five seeds was 0.26 (reported 0.793), and no seed exceeded the index (0.790), whose value in our data matched the reported one. A long-only equal-weight portfolio of the same 28 stocks reached 0.92.

**FRONTIER (Pretorius and van Zyl, 2022)** needs 128 hours per seed, over the 10-hour budget, and is not counted. In a reduced run its frontier matched the paper's figure (11.71% against 11.79%), but the frontier is built from parameters chosen on the test period, so this shows only that the procedure was followed. A reading of the public code for leakage of future information is reported in Appendix C.2.

## 4.6 What the verdicts show

At the paper level, two of the twelve papers were reproduced (WaveCorr and Adaptive DDPG), six partially reproduced (FinRL, the ensemble strategy, the Relation-Aware Transformer, Markowitz Meets Bellman (exploratory), Practical DRL and HARLF) and four not reproduced (DeepAries, AlphaMix+, MARS and Margin Trader). A reproduction means only that the public code yields the reported figure. Whether the method has the advantage the paper claims is a separate question. The twelve papers are not a random sample, so these counts are not a reproduction rate for the literature (Section 6.3).

**Alternative value criteria (exploratory).** We also rejudged the twelve papers with R1 replaced by three alternatives: the reported value lies inside the 95% interval of our mean (B), within the range of our runs (C), or within ±10% of our value (D) (Table 4.4). WaveCorr and Adaptive DDPG were reproduced, and MARS and Margin Trader not reproduced, under every criterion. FinRL was reproduced under all three alternatives.

**Table 4.4.** Verdicts under alternative value criteria (exploratory). R: reproduced; P: partially reproduced; N: not reproduced.

| Paper | A (main) | B | C | D |
|---|:-:|:-:|:-:|:-:|
| DeepAries | N | N | P | N |
| AlphaMix+ | N | P | P | N |
| FinRL | P | R | R | R |
| MARS | N | N | N | N |
| Ensemble strategy | P | N | N | N |
| Relation-Aware Transformer | P | P | P | P |
| WaveCorr | R | R | R | R |
| Adaptive DDPG | R | R | R | R |
| Practical DRL | P | P | P | P |
| Markowitz Meets Bellman | P | N | N | N |
| HARLF | P | P | P | P |
| Margin Trader | N | N | N | N |
| Reproduced / partially / not | 2 / 6 / 4 | 3 / 4 / 5 | 3 / 5 / 4 | 3 / 3 / 6 |

For Markowitz Meets Bellman, B and C compare single runs with the averaged curve, whose value exceeds every run, and are not suited to this target.

Figure 4.2 shows the same results on a continuous scale. Several partial or negative verdicts lie 10–25% below the reported value, the two reproductions within 10% of it, and the largest deviations are MARS and Margin Trader (−48% and −67%) and the Relation-Aware Transformer (+142%).

![Figure 4.2](../figures/fig_r1_continuous.png)

**Figure 4.2.** Our value relative to the reported value for each judged unit (dot), with the 95% t-interval of the mean of our runs (solid line) and the range of the runs (dotted line), as a percentage of the reported value. Colour gives the verdict under the main criterion. The shaded band marks ±10%. The Relation-Aware Transformer (+142%) lies off the scale.

## 4.7 A further sample from a recorded search

To see whether similar results appear in other papers, we screened a recorded search with criteria fixed in advance and ran the code of the papers it included. Its verdicts are not added to the counts above.

**Screening.** A Semantic Scholar search for publications from 2017 to 2026 whose titles contain both "portfolio" and "reinforcement learning" was retrieved once (494 records), and records already in the sample above were removed (435 remain). These were screened in a fixed random order (Table 4.5). A record is included if it applies RL to two or more risky assets with out-of-sample results (S1), has a free full text (S2) and links an author repository with training or evaluation code (S3). The criteria were written after the twelve verdicts were known. Departures from the registered procedure are listed in Appendix C.11.

**Table 4.5.** Screening flow of the further sample.

| Stage | Records 1–120 | Records 121–435 |
|---|---|---|
| Screened | 120 | 315 |
| Excluded at S1 (scope) | 14 (1 borderline) | 36 (1 borderline) |
| Undetermined at S1 | 1 | 0 |
| No free full text found (S2) | 57 | 134 |
| Full text not accessible (S2) | 1 | 23 |
| No linked author repository with code (S3) | 45 (1 borderline) | 117 (2 borderline) |
| **Included** | **2** | **5 (1 borderline)** |

Of the 169 records that passed S1 and whose full text we could read, 7 linked author code (one borderline; 95% interval about 2–8%).

**Execution rules.** For each paper, the proposed method's Sharpe ratio in its first out-of-sample table was compared with ours: reproduced if within 0.10, partially reproduced if within 0.25, otherwise not reproduced. One benchmark without learning was used to check that the data match. A paper over the budget (48 hours of compute) or not runnable without changing the method has no verdict (details in Appendix C.11).

**What this sample shows.** Of the seven included papers, three reached a verdict, and none of the three was reproduced (Gurgul et al., 2026; Pavithra and Vijayashree, 2026b; Qiu et al., 2021). The other four reached no verdict: one could not be run without changing the method, one reports no out-of-sample value of its own, and two exceeded the compute budget. Three verdicts are too few to estimate a reproduction rate. The status of each paper is given in Table C.3, and details of the first executed paper in Appendix C.11.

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

The measure Δ is the difference in annualized log growth between a policy and the baseline. Each window is an *advantage* if at least four of five seeds have Δ > 0, a *disadvantage* if at least four have Δ < 0, and *indeterminate* otherwise. A method

- *retains* its advantage if W0 is an advantage and so is W1 or W2,
- *loses* it if W0 is a disadvantage, or if two or more of the three windows are disadvantages,
- is *indeterminate* otherwise.

A method whose median |Δ| across seeds is below 2 percentage points per year in every window is also marked *small difference*. This label does not affect the classification. The rule is loose. In a calibration it accepted up to 37% of portfolios without skill (Appendix A.5). A stricter rule could only make an advantage harder to establish, so it would not turn any result below into a retained advantage.

### 5.1.3 Effect sizes

After the classifications were known, we added 95% intervals for the FinRL differences from daily equal weight in Sharpe ratio (ΔSR) and annualized log growth (ΔG), averaged over windows and seeds. As an equivalence margin we used the smallest advantage over the index that the original FinRL paper presents (δ_G = 2.36 percentage points per year, δ_SR = 0.09). A difference smaller than this is treated as no difference. A result is *superior* or *inferior* if the adjusted p-value is below 0.05, *equivalent* if the interval lies within the margin, and *inconclusive* otherwise (method in Appendix C.12).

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

![Figure 5.1](../figures/fig2_finrl_delta.png)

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
| DDPG | +0.02 (−0.04, +0.08) | Inconclusive | +0.06 (−0.9, +1.0) | Equivalent |
| TD3 | +0.01 (−0.06, +0.08) | Inconclusive | −0.18 (−1.4, +1.0) | Equivalent |

A2C and PPO are inferior to equal weight on both measures. For DDPG and TD3, the difference in log growth lies within the equivalence margin and the Sharpe difference is inconclusive. Daily returns of every FinRL run correlated 0.982–0.998 with those of equal weight.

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

![Before and after](../figures/fig_before_after_en.png)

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

ᵃ Five if Practical DRL is charged costs. Seven if AlphaMix+ is compared with 1/N bought and held (seed means), if the later revision of MARS by its authors is judged on return, or if FinRL counts as ahead when a majority of runs is ahead for two of its four algorithms. Several changes together could move it further.

Six papers were ahead of equal weight in at least 80% of our runs. With any single change of rule, this number lies between five and seven.ᵃ Each of these six left a question open that its return alone could not answer. Margin Trader can trade long and short, and the Relation-Aware Transformer can sell short, whereas their 1/N cannot. Costs and metrics differ between papers, so the rows are not a ranking. An open question does not mean that an advantage is spurious, and "No" does not mean that no advantage exists.

# Chapter 6. Discussion and limitations

## 6.1 What the results show

Advantages that could be traced lay in fixed allocations, the initial holding, hard-coded rules or misaligned inputs. None lay in period-by-period decisions. Table 6.1 lists the diagnosis for each judged code base. The cases are described in Chapters 3 to 5. The initial holding mattered in our own system but not in the published code bases tested (Appendix B.6).

**Table 6.1.** Diagnostics of the source of an advantage for the judged code bases.

| Code base | Verdict | Diagnostics of the source of advantage |
|---|---|---|
| DeepAries | Not reproduced | No reproduced advantage; returns correlated 0.98 with 1/N |
| AlphaMix+ | Not reproduced | Not applied |
| FinRL A2C, PPO, DDPG, TD3 | Partially reproduced | Fixed weights (DDPG, TD3); untrained behaviour (PPO); turnover of stochastic prediction (A2C, PPO) |
| MARS | Not reproduced | No reproduced advantage |
| Ensemble strategy | Partially reproduced | Advantage matched by 1/N with the same turbulence rule |
| Relation-Aware Transformer | Partially reproduced | Source not identified |
| Margin Trader | Not reproduced | No reproduced advantage |
| Markowitz Meets Bellman | Partially reproduced | Bought on the first day and held, behind the reported curve |
| WaveCorr | Reproduced | Not explained by mean allocation; depended on two misaligned input files |
| Practical DRL | Partially reproduced | Contribution of training not resolved |
| Adaptive DDPG | Reproduced | Level reached with hard-coded sales; untrained networks reached it too |
| HARLF | Partially reproduced | Not applied |

Summary metrics did not reveal these properties. In every case, the reported return and Sharpe ratio looked like evidence that training had produced a good allocation. The behaviour was revealed by simple checks, mostly comparisons with portfolios that need no training: dating the inputs and injecting trades, 1/N under the same conditions, an untrained policy with the same seed, the environment's rules applied to 1/N, and the policy's mean weights held fixed. Chapter 7 builds the checklist from these checks.

Verdicts and costs depended on details the papers do not state. The AlphaMix+ verdict changes with the epoch and with how the market average is defined, and the MARS verdict with the code version and evaluation window. Two of three official environments did not charge the configured cost. Both, and three of the four implementations whose training signal ignored the cost (FinRL, AlphaMix+ and MASA; Li, Tam and Yeung, 2024), derive from the FinRL stock-portfolio environment, so an error in one environment carried over into code built on it. A configured value or a sentence in a paper was not enough to establish that a cost was applied, but injecting trades was.

## 6.2 Relation to prior work

Behaviour close to equal weight has been reported for EIIE (Li, 2024) and for RL factor portfolios (André and Coqueret, 2020), and agents that choose only the largest or smallest allowed action are known from robot control (Seyde et al., 2021). We add that such behaviour occurs in the official code of published methods, that in the FinRL portfolio environment the softmax over actions in [0, 1] bounds each of 28 weights to [1.34%, 9.15%], and that the reproduced claims of the same methods are consistent with it. Kruthof and Müller (2025) test agents they implement themselves, whereas our unit is the published method and its released code. The low availability of code agrees with Felizardo et al. (2022) and Srikantha et al. (2026), and the dependence of verdicts on unspecified procedures and seeds echoes Henderson et al. (2018). Beyond the known sensitivity of backtests to their start dates (Anderson et al., 2012), the start-state test shows how the initial holding interacts with a policy that moves slowly.

## 6.3 Limitations

**What the verdicts can support.** The verdicts say whether the released code, run under definitions set before it was run, yields the reported values and claims. They do not show that a paper's numbers are wrong, because no record links the reported numbers to a specific run, and our hardware and library versions differ from those of the authors.

**Sample.** The code bases were not drawn at random. They are those with official code that we could run within our budget. The claims concern only the code bases examined.

**Seeds.** Most targets were run with five or ten seeds, so small differences cannot be excluded (for FinRL, below 0.07–0.19 in Sharpe ratio).

**Exploratory analyses.** The diagnostics of Chapter 5 and most of Chapter 3 were chosen after earlier results had been seen. They are marked as exploratory where they are introduced. Further limitations of the search, data, seeds and protocol are given in Appendix C.9, and those of our own system in Appendix B.

# Chapter 7. Conclusion

## 7.1 Conclusions

This thesis asked, for published reinforcement-learning portfolio methods, whether the official code regenerates the reported result, whether the result exceeds equal weight on the same assets under the same conditions, and whether any remaining advantage is due to training. We draw three conclusions.

First, where the source of an advantage over equal weight could be traced, it was not training. Six of the twelve code bases were ahead of equal weight on the same assets in at least 80% of our runs (Table 5.4). For three of them the advantage came from sources other than training, and for the other three the source was not established:

- **Other sources.** WaveCorr's advantage depended on two price files misaligned by three trading days. Retrained on aligned data, it was comparable to equal weight (Sharpe ratio 0.24 against 0.23). Adaptive DDPG's reported level was also reached by untrained networks under the sales rule hard-coded in its test environment. The ensemble strategy was matched by equal weight under the same turbulence rule (1.19 against at most 1.18).
- **Not established.** The Relation-Aware Transformer can use leverage and short positions that its 1/N cannot, and the source of its advantage was not identified. Practical DRL's small advantage could not be attributed to training and was indeterminate once costs were charged. HARLF's meta-agent is trained on data that include the test period.

In none of the twelve was an advantage shown to be due to training. An open question does not mean that an advantage is spurious. Figure 7.1 summarises the twelve papers in three steps.

![Figure 7.1](../figures/fig_three_levels.png)

**Figure 7.1.** The twelve judged papers in three steps. Step 1 is the pre-specified verdict (Table 4.3). Step 2 compares our runs of the released code with 1/N on the same assets in the paper's test period, at each code's own cost (Table 5.4). The common protocol was not used for this count. Step 3 gives the question left open (Tables 5.4 and 6.1). The grouping in steps 2 and 3 was made after all results were known, and step 3 is exploratory.

Second, a reproduced number was not sufficient evidence. Two of the twelve papers were reproduced, six partially reproduced and four not reproduced (Table 4.3), and both reproductions are among the cases whose advantage came from another source. FinRL reproduced its advantage over the Dow Jones Industrial Average, yet none of its four algorithms retained an advantage over equal weight under a common protocol. Two of three official environments did not charge their configured cost. None of this was visible in the reported return or Sharpe ratio.

Third, simple checks that run the released code, without training a model again, revealed most of these problems. Comparisons with equal weight under the same conditions, an untrained policy with the same seed, injected trades and a date check of the inputs found most of them. The rest were found by reading the code. These checks form the checklist of Section 7.2.

**Scope.** These conclusions concern the twelve code bases we ran. For most papers the questions could not be asked at all, because 41 of the 73 papers exited at the code-availability stage, and in a further sample from a recorded search only 7 of 169 records linked author code. They show that these failures occur in released code. They cannot tell how common the failures are, and they do not show that any paper's numbers are wrong or that RL cannot outperform equal weight.

## 7.2 A minimum checklist

The failures found here show what a reader needs in order to judge an RL portfolio result. We propose a checklist in four steps, in the order in which a claim is built: can the result be regenerated, is the evaluation valid, is the method better than 1/N, and is the advantage due to training (Table 7.1). A claim at one step presupposes the steps before it.

**Table 7.1.** Proposed minimum checklist.

| | Item | Case in this study |
|---|---|---|
| **A** | **Can the result be regenerated?** | |
| A1 | Link from the paper to the code, and the version used | 41 of 73 papers exited at the code-availability stage; the MARS verdict differs between code versions |
| A2 | Assets and dates actually used by the released scripts, with the data or a script that rebuilds them | The released Markowitz Meets Bellman script uses five stocks, the paper describes thirty |
| A3 | Number of runs and configurations tried, and the rule that selects the reported configuration, seed or epoch | The AlphaMix+ verdict changes with the epoch; our chosen seed was second-best of sixteen |
| A4 | All final hyperparameters and seeds, and a command that regenerates the reported table | WaveCorr's released hyperparameters differ from the paper's; the ensemble strategy's thresholds are hard-coded |
| **B** | **Is the evaluation valid?** | |
| B1 | An executed check that all inputs are joined by date and contain nothing from after the decision | WaveCorr: Sharpe ratio 1.39–1.95 with the original inputs, 0.12–0.23 with two files aligned by date; reading the code did not find this |
| B2 | Injected trades, with the charged cost compared with a hand calculation | Two of three official environments charged none of the configured cost |
| B3 | The initial holding, and any rule in the environment that overrides the policy, stated | Adaptive DDPG's test environment replaces all actions with sales in two hard-coded windows not mentioned in the paper |
| **C** | **Is it better than 1/N?** | |
| C1 | Daily-rebalanced 1/N on the same assets and dates at the same cost | FinRL exceeded the index it reported, but for none of its four algorithms were most of our runs ahead of this 1/N (1 to 3 of 5); no seed of Markowitz Meets Bellman exceeded 1/N of its five stocks; long-only 1/N of Margin Trader's stocks (0.92) exceeded the method (0.26) |
| C2 | Several seeds and non-overlapping test windows, all reported, with intervals | WaveCorr on aligned data exceeded 1/N in log growth in one of three windows |
| C3 | If decisions depend on previous holdings, a second initial holding | Our system: +8.73% fully invested at the start, +2.86% after a warm-up |
| **D** | **Is the advantage due to training?** | |
| D1 | An untrained policy with the same seeds in the same environment | Adaptive DDPG: mean Sharpe ratio 1.50 untrained, 1.49 trained, both with the sales rule |
| D2 | The environment's fixed rules applied to 1/N | Ensemble strategy: 1/N with the turbulence rule 1.19; best RL run 1.18 |
| D3 | The policy's mean weights held fixed as a constant portfolio | FinRL DDPG and TD3 set the same target weights on every day after the first; WaveCorr's mean weights reproduced only 13–14% of its advantage, which led to the search that found its misaligned inputs |

**Status of the proposal.** It is not a validated standard. The items were derived after the results were known, from the same cases that illustrate them, and have not been tested on an independent sample. Passing every item does not establish skill, but failing one limits the claim that can be made. REFORMS (Kapoor et al., 2024) covers machine-learning-based science in general, and PRUDEX-Compass (Sun et al., 2023a) evaluates financial RL along several axes, whereas this checklist is specific to RL portfolio methods.

B1 has to be checked by running the code. Our reading of the code (Appendix C.2) did not find the WaveCorr misalignment, because the problem lay in the data the code loads. The items under D can weaken a claim but not prove it, and an untrained policy that outputs uniform weights adds little to C1. C2 has no validated threshold. In a calibration, our rule requiring four of five seeds accepted up to 37% of portfolios without skill, and Appendix A outlines a stricter rule.

**A report card.** We recommend reporting the items side by side, without combining them into one score. "Not tested" is a valid entry and not a failure. Table 7.2 fills in the card for the FinRL agents from results already reported.

**Table 7.2.** Example report card: FinRL agents (28 assets, three one-year windows, five seeds, start from cash, cost 0.1%).

| Field | A2C | PPO | DDPG | TD3 |
|---|---|---|---|---|
| A. Reproduction of the paper's value and claim | Partial | Reproduced | Partial | Reproduced |
| B1. Inputs joined by date (exploratory) | Passed | Passed | Passed | Passed |
| B1. Executed test for future information (paper's test year) | Passed | Passed | Not tested | Not tested |
| B2. Cost charged by the original environment | Failed | Failed | Failed | Failed |
| C1–C2. Difference from 1/N in log growth, pp per year (95% interval) | −10.7 (−11.8, −9.6) | −12.3 (−13.5, −11.1) | +0.06 (−0.9, +1.0) | −0.18 (−1.4, +1.0) |
| C2. Classification under the common protocol | Lost | Lost | Indeterminate | Indeterminate |
| C3. Second initial holding | Not applicable | Not applicable | Not applicable | Not applicable |
| D1. Behaviour against untrained policies (exploratory) | Distinguishable | Not distinguishable by the measure used | Fixed weights arise in training | Fixed weights arise in training |

*Notes.* C1–C2 use the corrected cost model and, for A2C and PPO, the stochastic prediction of the official tutorial. Further notes are given in Appendix C.13. The card is not a ranking.

**Applying the checklist to two further papers.** Applied by reading alone to the first two papers included in Section 4.7 (Gurgul et al., 2026; Pavithra and Vijayashree, 2026a), which were not among the cases it was derived from, every item could be coded in under an hour per paper, and for Gurgul et al. it found that the public code does not charge the cost stated in the paper (B2; Appendix C.13).

## 7.3 An evaluation protocol for comparing methods

Appendix A drafts a protocol that applies one step of the checklist, the comparison with 1/N (step C), to different methods under the same conditions. A method submits its daily weights for every seed and test window, the same for an untrained policy, and the number of configurations tried. Before scoring, the inputs' date alignment, the absence of future information and the scorer's cost are checked (step B). Scoring uses one cost (0.1%), a cash start, at least five one-year test windows and five seeds per window, and compares with daily-rebalanced 1/N. A method is judged better than 1/N only if the 95% interval of its mean advantage lies above zero and it is ahead in at least four of five windows. On simulated markets without skill, this rule accepted 1.8% of portfolios (against up to 37.3% for the rule of Chapter 5) and detected an advantage of 5 percentage points per year 87.6% of the time, though only 19% of the time for methods that hold cash or concentrate in a few assets. It is a draft. What version 1.0 would need is listed in Appendix A.6.

## 7.4 Outlook

A future paper on an RL portfolio method could report the four steps of Table 7.1 beside its return and Sharpe ratio, so that readers can judge a claim from the paper itself instead of reconstructing it afterwards, as this thesis had to do.

# Appendix A. A draft evaluation protocol for RL portfolio methods (v0.1)

The protocol asks one question: **on the same assets, dates and costs, does a method exceed a daily-rebalanced equal-weight portfolio (1/N)?**

## A.1 What is submitted

1. Code and its version, the input data or a script that rebuilds them, all final hyperparameters and seeds, and a command that regenerates the reported table.
2. Daily target weights, including cash, for every seed and test window, with the prices used. For methods that trade shares, the weight is the value of each holding after trading divided by the portfolio value. The conversion is approximate and is reported.
3. The same weights for an untrained policy with the same seeds.
4. The number of configurations tried and the rule that selected the reported configuration, seed and epoch.

If code cannot be released, the weights and prices alone can be scored. Checks that need the code or the input data are then recorded as "not tested".

## A.2 Checks before scoring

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

## A.3 Scoring conditions

- **Timing.** Weights decided with data up to the close of day *t* earn the return from the close of *t* to the close of *t*+1. Execution at the decision close is an idealization.
- **Cost.** 0.1% of turnover, measured from drifted holdings: V(t+1) = V(t) · (1 − c·τ) · (1 + w·r). Here w and r cover risky assets only. Cash is 1 − Σw ≥ 0 and earns zero. The turnover τ is the sum of absolute differences between the new weights and the drifted weights w(1 + r)/(1 + w·r), and includes the first purchase.
- **Start.** Cash, for the method and the comparators. A method whose decisions depend on its holdings is also run from 1/N, with separate weights. The decision uses the cash start. The 1/N start is reported beside it.
- **Windows.** At least five consecutive, non-overlapping test windows of 252 trading days, more if feasible. Their number is fixed before any result is seen. Each model is trained only on data before its test window, which may include earlier test windows. Configurations are selected before the first test window.
- **Seeds.** Five per window, by convention. All runs are reported.
- **Comparators.** Daily-rebalanced 1/N (primary); 1/N bought and held; the untrained policy. The last two are reported and do not enter the decision.

## A.4 Decision rule

For each trading day, take the log return of the portfolio produced by the method under evaluation minus that of 1/N, and average it over the five seeds. These daily differences are added up within blocks of 21 trading days (about one month), so five one-year windows give 60 monthly values, Δ.

- **Better:** the two-sided 95% t-interval of the mean block value lies above zero, and Δ averaged over seeds is positive in at least two thirds of the windows (four of five).
- **Not shown:** otherwise. This is not evidence that no advantage exists. If the mirror-image condition holds, the result is described as below 1/N. This side was not calibrated and is descriptive only.

The difference in annual log growth, its interval and all window values are reported with the decision. The Sharpe ratio is secondary. Results are not combined into one score, and methods evaluated on different assets or dates are not ranked.

## A.5 How often the rule errs (exploratory)

A decision rule can go wrong in two ways: it can declare a method better than 1/N when the method has no skill, or it can miss a real advantage. We measured both on simulated markets in which, by construction, no allocation has skill. The markets were built from the daily returns of 28 U.S. stocks (2009–2021): the mean return of every stock was made equal, so that no allocation beats another on average, and dates were resampled in blocks of 126 days. Portfolios without skill held random weights, fixed or redrawn every 21 days. To measure detection, a constant advantage of 5 (or 2.36) percentage points per year was added to such a portfolio. The targets, fixed before the calculation, were to accept at most 5% of portfolios without skill and to detect at least 80% of advantages of 5 percentage points per year, in the least favourable class of portfolios.

**Table A.1.** Acceptance of portfolios without skill, and detection of a true advantage (five seeds; least favourable of the classes tested).

| Rule | Windows | Accepted without skill | Detected, 5 pp/yr | Detected, 2.36 pp/yr |
|---|---|---|---|---|
| Four of five seeds, in the last window and in two thirds of windows (rule used in Chapter 5) | 3 | 37.3% | 92.5% | 58.9% |
| Interval and window condition | 3 | 1.9% | 70.5% | 22.7% |
| **Interval and window condition** | **5** | **1.8%** | **87.6%** | **33.7%** |
| Interval and window condition | 8 | 1.6% | 96.1% | 46.5% |

The rule used in Chapter 5 (four of five seeds) accepted up to 37.3% of portfolios without skill, far above 5%. This happens when all seeds hold the same portfolio; with a different portfolio for each seed it was 6–7%. The rule of Section A.4 with five windows accepted 1.8% and detected 87.6% of 5-point advantages, and five was the smallest number of windows tested (1, 3, 5, 8 and 12) that met both targets. On the actual price path, whose mean returns were not equalized, its acceptance was 3.0%.

**Limits.** The simulation used one set of stocks, chosen with later information, one cost level and fully invested portfolios, and the added advantage was the same every day, which is easier to detect than most real advantages. For portfolios that hold cash or concentrate in a few stocks, acceptance stayed low (at most 2.1%), but a 5-point advantage was detected only 19% of the time with five windows. About 15 points per year was needed for 80% detection, so for such methods a result of "not shown" says little about smaller advantages.

## A.6 What is needed for version 1.0

1. A fixed public dataset whose asset list is determined at the start of each window, with redistributable prices.
2. Recalibration on that dataset, including methods that hold cash.
3. A public implementation of the scoring and the checks, tested by people other than those who wrote it.
4. Reference results for several methods under identical conditions.
5. A final test on data that arrive after the rules are frozen.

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

# Appendix C. Details of the reproduction study

Further details of the reproduction study. Section C.6 gives the eligibility and exclusions for the extension of the common protocol reported in Chapter 5.

## C.1 Check of the code-availability judgments

**Procedure.** Under a pre-registered procedure, we reexamined every paper that our first F1 judgment had not passed (44, excluding two whose full text could not be obtained) and a random sample of 10 papers that had passed. For each paper we searched the full text, the venue's supplementary material, the GitHub accounts and home pages of the first and corresponding authors, and the Hugging Face paper page. Authors were not asked for code.

**Results.** Among the 44 papers that the first F1 judgment had not passed, the second search located official code for 4 (9.1%; 95% Wilson interval 4–21%). If only first- or corresponding-author accounts are accepted, the count is 2 of 44. In all four cases the paper itself contained no link, and the repository could be identified only through an author's personal GitHub account. None of the 10 sampled papers that the first judgment had passed changed its judgment (0/10; 95% interval 0–28%).

**Search of author accounts.** Because every missed repository sat on an author's personal account, we also searched the GitHub accounts of the first and last authors of the remaining papers. The search was exploratory and its procedure was fixed before it was run. It covered 30 of the 40 remaining papers (for the others the authors could not be identified or the account search returned nothing) and located one more official repository, which, like the other four, was not linked from its paper (5 of 44 in total; 95% interval 5–24%). Applied to papers whose author repositories were already known, the same search found 2 of 5, so its sensitivity is low and the absence of a candidate is weak evidence that no code exists. The figures above are lower bounds on official code that our F1 stage missed.

**Consequence for Table 4.2.** The five papers whose code was located were taken through the later stages: one exited at F3 (the evaluation period is not reported), one at F4 (the dataset link given in the paper is not public and the news source is unspecified), one at F5 (the legacy exchange API used by the code no longer serves data), one (FRONTIER) at F6, and one, Markowitz Meets Bellman, was run to a verdict (partially reproduced; Table 4.3, note e).

## C.2 Leakage paths found in the public code (pre-registered, descriptive)

We read the public code of nine of the twelve judged papers (all except Practical DRL, Adaptive DDPG and HARLF) and of FRONTIER against eight pre-specified leakage items: normalization statistics computed over a span that includes test data, features computed with data after the decision time, overlap of training, validation and test periods, model or epoch selection on test-period performance, logging of test metrics during training, a universe chosen with information from after the test start, misaligned targets, and any other look-ahead. Each code was recorded as yes, no, not applicable or undetermined, with file and line evidence. How much these paths change performance was not measured. Table C.1 lists the paths found.

**Table C.1.** Leakage paths found by reading the public code.

| Path | Code base | Note |
|---|---|---|
| Checkpoint selected on test-period portfolio value | Relation-Aware Transformer | |
| Training on the paper's validation years, with test performance logged at every epoch | WaveCorr | |
| Volatility and volume estimates that include the same day's open-to-close range, in the state used to choose that day's weights | FRONTIER | |
| Model configuration selected on test-period performance | AlphaMix+ | In an author notebook for a market we did not evaluate (SZ50). No rule for choosing the epoch is given for the DJ30 data we evaluated |
| Missing values filled without grouping by asset | AlphaMix+ environment; FinRL preprocessing used by Margin Trader | Confined to the first rows of training |
| Universe fixed with information from after the test start | Most targets | |

Several other paths are not triggered in the configuration we ran.

The reading covered code only and did not verify the temporal alignment of the data that the code loads. It did not detect the join by row position in WaveCorr (Section 5.8). A separate, exploratory check found that the other eleven judged code bases and FRONTIER join assets by date in code. For nine of them the data used in our runs were available, and on every date they contained the same assets in the same order where this applies. For AlphaMix+ only test-period price snapshots were examined, and for Margin Trader and HARLF the run data were not retained.

Fills with later values occurred only in training data in the ensemble strategy (indicator warm-up) and the Relation-Aware Transformer (before late listings), with none in their test periods. For Markowitz Meets Bellman the files were already filled, so the number of filled cells could not be counted. The cross-asset fills in AlphaMix+ and Margin Trader are confined to the first rows of training. In HARLF every missing price, including a holiday in one market, is filled with the next available price, an effect we could not quantify. The table is descriptive and implies no verdict on any paper and no estimate of prevalence.

## C.3 Further details of the FinRL diagnostics (exploratory)

These details supplement Section 5.4.

- **Fixed portfolios (DDPG, TD3).** Which assets received the higher weight depended mainly on the seed and was largely unchanged across training windows and training conditions. Untrained DDPG and TD3 policies initialized with the same seeds had about a quarter of their actions on the boundary, and their target weights changed every day.
- **PPO.** The initial policy of the library is a zero-mean Gaussian with unit standard deviation, clipped to [0, 1]. The statistics of PPO actions were the same in every window. Under deterministic prediction, PPO weights stayed within 0.001 of 1/28 on every day in all 15 runs, and the match with untrained policies held under both stochastic and deterministic prediction.
- **Prediction setting (A2C).** The classification of A2C as lost depends on the prediction setting, but neither setting gives an advantage over equal weight.
- **Index return.** The return of the Dow Jones Industrial Average quoted in Section 5.4 (34.07%) is our computation over the same window.

## C.4 Equal weight for the other judged methods (exploratory)

Under the eligibility rule of Section 5.1.2, the common protocol was first applied only to FinRL (it is extended to two further methods in Section C.6). After its result was known, we compared the stored test outputs of three further judged methods whose papers do not include equal weight with a daily-rebalanced equal-weight portfolio of the same assets over the same dates, charged at the rate the method's environment implements or is configured with, starting from cash. The rule and its wording were fixed before the comparison. The comparison is exploratory and does not enter the verdicts.

- **DeepAries.** Four of ten seeds exceeded equal weight in compound annual growth. The seed selected by the paper's rule was 0.13 percentage points below it. The outcome was mixed.
- **MARS.** With the code released at publication, two of ten seeds exceeded equal weight in Sharpe ratio and three of ten in cumulative return. Most did not exceed it. With the code as later updated by the authors, seven and eight of ten did.
- **Ensemble strategy.** All five runs exceeded equal weight in Sharpe ratio (mean 1.01 against 0.44; Section 5.7). Before 2020, equal weight had a Sharpe ratio of 1.02 against a mean of about 1.07 for the runs, so the difference came from the first months of 2020. With the turbulence rule disabled, the strategy's Sharpe ratio was below that of equal weight.

These comparisons involve five or ten runs and a single test period each. For the ensemble strategy, paired circular block bootstrap intervals (20-day blocks) for the difference in Sharpe ratio between each run and equal weight with the turbulence rule all contained zero (point estimates −0.01 to −0.34), so over this period the learned policy was not distinguishable from the rule alone. The period and the thresholds were not held out. Checks after the period of the paper's data, and with other definitions of the turbulence index, are reported in Appendix C.8.

## C.5 Untrained policies for three further code bases (pre-registered)

For three code bases to which no untrained-policy comparison had been applied, we pre-specified a diagnostic in which each policy is evaluated at initialization, with no parameter updates, on the same data and test path as the trained runs, and the share of the trained advantage over equal weight that it attains is computed. Each target first had to show such an advantage in a majority of its trained runs, and all three did (against UCRP for the Relation-Aware Transformer, daily-rebalanced equal weight for Practical DRL and the code's equal weight for WaveCorr).

For the Relation-Aware Transformer and WaveCorr, the untrained policies attained almost none of the advantage (median share 0.01 and −0.01), so under the pre-specified rule the advantage came from the trained policies. Their daily returns, however, had a correlation of 1.00 with those of equal weight. Both models output softmax weights that are uniform at initialization, so for these two code bases the diagnostic adds little to the comparison with equal weight and shows only that the advantage appeared after training. It does not show that what was learned would hold out of sample, because the Relation-Aware Transformer selects checkpoints on test-period value and WaveCorr's inputs are misaligned (Section 5.8). The conclusion for the Relation-Aware Transformer does not change if the checkpoint selection is removed (exploratory check). For Practical DRL, the advantage over equal weight was small (about 0.02 in annual log growth), and the untrained share varied widely across seeds (−1.6 to 1.3; median 0.35, classified as partial), so the contribution of training could not be resolved. In the two code bases outside the FinRL group where it could be resolved, the advantage appeared only after training, but this diagnostic does not identify its source.

## C.6 The common protocol for two further methods

The common protocol had been applied only to FinRL. As for FinRL, only methods whose reported figures were reproduced or partially reproduced were eligible. Under this rule, the four papers that were not reproduced were not considered. Of the seven eligible papers other than FinRL, we extended the protocol, under classification rules fixed in advance and identical to those for FinRL, to two: Practical DRL and WaveCorr (the latter on date-aligned data, Section 5.8). The other five were excluded before any run of the extension, for the following reasons. The Relation-Aware Transformer would have required about 4.5 GPU hours per run for 15 runs, which did not fit the time available. The ensemble strategy retrains every quarter, which makes the computation large, and its turbulence thresholds are hard-coded for the trading periods of the original study. In Adaptive DDPG, the forced-sale windows are hard-coded as row positions of the original test period, so the method cannot be moved to other windows. For HARLF, the data needed for the runs were not available, and its meta-agent is trained on data that include the test period. Markowitz Meets Bellman was not extended for lack of time.

**Practical DRL.** A proportional transaction cost of 0.1% was added to the original environment, which models no costs. Both the policy and the benchmark start from cash, and the benchmark is a daily-rebalanced equal-weight portfolio of the same 28 stocks under the same cost. Three test windows of 686 trading days were used: the original test period and the two preceding periods, each preceded by 1,762 training days, with five seeds per window. Under the primary condition (trained and evaluated with costs), no window met the 4-of-5 seed criterion in either direction, so the method is classified as indeterminate, and the median difference in annualized log growth was below 2 percentage points in every window (+0.7, +0.4 and −1.3). When trained without costs, as in the original code, and evaluated with costs, the policy exceeded the benchmark in all five seeds in the original test period but not in the earlier periods (indeterminate in the window immediately before it, and below the benchmark in all five seeds in the earliest window). This secondary condition is also classified as indeterminate. An indeterminate classification is not evidence of no advantage, and the 4-of-5 criterion is loose with five seeds (Appendix A). With three windows, untuned hyperparameters, a short training budget and a cost model absent from the original environment, these results cannot establish whether the advantage in the original period generalizes.

**WaveCorr.** The code's own proportional cost formula (fee 0.05%) was kept, and the benchmark is the code's equal-weight portfolio under the same formula. The code has no cash asset, so both the policy and the benchmark start fully invested in equal weight. The original test period (January 2014 to October 2019) used the five runs retrained on date-aligned data in Section 5.8. The two earlier windows cover approximately 2010–2011 and 2012–2013, each of 504 trading days and trained on all preceding data, with five seeds per window and the released hyperparameters. In the original test period, annual log growth exceeded that of equal weight in four of five seeds (median +2.4 percentage points), which meets the pre-specified criterion for an advantage. In risk-adjusted terms the policy was comparable to equal weight (Sharpe ratios 0.12–0.32 against 0.23) and well below the reported level. In the two earlier windows the policy trailed equal weight in four and five of five seeds respectively (medians −8.8 and −6.8 percentage points per year). Under the pre-specified rule, WaveCorr is therefore classified as having lost its advantage. This classification follows from the two earlier windows and does not mean that the original period showed no advantage in log growth. The earlier windows also have shorter training sets with an unchanged number of gradient updates, and the hyperparameters were not retuned, so these results cannot separate dependence on the test period from reduced training data, overfitting, or settings fitted to the original period. With three windows, two of them two years long, and five seeds that share data and initial state, the 4-of-5 criterion is a loose one (Appendix A).

## C.7 Contact with authors

We contacted the authors of DeepAries and PRUDEX-Compass (AlphaMix+) by e-mail in early November 2026 with questions about settings not stated in the papers. No reply had been received at the time of writing (December 2026). The verdicts therefore do not incorporate author input.

## C.8 Sensitivity of the ensemble strategy to its turbulence threshold (exploratory)

The ensemble strategy moves to cash when a market turbulence index exceeds a threshold. In the released code the threshold is 140, described as based on the in-sample data, and is overwritten to 100 and then 90 in later trading periods. We compared, with five runs per condition, the released code (P) against three counterfactuals: the initial value of 140 throughout (C, pre-specified as the primary contrast), the quantile-based rule that the authors later added to the same repository (T), and no turbulence rule (O). The metric is the ensemble Sharpe ratio on the test period used for our reproduction verdict. Contrasts are mean differences with Welch 95% intervals.

**Table C.2.** Ensemble Sharpe ratio under alternative turbulence thresholds (five runs each).

| Condition | Mean Sharpe | Difference from P | 95% interval |
|---|---|---|---|
| P: released code (140 → 100 → 90) | 1.01 | — | — |
| C: 140 throughout (primary) | 0.79 | −0.22 | (−0.44, −0.003) |
| T: quantile rule added later by the authors | 0.79 | −0.22 | (−0.57, +0.14) |
| O: no turbulence rule | 0.27 | −0.74 | (−0.95, −0.52) |

Using 140 throughout lowered the Sharpe ratio by 0.22. The interval barely excludes zero, and the difference is below the minimum detectable effect of the design (about 0.24), so we treat it as weak evidence of sensitivity to the threshold choice. Under the constant threshold, the number of days with zero return fell from 375 to 138 of 1,097, and annualized volatility (+3.6 percentage points) and maximum drawdown were larger in every run, whereas cumulative return did not differ distinguishably. Because the threshold also enters the validation environment used for model selection, these differences cannot be attributed to a single mechanism. The rule added later by the authors did not yield a distinguishable difference, although differences below roughly 0.5 cannot be excluded given its higher run-to-run variance (SD 0.29). In this code, disabling the rule (an ablation that also changes model selection) lowered the Sharpe ratio by 0.74. The test period includes the market fall of March 2020. None of the variants approached the reported Sharpe ratio of 1.30. This experiment does not account for the gap between the reported value and ours. The later rule was published after the end of the test period.

These comparisons do not show whether the thresholds used in the paper were chosen with knowledge of the test period. The code computes the turbulence index from price levels, whereas the paper defines it on returns. We kept the code's definition.

**After the paper's data, and other definitions of the index (exploratory).** In an extension to the period after the paper's data (29 of the 30 original constituents, because one has since been delisted; trading from 6 October 2020 to 10 October 2025; five runs), no run exceeded the Sharpe ratio of equal weight under the same cost (mean −0.02 against 0.85), nor that of equal weight with the same turbulence rule (0.36). The code's turbulence index is computed from price levels and exceeded the hard-coded thresholds on about half of the trading days of this period, so the result mainly reflects how the rule behaves outside the original test period rather than the learned policy alone. The extension required changing the number of assets in the code and uses a single data source. It is exploratory and does not estimate a decline after publication. With the index computed from returns, as in the paper and in Kritzman and Li (2010), and the threshold fixed beforehand at the 90% quantile of its 2009–2015 values, equal weight with the cash rule had a Sharpe ratio of 0.40 in the original test period, below equal weight (0.44) and well below the same rule with the code's price-level index (1.19), and −0.07 after publication against 0.85. Because both the definition of the index and the way the threshold is set differ from the code, this does not isolate which of the two produced the rule's advantage. It indicates that the advantage depends on these choices. Keeping the code's price-level index but fixing the threshold beforehand in the same way gave 0.62 in the original test period (0.88 with the 95% quantile), between equal weight and the code's rule, and values well below equal weight after publication, when the growing price-level index kept the portfolio in cash on most days. The rule's advantage in the original period therefore depended on both the price-level index and the code's hard-coded thresholds (exploratory; the two are not separated), in proportions that the choice of quantile changes.

## C.9 Further limitations

**Selection.** Papers over the compute budget were not run, so the judged papers favour code that is light to run. Seven of the twelve judged papers are linked to the FinRL library or its developers: four through FinRL code (FinRL, AlphaMix+, Markowitz Meets Bellman and Margin Trader) and three through the hosting of the repository or the research group (the ensemble strategy, Practical DRL and Adaptive DDPG). The further sample of Section 4.7 was screened after the main verdicts were known. "No official code found" is an upper bound. Authors were not asked for code (Section C.1). Execution outcomes depend on our hardware, software and time budget.

**Data and universes.** Several targets use asset lists chosen with information from after the start of their data, and two (FinRL and AlphaMix+) were run with 28 of their stocks because others had no data or could not be downloaded. Because our primary baselines use the same assets, relative comparisons are not affected, but absolute performance may be overstated for policy and baseline alike. The AlphaMix+ run on the 29-stock files distributed by the authors does not isolate the effect of the missing stock, because those files also differ in adjusted prices. The released WaveCorr code reads the first 50 files in directory order, which need not match the paper's selection.

**Seeds and power.** The rule requiring four of five seeds is a consistency criterion, not a significance test (a one-sided sign test of four of five positive seeds has p ≈ 0.19). The minimum detectable effects for FinRL were 0.07–0.19 in Sharpe ratio and 1.1–1.7 percentage points per year in log growth. Resampling the runs behind each verdict with replacement left the verdicts of MARS, the ensemble strategy and the Relation-Aware Transformer unchanged in at least 94% of resamples, but the FinRL and the 28-stock AlphaMix+ verdicts in only 68–87%, because their aggregates lie close to the tolerance boundaries.

**Protocol choices.** Retraining with costs used the original hyperparameters without retuning. The equivalence margins were derived from one paper and applied against equal weight. The A2C classification depends on stochastic prediction. Where the released code and the paper differ, we followed the code and report the difference. Components that a paper proposes but its repository omits, such as knowledge distillation in Markowitz Meets Bellman, were not evaluated.

## C.10 Execution details

**Hardware and software.** Runs were carried out on laptop CPUs (macOS, and Linux under WSL), a consumer GPU (GTX 1650) and a cloud GPU (Colab T4), depending on the target, with library versions following each repository where it pins them. Results were not bitwise identical across devices. In one DeepAries comparison, the same seed differed by 3.4 percentage points between devices. The data as first downloaded were frozen. Permitted code changes were limited to compatibility fixes that restore removed library functions with the same behaviour, setting the periods, logging and, in the common protocol only, the cost calculation. Every change is listed in the supplementary material.

**Combining seeds.** The combination of seeds follows the paper where stated and was otherwise set before the runs: the seed with the lowest validation loss among ten for DeepAries (the paper's rule), the mean of five seeds per test year for AlphaMix+, the median of five seeds per algorithm for FinRL, and the median of ten seeds for MARS. For FinRL, each algorithm received its own verdict, and the paper counted as reproduced if at least three of four were.

**Definition of a reproduction.** There is no definition of a reproduced result shared across the field, and large replication projects define their own (Open Science Collaboration, 2015; Raff, 2019). Because the main criterion's band depends on the distance to the comparator, its width ranges from 4% of the reported value (FinRL DDPG) to 44% (Relation-Aware Transformer). Rescoring the existing runs under every combination of value criterion, comparator and rule on the number of runs gave the same verdict for five papers under every combination, whereas the verdicts for FinRL and AlphaMix+ varied with the combination. The 29-stock AlphaMix+ files also differ from our download in adjusted closing prices, and the runs used different environments, so the difference from the 28-stock verdict is not attributed to the one missing stock. For Markowitz Meets Bellman, an additional run with all 29 stocks in the data file distributed by the authors gave a Sharpe ratio of 1.31, and no seed exceeded equal weight. For Adaptive DDPG, the paper's main claim, an advantage over standard DDPG, was not tested.

## C.11 The further sample of Section 4.7

**Departures from the registered procedure.** Author web pages, one of the routes registered for S2, were not searched. Whether the repository builds on the FinRL library was an exclusion criterion in the first screening round, added after problems had been found in code built on FinRL, and became a recorded variable before the second round (no record had been excluded by it). Only papers with free full texts were considered, and the sample comes from a single title search.

**Execution rules.** The values to compare were fixed before running. The check benchmark matches if within 0.02 of the reported value. Only changes needed to run the code (paths, data download, device, library versions) were allowed. Each paper had a budget of 48 hours of compute and 20 GB of disk. Papers were started in their random order.

**Table C.3.** Status of the included papers of Section 4.7.

| Paper | Status | Note | Compute |
|---|---|---|---|
| Gurgul et al. (2026), quantum RL | Not reproduced | Sharpe −0.41 and −0.27 against 0.73 and 0.65 reported; equal-weight check matches | About 9 h (one seed, sum over models, CPU) |
| Pavithra and Vijayashree (2026a), event-driven graph RL | No verdict (not executable) | The training script stops before training with an error that every library version tried reproduces; passing it requires a code change outside the permitted list | About 1.5 h of data preparation; stopped before training |
| Espiga-Fernández et al. (2025), gymfolio (environment software) | No verdict (no reported value) | The paper reports no out-of-sample value of its own | Not run |
| Chuang et al. (2026), VisionTrader | No verdict (over budget on our hardware) | Memory exceeded on the available hardware; a rough scaling put one run far beyond the budget | Minutes (timing run stopped by memory) |
| Pavithra and Vijayashree (2026b), memory-augmented SAC | Not reproduced | Mean Sharpe over three seeds 0.28 (0.64, 0.01 and 0.18) against 0.86 reported; the equal-weight check does not match (1.63 against 1.54), and the reported baseline rows and the stated test period differ from those in the public code | About 6 h (three seeds, GPU) |
| Marzban et al. (2023), WaveCorr journal version | No verdict (over budget) | Estimated about 180 hours by the pre-specified formula (about 70–90 hours from epoch times alone); same method as WaveCorr above, not an independent case | 36 s (timing run) |
| Qiu et al. (2021), quantum finance system | Not reproduced | Sharpe 3.92 against 1.61 reported under the pre-specified definition of the current public code; rescaled after the verdict to the annualisation used at publication, 1.35, just outside the tolerance, and the best-stock check then matches exactly | About 45 min (CPU) |

Compute times are wall-clock times on shared hardware and partly overlap between papers.

**The first executed paper.** Gurgul et al. (2026) compare agents based on variational quantum circuits with classical agents over seven expanding-window folds. We executed the public code with its seed, the statevector simulator and data from the same source. The quantum agents' seven-fold mean Sharpe ratios were −0.41 and −0.27, against 0.73 and 0.65 reported, and neither exceeded our mean–variance benchmark. The equal-weight check matched (0.457 against 0.438) but the mean–variance check did not (0.558 against 0.592). The paper states a cost of 0.15% per trade, which the public code does not charge. Over further seeds run after the verdict, the quantum agents' mean Sharpe ratios ranged from −0.41 to 0.75, so a single run, ours or that of the authors, is weak evidence. The paper also reports running the trained circuits on quantum hardware without stating whether its Sharpe ratios come from hardware or simulation.

## C.12 Further details of Chapter 5

**Training-signal check.** For methods trained directly on a portfolio loss, we computed the relative difference between the parameter gradients at a cost of 0.01 and at zero (above 10⁻³: responds; at most 10⁻⁴: does not; otherwise inconclusive). For methods trained by RL on an environment reward, we compared the rewards received along the same sequence of trades. The thresholds were set after checking control implementations with and without a cost signal, before any target was run. The nine implementations whose training signal responded to the cost were the Relation-Aware Transformer, the ensemble strategy, WaveCorr, TradeMaster (Sun et al., 2023b), the PGPortfolio code of Jiang et al. (2017) as forked by Li (2024), DeepAries, MARS, Margin Trader and Markowitz Meets Bellman. In the EIIE loss of FinRL's portfolio-optimization environment, a reference case, the cost enters as a constant inside a logarithm and so has zero gradient. The DeepAries deviation of Table 5.1 neither systematically under- nor over-charges.

**Effect sizes.** Sharpe ratios use daily net returns and a zero risk-free rate. The 95% intervals come from a studentized circular block bootstrap in the manner of Ledoit and Wolf (2008) (blocks of 20 days, with 5 and 10 as sensitivity; 4,999 replications), with Holm's (1979) correction across the four algorithms. They are conditional on the five seeds and three windows. The margin δ_G = ln(1.3601/1.3284). *Equivalent* means that two one-sided tests place the interval within (−δ, δ). The size of the tests was checked beforehand on synthetic data and on observed returns transformed to satisfy the null hypothesis. A2C and PPO were inferior with Holm-adjusted p ≤ 0.001. For DDPG the Sharpe category is sensitive to block length. DeepAries runs, which were not judged under the protocol, correlated at 0.976–0.985 with an equal-weight portfolio of the assets they could hold, with a Sharpe difference of −0.04 (−0.13, +0.06). In the common protocol, the baseline grew at 30.99, 16.33 and 3.31% per year (log) in W0, W1 and W2.

**Markowitz Meets Bellman.** Untrained policies with the same architecture were already saturated at ±1 but traded on 43–382 days. What training produced was the fixed sign per asset.

**WaveCorr.** Retuning the hyperparameters on aligned data, which we did not attempt, might recover part of the gap. The result concerns the public code and data as we ran them. The pre-registered untrained-policy diagnostic for WaveCorr and the Relation-Aware Transformer is reported in Section C.5.

## C.13 Further details of the checklist

**Report card (Table 7.2).** The C1–C2 rows use the reference cost model, because the original environment did not charge the configured cost. The executed test for future information covers inference only, on ten dates of the paper's test year. Leakage during training and precomputed indicators were not tested. Its sensitivity for A2C is low. An injected one-day look-ahead changed the decision on only 12 of 50 model–date pairs (45 of 50 for PPO), so a pass for A2C cannot be told apart from insensitivity to the inputs. With deterministic prediction, A2C is indeterminate and PPO lost, both with differences below 2 percentage points per year. D1 compares behaviour instead of returns and uses policies trained with the original code and, for A2C and PPO, deterministic prediction, whereas C1–C2 use policies retrained with costs. C3 does not apply because these policies do not observe their holdings.

**Released code and item A.** Released code is not sufficient for A. Where code cannot be released, daily weights and the prices used allow returns and costs to be recomputed, but not training or the absence of future information. Links also change. Near the end of the study, 29 of 32 official repositories still resolved, and of the 21 for which we had recorded the commit we ran, the files we ran had since changed in five.

**Application to two further papers.** Items were coded from the paper and repository only, without running code. None was coded as undeterminable, and two items were not applicable to one paper. Both papers met A2 and, for the parts of the code read, B1. Both partly met A1, C1 and C2. Neither met D1 or D3. A B1 code assigned by reading alone is weak evidence, since in this study a date misalignment was found only by execution (WaveCorr). The details of the B2 finding for Gurgul et al. are given in Section C.11. Two papers show only that the items can be coded. Whether the items are valid remains untested.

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
- Coriat & Benhamou 2025. HARLF: Hierarchical reinforcement learning and lightweight LLM-driven sentiment integration for financial portfolio optimization. arXiv 2507.18560
- Cover 1991. Universal portfolios. Mathematical Finance 1(1):1–29. 10.1111/j.1467-9965.1991.tb00002.x
- DeMiguel, Garlappi, Uppal 2009. Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy? RFS 22(5):1915–1953. 10.1093/rfs/hhm075
- Espiga-Fernández et al. 2025. Espiga-Fernández, García-Sánchez, Ordieres Meré. gymfolio: A reinforcement learning environment for portfolio optimization in Python. SoftwareX, 102106. 10.1016/j.softx.2025.102106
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
- Jensen, Kelly, Pedersen 2023. Is there a replication crisis in finance? JF 78(5):2465–2518. 10.1111/jofi.13249
- Jeon 2024. Jeon, Park, Park, Kang. FreQuant: A reinforcement-learning based adaptive portfolio optimization with multi-frequency decomposition. KDD 2024, 1211–1221. 10.1145/3637528.3671668
- Jiang 2017. Jiang, Xu, Liang. A deep reinforcement learning framework for the financial portfolio management problem. arXiv 1706.10059
- Kapoor and Narayanan 2023. Kapoor, Narayanan. Leakage and the reproducibility crisis in machine-learning-based science. Patterns 4(9):100804. 10.1016/j.patter.2023.100804
- Kapoor et al. 2024. Kapoor, Cantrell, Peng, Pham, Bail, Gundersen, Hofman, Hullman, Lones, Malik, Nanayakkara, Poldrack, Raji, Roberts, Salganik, Serra-Garcia, Stewart, Vandewiele, Narayanan. REFORMS: Consensus-based recommendations for machine-learning-based science. Science Advances 10(18):eadk3452. 10.1126/sciadv.adk3452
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
- Liu et al. 2022. FinRL-Meta: Market environments and benchmarks for data-driven financial reinforcement learning. NeurIPS 2022 D&B. arXiv 2211.03107
- Lo 2008. Where do alphas come from? A measure of the value of active investment management. Journal of Investment Management 6(3):1–29
- Marzban 2021. Marzban, Delage, Li et al. WaveCorr: Correlation-savvy deep reinforcement learning for portfolio management. arXiv 2109.07005
- Marzban et al. 2023. Marzban, Delage, Li, Desgagne-Bouchard, Dussault. WaveCorr: Deep reinforcement learning with permutation invariant convolutional policy networks for portfolio management. Operations Research Letters 51(6):680–686. 10.1016/j.orl.2023.10.011
- Moody & Saffell 1999. Moody, Saffell. Reinforcement learning for trading. Advances in Neural Information Processing Systems 11 (NIPS 1998), 917–923
- Moody & Saffell 2001. Moody, Saffell. Learning to trade via direct reinforcement. IEEE Transactions on Neural Networks 12(4):875–889. 10.1109/72.935097
- Neuneier 1996. Neuneier. Optimal asset allocation using adaptive dynamic programming. Advances in Neural Information Processing Systems 8 (NIPS 1995), 952–958
- Open Science Collaboration 2015. Open Science Collaboration. Estimating the reproducibility of psychological science. Science 349(6251):aac4716, 2015. 10.1126/science.aac4716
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
- Sun 2023a. Sun, Qin, Wang, An. PRUDEX-Compass: Towards systematic evaluation of reinforcement learning in financial markets. TMLR 2023. ArXiv 2302.00586
- Sun 2023b. Sun, Qin, Zhang, Xia, Zong, Ying, Xie, Zhao, Wang, An. TradeMaster: A holistic quantitative trading platform empowered by reinforcement learning. NeurIPS 2023 (Datasets and Benchmarks Track)
- Velay et al. 2023. Benchmarking robustness of deep reinforcement learning approaches to online portfolio management. INISTA 2023, 1–6. 10.1109/INISTA59065.2023.10310402; arXiv 2306.10950
- Welch 1947. The generalization of 'Student's' problem when several different population variances are involved. Biometrika 34(1–2):28–35. 10.1093/biomet/34.1-2.28
- Wilson 1927. Probable inference, the law of succession, and statistical inference. JASA 22(158):209–212. 10.1080/01621459.1927.10502953
- Wu 2020. Zonghan Wu, Pan, Long, Jiang, Chang, Zhang. Connecting the dots: Multivariate time series forecasting with graph neural networks. KDD 2020, 753–763. 10.1145/3394486.3403118
- Xiong et al. 2018. Xiong, Liu, Zhong, Yang, Walid. Practical deep reinforcement learning approach for stock trading. NeurIPS 2018 workshop. arXiv 1811.07522
- Xu 2020. Xu, Zhang, Ye, Zhao, Tan. Relation-Aware Transformer for Portfolio Policy Learning. IJCAI 2020, 4647–4653. 10.24963/ijcai.2020/641
- Yang 2020. Yang, Liu, Zhong, Walid. Deep reinforcement learning for automated stock trading: An ensemble strategy. ICAIF 2020, 1–8. 10.1145/3383455.3422540; SSRN 10.2139/ssrn.3690996
- Zhang 2020. Zhang, Zhao, Li, Wu et al. Cost-sensitive portfolio selection via deep reinforcement learning. IEEE TKDE. 10.1109/TKDE.2020.2979700
- Zhang 2024. Reinforcement learning with maskable stock representation for portfolio management in customizable stock pools. WWW 2024. arXiv 2311.10801
