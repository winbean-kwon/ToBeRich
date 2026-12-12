# Chapter 1. Introduction

## 1.1 Motivation

Deep reinforcement learning (RL) is widely used for portfolio allocation. A typical paper trains a policy that maps recent market data to portfolio weights, evaluates it on a held-out period, and reports that it outperforms a market index and a set of baselines (e.g., Jiang et al., 2017; Liu et al., 2021; Sun et al., 2023a; Kim et al., 2025; Chen et al., 2026). How far such reports can be trusted is hard to judge from the papers alone, for three reasons.

- A result may come from a single training run on a single test period, without the seed or the final settings that produced it. Because RL results vary considerably with the seed and with implementation details (Henderson et al., 2018), one run does not show how well the method typically performs.
- Transaction costs are described in the text, but whether the code charges them is not shown.
- The comparison set often omits the equal-weight (1/N) portfolio, which is hard to beat out of sample (DeMiguel et al., 2009).

The author met these problems first as a developer. An RL allocation system built for this thesis on 44 cryptocurrency pairs earned a test Sharpe ratio of 2.60 against 0.26 for equal weight, yet the chosen seed was the second-best of sixteen, equal weight held with the policy's exposure reproduced most of the result, and in a period not used in development the policy fell behind equal weight with the same exposure (Chapter 3). None of this was visible in the headline comparison, which raised the question of how published methods would fare under the same checks.

Surveys have found source code for few papers on RL for trading (Felizardo et al., 2022; and, for machine-learning stock prediction more broadly, Srikantha et al., 2026), and benchmarks have re-run generic RL agents under common conditions (Velay et al., 2023; Kruthof and Müller, 2025). We did not find a study that re-runs the official code of RL portfolio papers under criteria fixed in advance and asks both whether the reported values are obtained and whether any advantage remains once transaction costs and equal weight are included. This thesis addresses that question.

## 1.2 Research questions

For papers that propose an RL method for multi-asset portfolio allocation, we examine a reported advantage in three steps: whether the authors' code regenerates it, whether it exceeds equal weight under the same conditions, and whether it is actually due to training. The research questions are:

- **RQ1 (availability).** For how many papers can a reproduction from the authors' code be attempted at all, and at which stage do the others drop out?
- **RQ2 (reproduction).** When the authors' code is run under its own procedure, does it yield the reported values and support the paper's comparative claim?
- **RQ3 (robustness).** For methods reproduced at least in part, does the advantage remain under a common protocol with correctly charged transaction costs, several test windows and seeds, and an equal-weight baseline?

The third step, whether an advantage is due to training, is addressed with diagnostics designed after the results were known, and is therefore exploratory. We ask, for example, whether a policy's weights change over time, and whether an untrained network with the same seed does as well.

The answers to RQ2 and RQ3 are case-level: they can show that particular failure modes occur in released code and that the reported summary metrics do not reveal them, but not how common such failures are. The proportions for RQ1 likewise describe our samples, not the literature.

Answering these questions in order yields the main practical result of the thesis. Before a method can be compared with 1/N, the evaluation itself has to be valid: costs must be charged as configured, the inputs must contain nothing from after each decision, and any rule in the environment that overrides the policy must be known. Adding this as a separate step gives a minimum checklist in four steps, proposed in Chapter 7: **(A)** can the result be regenerated, **(B)** is the evaluation valid, **(C)** is the method better than 1/N, and **(D)** is the advantage due to training. Chapter 4 concerns step A and Chapter 5 steps B to D; each section of Chapter 5 states the step it bears on.

## 1.3 Approach

**RQ1.** We collected 69 papers (52 from a list compiled earlier for another purpose, 12 from a recorded title search and 5 whose code was known to exist) and followed each through fixed stages, from eligibility and code availability to execution and a reproduction verdict (the reproduction funnel; Section 4.2). Exits at the execution and compute stages are outcomes under our environment and time limits, not reproduction failures.

**RQ2.** We ran the official code of four methods selected in advance for in-depth study (DeepAries, AlphaMix+, the FinRL portfolio agents and MARS) and of the eight papers that reached the last stage of the funnel. What would count as a reproduction was fixed for each paper before its code was run (Section 4.3), and the code was changed only as far as needed to run it.

**RQ3.** We first checked, by injecting trades, whether three official environments charge the cost they are configured with, and whether the training signals of thirteen implementations respond to that cost. The FinRL agents were then retrained under a common protocol and compared with a daily-rebalanced equal-weight portfolio of the same assets; the protocol was later extended to two further reproduced methods. Diagnostics of what the trained policies do were added afterwards and are labelled exploratory.

## 1.4 Summary of findings

**Main finding.** Six of the twelve code bases we ran were not ahead of equal weight on the same assets in at least 80% of our runs. Of the six that were, three advantages came from sources other than training: a data misalignment, a sales rule hard-coded in the test environment, and a rule-based move to cash that equal weight matched; for the other three, the source was not identified. In none was an advantage shown to be due to training. Most of these problems were found by checks that need the released code to be run but not retrained, and these checks form the four-step checklist of Chapter 7.

**Availability.** Of the 52 papers in the earlier list, 31 exited at the code-availability stage, 25 of them because no official code could be found; re-checking found code for a few on authors' personal accounts, so this is an upper bound.

**Reproduction.** Of the twelve papers judged, two were reproduced, six partially reproduced and four not reproduced; none of the four pre-selected methods was fully reproduced. Both full reproductions are among the cases whose advantage came from a source other than training (WaveCorr and Adaptive DDPG). In a separate sample from a recorded search, the three papers that reached a verdict were all not reproduced (Section 4.7).

**Costs.** Two of three official environments did not charge the transaction cost they were configured with. In four of thirteen implementations, the training signal did not respond to the configured cost.

**Robustness.** Under the common protocol, none of the four FinRL algorithms retained an advantage over equal weight; two had become fixed-weight portfolios and PPO behaved like its untrained initialization, which the summary metrics did not show. Practical DRL was indeterminate, and WaveCorr on date-aligned data lost its advantage.

## 1.5 Contributions

1. **Regeneration.** A reproduction funnel that follows RL portfolio papers through fixed stages and separates papers that could not be attempted from those that were attempted and not reproduced; and reproduction verdicts from the authors' own code under criteria fixed before results were seen.
2. **Comparison under the same conditions.** A check of whether official portfolio environments charge their configured transaction costs and whether training signals respond to them, and a re-evaluation of reproduced methods against equal weight under a common protocol.
3. **What the policies do, and a checklist.** Descriptions of how policies obtained from released code degenerate (fixed weights, behaviour indistinguishable from initialization, first-day buy-and-hold; exploratory), and a minimum checklist in four steps derived from these cases (Chapter 7).

The motivating case of Chapter 3 also contributes a pre-registered test of how the evaluation's initial holding affects the measured performance of slowly adjusting policies.

## 1.6 Scope and outline

The verdicts concern the released code run under the stated definitions and do not show that a paper's reported numbers are wrong, and the papers studied are a selected group, so we report no single reproduction rate (Section 6.3). The author's system was developed before pre-registration was adopted; only tests identified as pre-registered are confirmatory.

Chapter 2 reviews related work. Chapter 3 presents the motivating case, Chapter 4 the design of the reproduction study with the funnel and the verdicts, and Chapter 5 the cost checks, the common-protocol re-evaluation and the diagnostics. Chapter 6 discusses the results and their limitations. Chapter 7 states the conclusions and proposes a minimum checklist. Appendix A gives a draft evaluation protocol, Appendix B the development and further checks of the author's system, and Appendix C further details of the reproduction study.
