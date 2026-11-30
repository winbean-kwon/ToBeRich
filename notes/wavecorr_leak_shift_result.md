# WaveCorr 누수 — 이동 폭 시험: 결과 (2026-11-30, 탐색적)

> 사전 등록 `notes/wavecorr_leak_shift_prereg.md`(2c7b89c, 계산 전 커밋·푸시). 스크립트 `replication/wavecorr_leak_shift.py` 등록 뒤 변경 없음. 서버 1회 실행(15회, 각 약 17초). 출력 `replication/wavecorr_leak_shift.json`.

## 1. 사전 판정
- 15회 모두 rc 0. 이번 G0의 g는 앞 시험 G0와 5시드 모두 차이 0.
- **m_1 = 0.60, m_2 = 0.20 → 분류 "혼재"**(m_1 < 0.8). 규칙대로 값만 적는다.

| 시드 | q_1 | q_2 | q_3(앞 FIX) | SR G0 / s1 / s2 | 가중치 변화 s1 / s2 |
|---|---|---|---|---|---|
| 1112 | 0.60 | 0.19 | −0.04 | 1.87 / 1.17 / 0.49 | 0.14 / 0.19 |
| 1113 | 0.60 | 0.21 | −0.02 | 1.87 / 1.17 / 0.52 | 0.14 / 0.18 |
| 1114 | 0.58 | 0.12 | −0.08 | 1.39 / 0.87 / 0.34 | 0.11 / 0.14 |
| 1115 | 0.60 | 0.20 | −0.01 | 1.68 / 1.06 / 0.48 | 0.12 / 0.16 |
| 1116 | 0.61 | 0.22 | 0.01 | 1.95 / 1.23 / 0.56 | 0.14 / 0.18 |

- 앞 시험의 사전 분류("크게 의존")는 그대로 두고, 이 결과를 병기한다.

## 2. 냉정한 해석
- 이동 폭 0·1·2·3에서 q는 1.00 → 0.60 → 0.20 → −0.02로 서서히 줄었다.
- **설계 한계(반박 심사 지적, 사후 인식):** 사전 등록은 "누수라면 1과 2 사이에서 급격히 꺾인다"는 전제로 짜였다. 그런데 이 전제는 처음부터 성립하지 않았다.
  - s = 0에서 보상 당일 값은 입력 창의 끝에서 두 번째 칸에 있고, 정책은 그 위치의 값을 쓰도록 학습되었다.
  - s = 1에서는 같은 값이 맨 끝 칸으로 옮겨지고, r+1 값은 없어진다.
  - 따라서 s = 1의 40% 감소는 당일 정보에 의존하는 정책과 모순되지 않는다. 학습된 입력 관계가 깨진 데 대한 민감성과도 모순되지 않는다.
  - 이 시험은 "정보 유무"와 "위치 변화"를 분리하지 못했다. 서서히 줄어든 모양은 어느 가설에도 반대 증거가 아니다.
- 서술 비교(판정 아님): 일별 가중치 변화가 비슷한 수준에서 비교하면 다음과 같다. s = 2(변화 0.14~0.19)의 손실은 약 80%이고, PL1(변화 0.17~0.20)의 손실은 24~38%다. 같은 크기로 배분을 흔들었을 때, 당일 정보가 빠진 쪽의 손실이 더 크다. 다만 종목도 비중도 다르므로 이 비교는 약하다.
- 종합하면 이렇다. 재현된 우위는 MRU·SJR.B의 어긋난 입력에 크게 의존한다. 두 종목 입력을 어느 폭으로 옮겨도 우위가 줄고, 정렬하면 사라진다. 그러나 그 의존이 "보상 당일 정보" 때문인지, "학습된 입력 관계가 깨진 것" 때문인지는 이 시험들로 가릴 수 없다.
- 남은 결정적 질문은 "날짜를 맞춘 데이터로 학습해도 우위가 나오는가"다. 이것은 재학습으로만 답할 수 있다(5시드, 서버 CPU 약 13시간).

## 3. 한계
- 추론 시험이다(재학습 없음). 대상 1개, 시드 5개, 사후 발견, 시험 세 개를 순서대로 설계했다(앞 결과를 보고 다음을 정함).
- s = 1에서 당일 정보는 학습 때와 다른 창 위치에 놓이므로, 정보 유무와 위치 변화를 분리하지 못한다(설계 한계, 사후 인식).

## 4. 논문 문안 초안(반박 심사 제안, 적용은 사용자 결정)
- (a) 판정표 WaveCorr 각주: "In our run, the public loader joins the price files by row index, and two of the fifty files are offset by three trading days over the entire test period, so the inputs at each decision date contain same-day returns of these two stocks that are correlated with the other stocks' rewards. When only these two inputs were date-aligned at evaluation, the learned policy's advantage over equal weight disappeared (median retained fraction −0.02 across five seeds); whether the authors' runs included these files is unknown."
- (b) 계보 단락 교체: "Outside this lineage, FRONTIER in a reduced-scope run matched its reported figures and was not examined for the source of an advantage over equal weight, while WaveCorr matched its reported figures, but its advantage was not explained by the policy's average allocation and, in our run, depended on two input files misaligned by three trading days, without which it disappeared at evaluation."
- (c) 한계: "The static leakage checklist examined code only and did not verify the temporal alignment of the data that the code loads; it therefore missed the row-index join in WaveCorr, and similar data-level misalignments in the other targets cannot be excluded."

## 5. 반박 심사(결과 후) 반영
- 분류·수치·날짜 계산 확인됨. "꺾임 예측이 틀렸다"는 문장을 설계 한계로 바꿈(부풀리기 방향 오류 정정). 문안 초안 추가.
