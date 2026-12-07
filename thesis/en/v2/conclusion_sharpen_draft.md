# 결론 강화 초안 v2 (사용자 검토용, 본문 미반영) — 2026-12-07

목적: 교수님 지적("결론이 빈약하다, 주장하는 것을 분명하게")에 답한다. 새 실험 없음. 이미 보인 것을 앞에 세우고, 단서는 지우지 않고 '범위' 단락에 모은다. v1에 대한 반박 심사(사전 등록 C.5와의 충돌, RAT 서술 오류, 대조군 목록 과장, 435 분모, 저자 시스템 문장 등)를 반영했다.

---

## 7.1 Conclusions (proposed replacement for the current 7.1)

This thesis asked, for published reinforcement-learning portfolio methods, whether the authors' official code regenerates the reported result, whether the result exceeds equal weight on the same assets under the same conditions, and whether any remaining advantage comes from learned decisions. We draw four conclusions.

**1. In none of the twelve code bases we ran was an advantage over equal weight established as learned allocation.** Six of the twelve were not ahead of equal weight on the same assets in at least 80% of our runs (five to seven under single changes of rule; Table 5.4, grouping made after the results were known). Of the six that were ahead, three advantages were explained without learned allocation, and for three the source was not established (largely exploratory):
- **Explained.** WaveCorr's advantage depended on two price files misaligned by three trading days; retrained on date-aligned data, its Sharpe ratio was comparable to that of equal weight (0.24 against 0.23), although under the common protocol it still exceeded equal weight in log growth in its original test period. In our runs, Adaptive DDPG's reported level was also reached by untrained networks under the sales rule hard-coded in its test environment. The ensemble strategy was matched by equal weight under the same turbulence rule (1.19 against at most 1.18).
- **Not established.** The Relation-Aware Transformer remained ahead without test-period checkpoint selection, but it can use leverage and short positions that its 1/N cannot, and the source of its advantage was not identified. Practical DRL's small advantage (about 2 percentage points per year) could not be attributed to training (the untrained share varied from −1.6 to 1.3 across seeds) and was indeterminate in each of three windows once costs were charged. In the public notebook of HARLF, the meta-agent is trained on data that include the test period.

A pre-registered untrained-policy check attributed the advantages of WaveCorr and the Relation-Aware Transformer to the trained policies rather than their initialization; because both initialize to equal weight, the check shows that the advantage appeared after training but does not identify its source. Figure 7.1 summarises the twelve papers at the three levels.

**2. In the code we ran, a reproduced number was not sufficient evidence of learned allocation.** Both full reproductions are among the explained cases above. FinRL reproduced its claimed advantage over the Dow Jones Industrial Average, yet none of its four algorithms retained an advantage over equal weight under a common protocol; in exploratory diagnostics, two had become fixed-weight portfolios and one behaved like its untrained initialization. Two of three official environments did not charge the transaction cost they were configured with. None of this was visible in the reported return or Sharpe ratio.

**3. Checks that need no learning revealed each of these problems.** Equal weight on the same assets and dates (FinRL, Markowitz Meets Bellman), equal weight under the environment's own rules (the ensemble strategy), equal weight along the policy's exposure path and a second initial holding (the author's system), an untrained policy with the same seed (Adaptive DDPG), injected trades to check the cost (FinRL, AlphaMix+) and a date check of the inputs (WaveCorr). None requires retraining. We propose them, ordered by the three questions, as a minimum checklist (Table 6.1) with a reference scorer and validity checks (Appendix A); the checklist was derived from these cases and has not been validated on others.

**4. For most papers, the question cannot yet be asked.** In the main sample, 31 of 52 papers exited at the code-availability stage. In a further sample from a recorded search, 7 of the 169 records in scope whose full text we could read linked author code (one borderline). These counts describe what a reader can find, not what exists.

**Scope.** These conclusions concern the twelve code bases we ran, selected by availability and partly sharing the FinRL code lineage; they establish that these failure modes occur in released code, not how often. Most analyses of causes are exploratory, and hyperparameters were not retuned. They do not show that any paper's numbers are wrong or that RL cannot outperform equal weight. The author's own system, which motivated the study and whose test return was +8.73% (Sharpe ratio 2.60), failed two of these checks: a second initial holding lowered the return to +2.86%, and in a held-out period evaluated once it returned −0.32% against +2.03% for equal weight along its exposure path.

---

## 초록 마지막 단락 (대응 수정안)

> In the code we ran, no advantage over equal weight was established as learned allocation: it was absent, matched by a hard-coded rule, dependent on a data error, or of undetermined source. A reproduced number or a higher return than an index was therefore not sufficient evidence. These findings concern the code bases examined, several of which share one code lineage; they show that such failure modes occur in released code, not how often. We propose a minimum checklist of checks that need no learning, ordered by the three levels and derived from these cases, which has not been validated on others.

## 바뀌는 점 요약 (한국어)
- 7.1을 "질문 → 결론 4개(굵은 한 문장 + 근거) → 범위 한 단락"으로 재구성.
- 결론 1: 우위를 보인 6편을 "학습 없이 설명됨 3(WaveCorr·Adaptive DDPG·앙상블)"과 "출처 미확인 3(RAT·Practical DRL·HARLF)"으로 나눔. 사전 등록 C.5 판정(WaveCorr·RAT는 학습된 정책에서)을 문장에 남김.
- 결론 3: 각 대조군이 어느 사례에서 문제를 드러냈는지 명시. '평균 비중 고정'은 결정적이었던 사례가 없어 뺌. "minimum standard" 대신 "minimum checklist … not validated".
- 결론 4: 분모를 435 → 선별 범위 안·전문 확인 169로 정정.
- 범위: 저자 시스템이 실제로 실패한 점검 두 가지만 적음.
