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
