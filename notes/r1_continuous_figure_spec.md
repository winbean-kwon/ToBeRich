# 재현 판정의 연속 지표 그림 — 정의 (2026-11-30, 계산 전, 서술용)

> **판정이 아니다.** 12편 판정과 R1 민감도 결과를 이미 안 상태에서, 리뷰어 지적에 대응하려고 정의한다. 지적 내용은 "이산 판정(허용 폭 규칙)이 임의적이니 연속 지표를 주 그림으로 함께 보여라"였다. 판정(표 6.2)은 바꾸지 않는다.

- 입력: `replication/r1_criterion_sensitivity.json`의 `units`(17개 단위: DeepAries, AlphaMix+ 3개 연도, FinRL 4개 알고리즘, MARS L, Ensemble, RAT, WaveCorr, Adaptive DDPG, Practical DRL, MMB, HARLF, Margin Trader). 값을 다시 계산하지 않는다.
- 지표: 상대 차이 = (우리 집계값 a − 보고값 r) / |r| × 100(%). 오차 막대는 실행 평균의 95% t-구간을 같은 식으로 변환한 것이고, 점선은 실행 최소~최대다.
- 보조 열: 표준화 차이 = (실행 평균 − r) / 실행 SD. SD는 t-구간 폭에서 역산한다.
- 그림: 단위별 한 줄(숲 그림), 0% 세로선, ±10% 음영(R1 민감도의 기준 D, 참고용). 점의 색은 표 6.2 판정이다.
- 논문: 6.14(판정 기준 민감도) 끝에 그림 한 장과 두세 문장을 넣는다. 문장은 그림이 보여 주는 사실만 쓴다.
- 스크립트: `replication/r1_continuous_figure.py` → `thesis/en/figures/fig_r1_continuous.{pdf,png}`, `replication/r1_continuous_figure.json`.
