# 365위 실행 재현 결과 (시드 0, 사전 판정 1회, 2026-12-06)

사전 등록: `notes/rank365_repro_prereg.md`. 판정 출력: `replication/rank365/verdict.json`. 원자료: `replication/rank365/run_log.txt`, `best_stock.json`, `best_stock.out`, `timeline.txt`, `pip_freeze.txt`(서버 `~/r365/logs/`에서 복사, 크기 일치 확인).

## 1. 사전 판정
- **종합: N(미재현).** 자료 기준점은 "자료 불일치"다. C1(우리 QFPIS-1 > 우리 Best stock)은 참이다.

| 대상 | 보고값(SR) | 우리 값 | 차이 | 분류 |
|---|---|---|---|---|
| QFPIS-1(시험 구간) | 1.6132 | 3.9226 | +2.31 | 미재현(문턱 0.25 밖) |
| Best stock(기준점) | 0.2727 | 0.7903(NZDCHF) | +0.52 | 자료 불일치(0.02 밖) |

- 같은 실행의 다른 출력(판정에 안 씀): 최대 낙폭 0.092, 최종 자산 2.141(시작 1).
- 우리 값이 보고값보다 **높은 쪽으로** 벗어났다. 그래도 사전 규칙상 |Δ| > 0.25이므로 미재현이다.

## 2. 냉정한 해석
- **공개 노트북을 우리 조건(시드 0, CPU, 2020년 말 라이브러리 버전)에서 그대로 돌리면 보고된 SR 1.61이 나오지 않는다.** 나온 값은 3.92다.
- **기준점도 안 맞는다.** 우리 Best stock은 0.79이고 보고값은 0.27이다.
  - 우리 9종목 가운데 SR이 0.27에 0.02 이내로 가까운 종목은 없다(가장 가까운 것은 NZDUSD 0.117). 그래서 종목 선택 규칙(최종 자산 vs SR) 차이로는 설명되지 않는다. 최종 자산 대신 SR로 골랐다면 USDCHF 0.955다.
  - 즉 논문의 Best stock은 저장소 환경(우리가 쓴 것)과 다른 방식이나 다른 자료로 계산됐을 가능성이 높다. 사전 등록 §6에 적은 한계가 실제로 나타났다.
  - 기준점이 안 맞으므로, 자료·평가 계산이 논문과 같다는 확인이 없다. 차이가 방법에서 왔는지 평가 계산에서 왔는지 가를 수 없다.
- **우리 실행이 고장났다는 증거는 없다.** 학습 100 에피소드가 모두 끝났고(평균 보상이 0에서 2.2로 오름), 시험 405스텝 출력이 정상 형식이며, 로그에 예외가 없다.
- **탐색적 관찰(판정과 무관, 검증 안 함):** 외환 9종목, 수수료 0.25%에서 약 16개월 만에 자산 2.14배, SR 3.9는 외환 전략으로서 이례적으로 높다.
  - 시험 환경(`environment/QF_env_1.py`)은 행동 1(QPL+1)을 고르면, 당일 고가·저가 사이에 QPL+1이 있을 때 수익을 `QPL+1 / 종가`로 매긴다. 체결 시점과 기준 가격의 시간 순서가 일반적인 매매 시뮬레이션과 다를 수 있다.
  - 다만 자료를 뒤집는 처리(`data[::-1]`)와 창 인덱스(0, −1)의 시간 방향을 끝까지 따라가 보지 않았다. **미래 정보 사용이라고 말할 근거는 아직 없다.**
- **시드 하나, 시험 행동도 표본추출이다.** 같은 코드를 다른 시드로 돌리면 값이 크게 움직일 수 있다. 실행 한 번은 방법에 대해 어느 방향으로든 약한 증거다.

## 3. 한계
- 시드 하나(0). 저자는 시드를 밝히지 않았다.
- 라이브러리 버전은 요구 사항 파일이 없어 논문 시기 기준으로 우리가 골랐다. protobuf 3.20.3을 더했다(설치 문제, 기록됨).
- 기준점 계산 코드가 저장소에 없어 우리가 만든 것이다(사전 등록 §6). 실제로 0.52 어긋났다.
- 사람 작업 시간을 기록하지 않았다(상위 §3.7 위반, 다른 표본과 같은 공통 한계).

## 4. 계산 시간(서버 `timeline.txt`)
- 환경 설치 16:49–16:51(약 2분), 시험 실행 44초(첫 시도는 래퍼 import 경로 오류로 2초 만에 실패, 수정 후 재시도).
- 본 실행(학습 100 에피소드 + 시험) 21:07:56–21:50:40, **약 43분**(CPU). 기준점 계산 3초.
- 예산 48시간 안이다. 다른 논문 실행(273)과 같은 기계에서 동시에 돌았으므로 시간은 겹침이 있다.

## 5. 쓰면 안 되는 주장
- 논문이 틀렸다거나 조작됐다.
- 우리 값(3.92)이 방법의 실제 성능이다, 또는 방법이 보고보다 낫다.
- 수익 계산 규칙이 미래 정보를 쓴다(확인 안 함).
- 기준점 불일치의 원인이 무엇이다(자료·계산 방식 중 무엇인지 모름).

## 6. 논문 문장(영어 초안용)
"Running the authors' public notebook for QFPIS-1 end to end (training and test in one process, seed 0, CPU, library versions contemporary with the paper) did not recover the reported test-period Sharpe ratio: we obtained 3.92 against 1.61 reported. The buy-and-hold anchor also disagreed (best single product 0.79 against 0.27 reported); because the repository contains no code for this benchmark, we computed it in the repository's own environment, so the disagreement indicates that our evaluation does not match the paper's, and the source of the difference in the main figure cannot be isolated. The result is from a single seed, and the test-time policy samples its actions."

## 반박 검토
(아래에 추가)
