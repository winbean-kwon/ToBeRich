# 연구 질문 재구성 초안 — 2026-12-07 반영 완료(제목 1번)

> 반영 시 바꾼 점: 논지 문장의 "the comparisons ... were mostly absent from the papers" 절은 넣지 않았다. 표 5.4에서 WaveCorr·HARLF·RAT는 동일 비중 계열 비교군이 있어 사실과 어긋날 수 있다.

작성 2026-12-07, 반박 심사 1회 반영. 본문(abstract.md, ch1, ch7)은 아직 바꾸지 않았다. 사용자가 승인하면 영어판·한글판에 함께 반영한다.

## 0. 무엇을 바꾸나

지금 원고의 가장 강한 메시지는 7.1의 "재현된 숫자도, 더 높은 수익도 학습된 배분을 보여 주지 못했다"이다. 그런데 초록은 이 메시지 없이 퍼널 숫자부터 나열하고, 기여 목록 네 개도 한 줄로 이어지지 않아 사례 모음처럼 읽힌다.

재구성은 새 결과를 만들지 않는다. 이미 있는 결과를 세 단계(코드로 다시 만들 수 있나 → 같은 조건의 1/N보다 나은가 → 그 우위가 학습에서 오는가, 탐색적)에 맞춰 다시 배치한다. 6.3절 점검표와 7.1의 읽기 순서와 같은 축이다.

**반박 심사에서 버린 것:** RQ4(우위의 출처)를 연구 질문 목록에 넣는 안. 결과를 본 뒤 질문을 만든 것으로 읽히고, 문장이 답을 전제하며, WaveCorr(자료 어긋남)·HARLF(시험 구간 포함 학습)는 "학습이 필요 없는 성질"에 들어가지 않는다. 대신 RQ 뒤에 탐색적 서술 단락을 둔다.

## 1. 한 문장 논지 (초록 마지막 단락, 7.1)

> In the code we ran, neither a reproduced number nor a higher return than a market index was sufficient evidence of learned allocation; the comparisons that exposed this, with equal weight under the same conditions and with allocations that need no learning, were mostly absent from the papers.

## 2. 제목 후보 ([check: title] 대체)

1. **Beyond the Reported Sharpe Ratio: Reproducing Reinforcement-Learning Portfolio Methods from Their Official Code**
2. Running the Official Code of Reinforcement-Learning Portfolio Methods: Reproduction, Comparison with Equal Weight, and Policy Diagnostics

1번은 짧고 메시지가 있다. 2번은 가장 정확하지만 길다. ("Reproduced, but Learned?"는 12편 중 재현이 2편뿐이라 전제가 틀려 버렸다.)

## 3. 1.2 연구 질문 (수정안)

RQ1–3은 그대로 두고, 앞에 한 문장, 뒤에 한 단락을 더한다.

앞:
> The questions follow three levels of evidence for a reported advantage: whether the authors' code regenerates it, whether it exceeds equal weight under the same conditions, and, as an exploratory description, whether it comes from learned decisions. Before these, we ask how often the first level can be attempted at all.

뒤(RQ 목록 다음, 기존 "case-level" 단락 앞):
> After the confirmatory results, we also describe what the policies behind observed results do, for example whether their weights change over time or differ from those of an untrained network with the same seed. These descriptions were designed after the first results were known and are exploratory.

## 4. 초록 (수정안)

> Reinforcement-learning (RL) portfolio methods are often reported to outperform market indices. We ask whether the official code of published methods regenerates the reported result, whether the result exceeds an equal-weight (1/N) portfolio of the same assets under the same conditions, and, in exploratory analyses, whether any remaining advantage comes from learned decisions. The question was motivated by the author's own RL allocation system for 44 cryptocurrency pairs, whose test Sharpe ratio of 2.60 against 0.26 for equal weight did not survive further checks: thirteen of sixteen training seeds had a negative Sharpe ratio in validation, about two thirds of the test log growth came from the portfolio held at the start of the evaluation, and in a held-out period evaluated once under a pre-registered rule the policy fell behind equal weight held along its own exposure path.
>
> We followed 69 papers through fixed stages from eligibility to a reproduction verdict and ran the official code of four pre-selected methods and of the eight papers that reached the last stage. In the main sample, 31 of 52 papers exited at the code-availability stage. Of the twelve papers judged, two were reproduced, six partially reproduced and four not reproduced. Both reproductions carry a qualification: in our runs, one advantage depended on two price files misaligned by three trading days, and the other level was also reached by untrained networks under a sales rule hard-coded in the test environment. Two of three official environments did not charge their configured transaction cost. Under a common protocol with costs, several test windows and seeds, none of the re-evaluated methods (for WaveCorr, on date-aligned data) retained an advantage over equal weight. Exploratory diagnostics showed fixed-weight policies, a policy indistinguishable from its initialization, and first-day buy-and-hold positions behind one reported result, none of which the reported summary metrics revealed.
>
> In the code we ran, neither a reproduced number nor a higher return was sufficient evidence of learned allocation. These findings concern the code bases examined, several of which share one code lineage; they show that such failure modes occur in released code, not how often. We propose a minimum checklist ordered by the three levels, derived from these cases, which has not been validated on others.
>
> [check: update the sample counts after the extension of the fixed-frame sample.]

현 초록과 다른 점: (1) 첫 단락에 세 단계 질문(셋째는 "exploratory"), (2) WaveCorr 정렬 자료 명시, (3) 마지막 단락 첫 문장에 논지, (4) 점검표를 세 단계와 연결. 나머지 문장과 한정어는 현 초록 그대로다.

## 5. 1.5 기여 (수정안, 내용 동일·재묶음)

> 1. **Regeneration.** A reproduction funnel with fixed stages and a human-checked code-availability stage, and pre-registered verdicts from the authors' own code, with tolerance bands and comparative criteria fixed before results were seen.
> 2. **Comparison under the same conditions.** A check of whether official environments charge their configured transaction costs and whether training signals respond to them, and a re-evaluation of reproduced methods against equal weight under a common protocol.
> 3. **What the policies do (exploratory).** Descriptions of how policies obtained from released code degenerate (fixed weights, behaviour indistinguishable from initialization, first-day buy-and-hold), and a minimum checklist ordered by the three levels.

## 6. 7장

- 7.1 첫 단락을 세 단계 질문으로 시작하고 끝에 논지 문장을 둔다. 숫자는 그대로다.

## 7. 반박 심사가 남긴 경고 (그대로 기록)

재구성은 읽기 흐름을 개선하지만, 탐색적이고 FinRL 계보에 몰린 셋째 단계를 논지 앞에 세운다. 저널 심사자가 문제 삼는 표본 선택과 작은 n은 해결하지 않는다. 그래서 셋째 단계는 계속 "exploratory"로 표시하고, 우위의 "원인을 특정했다(traced)"는 표현은 쓰지 않는다.
