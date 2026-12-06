# 365위 실행 재현 결과 (시드 0, 사전 판정 1회, 2026-12-06)

사전 등록: `notes/rank365_repro_prereg.md`. 판정 출력: `replication/rank365/verdict.json`. 원자료: `replication/rank365/run_log.txt`, `best_stock.json`, `best_stock.out`, `timeline.txt`, `pip_freeze.txt`(서버 `~/r365/logs/`에서 복사, 크기 일치 확인).
대상(서지 정정, 아래 끝 절): Qiu, Liu, Lee, "The Design and Implementation of Quantum Finance-based Hybrid Deep Reinforcement Learning Portfolio Investment System", *J. Phys.: Conf. Ser.* 1828 (2021) 012011.

## 1. 사전 판정
- **종합: N(미재현).** 자료 기준점은 기계 판정상 "자료 불일치"다. C1(우리 QFPIS-1 > 우리 Best stock)은 참이다.

| 대상 | 보고값(SR) | 우리 값(현 코드 √252) | 차이 | 분류 |
|---|---|---|---|---|
| QFPIS-1(시험 구간) | 1.6132 | 3.9226 | +2.31 | 미재현(문턱 0.25 밖) |
| Best stock(기준점) | 0.2727 | 0.7903(NZDCHF) | +0.52 | 자료 불일치(0.02 밖) |

- 같은 실행의 다른 출력(판정에 안 씀): 최대 낙폭 0.092, 최종 자산 2.141.

## 2. 판정 뒤에 안 사실: 샤프 연율화 상수가 출판 뒤 바뀌었다 (사후, 판정 불변)
- 저장소 커밋 b98c627(2022-08-21, "Fix cuda bug and sharpe ratio calculcation")이 `environment/QF_env*.py`의 `sharpe(freq=30)`을 `freq=252`로 바꿨다(직전 커밋 7ffd7bd, 2020-12-18과 diff로 확인). 논문(2021)은 √30 연율화로 계산됐다.
- 사전 등록 §0의 "SR = √252 × …"는 출판 뒤 바뀐 코드를 읽은 것이다. 커밋 메시지가 이를 알리고 있었는데 보지 못했다(사전 등록 단계 누락, 운영 기록).
- **사후 환산(√30/√252 = 0.34503을 곱함):**

| 대상 | 보고값 | 우리 값(√30 환산) | 차이 |
|---|---|---|---|
| QFPIS-1 SR | 1.6132 | 1.3534 | −0.260(부분 문턱 0.25를 0.010 넘음) |
| Best stock SR | 0.2727 | 0.2727 | 0.000 |
| Best stock 최종 자산(fPAV) | 1.1597 | 1.1597 | 0.000(심사자가 논문 표 1에서 확인) |
| QFPIS-1 최종 자산 | 2.7659 | 2.141 | 낮음 |
| QFPIS-1 최대 낙폭 | 7.2% | 9.2% | 나쁨 |

- 판정은 바꾸지 않는다. 사전 등록 정의(Δ +2.31)로도, 논문 정의 사후 환산(Δ −0.26)으로도 N이다. 다만 논문 정의로는 **문턱 바로 밖(0.01 차이)**이고 시드 하나다.

## 3. 냉정한 해석
- **기준점은 사실상 정확히 재현됐다.** 논문 정의로 SR과 최종 자산이 모두 넷째 자리까지 같다. 따라서 자료·시험 구간·평가 경로는 논문과 같다. (처음 쓴 판의 "논문의 Best stock은 다른 방식이나 자료로 계산됐을 것", "차이의 출처를 가를 수 없다"는 틀렸다.)
- **같은 정의로 비교하면 우리 QFPIS-1은 보고값보다 낮다**(1.35 vs 1.61). 처음 판의 "높은 쪽으로 벗어났다"는 정의가 다른 값끼리 비교한 것이다.
- 남는 차이는 실행 쪽 요인(시드, 시험 단계 행동 표본추출, 라이브러리 버전)에서 온다. 셋 중 무엇인지는 가를 수 없다. 시드 하나, 확률적 시험이므로 0.01 차이로 문턱 밖이라는 것은 약한 증거다.
- 우리 실행이 고장났다는 증거는 없다(100 에피소드 완료, 예외 없음, 기준점 정확 일치).

## 4. 탐색적 관찰: 환경의 수익 계산 (판정과 무관, 사전 등록에 없음, 심사자가 코드·CSV로 확인, 별도 재검증 전에는 논문에 쓰지 않음)
행 번호는 저장소 b98c627 기준.
- (a) **가격 상대값이 2일짜리이고 방향이 반대다.** CSV는 최신 날짜가 위이고 `environment/data.py` L68의 `[::-1]`로 시간순이 된다. 창은 `data[:, step:step+3]`(L83)이다. `QF_env.py`·`QF_env_1.py` L89의 `y = close[창 첫날]/close[창 끝날] = C[s]/C[s+2]`이다. 논문 식 (2)는 `v_{t+1}/v_t`(하루, 매수 방향)다. 심사자 계산으로 고정 비중 최종값 0.9975·C₁C₂/(C₄₀₇C₄₀₈)이 9종목 best_stock.json 값과 넷째 자리까지 맞았다. NZDCHF는 이 구간 실제 매수 후 보유가 0.93(하락)인데 표 1은 1.1597이다. 즉 표 1의 "Best stock"은 통상의 매수 후 보유가 아니다.
- (b) **이미 지난 움직임이 보상에 들어간다.** 보상 C[s]/C[s+2]의 한 인자(C[s]/C[s+1])는 행동을 고르기 전에 실현됐고, 상태(종가/시가)로 사실상 관측된다. "미래 정보"라기보다 "시점 어긋남"이다.
- (c) **QPL+1 행동**: `QF_env_1.py` L105–106은 조건을 일 s의 고가·저가로 보고(논문 식은 t+1일), QPL1 = k·당일 종가(k ≈ 1.0048)라 조건 성립 시 알려진 배수가 수익에 붙는다.
- **말할 수 없는 것:** 학습된 정책이 이 어긋남을 실제로 이용했는지(측정 안 함), 논문의 1.61이 이 때문인지, 의도가 있었는지.

## 5. 한계
- 시드 하나(0). 저자는 시드·반복을 밝히지 않았다(논문은 단일 실행 표로 보인다).
- 주 수치의 연율화 정의가 출판 뒤 바뀌었다. 판정은 현 코드 정의, √30 환산은 사후다.
- 라이브러리 버전은 논문 시기 기준으로 우리가 골랐다. protobuf 3.20.3을 더했다.
- C1은 배율이 양쪽에 같이 곱해지므로 환산 뒤에도 참이다. 다만 기준점이 §4(a)에 따라 통상의 매수 후 보유가 아니다.
- 사람 작업 시간을 기록하지 않았다(상위 §3.7 위반, 공통 한계).
- 논문의 시험 시작은 "July 2019"이고 코드 창은 2019-06-25부터다(사소).

## 6. 계산 시간(서버 `timeline.txt`)
- 환경 설치 약 2분, 시험 실행 44초(첫 시도는 래퍼 import 경로 오류로 2초 만에 실패, 수정 후 재시도).
- 본 실행(학습 100 에피소드 + 시험) 21:07:56–21:50:40, **약 43분**(CPU). 기준점 계산 3초. 273 실행과 같은 기계에서 동시에 돌았다.

## 7. 쓰면 안 되는 주장
- 논문이 틀렸다거나 조작됐다.
- 우리 실행이 보고보다 좋다(정의를 맞추면 낮다).
- 논문 정의로 환산하면 P였다(0.26 > 0.25이고, 환산은 사후다).
- 환경의 시점 어긋남이 보고 성과의 원인이다(측정 안 함).

## 8. 논문 문장(영어 초안용)
"Running the authors' public notebook for QFPIS-1 end to end (training and test in one process, seed 0, CPU, library versions contemporary with the paper) did not recover the reported test-period Sharpe ratio. The public code's Sharpe function was revised after publication (annualisation factor √252 instead of √30); under the current definition we obtained 3.92 against 1.61 reported, and under the earlier definition 1.35, just outside the pre-specified tolerance of 0.25 (final portfolio value 2.14 against 2.77). Under the earlier definition, the best-single-asset benchmark computed in the repository's environment matched the reported values exactly (Sharpe ratio 0.2727, final value 1.1597), indicating that the data and evaluation path coincide with the paper's; the remaining gap therefore arises from the run itself (seed, stochastic action sampling at test time, library versions), which a single run cannot separate."

## 반박 검토 (2026-12-06, 독립 에이전트)
- 판정 계산은 사전 등록과 일치(파싱 값·문턱·종합 규칙). 기준점을 4특성 환경(QF_env)으로 계산한 것은 결과에 영향 없음(행동 0의 수익식 동일, 시작 위치·스텝 동일).
- 처음 판의 기준점 해석·방향 서술·영어 문장이 틀렸음을 지적 → 위 §2–§3, §8로 교체. 주장 핵심(커밋 b98c627의 freq 변경, 0.7903×0.34503 = 0.2727)은 직접 확인했다. fPAV 1.1597의 논문 표 값과 §4의 CSV 계산은 심사자 확인이며 직접 재확인하지 않았다.
- 판정 N 유지. 다만 논문 정의로는 문턱 바로 밖이므로 수치와 함께 적을 것.

## 서지 정정 (2026-12-06)
- 사전 등록 노트의 대상 제목("Quantum finance portfolio investment system")은 출판사 페이지(iopscience, doi:10.1088/1742-6596/1828/1/012011) 제목과 다르다. 실제 제목은 위 머리말의 것이고, 저자는 Yitao Qiu, Rongkai Liu, Raymond S T Lee다. DOI·권·번호가 같으므로 대상은 같다. 판정에는 영향이 없다. 사전 등록 노트는 고치지 않는다.
