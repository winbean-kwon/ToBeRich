# 160위 상태: 판단 불가(보고값 없음) (2026-12-06)

- 대상: Espiga-Fernández, García-Sánchez, Ordieres Meré, "gymfolio: A Reinforcement learning environment for Portfolio Optimization in Python", *SoftwareX* (2025), doi:10.1016/j.softx.2025.102106 (CC BY-NC). 저장소 github.com/franespiga/gymfolio(38f974e), SoftwareX 사본 ElsevierSoftwareX/SOFTX-D-25-00036.
- 선별: S1 경계 통과로 포함(환경 소프트웨어 논문).
- 상위 규칙 `notes/repro_extension_prereg.md` §3.2: 결과 절의 첫 표본 외 성과 표가 없고, 본문에 숫자로 적힌 표본 외 결과도 없다.
  - 표는 의존 패키지(표 1), 가격 자료 견본(표 2), 환경 매개변수(표 A.3·A.4)뿐이다.
  - 시험 구간 결과는 그림 3(누적 수익 곡선) 하나다. 캡션은 "Cumulative returns of the trained agents in [10]"으로, 다른 논문[10]의 결과다.
- 따라서 **U(판단 불가: 보고값 없음)**이고, 실행하지 않는다. 그림에서 값을 읽는 것은 규칙에 없어 하지 않는다.

## 반박 심사 (2026-12-06, 독립 에이전트) — 유지(조건부)
- §3.2 문언상 U(보고값 없음)가 맞다. 심사자는 PDF 본문을 직접 확인하지 못했다. 상태표에서는 실행 실패로 생긴 U와 따로 표시한다.
