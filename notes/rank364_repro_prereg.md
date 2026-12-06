# 364위 논문 실행 재현 (사전 등록, 2026-12-06)

> 상태: **확정(실행 전).** 이 문서와 `replication/rank364/judge.py`(자체 시험 통과)를 커밋한 뒤 환경을 구성하고 실행한다. 결과를 본 뒤 기준을 바꾸지 않는다.
> 상위 규칙: `notes/repro_extension_prereg.md` §3. 여기에는 이 논문에 적용한 값만 적는다.
> 대상: "WaveCorr: Deep reinforcement learning with permutation invariant convolutional policy networks for portfolio management", *Operations Research Letters* (2023), doi:10.1016/j.orl.2023.10.011. 저장소: github.com/saeedmarzban/waveCorr, 20ff832.
> 이 논문은 주 연구 12편의 WaveCorr(arXiv판)와 같은 방법의 학술지판이다. 이 실행의 결과는 12편 결과와 섞지 않는다.

## 0. 실행 전에 코드와 논문을 읽고 안 사실 (성과 파일은 열지 않음)
- **주 결과표:** 결과 절 4.2의 표 2 "The average (and standard deviation) performances using three data sets"다. 무작위 초기화를 달리한 10회 실험의 평균이다.
- **제안 방법 행:** WaveCorr. 자료셋이 셋이므로 상위 §3.2에 따라 셋을 각각 판정하고 §3.4로 합친다.
- **보고값(샤프 SR):**

  | 자료셋 | WaveCorr | EW(기준점) | C1 |
  |---|---|---|---|
  | Can-data | 1.73 | 0.31 | 적용(1.73 > 0.31) |
  | US-data | 1.17 | 1.18 | 적용 안 함(보고표에서 WaveCorr < EW) |
  | Covid-data | 2.16 | 0.93 | 적용(2.16 > 0.93) |

- **코드 구조(`src/wavecorr_run.py`, `src/wavecorr_agent.py`):**
  - `python wavecorr_run.py --dataset_name {can|us|covid}`는 기본 `network_model=waveCorr`, `train_mode=1`로 돈다.
  - 이 모드는 시드 1112–1121(`seed=1111`에서 실험마다 1씩 더함)로 10회를 순차 실행한다. 이것이 저장소에 고정된 시드다(상위 §3.5 1순위).
  - 실험마다 `epochs=3000`이다. 1000·2000 에폭과 마지막(2999) 에폭에 시험 구간 지표를 출력한다. 출력은 `Annual return`, `Annual return EW`, …, `SR` 두 줄(첫째 WaveCorr, 둘째 EW) 등이다.
  - 학습 구간은 앞 `trainSetLen`일(can·us 2766, covid 1967)이고, 나머지가 시험 구간이다. 코드에는 검증 구간과 조기 종료가 없다. 논문은 검증 구간과 조기 종료를 적는다. 우리는 코드 그대로 3000 에폭 마지막 출력을 쓴다.
  - SR = 연 수익률 / 로그수익률 연 변동성(무위험 0)이다.
- **판정에 쓰는 값:** 실험마다 마지막 출력 블록(에폭 2999)의 첫째 `SR`(WaveCorr)과 둘째 `SR`(EW)이다. 자료셋별로 10회 WaveCorr SR의 평균을 쓴다. EW는 실험마다 같아야 하므로 첫 실험 값을 쓴다.
- **자료:** 저장소 `src/data/{can,us,covid}`의 CSV(실행 중 내려받기 없음)다. 폴더에 파일이 69·70·81개 있다. `loadInput`은 `os.listdir` 순서의 앞 50개를 쓴다.
  - `print_stats.py`의 경로(`C:\SAEED\...`)로 보아 저자는 Windows(NTFS)에서 돌렸다. NTFS의 `listdir`는 이름 순서를 돌려준다.
  - 우리는 자료 폴더를 NTFS 위치(`/mnt/c/...`)에 두고 WSL에서 읽는다(경로 수정). 실행 전에 그 순서가 대소문자 무시 이름 순서와 같은지 확인하고, 고른 50개 파일 이름을 기록한다. 같지 않으면 그 사실과 실제 순서를 기록하고 그대로 쓴다.
- **환경:** `src/requirements.txt`는 pandas==0.24.2, tensorflow==1.14.0, numpy==1.18.5, Keras==2.3.1이다. TF 1.14는 python ≤ 3.7을 요구한다. GPU용 TF 1.14는 CUDA 10.0을 요구하므로 CPU판으로 돌린다(상위 §3.6 허용: CPU 실행).

## 1. 실행 경로
1. 환경: micromamba python 3.7, `pip install tensorflow==1.14.0 numpy==1.18.5 pandas==0.24.2 Keras==2.3.1`. 설치가 다른 의존성 고정(예: protobuf<4)을 요구하면 그 고정만 더하고 기록한다.
2. 시험 실행(시간 측정): 버리는 사본에서 `wavecorr_run.py`의 `epochs=3000`을 `epochs=5`, `number_of_experiments=10`을 `1`로 바꾼다. 그리고 `--dataset_name can`을 한 번 돌려 벽시계 시간 T를 잰다.
   - 실험 1회 추정은 T/5 × 3000이다. 전체 추정은 그 값 × 30(자료셋 3 × 10회)이다. covid는 길이가 짧지만 같다고 본다(보수적으로 크게 잡는 쪽).
   - 출력은 지표를 보지 않고 지운다. 에폭당 시간(`---------time`) 줄만 남긴다.
3. 전체 추정이 48시간 이하일 때만 본 실행을 한다. `python wavecorr_run.py --dataset_name can`, `us`, `covid`를 순서대로 돌리고, 각 표준출력을 `replication/rank364/log_{can,us,covid}.txt`로 저장한다.
4. `python3 replication/rank364/judge.py judge replication/rank364 <out.json>`을 한 번 돌린다.
- CS-PPN·EIIE·순열·자산 수·거래비용 민감도는 돌리지 않는다.

## 2. 허용 수정 (상위 §3.6 닫힌 목록 안)
- R1: 자료 폴더 위치(§0, NTFS 경로). 코드 수정 없이 `src/data`를 그 위치로 두거나 연결한다.
- R2: CPU판 TF 1.14와 requirements 고정 버전, 그리고 설치에 필요한 최소 고정.
- R3(시험 실행에만 적용): 에폭 수와 실험 수를 줄인 사본. 판정 실행에는 쓰지 않는다.

## 3. 판정 (고정, `replication/rank364/judge.py`)
- **U 조건:** 자료셋마다 10회 실험 각각의 마지막(에폭 2999) 출력 블록이 있어야 한다. 하나라도 없으면 그 자료셋은 U다.
  - 실험 경계는 "Training is over" 줄로 나눈다. 실험마다 마지막 지표 블록을 쓴다.
  - 코드에는 회전율이 0이면 그 실험을 일찍 끝내는 경로(`return 0, epoch, 0`)가 있다. 이 경우 지표가 출력되지 않으므로 U다.
- **대상:** 자료셋별 10회 WaveCorr SR 평균과 보고값을 비교한다. |Δ| ≤ 0.10이면 재현, ≤ 0.25면 부분, 그 밖은 미재현이다.
- **기준점:** 우리 EW SR과 보고 EW SR을 비교한다. |Δ| ≤ 0.02이면 자료 일치다. 판정에는 쓰지 않는다.
- **C1:** Can·Covid는 우리 10회 평균 WaveCorr SR이 우리 EW SR보다 큰가를 본다. US는 적용하지 않는다.
- **종합(§3.4):**
  - 자료셋 하나라도 U면 U다.
  - 셋 다 재현이고 C1(Can·Covid)이 모두 참이면 R이다.
  - 셋 다 미재현이면 N이다.
  - 그 밖은 P다.
- **예산:** 시험 실행 추정이 48시간을 넘으면 본 실행 없이 **U(예산 초과)**다.

## 4. 예산 (상위 §3.7)
- 사람 작업 8시간, 계산 48시간(30회 합산), 디스크 20 GB.
- 시험 실행은 CPU를 쓴다. 다른 논문 학습과 동시에 재면 시간이 부풀려진다. 추정이 48시간을 넘되 96시간 이하이면, 서버가 비었을 때 시험 실행을 한 번 다시 해서 그 값으로 정한다. 96시간을 넘으면 다시 재지 않고 예산 초과로 둔다.

## 5. 미리 적는 예상
- CPU에서 3000 에폭 × 30회는 48시간을 크게 넘을 것으로 본다(예상 U, 예산 초과).

## 6. 한계 (미리 적음)
- 코드와 논문의 학습 절차가 다르다(검증·조기 종료). 우리는 코드 그대로 돌린다.
- 50개 종목 선택이 파일 목록 순서에 달려 있다. 저자 환경의 순서를 NTFS로 흉내 내지만 같다는 보장은 없다. EW 기준점이 맞는지로 간접 확인한다.

## 운영 기록
- 2026-12-06: 논문·저장소 읽기, 이 문서와 판정 스크립트 작성.
- 2026-12-06 16:43–16:47 (서버 `~/r364`): micromamba python 3.7 환경을 만들고 requirements 고정 버전을 설치했다. TF 1.14의 pb2 파일이 protobuf 4.24에서 import에 실패했다. 그래서 protobuf==3.20.3을 고정했다(R2의 최소 고정). 세션 시험은 통과했다. 저장소는 20ff832이다.
- 같은 날, 자료 순서를 확인했다. 자료 폴더를 `/mnt/c/Users/ksbda/r364data/{can,us,covid}`(NTFS)에 복사했다. NTFS `listdir` 순서는 세 자료셋 모두 이름 순서(대소문자 구분·무시 모두)와 같았다. WSL ext4의 순서는 달랐고, 앞 50개의 **종목 집합도 달랐다**. 그래서 §0대로 NTFS 위치를 쓴다. 고른 50개는 서버 `~/r364/logs/listdir_order.txt`에 있다(Can: ABX…PWF, US: AAP…CNA, Covid: AEM…MIC).
- 20:57:51 첫 시험 실행 시도: 실험 수를 바꾸는 치환이 저장소 파일의 CRLF 줄바꿈 때문에 적용되지 않았다. 출력을 보지 않고 멈췄다.
- 20:58:08 다시 시작했다. 20:58:44에 끝났다(rc=1, 36초). 결과는 `notes/rank364_repro_result.md`에 있다(U, 예산 초과).
