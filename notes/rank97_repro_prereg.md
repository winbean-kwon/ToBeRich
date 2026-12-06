# 97위 논문 실행 재현 (사전 등록, 2026-12-06)

> 상태: **확정(실행 전).** 이 문서와 `replication/rank97/judge.py`(자체 시험 통과)를 커밋한 뒤 환경을 설치하고 실행한다. 결과를 본 뒤 기준을 바꾸지 않는다.
> 상위 규칙: `notes/repro_extension_prereg.md` §3(대상 수치, 허용폭, 종합 판정, 시드, 수정, 예산). 여기에는 이 논문에 적용한 값만 적는다.
> 대상: Pavithra B., Vijayashree J., "Event-driven graph reinforcement learning for risk-aware portfolio optimization", *Machine Learning with Applications* 26 (2026) 101018, doi:10.1016/j.mlwa.2026.101018 (CC BY). 저장소: github.com/pavithraB2024/Event_Driven_Portfolio_Optimization, master 105d23f(점검표 평가자 A가 본 것과 같다).

## 0. 실행 전에 코드와 논문을 읽고 안 사실 (성과 파일은 열지 않음)
- **주 결과표:** 결과 절은 5장 "Empirical evaluation of the proposed model"이다. 그 첫 성과표는 5.2절이 인용하는 표 10 "Comparative benchmark performance on the 28-asset portfolio"다. 4장은 "Architecture validation via ablation study"라 결과 절로 보지 않는다(표 3–9는 절제 실험이다).
- **보고값(표 10, 샤프):**
  - GNN-SAC(제안): 2.11
  - Buy-and-Hold(Market): 1.34
  - 동일 비중 행은 없다. 규칙상 다음 순서인 매수 후 보유(시장)가 기준점이다.
- **기준점 행의 실제 계산:** 평가 코드(`scripts/evaluation/evaluate_gnn_sac.py` 812–825행)의 "Buy-and-Hold (Market)" 행은 매일 동일 비중으로 재조정하고 거래비용 0.25%를 뺀다. 판정에는 코드가 계산한 그 행을 그대로 쓴다.
- **모의 결과 대체 경로:** 같은 파일 644–712·787–809행에 대체 경로가 있다.
  - GNN-SAC 체크포인트가 없거나 불러오기에 실패하면, "FALLING BACK TO SIMULATED RESULTS FOR VISUALIZATION"을 출력한다.
  - 이어서 LSTM-SAC 자산 곡선 × 1.0→1.35 선형 배수 × 잡음으로 GNN-SAC 값을 만든다(출력 문구 "Target > 2.0 Sharpe").
  - 이 값이 결과표의 "Event-Driven GNN-SAC (Ours)" 행에 그대로 들어간다.
  - 논문 표 10이 이 경로로 만들어졌다는 증거는 없다. 판정 근거로 쓰지 않는다. 우리 실행에서 이 경로가 켜지면 판정하지 않는다(§3).
- **체크포인트:**
  - `main.py --reproduce benchmark`는 `models/gnn_sac_event_driven_28stocks_best.pth`를 쓴다. 학습 스크립트는 이 파일을 **검증 구간 샤프 최고**일 때 저장한다(`train_gnn_sac.py` 528–683행). 검증 구간은 2012-12-06~2013-11-03이고, 시험 구간은 2013-11-04~2014-03-14다.
  - README는 "canonical checkpoint is step 40,000"이라고 적는다. 저장소의 `results/`에는 시험 구간 평가 파일이 스텝별(5천–7.5만)로 들어 있다. 판정은 코드 기본 경로(`_best.pth`)를 쓴다. README의 40,000 스텝 기준은 따르지 않고 서술만 한다.
- **시드:** `env.reset(seed=42)`만 있고 torch·numpy 전역 시드는 없다. 논문에 시드나 반복 수는 없다. 상위 규칙 §3.5에 따라 코드 그대로 **1회**, 첫 완주 실행만 판정한다.
- **자료:**
  - 가격은 yfinance로 실행 당일에 받는다.
  - 거시 지표는 FRED(사용자 키)에서 받는다.
  - 뉴스는 Kaggle "Massive Stock News Analysis DB"(miguelaenlle)에서 받는다. `news_ingester.py`는 `data/raw/news.csv`의 `stock` 열, `news_processor.py`는 `title` 열, `graph_builder.py`는 `date` 열을 읽는다. 데이터셋 파일 중 이 세 열을 모두 가진 파일(`analyst_ratings_processed.csv`)을 `news.csv`로 둔다. README에는 이 대응이 적혀 있지 않으므로 허용 수정(경로)으로 기록한다. 세 열을 모두 가진 파일이 하나가 아니면, 행 수가 가장 많은 파일을 쓰고 그 사실을 적는다.
- **설치 범위:** 실행 경로의 import는 torch, transformers, datasets, gymnasium, hmmlearn, fredapi, yfinance, sklearn, scipy, pandas 등이다. torch_geometric·dgl·stable-baselines3는 실행 경로에서 import되지 않으므로 설치하지 않는다(디스크). 버전은 requirements.txt의 하한을 만족하는 설치 당일 버전이고, `pip freeze`로 기록한다.
- **논문 환경:** Windows 11, RTX 3050, 12 GB RAM이다. 우리 환경은 GTX 1650(4 GB) 노트북 서버의 WSL이다.

## 1. 실행 경로 (README 순서, 제안 모델만)
1. `scripts/data_prep/prepare_28stocks_dataset.py`
2. `scripts/data_prep/generate_mrc_dataset.py` → `scripts/training/train_finbert_mrc.py --epochs 3` → `news_ingester.py --portfolio 28stocks` → `news_processor.py --portfolio 28stocks --force`
3. README Step 3의 1번 명령(Event-Driven GNN-SAC, 150,000 스텝, 인자 그대로)
4. `main.py --mode load --model 1 --reproduce benchmark` → 그 출력(평가 로그)을 `replication/rank97/eval_log.txt`로 저장한다.
- LSTM-SAC, GraphSAGE-PPO, 절제·위기·XAI는 돌리지 않는다. 평가 코드는 이들 체크포인트가 없으면 해당 행을 건너뛴다.
- 실행 전에 저장소에 들어 있던 `results/`와 `simulations/`를 `shipped_results/`로 옮긴다. 열지 않고, 우리 출력과 섞이지 않게 하기 위해서다.

## 2. 허용 수정 (상위 §3.6 닫힌 목록 안)
- R1: Kaggle 파일을 `data/raw/news.csv`로 둔다(§0).
- R2: FRED 키는 환경변수 `FRED_API_KEY`로 준다(코드가 읽는 이름).
- R3: 위 `results/` 이동.
- 그 밖의 수정이 필요하면 diff로 남기고 운영 기록에 적는다. 금지 목록(스텝 수·하이퍼파라미터·기간·종목·모델 논리)을 건드려야 하면 실행 불가다.

## 3. 판정 (고정, `replication/rank97/judge.py`)
- 평가 로그에 "FALLING BACK TO SIMULATED", "Generating Simulated", "Forcing Simulation" 중 하나라도 있으면 **U(실행 불가: 모의 결과)**다.
- GNN-SAC 샤프: |Δ| ≤ 0.10이면 재현, ≤ 0.25면 부분, 그 밖은 미재현이다.
- 기준점(Buy-and-Hold 행): |Δ| ≤ 0.02이면 자료 일치, 아니면 자료 불일치다. 판정에는 쓰지 않는다.
- C1: 우리 실행에서 GNN-SAC 샤프 > Buy-and-Hold 행 샤프인가.
- 종합: 재현이고 C1이 참이면 R, 미재현이면 N, 그 밖은 P다.
- 로그의 샤프는 소수 둘째 자리까지 출력된다. 반올림 그대로 쓴다.

## 4. 예산 (상위 §3.7)
- 사람 작업 8시간(이 문서 작성 전 코드 읽기 포함, 운영 기록의 시각으로 잰다)
- 계산 48시간(1–4단계 전체, 서버 하나)
- 디스크 20 GB
- 3단계는 먼저 짧은 시험(2,000 스텝)으로 시간을 재서 150,000 스텝 시간을 추정한다. 추정치가 48시간에서 1·2단계 실측을 뺀 값을 넘으면 본 실행 없이 예산 초과(U)다. 시험 실행의 출력(체크포인트·로그)은 성과를 보지 않고 지운다.
- 서버 C: 여유는 25 GB 이상일 때만 시작한다(2026-12-06 확인 40.1 GB).

## 5. 미리 적는 예상
- 90일 구간 하나, 시드 하나라 샤프의 우연 변동이 크다. 2.11 ± 0.10 안에 들 가능성은 낮다고 본다(예상 P 또는 N).
- 뉴스 처리(약 0.15초/헤드라인)와 학습 시간 때문에 12-11 마감 전에 판정이 나오지 않을 수 있다. 그러면 상위 §4대로 "진행 중"으로 적는다.

## 6. 한계 (미리 적음)
- 시드 하나, 구간 하나다. 재현 문턱은 관례적이다.
- yfinance 수정주가는 다시 받을 때마다 바뀔 수 있다. 뉴스 자료는 Kaggle 판(내려받은 날짜를 기록한다)이다.
- GPU가 논문(RTX 3050)과 다르다.

## 운영 기록
- 2026-12-06: 코드 읽기와 이 문서 작성. FRED 키는 사용자가 발급해 서버 `~/r97/fred_key`(권한 600)에 저장했다. Kaggle 토큰은 대기 중이다.
- 2026-12-06 (서버 실행, 시각은 서버 `~/r97/logs/timeline.txt`): Kaggle 뉴스 자료(`analyst_ratings_processed.csv`)를 15:24에 내려받았다. 받은 파일은 확장자 없는 zip이었고, `.zip`으로 이름을 바꿔 풀었다. 1단계는 15:24:49–15:24:57, 2a단계는 15:26:28–15:26:29에 돌았다.
- 환경 수정(코드는 바꾸지 않음): 2b(FinBERT 학습)가 두 번 실패했다. 첫째 원인은 transformers 4.57이 `.bin` 가중치를 읽으려면 torch 2.6 이상을 요구한 것이고, torch를 2.5.1에서 2.6.0+cu124로 올렸다. 둘째 원인은 Trainer가 accelerate를 요구한 것이고, accelerate 1.15.0을 설치했다. 바꿀 때마다 `pip_freeze*.txt`로 환경을 남겼다. 세 번째 시도(15:37:53–15:42:10)에서 성공했다.
- 2c 뉴스 연결(15:42:10–15:42:15): 기사 31,944건이 28종목에 연결됐다. CVX·GE·HON·MSFT·SHEL 5종목은 0건, BA·INTC·JPM·WMT는 각 10건이다. 코드가 처리하는 대로 두고 손대지 않는다(자료 차이로 한계에 적는다).
- 2d 뉴스 처리는 15:42:15에 시작했고, 16:32 기준 43%이며 약 1시간이 남았다.
- 시험 실행 대기 스크립트에 오류가 있었다. 대기 조건이 timeline의 아무 "FAIL"이나 잡아서, 이미 지난 2b 실패 줄 때문에 시작하자마자 끝났다. 조건을 "STEP2_OK 또는 FAIL s2c/s2d"로 고쳐 16:33에 다시 걸었다. 성과와 무관한 운영 수정이다.
- 디스크: 16:32 기준 C: 여유 27 GB(시작 시 40.1 GB), `~/r97` 7.7 GB, HF 캐시 3.2 GB.
- 2026-12-06 17:31 시험 실행 첫 시도는 2초 만에 끝났다(rc=1, `ModuleNotFoundError: src`). 학습 스크립트가 저장소 루트를 import 경로로 가정한다. 그래서 `PYTHONPATH=<저장소 루트>`를 준다(경로 수정, README의 평가 명령도 `PYTHONPATH=.`를 쓴다).
- 20:40 두 번째 시도는 6초 만에 끝났다(rc=0이지만 학습 없음). 메시지는 "Error: data/28stocks_data.npy not found"이다.
  - README 1–2단계는 이 파일을 만들지 않는다.
  - `main.py`의 파이프라인 표는 이 파일을 6단계 `scripts/data_prep/build_graphs.py`의 출력이라고 적는다. 그러나 그 스크립트는 `top10`과 `portfolio_data_20`의 인접 행렬만 저장한다.
  - 저장소에서 `{portfolio}_data.npy`를 저장하는 스크립트는 `scripts/data_prep/prepare_data.py` 하나다. 인자 없이 top10과 28stocks를 만들고, 기간은 2002-01-01–2022-04-01, yfinance와 FRED를 쓴다.
- **추가 결정(실행 전, 성과 미관찰):**
  - R5: 누락된 입력 생성 단계로 `prepare_data.py`를 인자 없이 한 번 실행한다. 저장소 파일은 고치지 않는다.
  - `main.py` 파이프라인을 따르기 위해 `build_graphs.py`도 한 번 실행하고, rc를 기록한다.
  - `28stocks_adj.npy`는 저장소 어느 스크립트도 만들지 않는다. 그래서 `graph_builder.py`의 코드 동작대로 단위행렬 대체가 일어난다. 이것을 한계에 적는다.
  - 판정 실행도 같은 입력을 쓴다.
- 20:48:12–20:48:37: `prepare_data.py`를 돌렸다(rc=0). 결과는 `28stocks_data.npy`(5265×43×32)와 top10 자료다.
  - 같은 시각에 `28stocks_adj.npy`(43×43)도 생겼다. 위에서 "단위행렬 대체가 일어난다"고 미리 적었는데, 이것은 틀렸다. 인접 행렬 파일이 있으므로 대체는 일어나지 않는다.
  - `build_graphs.py`는 rc=0이었다(top10 인접 행렬, 20:48:37–38).
- 20:48:42 시험 실행 세 번째 시도를 시작했다.
- 20:49:28 세 번째 시험 실행이 46초에 끝났다(rc=1). 동적 그래프 5,098일 생성 뒤, 294행 `val_mask.values`에서 AttributeError가 났다. pandas 0.24.2·1.1.3·2.3.3 모두에서 같은 오류가 남을 확인했다. 허용 목록 밖의 코드 수정이 필요하므로 판정은 U(실행 불가)다. 결과는 `notes/rank97_repro_result.md`에 있다.
