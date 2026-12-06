# 273위 논문 실행 재현 (사전 등록, 2026-12-06)

> 상태: **확정(실행 전).** 이 문서와 `replication/rank273/judge.py`(자체 시험 통과)를 커밋한 뒤 환경을 구성하고 실행한다. 결과를 본 뒤 기준을 바꾸지 않는다.
> 상위 규칙: `notes/repro_extension_prereg.md` §3. 여기에는 이 논문에 적용한 값만 적는다.
> 대상: Pavithra B., Vijayashree J., "Memory-augmented deep reinforcement learning framework for portfolio optimization with path-dependent transaction costs", *Array* 31 (2026) 100991, doi:10.1016/j.array.2026.100991 (CC BY). 저장소: github.com/pavithraB2024/Memory-Agumented-SAC-DRL-Portfolio-Optimization, 7ec4922.

## 0. 실행 전에 코드와 논문을 읽고 안 사실 (성과 파일은 열지 않음)
- **주 결과표:** 결과 절 6장의 첫 성과표는 표 2 "Out-of-sample evaluation of portfolio strategies"다. DRL 행은 시드 42, 43, 44의 평균 ± 표준편차다.
- **제안 방법 행:** 논문은 Memory SAC(LSTM)를 대표 에이전트로 서술한다(6.1절). README도 "manuscript headline agent"라고 적는다. 표의 첫 제안 행도 이것이다.
- **보고값(표 2, 샤프):**
  - Memory SAC(LSTM): 0.86 ± 0.28
  - Equal weight: 1.54(규칙상 기준점, 동일 비중이 1순위)
- **C1:** 보고표에서 제안 방법(0.86)이 기준점(1.54)보다 낮다. 상위 §3.2의 C1은 "보고표에서 제안 방법이 기준점보다 높다면"에만 적용되므로, 이 논문에는 **적용하지 않는다**. 종합 판정에서 C1 조건은 충족된 것으로 본다(§3).
- **논문과 코드의 기간 차이:** 논문 5.1절은 2014–2024, 2,008거래일, 시험 478일이라고 적는다. 코드(`scripts/prepare_headline_dataset.py`)는 2015-02-01–2024-12-31, BTC-USD·SPY·TLT·GLD다("Manuscript dates"라는 주석이 있다). README는 1,949일, 시험 327일이라고 적는다. 기간은 바꾸지 않고 코드 그대로 돌린다(상위 §3.6 금지 항목). 실제 시험 일수는 운영 기록에 적는다.
- **다중 시드 경로:** README 3단계는 `scripts/run_robustness_tests_improved.py`가 다중 시드 표 자료를 다시 만든다고 적는다. 이 스크립트는 `models/robustness/sac_{ARCH}_seed_{s}_best.pth`(없으면 `.pth`)를 읽는다. 이 파일을 만드는 명령은 README에 없다. README 2단계의 LSTM 학습 명령에 `--seed s`와 그 저장 경로를 주어 만든다(§2 R2).
- **자료 경로:** README 1단계는 `complete_dataset_causal.csv`를 만든다. 학습·다중 시드 평가 스크립트의 기본값은 `complete_dataset_enhanced.csv`인데, README 경로로는 이 파일이 생기지 않는다. README 2단계 명령처럼 `causal`을 명시한다(경로 수정).
- **체크포인트 선택:** `train_sac.py`는 5,000스텝마다 **시험 구간**(뒤 20%)에서 평가하고, 평균 수익률이 최고일 때 `_best.pth`를 저장한다. 즉 시험 구간을 보고 모델을 고른다. 코드 그대로 따르고 바꾸지 않는다. 해석에서 적는다.
- **샤프 정의:** `evaluate_for_paper.evaluate_agent`의 (연 수익률 − 0.02) / 변동성이다.
- **기준점 계산:** 표 2의 기준선 행은 `main.py`에 숫자로 박혀 있다("reproduced here verbatim"). 그 출처라고 적힌 `run_baseline_backtests.py`는 README 경로에 없는 `complete_dataset.csv` 전체 기간을 쓴다. 그래서 기준점은 `scripts/evaluate_for_paper.py`(시험 구간 뒤 20%, `EqualWeightAgent`, 같은 `evaluate_agent`)가 출력하는 "Equal-Weight Return: …, Sharpe: x"로 한다. 이 값은 판정에 쓰지 않고, 자료 일치 여부만 적는다.
- **모의 자료 대체:** `src/data_pipeline/download.py`는 FRED 키가 없거나 받기에 실패하면 모의 금리를 쓴다("Using mock data", "Using mock treasury rates"). 우리 실행에서 이 문구가 나오면 **U(실행 불가: 모의 자료)**다.
- **시드:** 상위 §3.5에 따라 논문과 평가 스크립트 기본값이 밝힌 시드 42, 43, 44를 모두 돌린다. 시드마다 첫 완주 실행만 쓴다.
- **논문 환경:** 밝히지 않았다. README는 "1 to 3 hours on a single mid-range GPU"라고 적는다.

## 1. 실행 경로
1. `FRED_API_KEY`를 설정하고 `python scripts/prepare_headline_dataset.py`를 돌린다.
2. 시험 실행: 버리는 사본에서 LSTM 학습을 `--total-timesteps 5000`(시드 42)으로 한 번 돌려 시간 T를 잰다. 5,000번째 스텝의 시험 구간 평가 1회가 포함된다. 시드당 추정은 T × 40이고, 3시드 추정은 그 3배다. 출력은 성과를 보지 않고 지운다. 진행 막대의 스텝 수와 속도만 남긴다.
3. 3시드 추정이 48시간에서 1단계 실측을 뺀 값 이하일 때만 본 실행을 한다. s = 42, 43, 44 순서로 다음을 돌린다.
   `python scripts/train_sac.py --network-type LSTM --data-path data/processed/complete_dataset_causal.csv --model-save-path models/robustness/sac_LSTM_seed_{s}.pth --total-timesteps 200000 --seed {s}`
4. `python scripts/run_robustness_tests_improved.py --archs LSTM --seeds 42 43 44 --data data/processed/complete_dataset_causal.csv`
   - 생성된 `results/robustness/detailed_results_multi_arch.csv`를 `replication/rank273/detailed_results_multi_arch.csv`로 복사한다.
   - 실행 로그를 `replication/rank273/robustness_log.txt`로 저장한다.
5. `python scripts/evaluate_for_paper.py --model models/robustness/sac_LSTM_seed_42_best.pth`를 돌리고, 출력을 `replication/rank273/eval_for_paper_log.txt`로 저장한다(기준점용).
6. 1단계 로그를 `replication/rank273/prep_log.txt`로 저장한다(모의 자료 문구 확인용).
7. `python3 replication/rank273/judge.py judge replication/rank273 <out.json>`을 한 번 돌린다.
- GRU·Transformer·MLP·PPO·위기·비용 민감도는 돌리지 않는다.
- 저장소의 `results/`, `models/`에는 `.gitkeep`만 있어서, 옮길 성과 파일은 없다.

## 2. 허용 수정 (상위 §3.6 닫힌 목록 안)
- R1: 자료 경로. 학습·평가에 `--data-path/--data data/processed/complete_dataset_causal.csv`를 명시한다.
- R2: 저장 경로. 시드별 체크포인트를 평가 스크립트가 읽는 이름(`models/robustness/sac_LSTM_seed_{s}.pth`)으로 저장한다.
- R3: 라이브러리.
  - `requirements.txt`는 하한(>=)만 적는다. 그중 실행 경로에서 import되는 것만 설치한다: torch, numpy, pandas, scipy, scikit-learn, hmmlearn, gymnasium, yfinance, fredapi, matplotlib, seaborn, tqdm, joblib.
  - 디스크 때문에 97위 환경(`~/r97/env`, torch 2.6.0, 하한 충족) 위에 `--system-site-packages` 가상환경을 만들고, 빠진 것만 더한다. 97위 환경 자체는 바꾸지 않는다.
  - mlflow·wandb·streamlit 등 실행 경로 밖 패키지는 설치하지 않는다. `pip freeze`로 기록한다.
- R4: FRED 키는 환경변수 `FRED_API_KEY`로 준다(코드가 읽는 이름).
- 그 밖의 수정이 필요하면 diff로 남기고 운영 기록에 적는다.

## 3. 판정 (고정, `replication/rank273/judge.py`)
- **입력과 U 조건:** `detailed_results_multi_arch.csv`의 LSTM 행이다. 시드 42, 43, 44 세 행이 모두 있어야 한다. 하나라도 없거나, `prep_log.txt`에 모의 자료 문구가 있으면 **U**다.
- **대상:** 세 시드 `sharpe_ratio`의 평균(반올림하지 않음)을 보고값 0.86과 비교한다. |Δ| ≤ 0.10이면 재현, ≤ 0.25면 부분, 그 밖은 미재현이다.
- **기준점(서술용):** `eval_for_paper_log.txt`의 Equal-Weight 샤프와 1.54를 비교한다. |Δ| ≤ 0.02이면 자료 일치다. 판정에는 쓰지 않는다.
- **C1:** 적용하지 않는다(§0). 우리 값에서 LSTM 평균이 EW보다 높은지 낮은지는 서술로만 적는다.
- **종합:** 재현이면 R, 미재현이면 N, 부분이면 P다.
- **예산:** 시험 실행 추정이 예산을 넘으면 본 실행 없이 **U(예산 초과)**다.

## 4. 예산 (상위 §3.7)
- 사람 작업 8시간, 계산 48시간(3시드 합산, 1·4·5단계 포함), 디스크 20 GB.
- **GPU 순서:** 97위 본 학습이 끝난 뒤 본 학습을 한다. 254위 일정도 rank 순서를 따른다. 1단계 자료 준비와 시험 실행은 GPU를 거의 쓰지 않거나 짧다. 그래서 97위 본 학습 중에 해도 된다.
  - 단, 시험 실행 시간은 97위 학습과 동시에 재면 부풀려진다. 그러면 추정이 커지는 쪽으로 치우친다. 이 경우 추정치가 예산을 넘으면, 97위 학습이 끝난 뒤 시험 실행을 한 번 다시 해서 그 값으로 정한다.
- 서버 C: 여유가 25 GB 이상일 때만 시작한다.

## 5. 미리 적는 예상
- 보고 표준편차가 0.28이라 3시드 평균의 우연 변동도 크다(대략 0.16). 재현 문턱 0.10 안에 들 가능성은 높지 않다고 본다(예상 P 또는 N).
- 가격 자료를 실행 당일 yfinance로 받는다. 그래서 수정주가가 달라질 수 있다.

## 6. 한계 (미리 적음)
- 논문이 적은 기간(2014–2024)과 코드 기간(2015-02–2024-12)이 다르다. 코드 기간을 쓴다.
- 체크포인트를 시험 구간 성과로 고르는 코드다. 따라서 이 판정은 "같은 절차를 다시 돌렸을 때 같은 수치가 나오는가"만 본다. 일반화 성능을 말하지 않는다.
- GPU와 라이브러리 버전이 논문과 다를 수 있다(논문 미기재).

## 운영 기록
- 2026-12-06: 논문·저장소 읽기, 이 문서와 판정 스크립트 작성.
- 2026-12-06 16:41 (서버 `~/r273`): 저장소 7ec4922를 받았다. `results/`, `models/`는 비어 있다. 97위 환경 위 가상환경(R3)은 실행 경로 import를 모두 충족해, 더한 패키지가 없다(torch 2.6.0, gymnasium 1.4.0, yfinance 1.8.0, hmmlearn 0.3.3, pandas 2.3.3, numpy 1.26.4). 자료 준비는 254위 시험 실행 뒤에 한다(착수 순서).
- 2026-12-06 20:48:37–20:48:43: 1단계 자료 준비(rc=0, 6초). 모의 자료 문구는 없었다. 자료는 1,877행(2015-06-24–2024-12-27)이고, 시험 구간은 뒤 376행(2023-01-31부터)이다. 논문은 2,008일·시험 478일, README는 1,949일·시험 327일이라고 적는다. 기간·일수가 셋 다 다르다. 코드 그대로 둔다(§6).
- 97위 시험 실행 뒤에 자동으로 5,000스텝 시험 실행이 돌도록 걸었다(tmux `r273p`).
- 20:51 첫 시험 실행은 저장 폴더 `models/robustness`가 없어서 마지막 저장에서 멈췄다. 빠진 폴더를 만들고(허용 수정) 다시 돌렸다. 20:54:43–20:57:41, rc=0, 178초가 걸렸다. 시드당 추정은 178초 × 40 ≈ 2.0시간이고, 3시드면 약 5.9시간이다. 예산 안이다.
- 20:58:28 본 실행을 시작했다. 그러나 서버 C: 여유가 20 GB였다. §4의 시작 조건(25 GB 이상)을 지키지 못한 것이다. 그래서 20:58:51에 멈췄다. 출력은 보지 않았다. 체크포인트와 로그는 지웠다.
  - C: 여유는 시작 전 27 GB에서 19 GB로 줄었다. 원인은 WSL 가상 디스크(ext4.vhdx 28.4 GB)와 swap.vhdx(4 GB)의 증가로 보인다. 254위 시험 실행 때 메모리 부족으로 스왑이 찼다.
  - C: 여유를 확보한 뒤 같은 명령으로 처음부터 다시 시작한다. 판정에는 그 첫 완주 실행만 쓴다.
- 21:00–21:03: 사용자 결정에 따라 WSL 디스크를 압축했다. 끝난 작업의 파일(HF 캐시, 364위 환경, 254위 저장소·환경)을 지우고, fstrim과 diskpart compact를 했다. ext4.vhdx는 28.4 GB에서 22.5 GB로 줄었고, C: 여유는 30.6 GB가 됐다.
- 21:02:55 본 실행을 처음부터 다시 시작했다(시드 42→43→44 → 다중 시드 평가 → evaluate_for_paper). 이전 시도는 23초 만에 멈췄고 출력은 지웠으므로, 이번이 첫 완주 대상이다.
