# 254위 논문 실행 재현 (사전 등록, 2026-12-06)

> 상태: **확정(실행 전).** 이 문서와 `replication/rank254/judge.py`(자체 시험 통과)를 커밋한 뒤 시험 실행을 한다. 결과를 본 뒤 기준을 바꾸지 않는다.
> 상위 규칙: `notes/repro_extension_prereg.md` §3. 여기에는 이 논문에 적용한 값만 적는다.
> 대상: VisionTrader(IEEE Access, 2D-ViT & 1D-ViT). 저장소: github.com/JunTingLin/VisionTrader, fc7109e(논문이 "Results in this paper correspond to commit fc7109eb8e7d"라고 적은 커밋). 자료: HuggingFace `tingting0218/VisionTrader`, 리비전 3f38cd9.

## 0. 실행 전에 코드와 논문을 읽고 안 사실 (성과 파일은 열지 않음)
- **주 결과표:** 결과 절(V-B)의 첫 성과표는 표 5 "DJIA Long-Horizon (8:8:8) Test-Set Performance With Basic Features and κ=0.1%"다. 행은 10회 독립 실행의 평균 ± 표준편차다.
- **보고값(표 5, ASR = 샤프):** 본문 텍스트 추출본에서는 표 5 본체가 빠져 있다. 같은 수치를 본문이 적는다.
  - VisionTrader(제안): ASR 1.17, ARR 18.71%(V-B1절, "the highest ASR (1.17) and ARR (18.71%)").
  - Buy-and-hold(^DJI): ASR 0.68, ARR 10.26%(같은 절, "ASR 0.59 against 0.68, ARR 4.83% against 10.26%").
  - 저장소 `src/docs/experiment_results.md`의 Basic 8/8/8 VisionTrader 평균(Test ASR 1.17, ARR 0.1871)과 같다.
  - 동일 비중 행은 없다. 규칙상 다음 순서인 매수 후 보유(지수)가 기준점이다.
- **대상 지표:** 샤프(ASR)가 1순위다. 대상은 10회 평균 ASR 하나다.
- **제안 모델 설정:**
  - 저장소 기본 `src/hyper.json`은 `transformer_asu_bool=false, spatial_bool=true`다. 이것은 DeepTrader 변형 설정이고, VisionTrader가 아니다.
  - 저자가 HuggingFace에 올린 Basic 8/8/8 VisionTrader 실행(실행 ID 0707/204535, 0708/153844)의 `log_file/hyper.json`을 열어 보았다. 열어 본 것은 설정 파일뿐이고, 성과 기록(`logger.log`, `npy_file`)은 열지 않았다.
  - 두 실행 모두 `transformer_asu_bool=true, spatial_bool=false`이다. 나머지 키는 저장소 기본과 같다(`seed=-1`, `epochs=1500`, `start_checkpoint_epoch=1200`, `lr=1e-6`, `fee=0.001`, `data_prefix=./data/DJIA/feature5-Inter/`, 분할 0/2086/2086/4174/6260). 설정 파일 이름은 `hyper_us_tf_less_inter.json`이다.
  - 우리 실행은 저자 실행의 이 설정을 그대로 쓴다. 바꾸는 키는 위 두 개뿐이다. 이것은 하이퍼파라미터 변경이 아니고, 저자가 쓴 제안 모델 설정을 고르는 것이다.
- **시드:** `seed=-1`이면 `setup_seed()`를 부르지 않는다. 저자 10회도 `seed=-1`이다. 상위 §3.5의 "저장소 시드"를 따라 `seed=-1`로 **10회** 실행한다. 10회 모두 첫 완주 실행만 판정한다.
- **체크포인트 선택:** `run.py`는 1200–1499 에폭 중 검증 Calmar 최고인 모델(`best_cr-*.pkl`)을 저장한다. `test.py`는 그 모델로 시험 구간을 평가하고 `ASR:`을 출력한다. 시험 구간은 보지 않는다.
- **ASR 계산:** `test.py`와 `plot/plot_us_7.py`는 같은 `utils.functions.calculate_metrics(trade_mode="M")`를 쓴다(월 12기간, ARR/AVOL, 무위험 0).
- **기준점 계산:** `plot/plot_us_7.py`의 방식(`src/plot/^DJI.csv`의 Open 기준 일간 수익률, 시험 구간 영업일 [4174:6260], 21일 간격 표본, `calculate_metrics`)을 그대로 부르는 래퍼로 계산한다. 저장소 파일은 고치지 않는다.
- **자료:** 저자가 올린 전처리 `.npy`(README Option A) 4개 파일을 쓴다. 합계 8.6 MB다. 데이터 생성 스크립트(Option B)는 돌리지 않는다.
- **논문 환경:** RTX 5090이고, 미국 시장 1회 학습은 약 4–5시간이다. 10회면 그 GPU로도 40–50시간이다. 우리 환경은 GTX 1650(4 GB)이다. **예산 초과일 가능성이 높다고 미리 적는다.**

## 1. 실행 경로
1. 시험 실행(시간 측정)
   - 버리는 사본에서 `epochs=5, start_checkpoint_epoch=0`으로 바꾸고 `run.py -c <설정>` 1회를 돌린다. 나머지 설정은 §0과 같다.
   - 벽시계 시간 T(초)를 잰다.
   - 1회 추정은 T/5 × 1500이고, 10회 추정은 그 10배다.
   - 출력(체크포인트·로그·npy)은 성과를 보지 않고 지운다.
2. 10회 추정이 48시간 이하일 때만 본 실행으로 간다.
   - 본 실행은 `bash run_and_test.sh -c <설정>`을 10회 순차로 돌린다.
   - 각 회의 `test.py` 출력을 `replication/rank254/test_run{01..10}.txt`로 저장한다.
3. 기준점 래퍼는 `replication/rank254/bh_anchor.py`다. 그 출력은 `replication/rank254/bh.json`이다.
4. `python3 replication/rank254/judge.py judge replication/rank254 <out.json>`을 한 번 돌린다.

## 2. 허용 수정 (상위 §3.6 닫힌 목록 안)
- R1: 설정 파일. 저장소 `hyper.json`을 복사하고 §0의 두 키만 저자 실행값으로 둔다. `outputs_base_path`는 우리 경로로 둔다.
- R2: 자료 경로. HF의 `data/DJIA/feature5-Inter/` 4개 파일을 `src/data/DJIA/feature5-Inter/`에 둔다.
- R3: 라이브러리. README의 `torch==2.5.0`(cu124)과 python 3.10을 쓴다. 나머지(numpy, pandas, einops, tqdm, tensorboard)는 설치 당일 버전으로 하고 `pip freeze`로 기록한다. tensorflow는 실행 경로에서 import되지 않고, `torch.utils.tensorboard`는 tensorboard만 요구하므로 설치하지 않는다.
- R4(시험 실행에만 적용): 시간 측정용으로 r97 환경 위에 `--system-site-packages` 가상환경을 만들고 einops·tensorboard만 더한다. torch는 2.6.0이다. r97 환경 자체는 바꾸지 않는다. 시험 실행의 추정치가 24–72시간이면 경계로 보고, R3 환경에서 시험 실행을 다시 한 번 해서 그 값을 쓴다. 그 밖이면 R4 측정값을 그대로 쓴다.
- 그 밖의 수정이 필요하면 diff로 남기고 운영 기록에 적는다.

## 3. 판정 (고정, `replication/rank254/judge.py`)
- 대상: 10회 `test.py`의 ASR 평균(반올림하지 않은 값). 보고값 1.17과 비교한다. |Δ| ≤ 0.10이면 재현, ≤ 0.25면 부분, 그 밖은 미재현이다.
- 10회 중 하나라도 ASR이 없으면(실패·미완주) **U**다.
- 기준점: 우리 DJIA 매수 후 보유 ASR과 0.68을 비교한다. |Δ| ≤ 0.02이면 자료 일치다. 판정에는 쓰지 않는다.
- C1: 보고표에서 1.17 > 0.68이므로 확인한다. 우리 10회 평균 ASR이 우리 매수 후 보유 ASR보다 큰가.
- 종합: 재현이고 C1이 참이면 R, 미재현이면 N, 그 밖은 P다.
- 시험 실행 추정치가 48시간을 넘으면 본 실행 없이 **U(예산 초과)**다.

## 4. 예산 (상위 §3.7)
- 사람 작업 8시간, 계산 48시간(10회 합산), 디스크 20 GB.
- GPU는 97위가 쓰고 있다. 시험 실행은 97위 시험 실행이 끝나고 본 학습을 시작하기 전의 빈 시간에 한다(약 30분 이내). 97위 본 학습과 동시에 돌리지 않는다. 시간 측정이 서로 오염되기 때문이다.
- 서버 C: 여유가 25 GB 미만이면 R3 환경을 설치하지 않는다. 그 경우 R3가 필요한 단계는 실행 불가가 아니라 "미착수(디스크)"로 적는다.

## 5. 미리 적는 예상
- GTX 1650은 RTX 5090보다 훨씬 느리다. 10회 × 1500 에폭은 48시간을 크게 넘을 것으로 본다(예상 U, 예산 초과).

## 6. 한계 (미리 적음)
- 예산 초과면 수치를 하나도 비교하지 못한다. 그 경우 판정이 아니라 비용 기록이다.
- 시험 실행은 처음 5에폭으로 잰다. 에폭당 시간이 일정하다고 가정한다(매 에폭 학습 + 검증 평가, `run.py` 구조상 같다).

## 운영 기록
- 2026-12-06: 논문·저장소 읽기, 저자 실행 설정 파일 2개 확인, 이 문서와 판정 스크립트 작성.
- 2026-12-06 16:37 (서버 `~/r254`): 저장소 fc7109e를 받았다. HF 자료 4개 파일(리비전 3f38cd9, sha256은 서버 timeline)을 받았다. 시험 실행용 가상환경(R4: torch 2.6.0, einops 0.8.2, tensorboard 2.22.0)을 만들었다. 97위 시험 실행이 끝나면 자동으로 시작하도록 대기 중이다(tmux `r254p`).
- 2026-12-06 17:31 GPU 시험 실행은 10초 만에 CUDA 메모리 부족으로 끝났다(GTX 1650 4 GB, PyTorch가 4.47 GiB 할당 시도). 상위 §3.6 허용 목록의 "CPU 실행"으로 장치를 바꿨다(설정 `device=cpu`). 20:40부터 CPU로 시험 실행 중이다. 판정 실행을 하게 되면 같은 이유로 CPU를 쓴다.
- 20:43 CPU 시험 실행은 상주 메모리 약 5 GB(WSL 메모리의 86%)를 쓰고, 스왑 대기 상태가 보인다. 스왑 때문에 시간이 부풀려질 수 있다. 이것은 추정을 크게 만드는 쪽의 편향이다.
- 20:44 CPU 시험 실행이 0번째 에폭 4/52 반복에서 커널 OOM으로 종료됐다(상주 5.65 GB). 진행 속도만 남기고 출력은 지웠다. 결과는 `notes/rank254_repro_result.md`에 적었다(U).
