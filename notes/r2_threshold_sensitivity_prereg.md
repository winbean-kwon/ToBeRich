# R2 문턱 민감도 — 사전 등록 (2026-11-30, 계산 전)

> **탐색적이다.** 판정 결과와 대상별 R2 통과 실행 수를 이미 안 상태에서 정한다. R1 민감도(`notes/r1_criterion_sensitivity_prereg.md`)에 이어, 반박 심사가 지적한 "R2 문턱(≥4/5, ≥7/10)도 임의적"에 답한다. 표 6.2 판정은 바꾸지 않고, 결과는 아래 규칙 그대로 보고한다.

## 1. 기준
비교 대상(comparator)은 표 6.2의 R2와 같다. 바꾸는 것은 "몇 개 실행이 이겨야 통과인가"뿐이다.
- **R2-0(본 판정):** 표 6.2 그대로.
- **R2-maj(과반):** 비교 대상을 이긴 실행이 절반 초과(5회 중 ≥ 3, 10회 중 ≥ 6).
- **R2-all(전부):** 모든 실행이 이김.
- **R2-agg(집계):** 사전 등록 집계값(표 6.2 "Ours")이 비교 대상을 이김.
- 단위가 여럿인 대상: AlphaMix+는 각 기준을 연도별로 적용해 3개 연도 중 ≥ 2. 연도별 본 판정은 원래부터 집계(시드 평균) 기준이다. FinRL은 알고리즘별로 판정한 뒤 묶음 규칙(재현 ≥ 3/4)을 적용한다. HARLF는 본 판정이 1회 실행이므로 R2-maj·R2-all에 메타 에이전트 시드 1–5를 쓴다.
- R1은 표 6.2 본 판정(A) 그대로다. 등급 규칙도 같다.

## 2. 입력(판정 파일의 실행별 값)
DeepAries 시드별 CAGR 대 ^DJI 7.584; AlphaMix+ 연도별 `n_beat_ew`·시드 평균 대 `ew_tr`; FinRL 알고리즘별 "DJIA·MinVar 모두 이긴 시드"·중앙값 대 DJIA 34.07, MinVar 21.83; MARS L `beat_dji`(CR·SR 모두)·중앙값 대 DJI W240(CR 15.36, SR 1.406); Ensemble 실행별 Sharpe 대 1.12; RAT 5/5(`n_beat_MTL_all3`); WaveCorr 대 1.14; Adaptive DDPG 대 0.91; Practical DRL 대 1.27; MMB 시드별 Sharpe·평균 곡선 Sharpe 대 EW5 1.996; HARLF 시드 1–5 대 0.5903; Margin Trader 대 0.79.

## 3. 보고
기준별 12편 등급과 집계. 바뀌는 대상과 이유. 실행기 `replication/r2_threshold_sensitivity.py` → `.json`.
