# Chapter 6. Discussion and limitations

## 6.1 What the results show

**Advantages that could be traced lay mainly in fixed allocations, exposure and the initial holding.** In the author's system, most of the test result was reproduced by equal weight held along the policy's exposure path, and about two thirds of its test log growth came from the evaluation's initial holding (Chapter 3). Under the unified protocol, two FinRL agents had become fixed-weight portfolios and one was indistinguishable from its untrained initialization; the stored runs behind the reported curve of Markowitz Meets Bellman were first-day buy-and-hold positions; the ensemble strategy's advantage over equal weight was matched by equal weight under the same turbulence rule; and Adaptive DDPG reached its reported level in our runs only with sales hard-coded in the test environment, as did untrained networks (Chapters 4 and 5). For the ensemble strategy the source of its gap to the reported value, and for the Relation-Aware Transformer the source of its deviation, were not identified, and where the reported value was not reproduced there was no advantage to explain.

**These cases come mainly from one code lineage.** Apart from the author's system, every case in which an advantage was traced to fixed allocations, exposure or a hard-coded rule occurred in the FinRL library (the FinRL agents and Markowitz Meets Bellman) or in code of its developers or extending it (the ensemble strategy and Adaptive DDPG; Table 6.3). For the last two, the link rests on the hosting repository and the research group rather than on recorded code derivation, and for Adaptive DDPG the finding concerns our runs. The diagnostics that revealed these properties were also applied mainly to that code, so the concentration reflects in part where we looked. The one independent code base examined in the same way, WaveCorr, showed a different problem: its advantage was not explained by its mean allocation and, in our run, depended on two misaligned input files. Near-equal-weight behaviour was not confined to the FinRL group (DeepAries' daily returns were highly correlated with equal weight), but there it had no reproduced advantage to explain. The initial holding was material in the author's system; in the three published code bases tested (four implementations), the policies had no learned inertia and it was not material, and the others were not tested.

**Summary metrics did not reveal these properties.** In every case above, the cumulative return and Sharpe ratio that a paper would report looked like evidence of a learned allocation, and PPO and TD3 met the reproduction criterion. What revealed the behaviour were simple checks, mostly comparisons with portfolios that need no learning: equal weight on the same assets and exposure path, an untrained policy with the same seed, a check for unchanged holdings, the environment's fixed rules applied to equal weight, a second initial holding and a date check of the inputs.

**For most papers, no reproduction could be attempted.** In the main sample, the most common outcome was that no official code could be found from the paper and public sources, and several repositories were reachable only through an author's personal account. Because our search was not exhaustive and authors were not contacted, this describes what a reader can find, not what exists.

**Verdicts depended on procedures the papers do not specify.** The AlphaMix+ verdict changes with the reported epoch, the definition of the market average and the data snapshot (partially reproduced on the authors' 29-stock files), and the MARS verdict with the code version and evaluation window. The released script of Markowitz Meets Bellman uses five stocks where the paper describes thirty. We report both readings where a choice is open and do not attribute the failed verdicts to these choices.

**For FinRL, the reproduced advantage over the index did not extend to equal weight.** The claim against the Dow Jones Industrial Average held for all four algorithms, yet none retained an advantage over daily-rebalanced equal weight of the same assets. The protocol changed several things at once (costs, a cash start, additional windows and the comparator), so this does not isolate the effect of the comparator. In an exploratory analysis of the paper's test year, a deterministic PPO policy whose weights stayed within 0.001 of 1/N earned, at zero cost, a return within the tolerance band of the reported value, so the reproduced advantage is consistent with equal weight having outperformed the index in that year.

**Configured costs were not always charged.** Two of three official environments did not charge the configured cost, so their results are zero-cost results whatever rate is configured. A configuration value or a sentence in a paper was therefore not sufficient to establish that a cost was applied; injecting trades settled the question in each runnable case. These failures were concentrated in one lineage: both environments that did not charge the cost, and three of the four implementations whose training signal did not respond to it, derive from the FinRL stock-portfolio environment.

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

**The funnel.** "No official code found" includes the limits of our search. The check of the code-availability stage was carried out by a single rater who was not blind to the original judgments; as a partial substitute, an automated agent re-searched a pre-specified sample of 15 papers and agreed with the rater on whether official code existed in all 15. Execution outcomes depend on our hardware, software and time budget.

**Data and universes.** Several targets use asset lists chosen with information from after the start of their data, and two (FinRL and AlphaMix+) were run with 28 of their stocks because others had no data or could not be downloaded. Because our primary baselines use the same assets, relative comparisons are not affected, but absolute performance may be overstated for policy and baseline alike. For AlphaMix+, a sensitivity run on the authors' 29-stock files was partially reproduced; because those files also differ in adjusted prices, it does not isolate the effect of the missing stock. For WaveCorr, the released code reads the first 50 files in directory order, which need not match the paper's selection.

**Runs, seeds and power.** Most targets were run with five or ten seeds. The four-of-five rule is a consistency criterion, not a significance test (a one-sided sign test of four of five positive seeds has p ≈ 0.19). The minimum detectable effects for FinRL were 0.07–0.19 in Sharpe ratio and 1.1–1.7 percentage points per year in log growth, so smaller differences cannot be excluded. Resampling the runs behind each verdict with replacement left the verdicts of MARS, the ensemble strategy and the Relation-Aware Transformer unchanged in at least 94% of resamples, but the FinRL and the 28-stock AlphaMix+ verdicts in only 68–87%, because their aggregates lie close to the tolerance boundaries; the 29-stock AlphaMix+ grade is likewise kept by margins below 0.3 percentage points.

**Protocol choices.** Retraining with costs used the original hyperparameters without re-tuning. The equivalence margins were derived from one paper and applied against equal weight. The A2C classification depends on stochastic prediction. Where the released code and the paper differ, we followed the code and report the difference.

**Exploratory findings.** The diagnostics of Chapter 5 were motivated by earlier results and describe particular code under particular settings. Some released repositories omit components that the papers propose, such as knowledge distillation in Markowitz Meets Bellman, and those components were not evaluated.

**The author's system.** Apart from the tests identified as pre-registered, the work of Chapter 3 was exploratory; several design choices were made after test-period results had been seen, each design was trained with one seed, and the validation and test periods were short. The universe was chosen with information from after the start of the sample, and the cost model has no slippage or market impact. The work was designed, run and interpreted by one researcher. Further limitations are given in Appendix B.

**Use of generative AI.** Generative AI tools, mainly Claude (Anthropic), were used to write and run analysis code, to search and screen the literature, to read code, to carry out partial re-checks, to check drafts against the recorded outputs and to edit the English text. Verdict rules were fixed in advance and numerical verdicts were computed by scripts; the author is responsible for all content.
