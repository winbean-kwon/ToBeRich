# FinRL 미래 정보 검사의 양성 대조: 불러오기 단계에 넣은 하루 누수 (사전 등록, 2026-12-05)

> 상태: **확정(실행 전).** 사용자가 계획(A)을 승인했다(2026-12-05). 이 문서와 `replication/future_info_check_pc.py`를 함께 커밋한 뒤 맥에서 1회 실행한다. 결과를 본 뒤 기준을 바꾸지 않는다.
> 성격: 이미 낸 FinRL 팔 판정(F1, 10/10 통과)의 **민감도 확인**이다. F1 판정 자체는 바꾸지 않는다. 결과는 표 8.3 칸의 문구와 B.3 문장에만 반영한다.

## 0. 왜 하는가
- 반박 심사는 두 가지를 지적했다(`notes/future_info_check_result.md`).
  - FinRL 팔에는 일부러 넣은 누수를 잡는지 보는 양성 대조가 없다.
  - A2C는 입력 변화에 둔하다. t 뒤 첫 변화가 +1인 경우가 50회 중 12회뿐이다.
- 그래서 "통과"가 누수가 없어서인지, 검사가 둔해서인지 구별되지 않는다. 이번 시험은 알려진 누수를 넣었을 때 같은 검사가 그것을 잡는지 잰다.

## 1. 누수를 넣는 방법
- **불러오기 단계에 넣는다.** FinRL `load_data`가 스냅샷 CSV를 읽은 직후, 종목별로 모든 수치 열을 다음 거래일 값으로 바꾼다. 즉 t일 행이 t+1일 값을 갖고, 마지막 날짜는 버린다. 그 뒤 공분산 계산, 분할, 환경은 FinRL 코드 그대로다. 구현은 `load_data` 실행 중에만 `pandas.read_csv`를 감싸는 방식이다.
- **파일에 넣지 않는 이유:** 검사는 파일에서 t 뒤 날짜의 행만 바꾼다. 따라서 파일 안에 미리 계산된 누수는 원리적으로 잡을 수 없다(B.3에 적은 한계). 이번 대조는 "불러오는 코드가 미래 값을 끌어오는" 경우를 흉내 낸다.
- **자체 시험(등록 전에 이미 봄):** 누수본의 t일 종가가 원래 t+1일 종가와 같은지, t일 공분산이 원래 t+1일 공분산과 같은지 확인했다. 지표만 옮긴 갈래(아래)에서는 종가와 공분산이 그대로인지도 확인했다. 결과는 통과였다.

## 2. 갈래
- **all (판정용):** 모든 수치 열(가격, 거래량, 기술 지표 8개)을 하루 앞당긴다. 공분산도 t+1까지의 값을 쓰게 된다.
- **tech (서술용):** 기술 지표 8개만 하루 앞당긴다. 가격과 공분산은 그대로다. 더 약한 누수에 대한 민감도를 보는 용도이며, 판정에 쓰지 않는다.

## 3. 그대로 두는 것
- 모델: 저장된 A2C·PPO W0 조건 b, 시드 0–4, 10개.
- 날짜: 원래 FinRL 팔의 10개(`replication/future_info_check_finrl.json`의 `dates`).
- 교란: `perturb_lines`의 'mul' 방식, 날짜 i의 잡음 씨앗 NOISE_SEED + i.
- 기준: TOL 1e−6, 반복 관문 1e−7, lag 1.
- 모델별 분류는 `classify_model`을 그대로 쓴다. 10개 날짜 중 하나라도 t의 결정이 TOL보다 많이 바뀌면 "검출"이다.

## 4. 판정 (고정, 갈래 all)
- **P1: 10/10 검출.**
  - B.3에 덧붙일 문장: "The same test detected an injected one-day look-ahead in the loading step for all ten saved A2C and PPO models (positive control)."
  - 표 8.3의 A2C·PPO 칸은 기존 권장 문구를 유지한다: "Passed (inference only; W0, 10 dates; training-time leakage and precomputed indicators not tested)".
- **P2: 1–9개 검출.**
  - B.3에 덧붙일 문장: "The injected one-day look-ahead was detected in [k] of ten models (A2C [a]/5, PPO [p]/5); for the others the test is not sensitive enough to support a pass."
  - 검출이 5/5에 못 미친 알고리즘의 칸은 "Passed (low sensitivity: injected leak detected in [x]/5 models; inference only, W0, 10 dates)"로 쓴다.
- **P3: 0/10 검출(판단 불가 모델 없음).**
  - B.3에 덧붙일 문장: "The test did not detect an injected one-day look-ahead in the loading step, so its pass for FinRL is not informative."
  - 표 8.3의 A2C·PPO 칸은 "Not informative (check did not detect an injected leak)"로 바꾼다.
- 반복 관문을 넘지 못해 판단 불가인 모델이 있으면 그 수를 적고, 나머지로 위 규칙을 적용한다.
- 어떤 경우에도 원래 F1 판정 기록은 지우지 않는다.

## 5. 서술(판정 아님)
- 모델별로 10개 날짜 중 검출된 날짜 수를 적는다(하루치 누수가 날짜 하나에서 잡힐 확률을 가늠하는 값).
- tech 갈래의 같은 표를 적는다.

## 6. 미리 적는 예상
- PPO는 t 다음 결정이 거의 항상 바뀌었으므로 5/5 검출을 예상한다.
- A2C는 둔해서 날짜별 검출률은 낮겠지만, 날짜가 10개이므로 모델 단위로는 대부분 검출될 것으로 예상한다. 예상 판정은 P1 또는 P2다.
- tech 갈래는 공분산이 깨끗하므로 검출이 더 적을 수 있다.

## 7. 한계(미리 적음)
- 넣은 누수는 하루, 그리고 모든 열(또는 지표 전부)이다. 이보다 약한 누수(일부 열, 일부 날짜)에 대한 민감도는 이 결과보다 낮을 수 있다.
- 모델은 깨끗한 자료로 학습했고, 누수는 평가 단계에만 넣었다. 학습 단계 누수의 검출은 여전히 시험하지 않는다.
- 창 하나(W0), 날짜 10개다.

## 8. 실행
- 맥: `PYTHONPATH=.t3env/pylib python3 replication/future_info_check_pc.py run replication/future_info_check_pc.json`(1회, 갈래당 약 5–10분).
- 12-07 24:00까지 끝나지 않으면 "미완"으로 적는다. 결과는 보고 전에 반박 심사를 받는다.
