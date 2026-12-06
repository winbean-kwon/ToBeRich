# 76위 실행 재현 결과 (시드 68, 사전 판정 1회, 2026-12-06)

사전 등록: `notes/rank76_repro_prereg.md`(수정 A1–A10 포함). 판정 출력: `replication/rank76/judge.json`. 원자료: `replication/rank76/results_seed68.json`.

## 1. 사전 판정
- **종합: N(미재현).** 자료 기준점은 "자료 불일치"다. C1(양자 > MVO)은 성립하지 않는다.

| 대상 | 보고값 | 우리 값(평균 샤프, 7접힘) | 차이 | 분류 |
|---|---|---|---|---|
| 동일 비중(SPO) | 0.4375 | 0.457 | +0.020 | 일치(0.02 이내) |
| MVO(SPO) | 0.5919 | 0.558 | −0.034 | 불일치 |
| 양자 DDPG-60(DPO) | 0.7281 | −0.412 | −1.14 | 미재현 |
| 양자 DQN-60(DPO) | 0.6537 | −0.267 | −0.92 | 미재현 |

- **2차(비용 0.15% 포함, A3):** 양자 DDPG −0.644, 양자 DQN −0.500. 둘 다 미재현이다.
- **서술:**
  - MVO(DPO)는 0.503이다. MVO-DPO 기준으로 본 C1도 성립하지 않는다.
  - 고전 MAIN 설정(대응 행 없음)은 DDPG 0.479, DQN 0.286(DPO)이다.
  - 괄호 값 확인: 동일 비중의 접힘 간 표준편차(ddof 0)는 0.533, 표준편차(ddof 1)는 0.576, IQR은 0.576이다. 어느 것도 0.6558과 0.01 이내로 맞지 않는다. 그래서 괄호 값이 무엇인지 판별할 수 없다.

## 2. 냉정한 해석
- **공개 코드를 우리 조건에서 실행하면 보고된 양자 결과가 나오지 않는다.** 우리 조건은 시뮬레이터, 시드 68, 비용 없음, 2026-12 yfinance 자료다.
  - 차이는 사전 문턱(0.25)의 약 4배다.
  - 부호도 반대다. 보고값은 양수이고 우리 값은 음수다.
- **우리 실행이 고장났다는 증거는 찾지 못했다(반박 심사).**
  - 기록된 할당과 가격 자료로 DPO 샤프를 따로 다시 계산했다. 두 양자 모델의 14개 접힘이 소수 셋째 자리까지 모두 일치했다.
  - 할당 합은 모두 1이다. 로그에는 NaN, 경고, 예외가 없다.
- **할당이 극단적이다.** 다만 이것은 공개 코드 설계(출력을 그 합으로 나누고, −1에서 자른 뒤 다시 정규화)에서 나온 결과다(탐색적).
  - 총 레버리지 중앙값이 2–4배이고 최대 8.3배다.
  - 음수 비중이 약 45%다.
  - 재조정 한 번의 회전율이 2.1–4.8이다.
  - 이웃한 재조정의 할당끼리 상관이 0.14–0.26으로 낮다.
- **같은 할당을 무작위로 섞으면 평균 샤프가 0.23±0.25다(탐색적, 판정 아님; `replication/rank76/exploratory/c.py`).**
  - 보고값 0.73과 0.65는 이 분포의 상위 약 3–4%에 든다.
  - 우리 값은 평균에서 약 2.5 표준편차 아래다.
  - 즉 정책 출력이 잡음에 가깝고, 결과가 실행 조건에 크게 흔들린다는 뜻으로 읽힌다.
- **고전 DDPG는 7접힘 중 4개에서 사실상 동일 비중으로 무너졌다.** 그래서 고전 대 양자 비교는 정보가 없다.

## 3. 한계
- **QPU 대 시뮬레이터:** 논문(4.4절)은 학습을 모두 잡음 없는 상태벡터 시뮬레이터에서 했고, 학습된 회로를 IBM Eagle r3 QPU에서 추론으로 실행했다(10,000샷)고 적는다. 그 목적은 하드웨어 지연 시간 측정이라고 적는다. 표 5.1의 'IBM Eagle r3 QPU' 각주(3)는 실행 시간 열에만 붙어 있다. **샤프가 QPU 추론에서 나왔는지 시뮬레이터에서 나왔는지는 논문에 명시되어 있지 않다.** (탐색적 관찰: 양자 DDPG의 클라우드 작업 시간 23분을 호출당 약 12초로 나누면 약 115회다. 이는 30일 재조정 시점 수와 비슷한 규모라, QPU 추론으로 시험 구간을 평가했을 가능성과 맞는다. 확인된 사실은 아니다.) 우리는 학습과 추론을 모두 상태벡터 시뮬레이터로 했다. 보고 샤프가 QPU에서 나왔다면 이것이 남은 원인 가운데 가장 크다. 샷 잡음을 넣는 것은 코드 변경이라 사전 등록 범위 밖이다. 저자 문의 질문 4로 확인한다.
- **자료:** 논문 본문은 기간을 2011년 8월~2025년 9월로 적는다. 이것은 config와 같고 약 3,540 거래일이므로, 논문의 "5049"와는 맞지 않는다. 따라서 A1의 "접힘 경계가 다를 것"이라는 예상은 근거가 약하다. 수정주가 개정이 더 그럴듯한 원인이다.
- **동일 비중 일치의 증거력:** 0.02 일치는 약한 증거다. 시작이나 끝을 옮기면 동일 비중 평균이 0.28–0.78 범위에서 움직인다(탐색적, `b.py`).
- **시드 하나:** 68은 코드 기본값이라 논문도 같은 시드를 썼을 수 있다. 그래도 플랫폼 차이가 x/sum(x)에서 커지므로 같은 궤적은 기대할 수 없다.
  - 추가 시드(서술용, 판정 뒤 실행, 판정 불변. 7접힘 평균 샤프, 30일 재조정, 비용 없음):
    - 양자 DDPG-60: 68 −0.412 / 69 0.512 / 70 −0.062 / 71 0.099 / 72 0.234 → 범위 −0.41~0.51
    - 양자 DQN-60: 68 −0.267 / 69 0.749 / 70 −0.043 → 범위 −0.27~0.75. 71·72는 실행하지 못했다(서버 디스크 부족으로 중단).
    - 시드 69의 양자 DQN(0.75)은 보고값 0.65보다 높다. 시드 사이 차이가 커서 실행 한 번(우리 것이든 저자 것이든)은 방법에 대해 어느 방향으로도 약한 증거다. 무작위 섞기 대조의 표준편차 0.25와 같은 규모다.
    - 출력: `replication/rank76/out/seed69`–`seed72`(2026-12-06 확인).
- **라이브러리:** statsforecast 2.1.1(고정 안 됨)이 만든 ARIMA 예측이 정책 입력으로 들어간다. 버전 차이가 원인 후보다. 반면 diff_method='best'는 시뮬레이터에서 parameter-shift와 같은 기울기라 영향이 작다.
- **비용:** 비용 보정은 하한이다. 매일 같은 비중을 유지하는 구조라 실제로는 매일 재조정하는 셈인데, 비용은 30일마다만 붙였다.

## 4. 쓰면 안 되는 주장
- 논문이 틀렸다거나 조작됐다.
- 양자 이점이 반박됐다.
- QPU나 자료 차이가 원인이다.
- 고전 모델이 양자보다 낫다.
- 비용 포함 수치가 논문 결과의 재현이다.
- 무작위 대조 결과를 판정처럼 쓰는 것.

## 5. 논문 문장(영어 초안용)
"Executing the authors' public code (seed 68; statevector simulation for training and inference; no transaction costs, as in the public code) on data retrieved from the same source for the stated period, we did not recover the reported Sharpe ratios of the 60-parameter quantum agents: the seven-fold mean Sharpe ratio under 30-day rebalancing was −0.41 (quantum DDPG) and −0.27 (quantum DQN), against 0.73 and 0.65 reported, and neither exceeded our mean–variance benchmark (0.56). The deterministic equal-weight benchmark agreed within 0.02, whereas the mean–variance benchmark differed by 0.03. Because the paper reports deploying the trained circuits to quantum hardware for inference without stating whether the reported Sharpe ratios come from that deployment or from simulation, and because our run used a simulator, different library versions and a single seed, this shows that the public code does not recover the reported figures under these conditions; it does not establish that the reported figures are incorrect."


## 정정 (2026-12-06)
- 처음 쓴 판에는 "표 5.1의 양자 행은 IBM QPU 추론 결과다(논문 본문과 부록)"라고 적었다. 원문을 다시 보니 QPU 각주는 실행 시간 열에만 붙어 있고, 샤프의 출처는 명시되어 있지 않다(부록 A.1의 "Number of shots per QPU circuit evaluation: 10,000"은 설정값일 뿐이다). 사전 등록 §0의 "분명하지 않다"가 맞다. 위 한계 문장과 논문 문장을 고쳤다. 판정은 바뀌지 않는다.
