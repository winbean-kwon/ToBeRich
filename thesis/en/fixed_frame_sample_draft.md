> Working draft (2026-12-06). New material for the thesis, written as a separate file because the chapter files carry uncommitted edits. Not read by `assemble.py`. Placement (decided): Section 6.16 within Chapter 6 (after the static leakage reading), one paragraph in Appendix B.3, and one subsection in Chapter 9. `[pending]` marks numbers that depend on runs still in progress; `[check]` marks items to settle before submission. Source notes are listed at the end and must not be cited in the thesis text.

---

## 6.16 A further sample drawn from a fixed search frame

The twelve papers judged in Sections 6.12–6.13 come from a convenience sample whose search was not recorded (Section 6.2.1). To see whether the same kind of result appears outside that sample, we drew a further sample from a recorded search, screened it with criteria fixed in advance, and executed the code of the papers it included. This sample is reported separately from the twelve papers, and its verdicts are not added to their counts.

### 6.16.1 Frame, order and screening

**Frame.** The frame is a Semantic Scholar search, retrieved once, for publications from 2017 to 2026 whose titles contain both "portfolio" and "reinforcement learning" (494 records). Records that overlap the convenience sample or the supplementary search were removed, leaving 435. The frame was built after the convenience sample was known, and the screening criteria below were written after the twelve verdicts; the sample is therefore not a systematic review, and we do not describe it as one.

**Order.** The 435 records were sorted by identifier and put in random order with a fixed seed. They are screened in that order.

**Criteria.** A record is included if it passes four stages in turn:
- **S1 (scope):** it proposes or evaluates an RL allocation over two or more risky assets and reports out-of-sample results on market data.
- **S2 (full text):** a free full text is available. The routes checked are the open-access PDF listed by Semantic Scholar, an arXiv title search, and the publisher page of records marked as open access.
- **S3 (official code):** the paper links an author repository that contains training or evaluation code and that can be opened at the time of screening.
- **Lineage:** whether the repository builds on the FinRL library is recorded. In the first screening round this was an exclusion criterion (S4); it was changed to a recorded variable before the second round because it had been introduced after problems were found in FinRL-based code. No record was excluded by it in the first round.

**Flow.** Table 6.x reports the flow in the format of a PRISMA 2020 flow diagram (Page et al., 2021). We use the format only; we make no claim of PRISMA compliance.

**Table 6.x.** Screening flow in the fixed search frame.

| Stage | Records 1–120 | Records 121–435 |
|---|---|---|
| Screened | 120 | 315 |
| Excluded at S1 (scope) | 14 (1 borderline) | 36 (1 borderline) |
| Undetermined at S1 | 1 | 0 |
| No free full text found (S2) | 57 | 134 |
| Full text not accessible (S2) | 1 | 23 |
| No linked author repository with code (S3) | 45 (1 borderline) | 117 (2 borderline) |
| **Included** | **2** | **5 (1 borderline)** |

As an exploratory description, of the 169 records in both rounds that passed S1 and whose full text we could read, 7 linked an author repository with training or evaluation code (one of them a borderline case; Wilson 95% interval about 2–8%). The sample favors papers with free full texts and comes from a single title search, so this is a description of the sample, not an estimate of code availability in the field.

**Screening and its limits.** We applied the written criteria and coding guide to every record. There was no independent second screener or rater, so the screening decisions and checklist codes were not checked for agreement. Records that could not be read automatically were opened in a browser; records that still could not be read are reported as not accessible rather than excluded. Author web pages, one of the registered routes for S2, were not searched. [check: a single declaration of AI-tool use for the whole thesis (literature screening, code analysis, drafting), worded according to the university's regulations, in the acknowledgments or a separate statement.]

### 6.16.2 The checklist on the included papers

We applied the checklist of Section 8.4 (Table 8.2) to the two papers included in the first round. Each item was coded from the paper and repository only, without running code. The items on leakage (B1) and costs (B2) were coded by reading the code, and the related execution-based checks were not run. Because only two papers were included and there was no second rater (Section 6.16.1), we report the codes without agreement statistics.

**Table 6.y.** Checklist codes for the two included papers (Y met, P partly met, N not met, NA not applicable).

| Item | Gurgul et al. (2026) | Pavithra & Vijayashree (2026) |
|---|---|---|
| A1 Code link and version | P | P |
| A2 Assets and dates actually used | Y | Y |
| A3 Runs, configurations tried, selection rule | P | N |
| A4 Initial holding and overriding environment rules | P | N |
| A5 Hyperparameters, seeds and a table-regenerating command | Y | P |
| B1 Date alignment and look-ahead (read) | Y | Y |
| B2 Configured cost actually charged (read) | N | Y |
| B3 Comparison with 1/N | P | P |
| B4 Several seeds, non-overlapping test periods, all reported, with intervals | P | P |
| B5 A second initial holding, if decisions depend on the previous holding | NA | N |
| C1 Untrained policy with the same seed | N | N |
| C2 1/N subject to the same fixed environment rules | NA | N |
| C3 1/N along the exposure path, or the fixed average allocation | N | N |

### 6.16.3 Executed reproduction

For each included paper we fixed the target before running: the first out-of-sample performance table in the results section, the proposed method's Sharpe ratio, and one benchmark without learning that serves as a data anchor. A reproduction is classed as reproduced if the Sharpe ratio is within 0.10 of the reported value, partly reproduced if within 0.25, and not reproduced otherwise. These are conventional thresholds and are not derived from a noise model. The data anchor is classed as matching if it is within 0.02. Only changes needed to run the code (paths, data download, device) were allowed. Each paper had a fixed budget of human time, compute and disk; a paper that exceeds it is reported as undetermined, not as not reproduced. The target rule reflects the choice made for the first paper and was fixed for all subsequent papers; the first paper had its own time limit.

**Gurgul et al. (2026): quantum RL for portfolio allocation.** The paper compares agents based on variational quantum circuits with classical agents and benchmarks over seven expanding-window folds (Table 5.1 of the paper). The public code trains and evaluates the quantum agents with a statevector simulator and charges no transaction cost; the paper states a cost of 0.15% per trade. The paper also reports deploying the trained circuits to an IBM Eagle r3 processor for inference (10,000 shots), to evaluate practical inference behaviour, including hardware latency. It does not state whether the Sharpe ratios in its Table 5.1 come from that deployment or from simulation; in the table, the hardware footnote is attached to the execution times only.

We executed the public code with its seed (68), the statevector simulator, and data retrieved from the same source for the stated period (Table 6.z). The verdict was **not reproduced** for both 60-parameter quantum agents. Their seven-fold mean Sharpe ratio under 30-day rebalancing was −0.41 (quantum DDPG) and −0.27 (quantum DQN), against 0.73 and 0.65 reported, and neither exceeded our mean–variance benchmark (0.56). Charging the stated cost of 0.15% lowered them further, to −0.64 and −0.50 (a lower bound on the cost, charged at rebalancing dates only); the paper states that all its results include this cost, whereas the public code charges none. The deterministic equal-weight benchmark agreed within 0.02, whereas the mean–variance benchmark differed by 0.03, so the data match on one anchor but not on the other.

**Table 6.z.** Executed reproduction of Gurgul et al. (2026); seven-fold mean Sharpe ratio.

| | Reported | Our run | Classification |
|---|---|---|---|
| Equal weight (anchor) | 0.438 | 0.457 | matches |
| Mean–variance (anchor) | 0.592 | 0.558 | does not match |
| Quantum DDPG, 60 parameters | 0.728 | −0.412 | not reproduced |
| Quantum DQN, 60 parameters | 0.654 | −0.267 | not reproduced |

Three observations bear on interpretation. First, we found no sign that the run failed: recomputing the Sharpe ratios from the recorded allocations reproduced the code's values, and the allocations summed to one. Second (exploratory), the code normalises the policy outputs by their sum, which can be close to zero; the median gross leverage was two to four. In an exploratory comparison, allocation vectors drawn at random with replacement from the agent's recorded allocations, with their assignment to assets randomly permuted, gave a seven-fold mean Sharpe ratio of 0.23 (standard deviation 0.25) for both agents; with allocations of this size, seven-fold means spread widely even when allocations bear no relation to dates or assets. Third, additional seeds run after the verdict are descriptive and do not change it: over seeds 68–72 the seven-fold mean Sharpe ratio of quantum DDPG ranged from −0.41 to 0.51, and over seeds 68–70 that of quantum DQN from −0.27 to 0.75 (quantum DQN was not run for seeds 71 and 72). One seed of quantum DQN exceeded the reported value. With a spread of this size between seeds, a single run, ours or the authors', is weak evidence about the method in either direction.

This shows that the public code does not recover the reported figures under our conditions: a simulator, current library versions and a single seed. It does not establish that the reported figures are incorrect. If the reported quantum results come from hardware inference, the difference between hardware and simulator remains the largest unresolved factor.

**Pavithra & Vijayashree (2026): event-driven graph RL.** [pending: verdict.] The target is the proposed GNN-SAC agent's Sharpe ratio of 2.11 on a 90-day test window, with the paper's "buy-and-hold (market)" row (1.34) as the data anchor. In the released code, that row is an equal-weight portfolio rebalanced daily with a cost of 0.25%. Reading the code before the run, we noted that if the trained agent's checkpoint is missing or cannot be loaded, including through the script's adapter, the evaluation script does not stop. Instead it prints a warning and fills the proposed method's row with the LSTM-SAC wealth path multiplied by a factor rising linearly from 1.0 to 1.35 and by a cumulative random-noise term. We have no evidence that the published table was produced this way. A run in which this branch was taken was fixed in advance to be reported as undetermined.

### 6.16.4 Status at submission

[pending: a table listing every included paper, with lineage, status (verdict, running, over budget, not executable, not started) and human and compute time. Status as of 11 December 2026.]

Screening of the remaining records and execution of the included papers continue beyond this thesis under the same rules; Section 9.x describes how we intend to turn them into a systematic study.

---

## Appendix B.3 (addition)

The same test detected an injected one-day look-ahead in the loading step for all ten saved A2C and PPO models (positive control). Per model–date pair, the injected leak changed the decision at t in 12 of 50 cases for A2C and 45 of 50 for PPO, so model-level detection for A2C relies on testing several dates. Shifting only the technical indicators produced practically the same changes, which suggests (exploratory) that a leak confined to the covariance input would be unlikely to be detected at this tolerance.

---

## 9.x Towards a systematic reproduction study

The verdicts in this thesis come from a convenience sample and from a small sample drawn from a frame built after the convenience sample was known (Section 6.16). Neither supports a statement about how often published RL allocation results can be reproduced. A study that could support such a statement would need the following:

- **A protocol registered before searching.** The protocol would be registered with a public registry such as OSF. It would cover the question, the databases and full queries, the inclusion criteria, the verdict rules, a resource budget per paper and stopping rules, and it would be followed by a new search run after registration.
- **More than one database and more than one screener.** At least a random part of the records would be screened independently by a second person, and agreement would be reported.
- **Execution of every included paper within a fixed budget.** Papers that exceed the budget or cannot be run without changing the method would be counted as such, not dropped.
- **Reporting.** Search and screening would follow the PRISMA 2020 flow diagram. Execution and verdicts would follow standards for reproduction studies, for example the ACM SIGSOFT Empirical Standards (Ralph et al., 2021) [check: whether a standard specific to reproduction studies exists, and its citation]. Reproduction would be defined in the sense of Gundersen and Kjensmo (2018).

The work in Section 6.16 serves as a pilot for such a study. In this sample, few screened records led to linked author code, and each execution required its own environment and data sources [pending: execution times]. The budget and stopping rules therefore matter as much as the search.

---

### Sources (repository only; do not cite in the thesis)
- Screening: `notes/checklist_newsample_prereg.md`, `notes/repro_extension_prereg.md`, `notes/lit/checklist_sample/screening.csv`
- Checklist codes: `notes/lit/checklist_sample/codes_rater_A.csv`
- Gurgul et al.: `notes/rank76_repro_prereg.md`, `notes/rank76_repro_result.md`, `replication/rank76/`
- Pavithra & Vijayashree: `notes/rank97_repro_prereg.md`, `replication/rank97/judge.py`
- B.3: `notes/future_info_check_result.md`
- Review of the systematic-study plan: summarized in this session's notes [check: save the review summary to `notes/`]
