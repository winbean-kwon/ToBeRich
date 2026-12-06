# Chapter 7. Conclusion

## 7.1 Summary

This thesis asked whether reinforcement-learning portfolio methods that appear to outperform simple allocation still do so under careful evaluation, first for a system the author built and then for published methods run from their official code.

**The central result.** In our runs of the released code of twelve papers, six were not ahead of equal weight on the same assets in at least 80% of runs in the paper's test period (five to seven under single changes of rule). Each of the other six left a question open that its return alone could not answer (Table 5.4). In the RL portfolio code we ran, neither a reproduced number nor a higher return was enough to show that a method had learned to allocate.

**What was found.** Of the twelve papers judged under criteria fixed in advance, two were reproduced, six partially reproduced and four not reproduced; none of the four pre-selected methods was fully reproduced under the main criterion, although FinRL was under each of three alternatives. In the main sample, 31 of 52 papers exited at the code-availability stage. Under a common protocol with costs, several test windows and five seeds, none of the methods re-evaluated retained an advantage over equal weight; two FinRL algorithms and WaveCorr on date-aligned data lost it, and two FinRL algorithms and Practical DRL were indeterminate, which is not evidence that no advantage exists. Two of three official environments did not charge the configured cost.

The author's system had a Sharpe ratio of 2.60 in its test period, against 0.26 for equal weight, but in a held-out period evaluated once under rules fixed in advance it returned −0.32%, against +2.03% for equal weight held along its exposure path. Thirteen of its sixteen seeds had a negative Sharpe ratio in validation, and about two thirds of its test log growth came from the evaluation's initial holding.

**What it means.** Both reproductions carry a qualification: WaveCorr's advantage, in our run, depended on two price files misaligned by three trading days, and Adaptive DDPG's reported level was also reached by untrained networks under a sales rule hard-coded in the test environment. Where the source of an advantage could be traced, in the author's system and in the FinRL group, it lay mainly in fixed allocations, exposure, the initial holding or hard-coded rules. The reported return and Sharpe ratio did not reveal these properties; reading the code, checking the data, injecting trades and comparing with portfolios that need no learning did.

**Limits.** These results do not show that any paper's numbers are wrong or that RL cannot outperform equal weight. They show that certain failure modes occur in released code, not how often. The papers are not a random sample, several share a code lineage, hyperparameters were not retuned, and most analyses of causes are exploratory.

**What readers and authors can use.** We propose that an RL portfolio result be read through three questions, in order: can it be regenerated, is it better than equal weight under the same conditions, and does the advantage come from learned decisions? The checklist of Section 6.3 turns these questions into checks that authors can apply before submission and reviewers can use to judge how strong a claim the evidence supports. It was derived from the cases studied here and has not been validated on others. As first reported, with one seed and one initial holding, the author's own system would not have passed the checks at the second level.

## 7.2 Towards a systematic reproduction study

The verdicts in this thesis come from a convenience sample and from a small sample drawn from a frame built after the convenience sample was known (Section 4.7). Neither supports a statement about how often published RL allocation results can be reproduced. A study that could support such a statement would need the following.

- **A protocol registered before searching.** The protocol would be registered with a public registry such as OSF and would cover the question, the databases and full queries, the inclusion criteria, the verdict rules, a resource budget per paper and stopping rules, followed by a new search run after registration.
- **More than one database and more than one screener.** At least a random part of the records would be screened independently by a second person, and agreement would be reported.
- **Execution of every included paper within a fixed budget.** Papers that exceed the budget or cannot be run without changing the method would be counted as such, not dropped.
- **Reporting.** Search and screening would follow the PRISMA 2020 flow diagram (Page et al., 2021), and the execution and verdicts would be reported against a consensus checklist for machine-learning-based science such as REFORMS (Kapoor et al., 2024).

The sample of Section 4.7 serves as a pilot for such a study. In it, few screened records led to linked author code, and each execution required its own environment and data sources, so the budget and stopping rules matter as much as the search. Applying the checklist, registered in advance, to code outside the FinRL lineage with a second independent rater is the first step. Developing it into a benchmark would further require a fixed public dataset with a rule against repeated tuning on the test period, a common scoring program, recalibration of the draft decision rule of Appendix A, and reference results obtained under identical conditions.

**Outlook.** A future paper on RL portfolio management could report, beside its return and Sharpe ratio, whether the result can be regenerated, how it compares with equal weight under the same conditions, and what remains when learning is removed. Readers could then judge the strength of a claim from the paper itself, rather than by reconstructing it afterwards as this thesis had to do.
