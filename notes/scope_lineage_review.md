# 범위 문장·계보 표(표 8.1) 반박 심사 기록 (2026-11-29)

대상: 편의 표본 비판(S56 검색식 없음, S-Q 나중 추가, F7 두 자리 상한, FinRL 계보 집중)에 대한 대응 편집. 사용자 승인 3항(범위 명시, 계보 표, F1 이탈률 병기). 새 체계적 검색은 하지 않았다.

## 편집 위치
- `thesis/en/abstract.md`: 앞부분에 범위 문장, 추적 사례 문장에 "built on FinRL", FinRL 밖 사례 한 문장.
- `thesis/en/introduction.md`: 1.2 끝 범위 단락, 1.3 두 자리 상한 설명·탐색적 7편, 1.4 다섯 편 후속 실행·7편 요약·계보 문장, 1.6 범위.
- `thesis/en/methods_limitations.md` 6.2(조립 후 8.7): 상한 설명, 범위 단락, 표 8.1, 계보 집중 단락.
- `thesis/en/discussion_conclusion.md`: 8.1 Adaptive DDPG 문장·"These cases come mainly from one library and its developers' code" 단락, 8.2 비용 실패의 계보 집중, 9장 7편 요약·계보 문장·범위 문장, 향후 과제 문장 정리.
- `thesis/en/funnel_methods_results.md` X.4: S56 31/52(60%, 46–72%) 대 S-Q 9/12(75%, 47–91%) 관찰 문장(대표성 증거 아님).
- `thesis/en/reproduction_verdicts.md` Y.3: "execution stages" → "execution stage".

## 표 8.1 위치 선택 이유
8.7(표본과 선택)에 넣었다. 계보는 판정(6장)과 진단(7장)을 가로지르는 표본 구성의 한계이고, 기존 계보 문장이 이미 이 절에 있었다. 6장에 넣으면 7장 진단 결과를 앞당겨 써야 한다.

## 계보 근거(노트)
- 목적 함수 감사 계보(`objective_cost_audit_prereg.md` 2절, `_result.md` 31행), 이전 감사(`code_audit_static.md`): RAT=PGPortfolio env, WaveCorr·DeepAries·MARS=독립, AlphaMix+=FinRL SPE 파생, Ensemble·Margin Trader·MMB=FinRL 주식 거래 env 계열(MT·MMB 배정은 결과 뒤).
- Margin Trader: `funnel_f4_margintrader.md` 13–15행(FinRL 0.3.6 전처리·유틸, 자체 marginEnv, SB3). MMB: `funnel_f4_p2407_prereg.md` 14행(FinRL StockTradingEnv).
- Practical DRL: `funnel_f4_xiong2018ddpg.md` 7행(2018 자체 env + OpenAI baselines, 2020-06 AI4Finance로 이동). Adaptive DDPG: `funnel_f4_li2019adaptive.md` 7–10행 및 xiong2018 노트 8행(Practical DRL env 확장).
- FRONTIER: 로컬 클론 `~/f4mac/frontier/code/REINFORCE/market_tickers.py` 1행 주석 "these are mostly from FinRL/FinRL-Library/finrl/apps/config.py"(이 노트에 처음 기록). 자체 TF REINFORCE 코드, finrl import 없음.
- HARLF: 로컬 노트북 코드 셀 검색 — `CustomPortfolioEnv` 등 자체 gymnasium env, SB3, finrl import 없음.

## 반박 심사(별도 에이전트) 지적과 대응
1. (높음) "FinRL 계보" 양보가 저자·호스팅에 기대어 표의 "코드 기준" 규칙과 충돌(Ensemble·Adaptive DDPG). → 수용. "FinRL 라이브러리(FinRL 에이전트·MMB)와 FinRL 개발자 코드 또는 그 확장(Ensemble, Adaptive DDPG)"로 나누고, 뒤 둘은 호스팅·연구 그룹 연결이며 코드 파생 기록이 없다고 명시. 표 각주에 "호스팅 저장소나 연구 그룹으로만 연결되면 표에 그렇게 적는다" 추가. 8.1 제목 "one library and its developers' code".
2. (중간) 계보 밖 등가중 근접 사례 누락(DeepAries 상관 0.976–0.985, HARLF 가중치 1/14 근처). → 수용. 8.1·8.7에 한 문장 추가(사후·1시드 표시).
3. (중간) 비용 실패도 FinRL SPE 계보에 집중. → 수용. 8.2 비용 단락과 8.7에 추가(예외 EarnMore).
4. (중간) "Only RQ1 is answered with proportions"가 4/13 등과 모순. → 수용, 문장 교체. 초록 "Its findings" → "Its reproduction and re-evaluation findings".
5. (중간) "시작 보유 효과는 저자 시스템에서만 실질적"이 절대적으로 읽히고 '4개'가 표 행 수와 다름. → 수용. "시험한 공개 코드 3개(구현 4개)에서는 쓴 설정에서 실질적 효과 없음, 나머지는 미시험".
6. (중간) "어떤 논문도 실행하기 전 프로토콜에 고정"은 틀림(T1–T4 결과는 프로토콜 전), 시간·연산 이유는 프로토콜에 명시 없음, 순서는 작은 저장소 우대. → 수용. "funnel protocol, alongside its time and compute budgets, before any funnel paper was run"(프로토콜 3절의 예산·마감과 같은 절에 있다는 사실만 씀), 작은 저장소 우대 명시(8.8 참조).
7. (중간) 다섯 편 "run only after"는 F4 실행에는 틀림; "execution stages" 복수형 부정확. → 수용. "run as reproductions only after", "execution stage (F4)".
8. (중간) 추적 사례·계보 밖 목록이 절마다 다름. → 부분 수용. 초록·서론·9장의 계보 밖 목록에 "for example" 추가, 8.1·8.7에 전체 목록. 메커니즘 목록은 8.1에서 "hard-coded rule"까지 넓힌 것을 유지(Adaptive DDPG 때문); 초록·서론은 기존 문장 유지.
9. (중간) FRONTIER "자산 목록 대부분 FinRL 설정에서" 근거 없음. → 반박. 로컬 클론 파일 주석으로 확인(위 근거, 이 노트에 기록). 표 문구를 "its asset-list file states that the tickers are mostly taken from FinRL's configuration"으로 좁힘.
10. (낮음–중간) Margin Trader 계보 서술 세 가지. → 수용. 표·8.7을 "FinRL 라이브러리 데이터 파이프라인·유틸 + 자체 margin env"로 통일. 7.1의 사후 묶음 표기는 이미 본문에 있음.
11. (중간) 각주 "시작 상태 시험은 사전 등록"이 저자 시스템의 노출 경로·분해(탐색적)까지 덮음. → 수용, 각주 분리.
12. (중간) 통합본 낡음("Chapters 6–5" 등), 표 제목 "every code base run"은 F4만 실행·비용 점검만 한 코드 제외. → 수용. 재조립(Chapters 3–5 확인), 제목 "whose performance was evaluated".
13. (낮음) 다섯 편 중 넷만 S56, 하나(Margin Trader)는 S-Q. → 수용(`static_layer.csv` 12행 확인), 1.4 수정.
14. (낮음) HARLF 가중치는 시드 1 → "(one seed)". Margin Trader "No holding test on the reported runs"는 과정 기록 냄새 → "Not applied".
15. (낮음) AlphaMix+ 미보고 탐색 노트(`failure_causes_table.md` 19행) — 논문에 없으므로 "Not applied" 유지.
- 틀 짓기: 존재 대 빈도 주장 제한은 표준적이라는 의견(Kapoor & Narayanan 2023, Patterns). 참고문헌 검증 목록 밖이라 이번에는 인용하지 않았다(추가는 사용자 결정).

## 남은 한계
- 계보 배정 일부(Ensemble·MT·MMB 묶음)는 감사 결과 뒤 배정. 진단이 FinRL 쪽에 주로 적용돼 집중이 부분적으로 "어디를 봤는가"를 반영함을 본문에 적었다.
- F1 이탈률 병기는 관찰일 뿐이며, 비판자는 여전히 대표성 암시로 읽을 수 있다.
