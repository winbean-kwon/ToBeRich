# 365위 논문 실행 재현 (사전 등록, 2026-12-06)

> 상태: **확정(실행 전).** 이 문서와 `replication/rank365/judge.py`(자체 시험 통과)를 커밋한 뒤 환경을 구성하고 실행한다. 결과를 본 뒤 기준을 바꾸지 않는다.
> 상위 규칙: `notes/repro_extension_prereg.md` §3. 여기에는 이 논문에 적용한 값만 적는다.
> 대상: Qiu Y. et al., "Quantum finance portfolio investment system"(ISAIC 2020), *J. Phys.: Conf. Ser.* 1828 (2021) 012011, doi:10.1088/1742-6596/1828/1/012011. 저장소: github.com/772435284/QF-portfolio-investment-system, b98c627.

## 0. 실행 전에 코드와 논문을 읽고 안 사실 (성과 파일은 열지 않음)
- **주 결과표:** 4.5절 표 1 "Performance Metrics"(MDD, fPAV, SR)다. 시험 구간은 2019-07–2020-10이고, 자료의 뒤 20%다.
- **제안 방법 행:** QFPIS-1과 QFPIS-2가 있다. 논문은 둘 중 하나를 최종·대표로 지칭하지 않는다("QFPIS-2 performs better"는 비교 서술이다). 그래서 규칙대로 표의 첫 제안 행인 **QFPIS-1**을 쓴다.
- **보고값(SR):** QFPIS-1은 1.6132다.
- **기준점:** 표에 동일 비중 행이 없다. 다음 순서는 매수 후 보유(또는 지수)다.
  - "Best stock"([8], 사후에 가장 좋았던 한 종목을 사서 보유)은 매수 후 보유 전략이다. 그래서 이것을 기준점으로 한다. 보고값은 SR 0.2727이다.
  - ONS는 표에서 Best stock보다 위에 있다. 그러나 매수 후 보유가 아니므로 다음 순서다.
- **C1:** 보고표에서 1.6132 > 0.2727이므로 확인한다.
- **코드 경로:**
  - `QFPIS-1.ipynb`의 코드 셀을 위에서 아래로 돌리면 다음 순서로 진행된다.
    - 학습(셀 11): 100 에피소드 × 1000 스텝, `range(100)` 고정이다. 학습이 끝나면 `models/QFPIS_DDPG_1`, `models/QFPIS_PG_1`에 저장한다.
    - 시험(셀 13–14): `QF_env_1`, Test 모드, 405스텝, `start_date='2019-6-25'`. 수수료 0.25%(환경 코드)다.
    - 마지막에 `env.render()`가 "Sharpe ratio x"를 출력한다. SR = √252 × mean / std(일간 수익률, 무위험 0)이다.
  - 시험 단계도 정책 행동을 `Categorical`에서 표본추출하므로 확률적이다.
  - 저장소 노트북 `QFPIS-1.ipynb`에는 저장된 출력이 없다. `backtest.ipynb`에는 출력이 있으므로 열지 않는다.
  - 저장소 `models/`에 저자가 학습한 가중치가 들어 있다. 이것은 쓰지 않는다. 실행 전에 열지 않고 `shipped_models/`로 옮긴다.
- **시드:** 저장소에도 논문에도 시드가 없다. 상위 §3.5에 따라 **시드 0**(python `random`, numpy, torch)으로 1회 돌린다. 학습과 시험을 한 프로세스에서 노트북 순서대로 돌리므로, 시드는 처음에 한 번만 준다.
- **자료:** 저장소 `Data/D_*.csv`(MetaTrader 4, 양자 가격 수준 열 포함)다. 실행 중 내려받기는 없다.
- **환경:** README는 Python 3.7, PyTorch, numpy, pandas, matplotlib만 적고 버전은 없다("detailed requirement will be updated"). 코드는 gym, tensorboardX도 import한다.

## 1. 실행 경로
1. 저장소 `models/`를 `shipped_models/`로 옮기고 빈 `models/`를 만든다.
2. 래퍼 `replication/rank365/run_nb.py`로 실행한다.
   - 래퍼는 `QFPIS-1.ipynb`의 코드 셀을 순서대로 이어 한 프로세스에서 돌린다. 맨 앞에 시드 0 설정을 넣는다.
   - CPU 실행을 위해 `.cuda()` 호출을 지운다(상위 §3.6 허용: CPU 실행). 저장소 파일은 고치지 않는다.
   - 표준출력을 `replication/rank365/run_log.txt`로 저장한다.
3. 기준점 래퍼 `replication/rank365/best_stock.py`를 돌린다.
   - DDPG용 환경(`environment/QF_env.py`, Test 모드, 시험과 같은 `start_index`·`start_date`·405스텝)에서 9종목 각각에 비중 1을 고정한다.
   - 최종 자산이 가장 큰 종목을 Best stock으로 한다.
   - SR은 같은 모듈의 `sharpe()`로 계산하고, 결과를 `replication/rank365/best_stock.json`에 저장한다.
4. `python3 replication/rank365/judge.py judge replication/rank365 <out.json>`을 한 번 돌린다.
- 시험 실행(시간 측정): 버리는 사본에서 `range(100)`을 `range(2)`로 바꿔 학습 시간 T를 잰다. 전체 추정은 T × 50이다. 예산(48시간)보다 훨씬 작을 것으로 본다.

## 2. 허용 수정 (상위 §3.6 닫힌 목록 안)
- R1: 장치. `.cuda()`를 지워 CPU로 돌린다(래퍼에서, 저장소 파일은 그대로).
- R2: 라이브러리. requirements가 없으므로 논문 제출(2020년 말) 무렵 버전으로 고정한다.
  - python 3.7, torch 1.7.0(CPU), numpy 1.19.2, pandas 1.1.3, matplotlib 3.3.2, gym 0.17.3, tensorboardX 2.1이다.
  - 설치가 다른 고정(예: protobuf)을 요구하면 최소로 더하고 기록한다.
- R3: 노트북을 스크립트로 이어 돌리는 래퍼와 시드 0 설정(§3.5 규칙 적용).
- R4: 저자 가중치를 옮기는 것(저장 경로 충돌 방지).

## 3. 판정 (고정, `replication/rank365/judge.py`)
- **U 조건:** `run_log.txt`의 마지막 "Sharpe ratio" 값을 쓴다. 이 값이 없거나 NaN이면 U다.
- **대상:** 위 값을 1.6132와 비교한다. |Δ| ≤ 0.10이면 재현, ≤ 0.25면 부분, 그 밖은 미재현이다.
- **기준점:** `best_stock.json`의 SR과 0.2727을 비교한다. |Δ| ≤ 0.02이면 자료 일치다. 판정에는 쓰지 않는다.
- **C1:** 우리 QFPIS-1 SR이 우리 Best stock SR보다 큰가. 기준점이 없으면 C1은 확인 불가이고, 종합은 R이 될 수 없다.
- **종합:** 재현이고 C1이 참이면 R, 미재현이면 N, 그 밖은 P다.

## 4. 예산 (상위 §3.7)
- 사람 작업 8시간, 계산 48시간, 디스크 20 GB.
- CPU로 돈다. 다른 논문 GPU 학습과 동시에 돌려도 된다. 단, 착수는 rank 순서다.

## 5. 미리 적는 예상
- 시드 하나, 시험 행동도 표본추출이다. 그래서 값의 흔들림이 클 것이다. 재현 문턱 안에 들 가능성은 낮다고 본다(예상 P 또는 N).

## 6. 한계 (미리 적음)
- 기준점(Best stock)은 저장소에 계산 코드가 없다. 그래서 우리가 저장소 환경으로 만든 값이다. 논문의 계산과 다를 수 있다.
- 라이브러리 버전이 저자 환경과 같다는 보장이 없다.
- 시드 하나다. 저자는 시드를 밝히지 않았다.

## 운영 기록
- 2026-12-06: 논문·저장소 읽기(노트북은 코드 셀만 읽음), 이 문서와 판정 스크립트 작성.
- 2026-12-06 16:49–16:53 (서버 `~/r365`): micromamba python 3.7에 R2 고정 버전을 설치했다. tensorboardX 2.1의 pb2 파일이 protobuf 4.24에서 import에 실패해서 protobuf==3.20.3을 고정했다. 저장소는 b98c627이다. 저자 가중치 5개 파일은 열지 않고 `shipped_models/`로 옮겼다.
- 21:05 시험 실행 첫 시도가 2초 만에 끝났다(`ModuleNotFoundError: utils`). 래퍼를 저장소 밖에 두어서, 노트북 커널과 달리 작업 폴더가 import 경로에 없었다. 래퍼에 `sys.path.insert(0, os.getcwd())`를 넣었다(래퍼 오류 수정, 저장소 코드 무관).
