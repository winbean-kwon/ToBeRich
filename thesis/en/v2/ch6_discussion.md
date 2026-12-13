# Chapter 6. Discussion and limitations

## 6.1 What the results show

Advantages that could be traced lay in fixed allocations, exposure, the initial holding, hard-coded rules or misaligned inputs. None lay in period-by-period decisions. Table 6.1 lists the diagnosis for each judged code base. The cases are described in Chapters 3 to 5. The initial holding mattered in our own system but not in the published code bases tested (Appendix B.5).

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

Summary metrics did not reveal these properties. In every case, the reported return and Sharpe ratio looked like evidence that training had produced a good allocation. The behaviour was revealed by simple checks, mostly comparisons with portfolios that need no training: dating the inputs and injecting trades (checklist items B1 and B2), 1/N under the same conditions (C1), an untrained policy with the same seed (D1), the environment's rules applied to 1/N (D2), and the policy's mean weights held fixed (D3). Chapter 7 builds the checklist from these checks.

Verdicts and costs depended on details the papers do not state. The AlphaMix+ verdict changes with the epoch and with how the market average is defined, and the MARS verdict with the code version and evaluation window. Two of three official environments did not charge the configured cost. Both, and three of the four implementations whose training signal ignored the cost (FinRL, AlphaMix+ and MASA; Li, Tam and Yeung, 2024), derive from the FinRL stock-portfolio environment, so an error in one environment carried over into code built on it. A configured value or a sentence in a paper was not enough to establish that a cost was applied, but injecting trades was.

## 6.2 Relation to prior work

Behaviour close to equal weight has been reported for EIIE (Li, 2024) and for RL factor portfolios (André and Coqueret, 2020), and agents that choose only the largest or smallest allowed action are known from robot control (Seyde et al., 2021). We add that such behaviour occurs in the official code of published methods, that in the FinRL portfolio environment the softmax over actions in [0, 1] bounds each of 28 weights to [1.34%, 9.15%], and that the reproduced claims of the same methods are consistent with it. Kruthof and Müller (2025) test agents they implement themselves, whereas our unit is the published method and its released code. The low availability of code agrees with Felizardo et al. (2022) and Srikantha et al. (2026), and the dependence of verdicts on unspecified procedures and seeds echoes Henderson et al. (2018). Beyond the known sensitivity of backtests to their start dates (Anderson et al., 2012), the start-state test shows how the initial holding interacts with a policy that moves slowly.

## 6.3 Limitations

**What the verdicts can support.** The verdicts say whether the released code, run under definitions set before it was run, yields the reported values and claims. They do not show that a paper's numbers are wrong, because no record links the reported numbers to a specific run, and our hardware and library versions differ from the authors'.

**Sample.** The code bases were not drawn at random. They are those with official code that we could run within our budget. The claims concern only the code bases examined.

**Seeds.** Most targets were run with five or ten seeds, so small differences cannot be excluded (for FinRL, below 0.07–0.19 in Sharpe ratio).

**Exploratory analyses.** The diagnostics of Chapter 5 and most of Chapter 3 were chosen after earlier results had been seen. They are marked as exploratory where they are introduced. Further limitations of the search, data, seeds and protocol are given in Appendix C.9, and those of our own system in Appendix B.
