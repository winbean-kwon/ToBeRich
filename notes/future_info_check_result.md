# 실행형 미래 정보 검사 — 결과 (2026-12-05, 진행 중)

> 사전 등록 `notes/future_info_check_prereg.md`(1f21357, 정정 1 b8949b6). 스크립트 `replication/future_info_check.py`.
> **상태: WaveCorr 갈래만 끝남. 사전 판정(`judge`)은 FinRL 갈래가 끝난 뒤 1회 돌린다.** 아래는 원 출력의 기술이다.

## 1. WaveCorr 원 출력 (`replication/future_info_check_wavecorr.json`, 서버 WSL p37, 120회 모두 rc 0)
- 날짜(공통 10개): 2014-01-29, 2014-12-24, 2015-08-10, 2015-11-20, 2016-07-05, 2017-05-10, 2017-06-01, 2018-02-16, 2018-07-20, 2019-04-09.
- 재실행 관문: 바꾸지 않은 데이터의 두 번 실행 차이는 10개 모델 모두 0.0이다.
- **원 데이터: 5/5 모델 검출.** 50개(모델×날짜) 모두에서 t 라벨 비중이 바뀌었다(최대 절대 변화 0.013–0.448). 가장 먼저 바뀐 행은 모두 t−2이고, 사전 등록 5절의 예상과 같다.
- **정렬 데이터: 5/5 모델 통과.** t와 그 이전 모든 행의 변화가 정확히 0이다. 가장 먼저 바뀐 행은 t+1이다.
- 바뀐 행 수가 갈래 사이에서 날짜마다 8씩 다르다. 원 MRU·SJR.B에는 파일마다 7행이 없다(시험 구간 앞에서 3행, 마지막 날짜 뒤에서 4행). 결함과는 무관하다(반박 심사 확인).

## 2. 기술 점검(판정 무관, 반박 심사 지적 뒤 추가)
- 심사 지적: 코드는 체크포인트가 없으면 메시지만 내고 진행하는데, 성공한 실행의 로그를 지워 복원 기록이 없었다.
- 확인 방법: `replication/future_info_check_restore.py`로 모델마다 바꾸지 않은 실행을 1회 더 돌리고 출력을 보존했다(`replication/future_info_check_restore.json`).
- 결과: 10개 모델 모두 "Model restored."가 출력되었고, "does not exist"는 없었다. 비중은 원래 실행이 저장한 `weightsMatrix_.csv`와 최대 절대 차이 0.0이다.

## 3. 반박 심사 요지(결과 뒤, 독립 에이전트)
- 구현에서 결과를 무효로 만드는 결함은 찾지 못했다. t 이하 행 보존, 비교 행 매핑(lag 0), 갈래별 체크포인트(md5 다름)를 확인했다.
- 쓸 수 있는 것: 공개 코드·원 로더·학습된 모델 5개로 날짜 10개를 시험했다. 원 데이터에서는 50/50에서 t일 비중이 바뀌었고, 영향은 t−2 결정부터 나타났다. 날짜를 맞춘 데이터에서는 t 이하 비중이 정확히 같았다.
- 쓸 수 없는 것: 검사의 일반 검출력, 알려지지 않은 결함을 찾는 능력, 정렬된 WaveCorr에 누수가 없다는 말(학습 단계 누수와 행 안에 미리 계산된 값은 보지 못함), 50회를 독립 시험처럼 세는 것(날짜는 모델 간 공유).
- 한계에 더할 것:
  - 원 데이터 검출은 구조상 거의 보장된다. 파일 날짜 대조만으로도 같은 결함이 잡힌다. 모델을 거친 실행이 더하는 정보는 "밀린 값이 실제 결정에 닿는다"는 것이다.
  - 두 갈래는 데이터와 모델이 함께 다르다.
  - 데이터셋 하나(can, 50종목)를 썼고, 날짜는 모델 간 공유된다.
  - 잡음 크기 N(0, 0.01)의 적절성은 확인하지 않았다. 다만 이것은 통과 쪽에만 영향을 주고, 정렬 갈래의 차이는 정확히 0이었다.

## 4. 남은 것
- FinRL 갈래(맥, 시범 학습 뒤) → `judge` 1회 → 고정 문장으로 부록 B.3 사례 표와 표 8.3 칸을 갱신하고, 보고 전 반박 심사를 받는다.

## FinRL 팔과 통합 판정 (2026-12-05, 사전 판정 1회)
- 실행: 맥, A2C·PPO W0 조건 b, 시드 0–4, 날짜 K = 10. 출력 `replication/future_info_check_finrl.json`, 통합 판정 `replication/future_info_check_judge.json`.
- **사전 판정: WaveCorr S1, FinRL F1.**
  - WaveCorr: 원본 5/5 검출, 정렬본 5/5 통과.
  - FinRL: 10/10 통과.
  - 고정 문장: "A2C·PPO(W0, 저장된 모델)는 실행형 미래 정보 검사를 통과했다. 이 검사는 학습 단계의 누수를 검출하지 못한다."
- **원자료 서술:**
  - 10개 모델 모두 반복 차이가 0이었다.
  - t의 결정(lag 1 행)과 그 앞 행의 변화는 모든 날짜에서 정확히 0이었다.
  - t 뒤 첫 변화의 위치는 결정 행 기준 PPO가 +1~+2, A2C가 +1~+19였다.
  - 즉 섞은 값은 모델 입력에 닿았다. 진단으로 a2c_0, 첫 날짜에서 섞은 자료로 비중을 다시 계산하니 t 뒤 최대 0.005가 바뀌었다.
- **냉정한 해석과 한계:**
  - A2C는 t 다음 결정조차 여러 날 동안 바뀌지 않는 경우가 많았다(행동이 잘림 경계에 붙은 것으로 보이나 확인하지 않음). 이런 정책에서는 하루치 누수가 있어도 비중에 드러나지 않을 수 있다. 검사의 민감도는 정책이 입력 변화에 반응하는 정도에 달려 있다.
  - PPO는 거의 항상 바로 다음 결정이 바뀌어, 이 점에서 더 민감한 사례다.
  - 이 검사는 학습 단계의 누수와 행 안에 미리 계산된 값(기술 지표가 어떻게 계산됐는지)은 보지 못한다. DDPG·TD3는 시험하지 않았다.
  - 표 8.3은 A2C·PPO 칸만 "Passed"로 바꾸는 것이 사전 규칙이다. 논문 파일은 사용자가 고친다.

### 반박 심사 (FinRL 팔·통합 판정)
- **코드:** 사전 규칙과 맞다(K = 10, TOL 1e−6, 반복 관문 1e−7, FinRL lag 1). 섞은 값은 모델 입력에 닿는다. 근거는 PPO의 첫 변화가 50회 중 41회에서 +1이라는 점이다. 그러나 **FinRL에는 일부러 넣은 누수를 잡는 양성 대조가 없다.**
- **A2C의 민감도가 낮다.** 첫 변화가 +1인 경우는 50회 중 12회뿐이다. 그래서 A2C의 "통과"는 누수가 없어서인지, 정책이 입력에 둔해서인지 구별되지 않는다. 다만 모델마다 +1인 날짜가 1개 이상 있어, "10개 중 하나라도" 규칙이 민감도를 일부 살린다(탐색적).
- **WaveCorr 원본 검출은 구조상 거의 보장된 결과다.** 논문에서는 "알려진 결함에 대한 양성 대조"로 부르고, 검출력의 증거로 쓰지 않는다.
- **선행 기법:** 퍼뜨림(교란)으로 미래 정보를 찾는 시험은 표준 기법이다. 예로 freqtrade `lookahead-analysis`, PyPI `temporal-leaks`가 있다. arXiv 2607.04958은 이 성질을 비간섭(temporal non-interference)으로 정식화하고, 시험으로 누수를 찾을 수는 있어도 없음을 증명할 수는 없다고 지적한다. 학습 단계 누수에는 정적 분석 연구가 있다(Yang et al., ASE 2022, arXiv 2209.03345). 기여는 "공개된 학습 DRL 모델에 적용했다"로만 주장한다. [check: 인용 전 원문 확인]
- **표 8.3 권장 문구(A2C·PPO):** "Passed (inference only; W0, 10 dates; training-time leakage and precomputed indicators not tested)". 사전 규칙의 "Passed"에 범위만 붙인 것이다.
- **부록 B.3 권장 문장:** "Perturbing all raw values dated after t left the decisions taken at the close of t unchanged for all ten saved A2C and PPO models on ten sampled dates, whereas the same test flagged the known date misalignment in the public WaveCorr data (a positive control); like other perturbation-based look-ahead tests, it can reveal but not exclude leakage, and it does not examine training-time leakage or values precomputed within a row."

## 양성 대조 결과 (사전 등록 `notes/future_info_check_pc_prereg.md`, 1회 실행, 2026-12-05)
- **사전 판정: P1.** 갈래 all에서 10/10을 검출했다(A2C 5/5, PPO 5/5). 판단 불가는 0이고, 반복 실행 차이는 모든 모델에서 0이다.
  - 표 8.3 칸은 기존 권장 문구를 유지한다.
  - B.3에 다음 고정 문장을 덧붙인다: "The same test detected an injected one-day look-ahead in the loading step for all ten saved A2C and PPO models (positive control)."
- **서술(판정 아님):** 모델별로 날짜 10개 중 검출된 날짜 수다. 출력: `replication/future_info_check_pc.json`.
  - A2C(시드 0–4): 4, 2, 1, 3, 2. 합하면 12/50으로, 날짜당 24%다.
  - PPO(시드 0–4): 8, 9, 9, 9, 10. 합하면 45/50으로, 날짜당 90%다.
  - t 시점의 최대 차이: A2C는 6.3e−6~1.8e−3이다. a2c_1은 6.3e−6으로 TOL의 약 6배에 불과하다. PPO는 1.7e−4~3.2e−4다.
  - tech 갈래(지표 8개만 하루 당김)도 10/10이고, 날짜별 검출 수와 차이가 all 갈래와 사실상 같다.

### 반박 심사 (보고 전)
1. **새로 확인된 것은 경로뿐이다. 민감도는 새로 잰 값이 아니다.**
   - 날짜별 검출 패턴이 원래 실행의 "t 뒤 첫 변화가 +1" 패턴과 겹친다. A2C는 12/50 대 12/50으로 날짜까지 일치하고, PPO는 45/50 대 41/50이다.
   - 하루를 당기면 교란된 t+1 행이 t 행이 된다. 따라서 검출 여부는 "하루치 입력이 흔들릴 때 정책이 TOL보다 크게 반응하는가"로 정해진다.
   - 즉 이번 대조가 보인 것은 불러오기 단계의 누수가 검사에 걸린다는 경로다. 정책의 민감도 자체는 원래 실행에서 이미 드러난 성질이다(탐색적).
2. **all과 tech가 같은 것은 버그가 아니다.**
   - FinRL 상태는 공분산 행렬과 지표 8개이고, 가격은 상태에 없다(`env_portfolio_yahoofinance.py` 240–251행).
   - all 갈래의 공분산이 하루 당겨진 것은 자체 시험에서 확인했다. 252일 공분산은 하루치가 바뀌어도 거의 변하지 않는다.
   - 따라서 **공분산만 통한 누수는 이 TOL에서 검출되기 어려울 가능성이 크다(탐색적).**
3. **모델 단위 10/10은 날짜를 10개 썼기 때문이다.** A2C의 날짜당 검출률은 24%다. 날짜당 검출률을 반드시 함께 적는다.
4. **대표성 한계:** 이번 누수는 하루치, 모든 지표를 당긴 강한 누수다. 다음 누수에 대한 민감도는 시험하지 않았다.
   - 일부 열만 새는 누수
   - 학습 단계 누수
   - 공분산만 새는 누수
5. **주장 범위:** P1은 "이 종류의 누수는 잡힌다"는 뜻이다. "누수가 없다"는 증거를 강화하지 않는다.

### 논문 반영 (B.3, 영어 초안용)
"The same test detected an injected one-day look-ahead in the loading step for all ten saved A2C and PPO models (positive control). Per model–date pair, the injected leak changed the decision at t in 12 of 50 cases for A2C and 45 of 50 for PPO, so model-level detection for A2C relies on testing several dates. Shifting only the technical indicators produced practically the same changes, which suggests that a leak confined to the covariance input would be unlikely to be detected at this tolerance."
