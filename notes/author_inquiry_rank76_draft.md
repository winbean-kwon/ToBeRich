# 76위 저자 문의 메일 초안 (2026-12-05, 사용자가 직접 발송)

- 대상: arXiv 2601.18811, "Variational Quantum Circuit-Based Reinforcement Learning for Dynamic Portfolio Optimization"(Gurgul, Chen, Lessmann). 공개 저장소는 VincentGurgul/qrl-dpo-public(평가자 A가 본 커밋 c8bd4e0).
- 받는 사람: 논문에 적힌 교신 저자. 주소는 사용자가 논문 PDF에서 확인한다.
- 원칙: 중립적인 질문만 한다. 오류라고 단정하지 않고, 답이 없어도 점검표 코드는 바꾸지 않는다. 답이 오면 "저자 확인"으로 따로 적는다.
- 근거(2026-12-05 재확인):
  - 논문 본문(1188행 부근)에 "transaction cost of 0.15 % per trade"라고 적혀 있다. 저장소의 .py 파일에서 transaction, cost, fee, commission, 0.0015를 검색하면 하나도 나오지 않는다.
  - MAIN.py 69행: `std = percentile 75 − percentile 25`. 출력 이름은 "std"이고, 논문 표 주석은 "standard deviation"이다.
  - MAIN.py 51행: `'SEED': 68`. 시드는 하나다.

---

Subject: Question about the evaluation code for "Variational Quantum Circuit-Based RL for Dynamic Portfolio Optimization" (arXiv 2601.18811)

Dear Dr. Gurgul,

I am an undergraduate student writing a thesis on how reinforcement-learning portfolio papers report their evaluation. Your paper is one of the two studies in our sample with public training and evaluation code, so thank you for releasing qrl-dpo-public.

While reading the code (commit c8bd4e0), I could not match three points to the paper. I may have missed something, so I would be grateful for a short clarification:

1. Transaction cost. The paper states that all results include a transaction cost of 0.15% per trade. I could not find where this cost is deducted in the public code (for example in utilities/metrics.py). Is it applied in another file or version, or were the reported results computed without it?
2. Dispersion. In MAIN.py the value printed as "std" is the difference between the 75th and 25th percentiles across folds. Do the values in parentheses in the results tables show this interquartile range, or a standard deviation?
3. Seeds. MAIN.py fixes SEED = 68. Were the reported results obtained with this single seed, or averaged over several?

I will describe your answers accurately in the thesis, and only with your permission. If you prefer not to reply, I will report only what the public code shows.

Thank you for your time.

Kind regards,
[이름]
[소속 — 사용자가 채움]
