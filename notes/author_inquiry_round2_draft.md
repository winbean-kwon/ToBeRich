# 저자 문의 2차 초안 (미발송 — 사용자 확인 후 발송, 2026-11-30)

> 기존 `notes/author_inquiry_draft.md`(사용자 수정본)는 건드리지 않고 별도 파일로 쓴다. 원칙은 1차와 같다.
> - 재현 성과 수치는 보내지 않는다.
> - 설정을 묻고, 코드에서 본 점은 "제가 잘못 읽었는지" 묻는 형태로 쓴다.
> - 일부만 답해도 된다고 적고, 확인에 쓴 스크립트를 공유하겠다고 제안한다.
>
> 이번에 보내는 이유: 리뷰어 지적 M6. 논문에 결함이나 미재현을 공개하는 대상에게는 해명 기회를 주는 것이 공정하다.
> 받는 사람의 이름과 주소는 각 논문 1쪽에서 사용자가 확인해 넣는다. 보내는 사람의 이름·소속·주소도 발송 전에 확인한다. 발송하면 `notes/author_inquiry_log.md`에 날짜를 적는다.

---

## 1. WaveCorr (Marzban, Delage, Li, 2021; 공개 저장소 @20ff832)

**Subject:** A question about the data loading in the WaveCorr repository

Dear Dr. [이름],

My name is Seungbin Kwon, an undergraduate student at Hanyang University. For my graduation thesis I am re-running several published RL portfolio methods with their official code, and WaveCorr is one of them. Thank you for releasing the code and data; the repository was straightforward to run.

While checking the inputs, I noticed something I would like to confirm with you, in case I have misread the code.

1. **Date alignment of the input files.** `wavecorr_input.py` joins the stock files by row position (in `os.listdir` order) rather than by date. In the Canadian data, `MRU.csv` and `SJR.B.csv` lack three trading days in May 2006 (2006-05-25, 26 and 29), so from that point on their rows appear to carry dates three trading days later than the other files on the same row. Was the data aligned by date in the runs behind the paper, or were these two files perhaps not among the 50 stocks used?
2. **The 50-stock subset.** The code reads the first 50 files in directory order. Could you tell me which 50 stocks were used for Table 2, or how they were selected?
3. **Hyperparameters.** The defaults in the repository (learning rate 1e-4, decay 0.9999, 3000 epochs) differ from those listed in the appendix (5e-5, 0.99999, 5000). Which setting produced the reported results?

Any answer, even to only part of these, would help me describe the method accurately. I would be happy to share the short script I used to check the dates.

Best regards,
Seungbin Kwon
Hanyang University, [학과] | [이메일]

---

## 2. Adaptive DDPG (Li, Li, Zhan, Liu, ICML 2019 workshop; arXiv 1907.01503)

**Subject:** A question about the test environment of Adaptive DDPG

Dear Dr. [이름],

My name is Seungbin Kwon, an undergraduate student at Hanyang University. For my graduation thesis I am re-running several published RL portfolio methods with their official code, including Adaptive DDPG. Thank you for making the code available.

There is one point in the test environment that I would like to understand correctly.

1. In `portfolio_testenv.py`, an array `normalized_market_diff` is set to a different value on fixed row ranges (for example `[3268+300:3268+520]` and `[3268+980:3268+1080]`), and, as far as I can tell, actions on those days are replaced by sales. Is this rule part of the method described in the paper (for example, a market-condition signal), and how were these row ranges determined?
2. How many training timesteps (or epochs) were used for the reported results?

If I have misread the code, I would be grateful for a correction. A short answer to either question would be very helpful.

Best regards,
Seungbin Kwon
Hanyang University, [학과] | [이메일]

---

## 3. MARS (AAAI 2026)

**Subject:** Questions about the evaluation setup of MARS

Dear Dr. [이름],

My name is Seungbin Kwon, an undergraduate student at Hanyang University. For my graduation thesis I am re-running several recent RL portfolio methods with their official code, and MARS is one of them. Thank you for releasing the code.

I would like to confirm two points so that I describe your evaluation accurately.

1. **Evaluation window.** Which test dates (and how many trading days) were used for the reported results? The bundled test file covers 2024-01-02 to 2024-12-30.
2. **Code version and checkpoint selection.** A later commit in the repository changes how the checkpoint is selected. Which version of the code, and which checkpoint rule, produced the reported table?

Any answer, even partial, would be very helpful.

Best regards,
Seungbin Kwon
Hanyang University, [학과] | [이메일]

---

## 4. Margin Trader

**Subject:** A question about the experimental settings of Margin Trader

Dear Dr. [이름],

My name is Seungbin Kwon, an undergraduate student at Hanyang University. For my graduation thesis I am re-running several RL portfolio methods with their official code, including Margin Trader. Thank you for making the code available.

Could you tell me which settings produced the reported results? In particular, I would like to know the training length, the random seeds, and the data period. If the released script differs from the configuration used in the paper, a pointer to the difference would help me describe your method accurately.

Best regards,
Seungbin Kwon
Hanyang University, [학과] | [이메일]

---

### 발송 전 확인할 것(사용자)
- 각 논문의 교신저자 주소, 직함, 성
- WaveCorr 질문 1의 날짜 세 개(우리 기록: `notes/wavecorr_fixed_weight_result.md` 3절, `HANDOFF_2026-11-30.md` 4절)
- MARS 후속 커밋의 내용(`notes/mars_t4_o1_result.md`)과 Margin Trader의 논문 설정(`notes/funnel_f4_margintrader.md`)을 대조해 질문을 구체화할지 여부
- 지도교수 참조 여부
