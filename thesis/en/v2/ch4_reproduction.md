# Chapter 4. The reproduction study: design, funnel and verdicts

---

We followed 69 papers through fixed stages from eligibility to a reproduction verdict and ran the official code of twelve. Of the 69, 41 exited at the code-availability stage. Of the twelve judged under criteria fixed before results were seen, two were reproduced, six partially reproduced and four not reproduced, and both reproductions carry a qualification. This chapter concerns step A of the checklist in Chapter 7: whether the result can be regenerated from the authors' code.

---

## 4.1 Design

The study has two parts. The first follows a sample of papers through a sequence of stages, from eligibility to an attempted reproduction (the reproduction funnel). The second re-runs the official code of selected methods and asks whether the reported values and claims are reproduced (this chapter) and whether a reproduced advantage remains under a common evaluation protocol (Chapter 5).

For every reproduction, the value to compare with and the decision rule were fixed before any performance output was seen. Deviations were recorded with their reasons. Analyses added after a result was known are marked as exploratory in their headings and do not change the verdicts. Hardware and software are described in Appendix C.10.

## 4.2 The reproduction funnel

### 4.2.1 Samples

We assembled three samples of papers that propose an RL method for multi-asset portfolio allocation and report out-of-sample performance.

- **Earlier list.** 56 papers (2017–2026) compiled earlier for a different purpose. Its search strings and selection rules were not recorded. Four of these papers (T1–T4) were set aside for in-depth reproduction (three before the funnel's stages and criteria were fixed, one later) and are reported separately, leaving 52.
- **Title search.** Twelve papers not already in the earlier list, from a recorded title search (Semantic Scholar, titles containing both "portfolio" and "reinforcement learning", 2017–2026, eleven machine-learning and AI venues).
- **Supplementary.** Five papers added because code was known to exist. They are excluded from any code-availability rate.

The unit of analysis is the paper. Papers that share a code lineage are counted separately.

### 4.2.2 Stages

Each paper passes through the stages of Table 4.1 in order and is counted once, at the first stage it does not pass.

**Table 4.1.** Stages of the reproduction funnel.

| Stage | Question | Pass criterion |
|---|---|---|
| F0 Eligibility | Does the paper propose a multi-asset RL method and report out-of-sample results? | Both hold; platforms and surveys are excluded |
| F1 Official code | Is the authors' code publicly available? | The paper or an author page points to the repository, or it is on an author's or the authors' organization's account, and it opens on the day of checking |
| F2 Code completeness | Is there code to run training and evaluation? | Training and evaluation scripts plus environment and reward code |
| F3 Comparison target | Are there reported values to compare with? | An evaluation period and values in a table or the text |
| F4 Data | Can the original data be obtained without asking the authors or paying for a subscription? | The data are in the repository, the same public data can be downloaded, or they can be downloaded again with the assets and period stated in the paper or code |
| F5 Execution | Do training and evaluation run to completion with permitted changes only? | Judged by a short actual run, without looking at performance figures |
| F6 Compute | Does one seed fit the compute budget? | ≤ 10 hours per seed, scaled up from a short run by a formula fixed in advance |
| F7 Verdict | Are the reported values reproduced? | Per-paper criteria fixed in advance (Section 4.3) |

"Not executable" and "over budget" are outcomes under our environment and time limits, not reproduction failures.

## 4.3 Targets and verdict criteria

**Official code.** A repository is official if the paper or the authors state that it implements the paper. Forks and third-party implementations are excluded. Each repository was used at a fixed commit, where possible the one closest to publication.

**Pre-selected targets.** Four methods were studied in depth: DeepAries (T1; Kim et al., 2025), AlphaMix+ from PRUDEX-Compass (T2; Sun et al., 2023a), the FinRL portfolio-allocation agents A2C, PPO, DDPG and TD3 (T3; Liu et al., 2021), and MARS (T4; Chen et al., 2026).

**Permitted changes.** The official code was changed only as far as needed to run it: compatibility fixes for library versions, setting the periods, logging and, only in the common protocol of Chapter 5, the cost calculation. Algorithms, rewards, observations and hyperparameters were not changed.

**Verdict criteria.** For each paper, three things were fixed before its code was run: the reported value to compare with, how the results of several seeds are combined into one, and what counts as a reproduction. Reproduction was judged on two criteria.

- **R1 (value).** Is our value close enough to the reported value? "Close enough" means closer to the reported value than to the comparator over which the paper claims its advantage in the same table, usually a market index. If the reported value is 10% and the index 6%, for example, the tolerance band is 10% ± 2%, that is, 8–12%. For AlphaMix+, which reports no comparator, the band was ±2σ/√n from the reported standard deviation. Results under three alternative definitions are given in Section 4.6.
- **R2 (claim).** Does the paper's comparative claim (for example, that the method exceeds the index) hold in at least a pre-specified number of our runs?

A target is *reproduced* if both hold, *partially reproduced* if one holds and *not reproduced* if neither holds. Each target was run under the paper's own procedure, with unstated settings taken from the code's defaults. How the seeds are combined follows the paper where stated and was otherwise fixed in advance (Appendix C.10).

## 4.4 Results of the funnel

Table 4.2 and Figure 4.1 give the first stage at which each paper exited.

**Table 4.2.** Reproduction funnel: first stage at which each paper exited, by sample.

| Exit stage / outcome | Earlier list (n = 52) | Title search (n = 12) | Suppl. (n = 5) | Pre-selected T1–T4 (n = 4) |
|---|---:|---:|---:|---:|
| F0 not eligible | 4 | 0 | 1 | 0 |
| F1 no official code foundᵃ | 25 | 9 | 0 | 0 |
| F1 link dead | 2 | 0 | 1 | 0 |
| F1 third-party code only | 2 | 0 | 0 | 0 |
| F1 full text unavailable | 2 | 0 | 0 | 0 |
| F2 incomplete code | 0 | 0 | 2 | 0 |
| F3 reported values not comparable | 1 | 0 | 0 | 0 |
| F4 data not obtainable as specified | 4 | 0 | 0 | 0 |
| F5 not executable | 2 | 1 | 1 | 0 |
| F5 not tested (input construction out of scope) | 0 | 1 | 0 | 0 |
| F6 over compute budgetᵇ | 3 | 0 | 0 | 0 |
| F7 verdict reached | 7 | 1 | 0 | 4 |

ᵃ An upper bound on papers without code (Appendix C.1).
ᵇ Includes FRONTIER (128 hours per seed under the paper's procedure), of which a reduced scope was run (Section 4.5). It is not counted as a verdict.

![Figure 4.1](figures/fig1_funnel.png)

**Figure 4.1.** Reproduction funnel: number of papers by the first stage at which they exited, stacked by sample (the four pre-selected methods are not included).

The most common outcome was that no official code was found, which applied to 31 of the 52 papers in the earlier list (60%; 95% Wilson (1927) interval 46–72%) and 9 of the 12 from the title search (75%; 47–91%) exited at F1. Of the 17 papers in the earlier list that passed F1, 7 reached a verdict. A second search of the papers that had not passed F1 found code for five more, none linked from its paper. They were taken through the later stages and are included in the table (Appendix C.1). "No official code found" is therefore an upper bound.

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

**DeepAries (T1).** Under the paper's rule of reporting the seed with the lowest validation loss among ten, our compound annual growth rate was 5.04% (reported 7.90%). Only two of ten seeds fell inside the band, and the advantage over the index did not hold. We judged it not reproduced.

**AlphaMix+ (T2).** The reported total return was matched in only one of three test years, and the advantage over the market average did not hold. One of 29 stocks could not be downloaded, so our runs used 28. Choosing the epoch with the best test return placed the result inside the band in all three years, which is consistent with, but does not show, epoch selection on the test period. We judged it not reproduced.

**FinRL (T3).** Using 28 of the paper's 30 stocks, PPO and TD3 were reproduced. A2C (35.36% against 42.57%) and DDPG (outside the band by less than 0.01 percentage points) were partially reproduced. The advantage over the Dow Jones Industrial Average and the minimum-variance portfolio held for all four (for A2C in exactly the required four of five runs). Because the paper counts as reproduced only if at least three of the four algorithms are, the verdict is partially reproduced.

**MARS (T4).** With the code as of publication, the median cumulative return over ten seeds was 15.26%, below the reported 29.50% and close to the index. The evaluation period had to be inferred from the paper's index value. Over an alternative 251-day period the verdict would be partially reproduced. A later revision by the authors meets both criteria. We judged it not reproduced.

**Ensemble strategy (Yang et al., 2020).** The mean Sharpe ratio over five runs was 1.01, within the band around the reported 1.30, but only one of five runs exceeded the paper's strongest baseline. We judged it partially reproduced.

**Relation-Aware Transformer (Xu et al., 2020).** The mean final portfolio value was 378.35, far above the reported 156.53 and outside the band, while the ranking against baselines held in all runs. The code selects its checkpoint on test-period performance and permits leverage, and the authors state that the released code differs from the paper's version. Which of these caused the difference could not be determined. We judged it partially reproduced.

**WaveCorr (Marzban et al., 2021).** The latest public commit, run unchanged for five of the authors' seeds on the Canadian dataset, gave a mean test Sharpe ratio of 1.75 (reported 1.73), and all five seeds exceeded the paper's strongest baseline. We judged it reproduced. However, the code joins price files by row position rather than by date, and in our run two of the fifty files were offset by three trading days. With these two files aligned by date, the advantage over equal weight disappeared, and retraining on aligned data gave a mean Sharpe ratio of 0.24 (Section 5.8).

**Adaptive DDPG (Li et al., 2019).** The public code reached the reported Sharpe level (mean 1.49 against 1.63), and every seed exceeded the index. However, the test environment replaces all actions with sales during two hard-coded windows of the test period, a rule the paper does not mention. With the rule disabled, the same models averaged 0.82, below equal weight of the same stocks (1.02) in every seed. Untrained networks with the rule enabled averaged 1.50. The asset path stored by the authors does not stay in cash throughout these windows, so this does not show how the reported value arose. We judged it reproduced, but the level reached cannot be told apart from the effect of the hard-coded sales.

**Markowitz Meets Bellman (Hu and Gu, 2024).** The paper proposes teaching an RL agent (FinRL's DDPG), by knowledge distillation, portfolio weights from Markowitz optimization, and reports a Sharpe ratio of 2.03 on the Dow Jones 30 stocks, above DDPG and the index. The public script that produces the reported curve, however, uses only five stocks, and the distillation component is switched off in the public code. Whether it was on for the reported run cannot be determined. Retraining with five seeds gave 1.81, within the band, but no seed exceeded equal weight of the same five stocks (2.00), the comparator fixed in advance. Against the paper's own comparators (DDPG 0.98, index 1.21) every seed would pass. Every policy, including those behind the reported curve, bought on the first day and held (Section 5.6). We judged it partially reproduced (exploratory; Table 4.3, note e).

**Practical DRL (Xiong et al., 2018).** The mean Sharpe ratio of DDPG over five seeds was 1.49 (reported 1.77). Every seed exceeded the reported index value (1.27), but only three of five exceeded the paper's minimum-variance portfolio (1.45), and equal weight of the same 28 stocks reached 1.30. The code charges no transaction cost. We judged it partially reproduced.

**HARLF (Coriat and Benhamou, 2025).** The public notebook simulates the sentiment scores with random numbers, so only the sentiment-independent meta-agent row could be compared. Its Sharpe ratio was 0.60 (reported 0.80; five further seeds 0.60–0.68). It exceeded the S&P 500 only narrowly (0.59), and the meta-agent is trained on data that include the test period. We judged it partially reproduced.

**Margin Trader (Gu et al., 2023).** Compared with the paper's A2C long–short row, the mean Sharpe ratio over five seeds was 0.26 (reported 0.793), and no seed exceeded the index (0.790), whose value in our data matched the reported one. A long-only equal-weight portfolio of the same 28 stocks reached 0.92. We judged it not reproduced.

FRONTIER (Pretorius and van Zyl, 2022) needs 128 hours per seed, over the 10-hour budget, and is not counted. In a reduced run its frontier matched the paper's figure (11.71% against 11.79%), but the frontier is built from parameters chosen on the test period, so this shows only that the procedure was followed. A reading of the public code for leakage of future information is reported in Appendix C.2.

## 4.6 What the verdicts show

At the paper level, two of the twelve papers were reproduced (WaveCorr and Adaptive DDPG), six partially reproduced (FinRL, the ensemble strategy, the Relation-Aware Transformer, Markowitz Meets Bellman (exploratory), Practical DRL and HARLF) and four not reproduced (DeepAries, AlphaMix+, MARS and Margin Trader). A reproduction means only that the public code yields the reported figure. Whether the method has the advantage the paper claims is a separate question. The twelve papers are not a random sample, so these counts are not a reproduction rate for the literature (Section 6.3).

**Alternative value criteria (exploratory).** We also re-judged the twelve papers with R1 replaced by three alternatives: the reported value lies inside the 95% interval of our mean (B), within the range of our runs (C), or within ±10% of our value (D) (Table 4.4). WaveCorr and Adaptive DDPG were reproduced, and MARS and Margin Trader not reproduced, under every criterion. FinRL was reproduced under all three alternatives, so "no pre-selected method was fully reproduced" holds only under the main criterion.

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

For Markowitz Meets Bellman, B and C compare single runs with the averaged curve, whose value exceeds every run, and are not suited to this target.

Figure 4.2 shows the same results on a continuous scale. Several partial or negative verdicts lie 10–25% below the reported value, the two reproductions within 10% of it, and the largest deviations are MARS and Margin Trader (−48% and −67%) and the Relation-Aware Transformer (+142%).

![Figure 4.2](figures/fig_r1_continuous.png)

**Figure 4.2.** Our value relative to the reported value for each judged unit (dot), with the 95% t-interval of the mean of our runs (solid line) and the range of the runs (dotted line), as a percentage of the reported value. Colour gives the verdict under the main criterion. The shaded band marks ±10%. The Relation-Aware Transformer (+142%) lies off the scale.

## 4.7 A further sample from a recorded search

The twelve papers come from a sample whose search was not recorded. To see whether similar results appear outside it, we screened a recorded search with criteria fixed in advance and ran the code of the papers it included. Its verdicts are not added to the counts above.

**Screening.** A Semantic Scholar search for publications from 2017 to 2026 whose titles contain both "portfolio" and "reinforcement learning" was retrieved once (494 records), and records already in the samples above were removed (435 remain). These were screened in a fixed random order (Table 4.5). A record is included if it applies RL to two or more risky assets with out-of-sample results (S1), has a free full text (S2) and links an author repository with training or evaluation code (S3). The criteria were written after the twelve verdicts were known. Departures from the registered procedure are listed in Appendix C.11.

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

Of the 169 records that passed S1 and whose full text we could read, 7 linked author code (one borderline; 95% interval about 2–8%). This describes the sample, not code availability in the field.

**Execution rules.** For each paper, the proposed method's Sharpe ratio in its first out-of-sample table was compared with ours: reproduced if within 0.10, partially reproduced if within 0.25, otherwise not reproduced. One benchmark without learning was used to check that the data match. A paper over the budget (48 hours of compute) or not runnable without changing the method has no verdict (details in Appendix C.11).

**What this sample shows.** Of the seven included papers, three reached a verdict, and none of the three was reproduced (Gurgul et al., 2026; Pavithra and Vijayashree, 2026b; Qiu et al., 2021). The other four reached no verdict: one could not be run without changing the method, one reports no out-of-sample value of its own, and two exceeded the compute budget. Three verdicts are too few to estimate a reproduction rate. The status of each paper is given in Table C.2, and details of the first executed paper in Appendix C.11.
