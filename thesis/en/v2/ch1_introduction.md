# Chapter 1. Introduction

[check: the sample counts in this chapter (69 papers, 52 in the main sample, twelve verdicts, eight funnel papers) are those before the extension of the fixed-frame sample; update them from Chapter 4 once the extension is complete.]

## 1.1 Motivation

A reported result may come from a single training run, with the seed and final settings that produced it not stated. Because reinforcement-learning (RL) results can change with the seed and with implementation and evaluation choices (Henderson et al., 2018), such a result shows what one run produced, not how typical that run is. For RL portfolio methods, this thesis asks whether the authors' released code yields the reported values, and whether the reported advantage remains when transaction costs are charged and equal weight is included as a baseline.

Deep RL has become a common approach to portfolio allocation. A typical paper trains a policy that maps recent market data to portfolio weights, evaluates it on a held-out period, and reports that it outperforms a market index and a set of baselines (e.g., Jiang et al., 2017; Liu et al., 2021; Sun et al., 2023; Kim et al., 2025; Chen et al., 2026). Such reports are difficult to assess from the papers alone. Results may be given for a single test period and a single training run, without the seed or the final settings that produced them; transaction costs are described in the text, but whether the code charges them is not usually shown; and the comparison set often omits the equal-weight (1/N) portfolio, which is hard to beat out of sample (DeMiguel et al., 2009).

The author met these difficulties first as a developer. An RL allocation system built for this thesis on 44 cryptocurrency pairs earned a test Sharpe ratio of 2.60 against 0.26 for equal weight. Further checks showed that the chosen seed was the second-best of sixteen, thirteen of which had a negative Sharpe ratio in validation; that equal weight held along the policy's exposure path reproduced most of the test result; and that about two thirds of the test log growth came from the portfolio held at the start of the evaluation. In a period not used for any decision, evaluated once under a rule fixed beforehand, the policy fell behind both benchmarks with the same exposure (Chapter 3). None of these problems was visible in the headline comparison, which raised the question of how published methods would fare under the same scrutiny.

Studies of reproducibility in machine learning have shown that RL results are sensitive to seeds, implementation details and evaluation choices (Henderson et al., 2018), and in finance large-scale replications of return anomalies have reached different conclusions depending on their criteria (Hou et al., 2020; Jensen et al., 2023). For RL trading, surveys have found source code for few papers (Felizardo et al., 2022; Srikantha et al., 2026), and benchmarks have re-run generic agents under common conditions (Velay et al., 2023; Kruthof and Müller, 2025). We are not aware of independent re-runs of the official code of RL portfolio papers, with criteria fixed in advance, that ask whether the code yields the reported values and whether any advantage remains once transaction costs are charged and equal weight is included as a baseline. This study addresses that gap.

## 1.2 Research questions

For papers that propose an RL method for multi-asset portfolio allocation, we ask three questions.

- **RQ1 (availability).** For how many papers can a reproduction from the authors' code be attempted at all, and at which stage do the others drop out?
- **RQ2 (reproduction).** When the authors' code is run under its own procedure, does it yield the reported values and support the paper's comparative claim?
- **RQ3 (robustness).** For methods whose results are reproduced at least in part, does the advantage remain under a common protocol with correctly charged transaction costs, several test windows and seeds, and an equal-weight baseline?

The answers to RQ2 and RQ3 are case-level. They can show that particular failure modes occur in released code and that the summary metrics reported for those methods do not reveal them; they cannot show how often such failure modes occur in the literature, because the code bases examined are a selected group, several of which share the FinRL code lineage. Proportions for RQ1 describe our samples, not the literature.

## 1.3 Approach

For RQ1, we followed papers from three samples through a fixed sequence of stages (the reproduction funnel): eligibility, availability of official code, completeness of the code, availability of reported values, availability of data, execution, compute budget and, finally, a reproduction verdict. Each paper is counted once, at the first stage it does not pass. Exits at the execution and compute stages are outcomes under our environment and limits, not reproduction failures.

For RQ2, we ran the official code of four methods selected in advance for in-depth study (DeepAries, AlphaMix+, the FinRL portfolio agents and MARS) and of every paper that reached the last stage of the funnel. For each, the reported value, the aggregation over runs and two criteria were fixed before any performance output was inspected: whether our aggregate lies within a tolerance band around the reported value (R1), and whether the paper's comparative claim holds in our runs (R2). Code was modified only within a pre-specified set of permitted changes, and every change is reported.

For RQ3, we checked whether three official environments charge the transaction cost they are configured with, by driving them with injected actions, and whether the training signals of thirteen implementations respond to the configured cost. The FinRL agents, the pre-selected method reproduced at least in part, were then retrained and evaluated under a unified protocol against a daily-rebalanced equal-weight portfolio of the same assets, with pre-specified classification rules; the protocol was later extended to two further reproduced methods. Diagnostics of what the trained policies do were added afterwards and are labelled exploratory.

## 1.4 Summary of findings

**Availability.** Of the 52 papers in our main sample, 31 exited at the code-availability stage, 25 of them because no official code could be found. A human check of these judgments located official code for a few papers only through authors' personal accounts, so "no official code found" is an upper bound on the number of papers without code.

**Reproduction.** Of the twelve papers judged, two were reproduced, six partially reproduced and four not reproduced (two, seven and three if AlphaMix+ is judged on the 29-stock price files distributed by its authors). None of the four pre-selected methods was fully reproduced under the pre-specified criterion: FinRL was partially reproduced (and reproduced under each of three alternative value criteria), and DeepAries, AlphaMix+ and MARS were not reproduced. Both full reproductions carry a qualification. WaveCorr's advantage, in our run, depended on two price files that the loader misaligns by three trading days; retrained on date-aligned data with the released hyperparameters, it did not reach the reported level. Adaptive DDPG reached its reported level only in a test environment that replaces all actions with sales during two hard-coded windows, under which untrained networks reached the same level.

**Costs.** Two of three official environments did not charge the transaction cost they were configured with. In four of thirteen implementations, the training signal did not respond to the configured cost.

**Robustness.** Under the unified protocol, none of the four FinRL algorithms retained an advantage over equal weight: two lost it (for A2C, under the stochastic prediction of the official tutorial) and two were indeterminate, inside an equivalence margin. Exploratory diagnostics showed that the two indeterminate agents had become fixed-weight portfolios, and that PPO behaved like its untrained initialization; the summary metrics did not reveal this. Under the same protocol, Practical DRL was indeterminate in each of three test windows, and WaveCorr on date-aligned data exceeded equal weight only in its original test period and was classified as having lost its advantage.

**Taken together.** Where the source of an apparent advantage could be traced, in the author's system, the FinRL agents and code of the FinRL developers or extending it, it lay mainly in fixed allocations, exposure and the evaluation's initial holding rather than in period-by-period decisions (largely exploratory). These results do not show that reported numbers are wrong or that RL cannot outperform equal weight.

## 1.5 Contributions

1. A reproduction funnel over RL portfolio papers with fixed stages and a human-checked code-availability stage, which separates papers that could not be attempted from those that were attempted and failed.
2. Pre-registered reproduction verdicts from the authors' own code, with tolerance bands and comparative criteria fixed before results were seen, and with verdicts that depend on unspecified choices reported under each reading.
3. A check of whether official portfolio environments charge their configured transaction costs, and of whether the training signals of official code bases respond to them.
4. A re-evaluation of reproduced methods against equal weight under a common protocol, with exploratory descriptions of how policies obtained from released code degenerate (fixed weights, behaviour indistinguishable from initialization, first-day buy-and-hold), and a minimum checklist derived from these cases.

The motivating case of Chapter 3 also contributes a pre-registered test of how the evaluation's initial holding affects the measured performance of policies with inertia. Our literature search was not exhaustive, and we do not claim priority for these items or their combination.

## 1.6 Scope and outline

The verdicts concern the released code run under the stated definitions. They do not show that any paper's reported numbers are wrong, since our runs differ from the authors' in hardware, library versions and nondeterminism, and several papers do not specify the procedure behind the reported value. The papers studied in depth are a selected group, so we do not report a single reproduction rate. The author's system was developed before pre-registration was adopted and is reported as a motivating case; only the tests identified as pre-registered are confirmatory.

Chapter 2 reviews related work. Chapter 3 presents the motivating case. Chapter 4 describes the design of the reproduction study and reports the funnel and the verdicts. Chapter 5 reports the cost checks, the unified-protocol re-evaluation and the diagnostics. Chapter 6 discusses the results and their limitations, and Chapter 7 concludes. Appendix A gives a draft evaluation protocol, Appendix B the development and further checks of the author's system, and Appendix C further details of the reproduction study.
