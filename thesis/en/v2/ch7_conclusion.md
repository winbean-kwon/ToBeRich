# Chapter 7. Conclusion

## 7.1 Conclusions

This thesis asked, for published reinforcement-learning portfolio methods, whether the authors' official code regenerates the reported result, whether the result exceeds equal weight on the same assets under the same conditions, and whether any remaining advantage is due to training. We draw three conclusions.

**1. Where the source of an advantage over equal weight could be traced, it was not training.** Six of the twelve code bases were not ahead of equal weight on the same assets in at least 80% of our runs (Table 5.4). Of the six that were, three advantages came from sources other than training, and for three the source was not established:

- **Other sources.** WaveCorr's advantage depended on two price files misaligned by three trading days; retrained on aligned data, it was comparable to equal weight (Sharpe ratio 0.24 against 0.23). Adaptive DDPG's reported level was also reached by untrained networks under the sales rule hard-coded in its test environment. The ensemble strategy was matched by equal weight under the same turbulence rule (1.19 against at most 1.18).
- **Not established.** The Relation-Aware Transformer can use leverage and short positions that its 1/N cannot, and the source of its advantage was not identified. Practical DRL's small advantage could not be attributed to training and was indeterminate once costs were charged. HARLF's meta-agent is trained on data that include the test period.

In none of the twelve was an advantage shown to be due to training. An open question does not mean that an advantage is spurious. Figure 7.1 summarises the twelve papers in three steps.

![Figure 7.1](figures/fig_three_levels.png)

**Figure 7.1.** The twelve judged papers in three steps. Step 1 is the pre-specified verdict (Table 4.3). Step 2 compares our runs of the released code with 1/N on the same assets in the paper's test period, at each code's own cost (Table 5.4), not under the common protocol. Step 3 gives the question left open (Tables 5.4 and 6.1). The grouping in steps 2 and 3 was made after all results were known, and step 3 is exploratory.

**2. A reproduced number was not sufficient evidence.** Two of the twelve papers were reproduced, six partially reproduced and four not reproduced (Table 4.3), and both reproductions are among the cases whose advantage came from another source. FinRL reproduced its advantage over the Dow Jones Industrial Average, yet none of its four algorithms retained an advantage over equal weight under a common protocol. Two of three official environments did not charge their configured cost. None of this was visible in the reported return or Sharpe ratio.

**3. Checks that need no retraining revealed most of these problems.** Comparisons with equal weight under the same conditions, an untrained policy with the same seed, injected trades and a date check of the inputs found most of them; the rest were found by reading the code. These checks form the checklist of Section 7.2.

**Scope.** These conclusions concern the twelve code bases we ran; for most papers the questions could not be asked at all, because 31 of the 52 papers in the earlier list exited at the code-availability stage, and in a further sample from a recorded search only 7 of 169 records linked author code. They show that these failures occur in released code, not how often, and they do not show that any paper's numbers are wrong or that RL cannot outperform equal weight. The author's own system, which motivated the study (test return +8.73%, Sharpe ratio 2.60), failed two of the same checks: a second initial holding lowered the return to +2.86%, and in a held-out period it returned −0.32% against +2.03% for equal weight with the same exposure.

## 7.2 A minimum checklist

The failures found here show what a reader needs in order to judge an RL portfolio result. We propose a checklist in four steps, in the order in which a claim is built: can the result be regenerated, is the evaluation valid, is the method better than 1/N, and is the advantage due to training (Table 7.1). A claim at one step presupposes the steps before it. Items such as reporting seeds or comparing with 1/N are not new in themselves. What this checklist adds is that every item is tied to a case from this study in which it changed or qualified a conclusion (right-hand column of Table 7.1), and that most items are checked by running the code, without retraining, rather than by reading the paper.

**Table 7.1.** Proposed minimum checklist.

| | Item | Case in this study |
|---|---|---|
| **A** | **Can the result be regenerated?** | |
| A1 | Link from the paper to the code, and the version used | 31 of 52 papers in the earlier list exited at the code-availability stage; the MARS verdict differs between code versions |
| A2 | Assets and dates actually used by the released scripts, with the data or a script that rebuilds them | The released Markowitz Meets Bellman script uses five stocks, the paper describes thirty |
| A3 | Number of runs and configurations tried, and the rule that selects the reported configuration, seed or epoch | The AlphaMix+ verdict changes with the epoch; the author's seed was second-best of sixteen |
| A4 | All final hyperparameters and seeds, and a command that regenerates the reported table | WaveCorr's released hyperparameters differ from the paper's; the ensemble strategy's thresholds are hard-coded |
| **B** | **Is the evaluation valid?** | |
| B1 | An executed check that all inputs are joined by date and contain nothing from after the decision | WaveCorr: Sharpe ratio 1.39–1.95 with the original inputs, 0.12–0.23 with two files aligned by date; reading the code did not find this |
| B2 | Injected trades, with the charged cost compared with a hand calculation | Two of three official environments charged none of the configured cost |
| B3 | The initial holding, and any rule in the environment that overrides the policy, stated | Adaptive DDPG's test environment replaces all actions with sales in two hard-coded windows not mentioned in the paper |
| **C** | **Is it better than 1/N?** | |
| C1 | Daily-rebalanced 1/N on the same assets and dates at the same cost | FinRL exceeded the index it reported, but for none of its four algorithms were most of our runs ahead of this 1/N (1 to 3 of 5); no seed of Markowitz Meets Bellman exceeded 1/N of its five stocks; long-only 1/N of Margin Trader's stocks (0.92) exceeded the method (0.26) |
| C2 | Several seeds and non-overlapping test windows, all reported, with intervals | WaveCorr on aligned data exceeded 1/N in log growth in one of three windows |
| C3 | If decisions depend on previous holdings, a second initial holding | The author's system: +8.73% fully invested at the start, +2.86% after a warm-up |
| **D** | **Is the advantage due to training?** | |
| D1 | An untrained policy with the same seeds in the same environment | Adaptive DDPG: mean Sharpe ratio 1.50 untrained, 1.49 trained, both with the sales rule |
| D2 | The environment's fixed rules applied to 1/N | Ensemble strategy: 1/N with the turbulence rule 1.19; best RL run 1.18 |
| D3 | 1/N held with the policy's exposure, and the policy's mean weights held fixed | The author's system: 2.60, against 2.00 for 1/N with the same exposure |

**Status of the proposal.** It is not a validated standard. The items were derived after the results were known, from the same cases that illustrate them, and have not been tested on an independent sample. Passing every item does not establish skill; failing one limits the claim that can be made. REFORMS (Kapoor et al., 2024) covers machine-learning-based science in general, and PRUDEX-Compass (Sun et al., 2023a) evaluates financial RL along several axes; this checklist is specific to RL portfolio methods.

Three points govern its use. B1 has to be run, not read: our reading of the code (Appendix C.2) did not find the WaveCorr misalignment, because the problem lay in the data the code loads. The items under D can weaken a claim but not prove it, and an untrained policy that outputs uniform weights adds little to C1. C2 has no validated threshold: in a calibration, our four-of-five-seeds rule accepted up to 37% of portfolios without skill, and Appendix A outlines a stricter rule.

**A report card.** We recommend reporting the items side by side, without combining them into one score; "not tested" is a valid entry and not a failure. Table 7.2 fills in the card for the FinRL agents from results already reported.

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

**Applying the checklist to two further papers.** Under a pre-registered procedure, we applied the checklist by reading to the first two papers included in Section 4.7 (Gurgul et al., 2026; Pavithra and Vijayashree, 2026a), which were not among the cases it was derived from. Every item could be coded, in under an hour per paper, and for Gurgul et al. reading found that the public code does not charge the cost stated in the paper (B2). Two papers show only that the items can be coded, not that they are valid (Appendix C.13).

## 7.3 An evaluation protocol for comparing methods

Appendix A turns the checklist into a draft protocol with a reference scorer. A method submits its daily weights for every seed and test window, the same for an untrained policy, and the number of configurations tried. Before scoring, the inputs' date alignment, the absence of future information and the scorer's cost are checked. Scoring uses one cost (0.1%), a cash start, at least five one-year test windows and five seeds per window, and compares with daily-rebalanced 1/N. A method is judged better than 1/N only if the 95% interval of its mean advantage lies above zero and it is ahead in at least four of five windows. On simulated markets without skill, this rule accepted 1.8% of portfolios (against up to 37.3% for the rule of Chapter 5) and detected an advantage of 5 percentage points per year 87.6% of the time, though only 19% of the time for methods that hold cash or concentrate in a few assets. It is a draft; what version 1.0 would need is listed in Appendix A.7.

## 7.4 Outlook

A future paper on RL portfolio management could report the four steps of Table 7.1 beside its return and Sharpe ratio, so that readers can judge a claim from the paper itself rather than by reconstructing it afterwards, as this thesis had to do.

**Use of generative AI.** English is not the author's first language; generative AI tools (mainly Claude, Anthropic) were used to edit the English text and to assist in writing code. The author is responsible for all content.
