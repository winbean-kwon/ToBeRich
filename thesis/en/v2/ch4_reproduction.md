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

![Figure 4.1](figures/fig1_funnel.png)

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

![Figure 4.2](figures/fig_r1_continuous.png)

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
