# 76위 저자 문의 메일 초안 (2026-12-05)

> **보내지 않음(사용자 결정, 2026-12-06).** 논문에는 저자 확인 없이 공개 코드와 논문 본문이 보여 주는 것만 쓴다.

- 대상: arXiv 2601.18811, "Variational Quantum Circuit-Based Reinforcement Learning for Dynamic Portfolio Optimization"(Gurgul, Chen, Lessmann). 공개 저장소는 VincentGurgul/qrl-dpo-public(평가자 A가 본 커밋 c8bd4e0).
- 받는 사람: 논문에 적힌 교신 저자. 주소는 사용자가 논문 PDF에서 확인한다.
- 원칙: 중립적인 질문만 한다. 오류라고 단정하지 않고, 답이 없어도 점검표 코드는 바꾸지 않는다. 답이 오면 "저자 확인"으로 따로 적는다.
- 근거(2026-12-05 재확인):
  - 논문 본문(1188행 부근)에 "transaction cost of 0.15 % per trade"라고 적혀 있다. 저장소의 .py 파일에서 transaction, cost, fee, commission, 0.0015를 검색하면 하나도 나오지 않는다.
  - MAIN.py 69행: `std = percentile 75 − percentile 25`. 출력 이름은 "std"이고, 논문 표 주석은 "standard deviation"이다.
  - MAIN.py 51행: `'SEED': 68`. 시드는 하나다.
  - (12-06 추가) 4.4절은 학습은 시뮬레이터, 추론은 IBM Eagle r3 QPU(10,000샷)라고 적는다. 표 5.1의 QPU 각주(3)는 실행 시간 열에만 붙어 있고, 샤프의 출처는 적혀 있지 않다. 우리 실행 결과(`notes/rank76_repro_result.md`)가 보고값과 달라 질문 4를 추가했다. 결과 숫자는 메일에 쓰지 않는다.

---

Subject: Question about the evaluation code for "Variational Quantum Circuit-Based RL for Dynamic Portfolio Optimization" (arXiv 2601.18811)

Dear Dr. Gurgul,

I am an undergraduate student writing a thesis on how reinforcement-learning portfolio papers report their evaluation. Your paper is one of the two studies in our sample with public training and evaluation code, so thank you for releasing qrl-dpo-public.

While reading the code (commit c8bd4e0), I could not match four points to the paper. I may have missed something, so I would be grateful for a short clarification:

1. Transaction cost. The paper states that all results include a transaction cost of 0.15% per trade. I could not find where this cost is deducted in the public code (for example in utilities/metrics.py). Is it applied in another file or version, or were the reported results computed without it?
2. Dispersion. In MAIN.py the value printed as "std" is the difference between the 75th and 25th percentiles across folds. Do the values in parentheses in the results tables show this interquartile range, or a standard deviation?
3. Seeds. MAIN.py fixes SEED = 68. Were the reported results obtained with this single seed, or averaged over several?
4. Simulator or hardware. Section 4.4 describes deploying the trained circuits to the IBM Eagle r3 QPU for inference (10,000 shots), and in Table 5.1 the QPU footnote is attached to the execution times. Are the Sharpe ratios of the quantum agents in Table 5.1 computed from the QPU inference runs or from the statevector simulator? When we ran MAIN.py with the statevector simulator, our results differed from Table 5.1, so this would help us describe the comparison correctly.

I will describe your answers accurately in the thesis, and only with your permission. If you prefer not to reply, I will report only what the public code shows.

Thank you for your time.

Kind regards,
[이름]
[소속 — 사용자가 채움]
