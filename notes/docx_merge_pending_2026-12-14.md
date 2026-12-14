# 외부 docx 병합용 변경 기록 (2026-12-14 이후)

1. 사용자 수정 목록 반영(영·한):
   - 첫 쪽 요약(SUMMARY): "Of [-69-]{+73+} papers we followed" / 한: "따라간 논문 [-69편-]{+73편+} 중 41편"
   - 모든 쪽 머리글: "S. Kwon" → "S. Kwon et al."
   - 사사(ACKNOWLEDGMENTS) 문단 전체를 다음으로 교체: "This research was supported by the MSIT(Ministry of Science,ICT), Korea, under the National Program for Excellence in AI, supervised by the IITP(Institute of Information & communications Technology Planning & Evaluation) in 2026(2026-0-00093)"
   - 4.5절 MARS 문단: "…With the code [-as of-]{+released at+} publication, … partially reproduced. [-A later revision by the authors meets both criteria.-]{+After publication the authors updated the public code. The update also widened the range of episodes from which the checkpoint is selected. With the updated code the median was 26.41%, which meets both criteria (Table 4.3). The verdict refers to the code released with the paper.+}"
     한: "**MARS.** 논문 출판 때 공개된 코드로는 시드 10개의 누적 수익 중앙값이 15.26%로, 보고값 29.50%보다 낮고 지수에 가까웠다. 평가 기간은 논문의 지수 값에서 거꾸로 추정해야 했고, 다른 251일 기간이면 부분 재현이 된다. 저자들은 출판 뒤 공개 코드를 고쳤고, 그중에는 체크포인트를 고르는 에피소드 범위를 넓힌 것이 있다. 고친 코드로는 중앙값이 26.41%로 두 기준을 모두 만족했다(표 4.3). 판정은 논문과 함께 공개된 코드를 기준으로 하며, 미재현으로 판정했다."
   - 4.5절 FRONTIER 문단 첫머리 굵게: "**FRONTIER (Pretorius and van Zyl, 2022)** needs…" / 한: "**FRONTIER(Pretorius and van Zyl, 2022).** 시드 하나에…"
   - 7.2절 첫 문단: "…presupposes the steps before it. [-Items such as reporting seeds … rather than by reading the paper.-]" / 한: "…앞 단계를 전제한다. [-시드를 보고하라거나 … 확인한다는 것이다.-]"
   - 7.4절 끝 "Use of generative AI" 문단 삭제 / 한: "생성형 AI 사용" 문단 삭제

2. 그림 4.2 세로축 이름을 본문 표기로(영·한): AlphaMix+ S2021/S2020/S2019 → AlphaMix+ 2021/2020/2019, MARS L → MARS (code at publication) / MARS (출판 시점 코드), Ensemble → Ensemble strategy / 앙상블 전략, RAT → Relation-Aware Transformer. fig_r1_continuous.png / _ko.png 교체.

3. 본문 중복 문장 삭제(영·한):
   - 초록 셋째 문단: "…a minimum checklist in four steps (…due to training)[-, in which each item is tied to a case where it changed a conclusion and most checks only require running the released code, without training a model again-]." / 한: "[-모든 항목에는 그 항목이 결론을 바꾼 사례가 붙어 있고, 대부분의 점검은 … 하면 된다.-]"
   - 1.2절: "The answers to RQ2 and RQ3 concern individual cases. … describe only our samples." 문단 삭제 / 한: "RQ2와 RQ3의 답은 사례 수준이다. … 우리 표본에만 해당한다." 문단 삭제
   - 2.2절 둘째 단락 끝 "What we add is that … of the same methods." 삭제 / 한: "우리가 더하는 것은, … 연결된다는 점이다." 삭제
   - 2.3절: "Because there is no established benchmark for this, we fixed our own stages and criteria before running each code (Chapter 4)." 삭제 / 한: "이런 평가를 위한 정해진 벤치마크가 없으므로, … 직접 정했다(4장)." 삭제
   - 4.7절: "This describes only the sample." 삭제 / 한: "이 비율은 이 표본에만 해당한다." 삭제
   - 7.1절 Scope 끝: "Our own system, which motivated the study … (+2.03%)." 삭제 / 한: "이 연구의 동기가 된 우리 시스템 … 뒤졌다." 삭제

4. 부록 B 전면 교체(영·한): 본문이 쓰는 내용만 남겨 다섯 절로 다시 씀. 외부 docx의 부록 B는 thesis/en/v2/appendix_B_author_system.md(한: ko/appendix_B_author_system_KO.md) 전체로 바꿔 넣는다.
   - 새 구성: B.1 The system and its design(옛 B.3을 요약, 표 B.1 = 옛 표 B.4 설계표, 표 B.2 = 옛 표 B.3 에이전트표), B.2 Where the performance comes from(옛 B.4, 표 B.3), B.3 The evaluation start state(옛 B.5, 표 B.4·B.5; '56편 읽기' 단락과 B.9 참조 문장 삭제), B.4 Statistical uncertainty(옛 B.7; 한계 문단의 '연구자 한 명' 구절 삭제), B.5 Further checks(옛 B.8 중 생존 편향·미지 구간 단락만)
   - 삭제: 옛 B.1(관련 연구), B.2(주식 예측), B.3 세부 서술, B.6, B.9, B.10(실계좌), B.11
   - 본문 참조 번호: 3장·6장의 부록 B.3→B.1, B.5→B.3, B.7→B.4, B.8→B.5. 3장 첫 상자 "The development of the system and the remaining checks are given in Appendix B." → "Further details of the system are given in Appendix B." / 한: "시스템의 세부 사항은 부록 B에 있다." 3.1절 끝 "…described in Appendix B[+.1+]." / 한: "…부록 B[+.1+]에 있다."
   - 1.6절: "Appendix B [-the development and further checks of-]{+further details of+} our own system" / 한: "부록 B는 우리 시스템의 [-개발 과정과 추가 점검-]{+세부 사항+}"
   - 2.3절 끝 "Related work on hierarchical RL … Appendix B.1." 삭제 / 한: "우리 시스템에만 해당하는 … 부록 B.1에서 다룬다." 삭제
   - 참고문헌에서 더는 인용되지 않는 12개 삭제: Cuturi & Blondel 2017, Fan & Shen 2024, Hu 2022, Ke 2017, Kim 2022, Liu 2024, Mysore 2021, Nie 2023, Sutton 1999, Tavenard 2020, Wang et al. 2021, Zha 2022. (Schulman et al. 2017은 새 B.1에서 PPO에 인용)

5. 부록 C 문장 정리(영·한):
   - C.3 첫 문장: "These details supplement Section 5.4[- and were obtained after the outcomes were known-]." / 한: "5.4절을 보충하는 세부[-이며, 결과를 안 뒤에 얻었-]다."
   - C.4 MARS 항목: "With the code [-as of-]{+released at+} publication, …" "[-With the later revision by the authors, reported alongside,-]{+With the code as later updated by the authors,+} seven and eight of ten did." / 한: "[-출판 시점 코드로는-]{+논문 출판 때 공개된 코드로는+}", "[-함께 보고하는 저자의 이후 수정판으로는-]{+저자들이 나중에 고친 코드로는+}"
   - C.6: "Markowitz Meets Bellman [-was to be registered separately if time allowed, and time did not allow-]{+was not extended for lack of time+}." / 한: "Markowitz Meets Bellman은 [-시간이 되면 따로 등록하기로 했는데 시간이 되지 않았다-]{+시간이 부족해 넓히지 못했다+}."
   - C.11 실행 규칙: "…a budget of 48 hours of compute[-, 8 hours of human time-] and 20 GB of disk. [-Human time was not recorded, so only compute time is reported.-] Papers were started in their random order. [-Screening and execution of further records continue under the same rules.-]" (한글 같은 취지)
   - 표 C.2 제목: "[-Final status-]{+Status+} of the included papers of Section 4.7[- (7 December 2026)-]." / 한: "4.7절에 포함된 논문의 [-최종 -]상태[-(2026년 12월 7일)-]."
   - C.12 "Ensemble strategy" 단락 삭제(C.4와 중복) / 한: "앙상블 전략" 단락 삭제

6. 부록 A 다시 씀(영·한). 외부 docx의 부록 A는 thesis/en/v2/appendix_A_benchmark.md(한: ko/appendix_A_benchmark_KO.md) 전체로 바꿔 넣는다.
   - A.1: 질문 한 문장만 남김(초안 지위·판정 불변·참조 구현 URL 문장 삭제). 제목 "Purpose and status" → "Purpose" / 한: "목적과 지위" → "목적"
   - A.3: 제목 "Checks before scoring" / 한: "채점 전 점검". 점검 표에 "What it asks / 묻는 것" 열 추가, 설명 문단을 풀어 씀, "Worked examples" → "Testing the checks / 점검 자체의 시험", 공개 코드 적용 단락 정리(지표·공분산 탐색 문장 삭제)
   - A.5 첫 문단: Δ 정의를 "the portfolio produced by the method under evaluation"(한: "평가하는 방법이 만든 포트폴리오")으로 풀어 씀
   - A.6: 제목 "How often the rule errs (exploratory)" / 한: "규칙은 얼마나 자주 틀리는가(탐색적)". 무엇을 쟀는지 먼저 설명하고 한계 문단 축약(표 A.1 수치는 그대로)
   - A.7 3번: "A public implementation of the scoring and the checks, tested by people other than those who wrote it." / 한: "채점과 점검을 공개 구현으로 내고, 만든 사람이 아닌 사람들이 시험한다."
   - 7.3절 첫 문장: "…into a draft [-protocol with a reference scorer-]{+evaluation protocol+}." / 한: "…평가 규약 초안[-과 기준 채점기-]으로 만든 것이다."

7. 부록 A의 A.1 제목 삭제·번호 당김(영·한):
   - "## A.1 Purpose"(한: "## A.1 목적") 제목만 지우고, 질문 문장은 부록 A 제목 바로 아래 첫 문단으로 둔다.
   - A.2→A.1, A.3→A.2, A.4→A.3, A.5→A.4, A.6→A.5, A.7→A.6.
   - A.5(새 번호) 안의 "Section A.5"→"Section A.4" / 한: "A.5절"→"A.4절"
   - 5.2절(평가 기준 단락) "Appendix A.6"→"Appendix A.5" / 한: "부록 A.6"→"부록 A.5"
   - 7.3절 끝 "Appendix A.7"→"Appendix A.6" / 한: "부록 A.7에"→"부록 A.6에"

8. 한글판 기울임 별표 처리(원고 변경 없음, 빌더 수정): 한글 조사가 바로 붙은 *…*가 기울임으로 바뀌지 않고 별표째 찍혔다(예: "*작은 차이*로", "*미재현*이다", "*판단 불가*로", "*열위*로", "*미정*이다" — 5.2절, 4장 판정 기준·표 4.5 각주). 외부 한글 docx에서는 이 별표를 지우고 해당 낱말을 기울임으로 바꾼다. 영문판은 해당 없음.

9. 부록 B.1 학습 기간·인코더 문장, 7.3절 첫 문장(영·한, 2026-12-14):
   - B.1 "Data." 문단: "…tested on the first half of 2026 (9,319 rebalancing steps). {+A longer training period, January 2021 to September 2025, was also tested with sixteen seeds under a comparison fixed in advance. It did not improve the test result: the mean test Sharpe ratio was 0.96 against 1.07 for the sixteen seeds of Section 3.2, and −0.21 against 0.24 when each evaluation started after a two-week warm-up (Appendix B.3), and neither difference could be distinguished (Mann–Whitney p = 0.87 and 0.16). The two groups also differ in the encoder and in the minute at which the 30-minute grid starts, so the comparison does not isolate the length of training.+} The fourth quarter…"
     한: "…(재조정 9,319번). {+더 긴 학습 기간(2021년 1월–2025년 9월)도 미리 정한 비교로 시드 16개를 써서 시험했다. 시험 결과는 나아지지 않았다. 평균 시험 샤프 지수는 3.2절의 시드 16개가 1.07일 때 0.96이었고, 평가를 2주 예열 뒤에 시작하면(부록 B.3) 0.24일 때 −0.21이었으며, 두 차이 모두 가려낼 수 없었다(맨–휘트니 p = 0.87, 0.16). 두 묶음은 인코더와 30분 격자가 시작하는 분(分)도 달라서, 이 비교가 학습 기간의 효과만 떼어 보여 주지는 않는다.+} 2025년 4분기…"
   - B.1 "State." 문단: "The encoder was trained on data up to June 2025[-and its checkpoint chosen on July–December 2025, so the validation quarter was used in choosing it but the test period was not.-]{+, with its checkpoint chosen on July–December 2025, and used no data from the test period.+}"
     한: "인코더는 … 체크포인트는 2025년 7–12월로 골랐[-으므로, 검증 분기는 인코더 선택에 쓰였지만 시험 구간은 쓰이지 않았다.-]{+으며, 시험 구간 자료는 쓰지 않았다.+}"
   - 7.3절 첫 문장: "[-Appendix A turns the checklist into a draft evaluation protocol.-]{+Appendix A drafts a protocol that applies one step of the checklist, the comparison with 1/N (step C), to different methods under the same conditions.+}" 같은 문단 셋째 문장 끝 "…the scorer's cost are checked{+ (step B)+}."
     한: "[-부록 A는 이 점검표를 평가 규약 초안으로 만든 것이다.-]{+부록 A는 점검표의 한 단계인 1/N과의 비교(C단계)를 여러 방법에 같은 조건으로 적용하는 평가 규약 초안이다.+}" / "…채점기의 비용을 점검한다{+(B단계)+}."

10. 읽기 쉬움 수정 4·5·6·9번(notes/readability_revision_proposal_2026-12-14.md, 영·한, 2026-12-14). 문장은 thesis/en/v2 md에서 그대로 복사:
   - 5장 소제목 5.2–5.9에서 "checklist …"/"점검표 …" 괄호 삭제, "(exploratory)"/"(탐색적)"만 남김. 5.4절 첫 문단 끝에 "Further details of these diagnostics are given in Appendix C.3." / "이 진단의 세부는 부록 C.3에 있다." 추가
   - 6.1절: 점검 나열에서 (B1, B2), (C1), (D1), (D2), (D3) 삭제
   - 5.2절 "Does the training signal respond to the cost?" 문단 본문 교체(판정 코드 9개 중 7개 반응, 추가 4개 중 2개 반응 순서로)
   - 3.3절 마지막 문단을 둘로 나눔: "Published policies could have the same problem…"부터 새 문단, "three published code bases (four implementations)" 표현 삭제
   - 4.4절 그림 아래 문단 앞부분: "Of all 73 papers, 41 exited at F1. The rate below leaves out … Of the other 68, 40 (59%; …)"
   - 5.8절 retained fraction 정의를 괄호 안에 추가
   - 부록 C.2: 긴 문단을 문단 + 새 표 C.1(누출 경로) + 두 문단으로 나눔. 그에 따라 기존 표 C.1 → C.2(앙상블 문턱), C.2 → C.3(4.7절 포함 논문). 4.7절 본문의 "Table C.2"/"표 C.2" → C.3
   - 부록 C.4 앙상블 둘째 문단의 "In an exploratory extension…"부터 끝까지를 C.8 끝 새 단락 "**After the paper's data, and other definitions of the index (exploratory).**"로 옮김. C.4에는 "Checks after the period of the paper's data, and with other definitions of the turbulence index, are reported in Appendix C.8." 한 문장만 남김

11. 읽기 쉬움 수정 1·2·3·7·8번(영·한, 2026-12-14). 문장은 thesis/en/v2 md(한: ko/)에서 그대로 복사:
   - 1.2절 연구 질문 전체 교체: RQ1 (regeneration) / RQ2 (comparison with 1/N) / RQ3 (source), 다음 문단 "RQ3 is addressed with diagnostics chosen after earlier results were known, so it is exploratory. …"
   - 1.3절: RQ1 문단 끝에 12편 실행·판정 기준 문장을 옮겨 붙임, RQ2 문단 = 비용 점검·공통 규약(옛 RQ3 문단 앞부분), RQ3 문단 새로 씀("For RQ3, we examined what the trained policies do, …")
   - 80% 문장을 긍정형으로: 초록, 1.4절, 5.9절, 7.1절 "Six … were ahead of … in at least 80% of our runs. For three of these six, …" / 한: "…앞섰다. 이 6편 가운데 3편…". 5.9절 각주 ᵃ 숫자 바꿈: "Five if Practical DRL is charged costs. Seven if AlphaMix+ …" / 한: "비용을 물리면 5편 … 앞섬으로 세면 7편"
   - 5.1.2절 판정 규칙을 항목 셋(retains / loses / indeterminate)으로, 다음 문장 "The rule is loose. In a calibration it accepted up to 37% … (Appendix A.5)."
   - 용어: 5.1.3절·표 5.3·5.5절 undetermined → inconclusive(한글판은 원래 '미정'이라 그대로). 부록 A.4 "Undetermined" → "Not shown" / 한 "판단 불가" → "보이지 않음", A.5 끝 같은 말 바꿈
   - inertia/관성 삭제: 3.3절 H3 제목 "(small without damping)" / "(완화 없는 정책은 작다)", 부록 B 전체에서 "slow adjustment"/"천천히 조정"으로 풀어 씀
   - 부록 B: 머리 문장에 B.6 추가. B.1 Data 문단에서 긴 학습 기간 문장을 빼고 바로 아래 새 단락 "**Training period.**". "Designs" 문단을 항목(Single PPO, v1–v4)으로, v1 항목에 β가 구간 추출 빈도로만 들어갔다는 설명 추가. B.3 H1 제목 "(slow adjustment)", H3 문장 "without damping". B.3의 "In published code"부터 끝까지를 새 절 "## B.6 Do policies trained with published code adjust slowly?"로 옮기고, 첫 단락·"Measure." 단락(α_eff 설명)을 새로 쓰고 소제목 셋(FinRL's portfolio-optimization environment / Restoring the cost gradient / WaveCorr and the original EIIE)을 붙임. 표 B.5 제목 괄호와 마지막 행 이름 바뀜
   - 3.3절 끝·6.1절의 공개 코드 참조 (Appendix B.3) → (Appendix B.6)

12. 부록 C.1 F1 점검 문장(영·한, 2026-12-14): "F1을 통과하지 못한"이 처음 판정을 뜻함을 밝힘
   - Procedure: "every paper that [-had not passed F1-]{+our first F1 judgment had not passed+} (44, …"
     한: "[-F1을 통과하지 못한-]{+처음 F1 판정에서 통과하지 못한+} 논문 전부(44편, …"
   - Results 첫 문장: "Among the 44 papers that [-had not passed F1, official code was located for 4-]{+the first F1 judgment had not passed, the second search located official code for 4+} (9.1%; …"
     한: "[-F1을 통과하지 못한 44편 중 4편(…)에서 공식 코드를 찾았다.-]{+처음 F1 판정에서 공식 코드가 없다고 본 44편 중 4편(…)에서 다시 찾아 공식 코드를 발견했다.+}"
   - Results 끝 문장: "None of the 10 sampled [-passes was overturned-]{+papers that the first judgment had passed changed its judgment+} (0/10; …"
     한: "[-표본으로 뽑은 통과 10편 중 뒤집힌 것은-]{+처음 판정에서 통과로 보고 표본으로 뽑은 10편 중 판정이 바뀐 것은+} 없었다(0/10; …"

13. 부록 C.1 "Consequence for Table 4.2" 끝 문장(영·한, 2026-12-14): F7에 이른 1편의 이름과 판정을 밝힘
   - "…one (FRONTIER) at F6, and one[- reached F7 (Table 4.3)-]{+, Markowitz Meets Bellman, was run to a verdict (partially reproduced; Table 4.3, note e)+}."
     한: "…1편(FRONTIER)은 F6에서 빠졌[-고, 1편은 F7에 이르렀다(표 4.3)-]{+다. 나머지 1편(Markowitz Meets Bellman)은 판정까지 진행해 부분 재현으로 판정했다(표 4.3, 주 e)+}."

14. 부록 C.2 제목·문장(영·한, 2026-12-14): '정적 읽기' 은어 삭제
   - 제목: "C.2 [-Static reading for leakage-]{+Leakage paths found in the public code+} (pre-registered, descriptive)"
     한: "C.2 [-누출에 대한 정적 읽기-]{+공개 코드에서 찾은 누출 경로+}(사전 등록, 서술)"
   - 첫 문단: "[-The reading was static, and no effect on performance was measured.-]{+How much these paths change performance was not measured.+}"
     한: "[-읽기는 정적이었고, 성과에 미치는 효과는 재지 않았다.-]{+이 경로들이 성과를 얼마나 바꾸는지는 재지 않았다.+}"

15. 군더더기 정리(영·한, 2026-12-14). 삭제는 [-…-], 문장은 thesis/en/v2 md(한: ko/)에서 그대로 확인:
   - 1.3절 RQ1 문단: [-Exits at the execution and compute stages … not counted as reproduction failures.-] / 한 [-실행이나 계산 단계에서 빠진 것은 … 재현 실패로 세지 않는다.-]
   - 1.6절: "(steps B to D[-, with the items named in each section heading-])" / 한 "(B~D단계[-, 각 절 제목에 해당 항목 표시-])"
   - 4.3절 Targets: "Code was run for twelve papers (Table 4.3).[- among them DeepAries … The other eight are cited in Section 4.5.-]" / 한 "코드를 돌린 논문은 12편이다(표 4.3)." 대신 4.5절 단락 머리에 인용: **DeepAries (Kim et al., 2025)**, **AlphaMix+ from PRUDEX-Compass (Sun et al., 2023a)**, **FinRL (Liu et al., 2021).**, **MARS (Chen et al., 2026)** / 한 **DeepAries(Kim et al., 2025).**, **PRUDEX-Compass의 AlphaMix+(Sun et al., 2023a).**, **FinRL(Liu et al., 2021).**, **MARS(Chen et al., 2026).**
   - 4.6절 첫 문단 끝: [-The twelve papers are not a random sample, … (Section 6.3).-] / 한 [-12편은 무작위 표본이 아니므로 … (6.3절).-]
   - 5.6절: "…43 to 382 days[- (Appendix C.12)-]." / 한 "…계속 거래했다[-(부록 C.12)-]."
   - 6.1절: [-In every case, the reported return and Sharpe ratio looked like evidence …-] / 한 [-모든 사례에서 보고된 수익과 샤프 지수는 … 증거처럼 보였다.-]
   - 6.2절: [-Kruthof and Müller (2025) test agents they implement themselves, …-] / 한 [-Kruthof and Müller (2025)는 직접 구현한 에이전트를 …-]
   - 7.1절: [-An open question does not mean that an advantage is spurious.-] / 한 [-남은 질문이 있다는 것이 우위가 가짜라는 뜻은 아니다.-]
   - 부록 B.3 끝 문단: [-A closed-form approximation … it is not a test.-] / 한 [-이 결과 뒤에 유도한 효과의 닫힌 형태 근사는 …-]
   - 부록 B.4: "**Limitations of this work.**" / "**이 작업의 한계.**" 단락 통째 삭제
   - 부록 B.6: "In exploratory comparisons made after the first verdict, …" / "첫 판정 뒤의 탐색적 비교에서 …" 단락 통째 삭제
   - 부록 C 머리 문단("Further details of the reproduction study. Section C.6 …" / "재현 연구의 세부 사항이다. C.6절은 …") 삭제
   - C.2: [-Several other paths are not triggered in the configuration we ran.-] / 한 [-그 밖의 몇몇 경로는 …-] 한 줄 문단 삭제
   - C.3 첫 줄 [-These details supplement Section 5.4.-] / 한 [-5.4절을 보충하는 세부다.-] 삭제
   - C.6 Practical DRL: "An indeterminate classification is not evidence of no advantage[-, and the 4-of-5 criterion is loose with five seeds (Appendix A)-]." / 한 "판단 불가 분류는 우위가 없다는 증거가 아니[-며, … 느슨하다(부록 A)-]{+다+}."
   - C.6 WaveCorr 끝 문장 [-With three windows, … is a loose one (Appendix A).-] / 한 [-창 3개(그중 둘은 2년), … 느슨하다(부록 A).-]
   - C.9 Selection: [-The further sample of Section 4.7 … Authors were not asked for code (Section C.1).-] / 한 [-4.7절의 추가 표본은 … (C.1절).-]
   - C.10: [-Every change is listed in the supplementary material.-] / 한 [-모든 수정은 보충 자료에 나열한다.-]
   - C.12: "**Markowitz Meets Bellman.**" 단락 삭제. WaveCorr 단락에서 [-The result concerns the public code and data as we ran them.-] / 한 [-이 결과는 우리가 돌린 공개 코드와 자료에 관한 것이다.-]
