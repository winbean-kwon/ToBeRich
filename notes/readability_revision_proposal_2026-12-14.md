# 읽기 쉬움 수정안 — 현재 문장과 비교 (2026-12-14)

대상: thesis/en/v2 영어판. 승인되면 한글판(ko/)도 같은 내용으로 고치고 docx 병합 기록에 남긴다.
수치는 바꾸지 않는다. 문장 구조와 용어, 배치만 바꾼다.
★ = 논문 틀을 건드리는 것이라 사용자가 먼저 정해야 함.

---

## 1. ★ 연구 질문을 초록·3.5절·7.1절의 세 질문과 맞추기 (1.2절, 1.3절)

지금은 초록이 "다시 나오나 / 1/N을 넘나 / 학습 덕인가"를 묻는데, 1.2절의 RQ는 "코드가 있나 / 재현되나 / 공통 조건에서 남나"라서 서로 어긋난다. RQ를 초록 쪽에 맞춘다. RQ 번호는 1.2절과 1.3절에만 나오므로 다른 장은 안 바뀐다.

| 현재 | 수정안 |
|---|---|
| **RQ1 (availability).** For how many papers can a reproduction from the released code be attempted at all, and at which stage do the others drop out? | **RQ1 (regeneration).** Does the code released by the authors regenerate the reported result? This includes how many papers can be attempted at all, and where the others drop out. |
| **RQ2 (reproduction).** When the released code is run under its own procedure, does it yield the reported values and support the paper's comparative claim? | **RQ2 (comparison with 1/N).** Does the result exceed an equal-weight portfolio of the same assets under the same conditions, with the cost charged correctly and with several test windows and seeds? |
| **RQ3 (robustness).** For methods reproduced at least in part, does the advantage remain under a common protocol with correctly charged transaction costs, several test windows and seeds, and an equal-weight baseline? | **RQ3 (source).** Is any remaining advantage due to training? |
| The third step, whether an advantage is due to training, is addressed with diagnostics designed after the results were known, and is therefore exploratory. We ask, for example, … | RQ3 is addressed with diagnostics chosen after earlier results were known, so it is exploratory. We ask, for example, … |

1.3절은 RQ 배정만 바꾼다.

| 현재 | 수정안 |
|---|---|
| For RQ1, we collected 73 papers … For RQ2, we ran the official code of twelve papers … For RQ3, we first checked, by injecting trades, … Diagnostics of what the trained policies do were added afterwards and are labelled exploratory. | For RQ1, we collected 73 papers and followed each through fixed stages … (그대로), and ran the official code of the twelve that reached the last stage, with the criteria for a reproduction fixed before each run (Section 4.3). For RQ2, we checked by injecting trades whether three official environments charge their configured cost, and whether the training signals of thirteen implementations respond to it. We then retrained the FinRL agents under a common protocol against daily-rebalanced equal weight, and later two further methods. For RQ3, we examined what the trained policies do, for example whether their weights change over time and whether an untrained network with the same seed does as well. |

이유: 독자가 초록에서 본 질문 세 개가 1장에서 그대로 RQ1–3이 되고, 체크리스트 A ↔ RQ1, B·C ↔ RQ2, D ↔ RQ3으로 바로 이어진다.

---

## 2. 용어 통일

### 2-1. indeterminate / undetermined

5장 분류의 *indeterminate*와 효과크기·부록 A의 *undetermined*는 글자가 거의 같은데 뜻이 다르다.

| 위치 | 현재 | 수정안 |
|---|---|---|
| 5.1.3절, 표 5.3, 5.5절 본문 | *undetermined* / Undetermined | *inconclusive* / Inconclusive |
| A.4 판정 | **Undetermined:** otherwise. | **Not shown:** otherwise. |
| A.5 끝 | an undetermined result says little about smaller advantages | a result of "not shown" says little about smaller advantages |
| 5장 분류(5.1.2, 표 5.2, C.6, 표 7.2) | *indeterminate* | 그대로 |

C.2의 "undetermined"(코드 읽기 기록값)는 일상어라 그대로 둔다.

### 2-2. inertia를 한 번 정의하고 그 말만 쓰기 (3.3절 첫 문단)

| 현재 | 수정안 |
|---|---|
| With α = 0.01 the policy moves only 1% of the way toward its target at each step, so the equal-weight portfolio held on the first day remains largely in place for weeks, and if the market rises in that time the gain is credited to the policy. | With α = 0.01 the policy moves only 1% of the way toward its target at each step. We call this slow adjustment inertia. Because of it, the equal-weight portfolio held on the first day stays largely in place for weeks, and if the market rises in that time the gain is credited to the policy. |

H3 이름 "(small without inertia)"와 3.3절 끝 "had no inertia"는 이 정의로 읽히게 된다. damping은 장치 이름(w_t 식)으로만 남긴다.

---

## 3. "not ahead … in at least 80%" 부정 표현을 긍정형으로

| 위치 | 현재 | 수정안 |
|---|---|---|
| 초록 | Six were not ahead of 1/N on the same assets in at least 80% of our runs. Of the six that were, three advantages came from sources other than training: … | Six were ahead of 1/N on the same assets in at least 80% of our runs. For three of these six, the advantage came from sources other than training: … |
| 1.4절 | Six of the twelve code bases we ran were not ahead of equal weight on the same assets in at least 80% of our runs. Of the six that were, three advantages came from … | Six of the twelve code bases we ran were ahead of equal weight on the same assets in at least 80% of our runs. For three of these six, the advantage came from … |
| 5.9절 | Six papers were not ahead of equal weight in at least 80% of our runs. With any single change of rule, this number lies between five and seven.ᵃ Each of the other six left a question open … | Six papers were ahead of equal weight in at least 80% of our runs. With any single change of rule, this number lies between five and seven.ᵃ Each of these six left a question open … |
| 7.1절 | Six of the twelve code bases were not ahead of equal weight … Of the six that were, three advantages came from sources other than training, and for three the source was not established: | Six of the twelve code bases were ahead of equal weight on the same assets in at least 80% of our runs (Table 5.4). For three of them the advantage came from sources other than training, and for the other three the source was not established: |

5.9절 각주 ᵃ("Seven if Practical DRL is charged costs. Five if …")는 "앞서지 않은 논문 수" 기준으로 쓰여 있다. 앞선 쪽으로 세면 "Five if Practical DRL is charged costs. Seven if …"로 숫자를 뒤집어야 한다. 그래서 각주까지 같이 고친다.

---

## 4. 5장 소제목에서 체크리스트 번호 빼기

체크리스트(표 7.1)는 7장에서 처음 나오는데, 5장 소제목에 "B2", "D1, D3" 같은 번호가 먼저 나온다. 단계 대응은 5장 첫 상자에 이미 말로 적혀 있으므로(Sections 5.2 and 5.8 concern step B …) 소제목에서는 번호를 뺀다.

| 현재 | 수정안 |
|---|---|
| 5.2 Do the implementations charge the configured transaction cost? (checklist B2) | 5.2 Do the implementations charge the configured transaction cost? |
| 5.3 FinRL under the common protocol (checklist C1, C2) | 5.3 FinRL under the common protocol |
| 5.4 What the FinRL policies do (exploratory; checklist D1, D3; details in Appendix C.3) | 5.4 What the FinRL policies do (exploratory) |
| 5.5 Effect sizes and detectable differences (checklist C2) | 5.5 Effect sizes and detectable differences |
| 5.6 … (exploratory; checklist step D) / 5.7 … (exploratory; checklist D2) / 5.8 … (exploratory; checklist B1) / 5.9 … (exploratory; checklist C1) | 괄호는 (exploratory)만 남김 |
| 6.1절: dating the inputs and injecting trades (checklist items B1 and B2), 1/N under the same conditions (C1), … (D1), … (D2), … (D3). Chapter 7 builds the checklist from these checks. | dating the inputs and injecting trades, 1/N under the same conditions, an untrained policy with the same seed, the environment's rules applied to 1/N, and the policy's mean weights held fixed. Chapter 7 builds the checklist from these checks. |

5.4절의 "details in Appendix C.3"은 본문 첫 문장 끝으로 옮긴다.

---

## 5. 5.2절 학습 신호 문단 (숫자가 계속 바뀌는 문단)

| 현재 | 수정안 |
|---|---|
| Of thirteen implementations from eight code lineages, nine had a training signal that responded to the cost (listed in Appendix C.12). Nine of the thirteen are among the twelve judged code bases. The other three judged code bases (Adaptive DDPG, Practical DRL and HARLF) configure no transaction cost, so the check does not apply to them. The remaining four (TradeMaster, the PGPortfolio fork of Li (2024), EarnMore and MASA) are official implementations added to widen the check, which needs no training. In four it did not: three (…) deduct the cost neither in training nor in evaluation, and one (MASA) deducts it in evaluation but not in training. The check shows … | We checked the nine judged code bases that configure a transaction cost. Adaptive DDPG, Practical DRL and HARLF configure none. Because the check needs no training, we added four further official implementations: TradeMaster, the PGPortfolio fork of Li (2024), EarnMore and MASA. Of the nine judged code bases, seven had a training signal that responded to the cost, and two, the FinRL portfolio environment and AlphaMix+, did not. Of the four added implementations, TradeMaster and the PGPortfolio fork responded, and EarnMore (Zhang et al., 2024) and MASA did not. FinRL, AlphaMix+ and EarnMore deduct the cost neither in training nor in evaluation. MASA deducts it in evaluation only. The implementations that responded are listed in Appendix C.12. The check shows … (그대로) |

숫자 확인: C.12 목록 9개 = 판정 대상 7개(RAT, 앙상블, WaveCorr, DeepAries, MARS, Margin Trader, MMB) + 추가 2개(TradeMaster, PGPortfolio). 비용 설정이 있는 판정 대상 = 12 − 3 = 9. 맞음. "eight code lineages"는 빠지지만 다른 곳에서 쓰지 않는다.

---

## 6. 3.3절 끝 문단: 우리 시스템 이야기와 공개 코드 이야기 나누기

| 현재 | 수정안 |
|---|---|
| The start-state effect therefore does not always favour the policy. It raises … In our validation and test periods the market rose early, which added several percentage points. The same test was applied to three published code bases (four implementations): the EIIE and EI3 agents of FinRL's portfolio-optimization environment (code different from the FinRL agents of Chapter 5), WaveCorr and the original EIIE code. Their trained policies had no inertia, and the effect was about the cost of the first rebalancing (Appendix B.3). The Relation-Aware Transformer could not be measured … The effect can be large only for policies that move slowly towards their targets. | (문단 1) The start-state effect therefore does not always favour the policy. It raises … In our validation and test periods the market rose early, which added several percentage points.<br><br>(문단 2) Published policies might have the same problem if they learn inertia. We tested three code bases: FinRL's portfolio-optimization environment with its EIIE and EI3 agents (a different code path from the FinRL agents of Chapter 5), WaveCorr, and the original EIIE code. None of the trained policies had inertia. They moved almost fully to their target at each step, and the start changed their results by about the cost of the first purchase (Appendix B.6). The Relation-Aware Transformer could not be measured … The effect can be large only for policies that move slowly towards their targets. |

"three published code bases (four implementations)"를 없애고 셋을 바로 나열한다. 참조는 8번 항목에 따라 B.6으로 바뀐다.

---

## 7. 5.1.2절 판정 규칙을 항목으로

| 현재 | 수정안 |
|---|---|
| The measure Δ is … A window counts as an *advantage* or a *disadvantage* when at least four of five seeds have Δ of the same sign, and as *indeterminate* otherwise. A method *retains* its advantage if W0 and at least two of the three windows are advantages, *loses* it if W0 or at least half of the windows are disadvantages, and is *indeterminate* otherwise. … In a calibration (Appendix A.5), the rule requiring four of five seeds accepted up to 37% of portfolios without skill. A stricter rule could only make an advantage harder to establish, so it would not turn any result below into a retained advantage. | The measure Δ is … (그대로). Each window is an *advantage* if at least four of five seeds have Δ > 0, a *disadvantage* if at least four have Δ < 0, and *indeterminate* otherwise. A method<br>- *retains* its advantage if W0 is an advantage and so is W1 or W2;<br>- *loses* it if W0 is a disadvantage, or if two or more of the three windows are;<br>- is *indeterminate* otherwise.<br>… (small difference 문장 그대로). This rule is loose. In a calibration it accepted up to 37% of portfolios without skill (Appendix A.5). A stricter rule would only make an advantage harder to establish, so it would not turn any result below into a retained advantage. |

"W0 and at least two of the three windows"(= W0 + 하나 더), "at least half of the windows"(셋 중 둘)를 풀어 쓴 것. 뜻은 같다.

---

## 8. 부록 B 배치

| 위치 | 현재 | 수정안 |
|---|---|---|
| B.1 Data 문단 | 4년 9개월 학습 결과 4문장이 자료 설명 한가운데 있음 | B.5 끝에 별도 단락으로 옮김. 제목 **Longer training period (comparison fixed in advance).** 문장은 그대로 쓰되 B.3 예열을 설명한 뒤라 "(Appendix B.3)" 참조가 자연스러워짐 |
| B.3 | "In published code (pre-registered)."부터 B.3 끝(WaveCorr·원본 EIIE)까지 | 새 절 **B.6 Inertia in published code**로 분리. 첫 문장: "This section asks whether published RL portfolio policies learn the inertia that made the start state matter in our system." 표 B.5와 내용은 그대로 |
| 3.3절, 6.1절, B.2 | (Appendix B.3) — 공개 코드 결과를 가리키는 곳 | 3.3절 끝, 6.1절은 (Appendix B.6). B.2의 "start-state effect of Appendix B.3"는 그대로 |
| 부록 B 머리 문장 | … statistical uncertainty (B.4) and further checks (B.5). | … further checks (B.5) and inertia in published code (B.6). |
| B.1 Designs 문단 | v1–v4를 한 문단에 | v1, v2, v3, v4를 각각 한 줄 항목으로. 표 B.1 2행 "sampling-priority preferences"에 각주: "Each agent's risk preference was set by how often transitions were sampled for training." ※ 원래 구현 확인 필요 |

---

## 9. 부록 C

| 위치 | 현재 | 수정안 |
|---|---|---|
| C.2 | 약 500단어 한 문단 | 문단 1: 방법(그대로 앞 세 문장). 그다음 표 C.0 아래와 같이. 문단 2: "The reading covered code only …"부터 날짜 결합 점검까지(그대로). 문단 3: 결측치 채우기 이야기(그대로) |
| C.4 둘째 문단 | 앙상블 전략의 공개 이후 기간 연장과 난류 지수 변형 네 가지 | C.8 끝으로 옮김. C.4에는 "Further checks of the turbulence rule, including the period after the paper's data, are in Appendix C.8."만 남김. 앙상블 이야기가 5.7절(요약)과 C.8(세부) 두 곳으로 정리됨 |
| 5.8절 | (median retained fraction −0.02; …) | (median retained fraction −0.02, that is, the advantage over equal weight with aligned inputs divided by that with the original inputs; …) ※ 이 정의가 실제 계산과 맞는지 확인 필요 |
| 4.4절 | Excluding the five papers added because their code was known, 40 of 68 papers (59%; …) exited at F1, 34 of them because no official code was found. | Of all 73 papers, 41 exited at F1. The rate leaves out the five papers added because their code was already known. Of the other 68, 40 exited at F1 (59%; …), 34 of them because no official code was found. |

C.2에 넣을 표(안):

| Path found | Code base | Note |
|---|---|---|
| Checkpoint selected on test-period portfolio value | Relation-Aware Transformer | |
| Training on the paper's validation years, test performance logged every epoch | WaveCorr | |
| Same day's open-to-close range in the state used to choose that day's weights | FRONTIER | |
| Model configuration chosen on test performance | AlphaMix+ | Author notebook for SZ50, a market we did not evaluate. No epoch rule is given for DJ30 |
| Missing values filled across assets | AlphaMix+ environment; FinRL preprocessing used by Margin Trader | First rows of training only |
| Universe fixed with later information | Most targets | |

---

## 문체 원칙 (수정안 전체에 적용)

- 한 문장에 하나만 말한다. 괄호 안에 정의를 끼우지 않고 따로 문장을 쓴다.
- 대시(—)와 세미콜론 나열, "notably", "crucially", "it is worth noting" 같은 표현을 쓰지 않는다.
- 숫자를 여러 개 이어 쓸 때는 무엇의 숫자인지 매번 명사를 붙인다.
- 같은 대상은 같은 이름으로 부른다(1/N과 equal weight는 지금처럼 같은 뜻으로 둔다).
