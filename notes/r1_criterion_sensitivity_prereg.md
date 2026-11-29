# R1 기준 민감도 — 사전 등록 (2026-11-30, 계산 전)

> **탐색적이다.** 12편 판정 결과(집계값, 일부 시드 최소·최대)를 이미 안 상태에서 정한다. 사용자 질문("허용 폭 규칙을 내 마음대로 정한 것 아니냐")에 답하려고, R1을 다른 합리적인 정의로 바꿔도 결론이 유지되는지 본다. 판정(표 6.2)은 바꾸지 않는다. 결과가 어떻든 아래 규칙 그대로 보고한다.

## 1. 대상
표 6.2의 12편(T1–T4, 깔때기 8편). MARS는 논문 시점 코드(L)가 판정이고 저자 수정본(N)은 병기만 한다. FRONTIER는 판정이 아니므로 제외한다.

## 2. 기준
기호: r = 논문 보고값, X = 우리 실행별 값(n개), a = 사전 등록 집계값(표 6.2 "Ours").

- **A(본 판정):** 표 6.2의 R1 그대로(허용 폭 = 보고값과 비교 대상 차이의 절반).
- **B(신뢰구간):** r이 X 평균의 95% t-구간(자유도 n−1) 안이면 통과. 근거: Open Science Collaboration(2015)이 쓴 기준 중 하나("원 효과가 재현의 신뢰구간 안"). n < 3이면 판정 불가.
- **C(범위):** min(X) ≤ r ≤ max(X)이면 통과. 가장 관대한 기준(우리 실행 중 하나라도 보고값에 이르거나 넘고, 하나라도 못 미침).
- **D(상대 10%):** |a − r| ≤ 0.10·|r|이면 통과.

R2는 모든 기준에서 표 6.2 그대로다. 등급은 R1·R2 둘 다 → 재현, 하나 → 부분 재현, 없음 → 미재현. 묶음 규칙도 그대로다: FinRL은 알고리즘별로 판정해 재현 ≥ 3/4이면 재현, 1–2면 부분 재현. AlphaMix+는 R1·R2 각각 3개 연도 중 ≥ 2.

## 3. 대상별 X
- DeepAries: 10시드 CAGR(`replication/deeparies/runs/judge_o1.json`). a = 선택 시드 5.04.
- AlphaMix+: 연도별 5시드 TR(`replication/alphamix_t2/judge_o1.json`). a = 시드 평균.
- FinRL: 알고리즘별 5시드 연수익(`replication/finrl_t3/o1/judge_W0.json`). a = 중앙값.
- MARS L: 10시드 CR(W240)(`data/mars_t4/judge_o1.json`, 없으면 `notes/mars_t4_o1_result.md` 41행). a = 중앙값.
- Ensemble: 5회 Sharpe(`replication/funnel_f7/ensemble_judge_result.json`).
- RAT: 5회 fAPV(`replication/funnel_f7/rat_f7_result.json` P_runs).
- WaveCorr: 5시드 SR(`replication/funnel_f7x_wavecorr_judge.json`).
- Adaptive DDPG, Practical DRL: 5시드 SR(`replication/funnel_f7x_li2019/judge.json`, `funnel_f7x_xiong2018/judge.json`, arm P_orig).
- Markowitz Meets Bellman: 5시드 Sharpe(`replication/funnel_f7x_p2407_judge.json` per_seed). a = 평균 곡선 Sharpe 1.81.
- HARLF: 메타 에이전트 시드 1–5 Sharpe(`replication/funnel_f7x_harlf/judge.json` aux_meta_seeds; 시드 1 = 본 실행). a = 0.60.
- Margin Trader: 정정판 5시드 Sharpe(`replication/margintrader_fix/judge_P.json`).

## 4. 보고
- 기준별 12편 등급 표와 집계(재현/부분/미재현), 그리고 두 문장의 유지 여부: (S1) "사전 선정 4편 중 완전 재현 없음", (S2) "12편 중 재현은 소수(≤ 3)".
- 논문에는 6.14에 탐색적 민감도로 한 단락과 짧은 표를 넣는다. 결과가 본 판정과 다르면 다르다고 쓴다.
- 실행기: `replication/r1_criterion_sensitivity.py` → `replication/r1_criterion_sensitivity.json`.

## 5. 결과 뒤 정정(판정 규칙 변경 아님, 2026-11-30)
- 2절의 "C가 가장 관대하다"는 틀렸다. 실행이 보고값 한쪽에 몰려 있으면 C는 A보다 엄격하다(Ensemble, MMB).
- 결과: `replication/r1_criterion_sensitivity.json`. 반박 심사 반영: MMB의 B·C는 시드별 값과 평균 곡선 지표를 비교해 구조적으로 맞지 않음(각주), D 정의 문장 수정, AlphaMix+ B 누락 수정, Raff 2019 인용 정정, "계산 전 고정"의 범위 한정. DDPG 차이는 원 CSV로 0.0049 pp 밖(허용 폭 1.59 자체가 1.585의 반올림).
