# 사용자 확인표 — 논문 [check] 항목 (2026-11-30)

> 통합본 `thesis/en/THESIS_EN_DRAFT.md`의 [check]를 어디서 무엇을 보면 되는지 정리했다. 확인이 끝나면 원 장 파일(thesis/en/*.md)에서 [check]를 지우고 `python3 thesis/en/assemble.py`를 돌린다. Brinson 1986·Cover 1991·Pérignon 2024 서지는 Crossref로 대조했다(2026-11-30).

## A. 원문 대조(사용자가 PDF를 직접 확인)
| # | 통합본 위치 | 볼 것 | 원문 |
|---|---|---|---|
| A1 | 6장 Practical DRL 판정 단락(692행 근처) | Table 1 "Trading Performance": DDPG Sharpe 1.77, 연수익 22.24%, DJIA 1.27, Min-Variance 1.45. v1 값이다(v2·v3는 Sharpe 1.79). 논문에 v1이라고 밝힘 | arXiv 1811.07522v1, 6쪽 표 |
| A2 | 같은 곳 | Adaptive DDPG 보고 Sharpe 1.63과 비교값 | arXiv 1907.01503, Table 1 |
| A3 | 같은 곳 | HARLF Table 2 Meta-Agent (Metrics): ROI 14.7, Sharpe 0.8, Vol 16.0, S&P 0.63, Equal-Weights 0.57. Table 3 하위 에이전트(PPO 0.6, SAC 0.6, TD3 0.8, DDPG 0.5) | arXiv 2507.18560v1, 8절 Table 2·3 |
| A4 | 2장(84행) | Pérignon et al. 2024 초록의 "52%" | RFS 37(11):3558–3593, doi 10.1093/rfs/hhae029 |
| A5 | 2장(84행) | Collberg & Proebsting 수치(402편, 30분 안 빌드 32.3% 등)가 CACM판에도 같은지 | CACM 59(3):62–69, doi 10.1145/2812803 |
| A6 | 2장(115행) | Prata et al. 2024가 원 벤치마크에서도 보고값보다 낮았는지 | AI Review 57, doi 10.1007/s10462-024-10715-4 |
| A7 | 2장(121행) | Kruthof & Müller 2025의 결론 문장(유료). Aarnio 2025·Lavko 2023은 전문을 읽은 뒤에만 추가 | FRL 75:106866 |
| A8 | 2장(105·107행), 4장(291행) | DeepTrader·MoEDRLPM 언급 여부, FreQuant top-K 메커니즘 | 각 논문 전문 |
| A9 | 3장(265행), 8장(893행) | EarnHFT 데이터셋별 결과, Bailey & López de Prado 2014 인용 위치 | 각 논문 |
| A10 | 참고문헌 | Lo 2008(JIM 6(2):1–29, DOI 없음) 서지, Srikantha 2026 전체 제목 | 원문 |

## B. 사용자 결정·기록
| # | 위치 | 할 일 |
|---|---|---|
| B1 | 제목(1행) | 논문 제목 확정 |
| B2 | 8장(925행) | AI 사용 고지(학교 규정에 따라 방법 또는 감사의 글) |
| B3 | 8.11(992행) | 저자 문의 메일 발송 날짜, 응답 확인 날짜 |
| B4 | 부록(1022행) | 대회 결과 |
| B5 | 참고문헌(1027행) | 학교 인용 양식으로 변환 |

## C. 저자 문의 추가 권고(리뷰어 M6 대응)
- 지금까지 연락한 곳은 DeepAries, PRUDEX-Compass(AlphaMix+), MASA 세 곳이다.
- **WaveCorr 저자에게는 데이터 정렬 결함을 알리고 저자 실행의 50종목 구성을 묻는 것이 공정하다.** 논문에 결함을 공개하기 때문이다. Adaptive DDPG(하드코딩 매도 구간)와 MARS·Margin Trader 미재현도 같은 이유로 문의할 만하다.
- 응답이 없어도 "문의했고 응답 없음"으로 쓸 수 있다.
