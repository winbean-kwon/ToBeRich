"""v0.1 시범 적용: FinRL 4개 알고리즘, 1년 창 5개, 시드 5개. 규칙은 notes/finrl_v01_pilot_prereg.md.

기존 실행기 finrl_t3_run.py를 불러 쓰고 바꾸지 않는다. 새 결과는 replication/finrl_v01/에만 쓴다.
    selftest | gate | returns | train <algo> <seed> <W3|W4> | judge
"""
import json
import os
import pathlib
import sys
import time

import numpy as np
import pandas as pd
from scipy import stats

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import finrl_t3_run as T  # noqa: E402

OUT = HERE / "finrl_v01"
FM = str(HERE.parent / ".t3env" / "fm")
NEW = {"W3": ("2017-07-01", "2018-07-01"), "W4": ("2016-07-01", "2017-07-01")}
ORDER = ["W4", "W3", "W1", "W2", "W0"]      # 시간순
SEEDS, C, NB = range(5), 0.001, 12
MAX_TRY = 2
T.WINDOWS.update(NEW)


def decide(D):
    """D: 창별 (일,) 시드 평균 일별 로그 차이 목록. 창마다 순서대로 12등분한 합에 t 구간."""
    x = np.array([b.sum() for d in D for b in np.array_split(d, NB)])
    k = len(x)
    half = stats.t.ppf(0.975, k - 1) * x.std(ddof=1) / np.sqrt(k)
    m = x.mean()
    win = [float(d.sum() * 252 / len(d) * 100) for d in D]
    pos, neg = sum(w > 0 for w in win), sum(w < 0 for w in win)
    need = int(np.ceil(len(D) * 2 / 3))
    cls = "나음" if m - half > 0 and pos >= need else "판단 불가"
    below = bool(m + half < 0 and neg >= need)
    return dict(blocks=k, diff_pp=m * NB * 100, lo_pp=(m - half) * NB * 100, hi_pp=(m + half) * NB * 100,
                windows_pp=win, windows_ahead=pos, decision=cls, below_descriptive=below)


def selftest():
    rng = np.random.default_rng(0)
    mk = lambda mu, sd: [rng.normal(mu / 252, sd, n) for n in (251, 252, 251, 249, 251)]
    assert decide(mk(.20, .001))["decision"] == "나음"
    assert decide(mk(0, .003))["decision"] == "판단 불가"
    r = decide(mk(-.20, .001)); assert r["decision"] == "판단 불가" and r["below_descriptive"] and r["blocks"] == 60
    one = [np.full(251, 1e-5 * (i == 0) * 100) + rng.normal(0, 1e-4, 251) - 2e-5 * (i > 0) for i in range(5)]
    assert decide(one)["decision"] == "판단 불가"      # 한 해만 크게 앞섬
    print("selftest 통과")


def path(algo, win, s):
    return OUT / f"{algo}_{win}_b_s{s}.csv" if win in NEW else T.D / "o2" / f"{algo}_{win}_b_s{s}.csv"


def gate():
    """기존 실행 1개(A2C, W1, 조건 b, 시드 0)를 다시 학습해 비중이 같은지 본다. 성과는 출력하지 않는다."""
    T.setup_fm(FM)
    model, trade, kw, SPE, _ = T._train("a2c", 0, "W1", "b")
    new = T._predict(model, trade, kw, SPE, 0).filter(like="w_")
    old = pd.read_csv(T.D / "o2" / "a2c_W1_b_s0.csv", index_col="date").filter(like="w_")
    d = float(np.abs(new[old.columns].to_numpy() - old.to_numpy()).max())
    OUT.mkdir(exist_ok=True)
    (OUT / "gate.json").write_text(json.dumps(dict(max_abs_weight_diff=d, passed=d <= 1e-8)))
    print("관문", d, "통과" if d <= 1e-8 else "실패")
    sys.exit(0 if d <= 1e-8 else 1)


def returns():
    T.setup_fm(FM)
    df = T.load_data()
    for w, (s, e) in NEW.items():
        px = T.split(df, s, e).pivot_table(index="time", columns="tic", values="close").sort_index()
        R = px.pct_change().fillna(0); R.index.name = "date"
        R.to_csv(OUT / f"returns_{w}.csv", float_format="%.12g")
        print(w, R.index[0], R.index[-1], R.shape)


def train(algo, s, win):
    out = path(algo, win, s)
    log = OUT / "attempts" / f"{out.stem}.txt"
    if out.exists():
        return
    log.parent.mkdir(parents=True, exist_ok=True)
    n = len(log.read_text().splitlines()) if log.exists() else 0
    if n >= MAX_TRY:                         # 오류로 실패한 횟수만 센다(끊긴 실행은 세지 않음)
        print("재시도 한도", out.stem); return
    T.setup_fm(FM)
    try:
        model, trade, kw, SPE, mins = T._train(algo, s, win, "b")
        T._write(T._predict(model, trade, kw, SPE, s), out)
        print(f"{out.stem}: {mins:.1f}분 {time.strftime('%F %T')}", flush=True)
    except Exception as e:
        with open(log, "a") as f:
            f.write(f"{time.strftime('%F %T')} {type(e).__name__}\n")
        print("오류", out.stem, type(e).__name__, flush=True)


def judge():
    out = OUT / "judge.json"
    assert not out.exists(), "이미 판정함"
    assert json.loads((OUT / "gate.json").read_text())["passed"]
    miss = [path(a, w, s).name for a in T.PARAMS for w in ORDER for s in SEEDS if not path(a, w, s).exists()]
    assert not miss, ("미완", miss)
    res = {}
    R = {w: pd.read_csv((OUT if w in NEW else T.D / "o2") / f"returns_{w}.csv", index_col="date") for w in ORDER}
    ew = {w: np.log1p(T.u1_returns(T.baseline_weights(r.to_numpy(), "daily"), r.to_numpy(), C)[0])[1:] for w, r in R.items()}
    for a in T.PARAMS:
        D, seeds = [], {}
        for w in ORDER:
            ds = []
            for s in SEEDS:
                f = pd.read_csv(path(a, w, s), index_col="date")
                assert list(f.index) == list(R[w].index)
                net, _ = T.u1_returns(f[[f"w_{t}" for t in R[w].columns]].to_numpy(), R[w].to_numpy(), C)
                ds.append(np.log1p(net)[1:] - ew[w])
            seeds[w] = [float(d.sum() * 252 / len(d) * 100) for d in ds]
            D.append(np.mean(ds, axis=0))
        res[a] = dict(decide(D), order=ORDER, seeds_pp=seeds)
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "train":
        train(sys.argv[2], int(sys.argv[3]), sys.argv[4])
    else:
        {"selftest": selftest, "gate": gate, "returns": returns, "judge": judge}[c]()
