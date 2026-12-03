"""v0.1 유효성 검사 시연: 정상 입력은 통과하고, 일부러 고장 낸 입력은 걸리는지 본다.

    python3 replication/validity_checks_demo.py      # 합성 예제 + 공개 WaveCorr 가격 파일의 날짜 정렬

기대 결과를 EXPECT에 먼저 적고 실제와 대조한다. 못 잡는 고장(학습 단계 누수)도 하나 넣는다.
WaveCorr 파일은 이미 아는 사례다. 성과는 계산하지 않는다.
"""
import json
import pathlib

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
T, N, LOOK, C = 300, 5, 5, 0.001


# ---------- 검사 세 개 ----------
def check_alignment(files):
    """행 번호로 합칠 때 같은 행의 날짜가 다수 파일과 다른 파일 목록(빈 목록이면 통과)."""
    n = min(len(f) for f in files.values())
    D = pd.DataFrame({k: f["date"].astype(str).values[:n] for k, f in files.items()})
    mode = D.mode(axis=1)[0]
    return [k for k in D if (D[k] != mode).any()]


def check_future(raw, load, policy, days, rng):
    """원자료에서 날짜 t 뒤의 값을 모두 바꾸고 같은 로더로 다시 읽었을 때 t의 비중이 같은가."""
    base = policy(load(raw))
    for t in days:
        mod = {}
        for k, f in raw.items():
            g = f.copy()
            late = g["date"] > t
            g.loc[late, "close"] = g.loc[late, "close"] * np.exp(rng.normal(0, .05, late.sum()))
            mod[k] = g
        new = policy(load(mod))
        if not np.allclose(base.loc[t], new.loc[t], atol=1e-12):
            return False
    return True


def check_cost(env):
    """두 종목을 번갈아 전액 매수하는 행동을 넣고, 부과된 비용이 손계산과 같은가."""
    w = np.zeros((6, 2)); w[::2, 0] = 1; w[1::2, 1] = 1
    R = np.array([[.01, -.02], [.0, .01], [-.01, .02], [.02, .0], [.0, -.01], [.01, .01]])
    v0, vc = env(w, R, 0.0), env(w, R, C)
    hold, hand = np.zeros(2), 1.0
    for x, r in zip(w, R):
        hand *= 1 - C * np.abs(x - hold).sum()
        hold = x * (1 + r) / (1 + x @ r)
    return abs(vc / v0 - hand) < 1e-12


# ---------- 합성 자료와 정상·고장 구현 ----------
def synth(seed=0):
    rng = np.random.default_rng(seed)
    d = pd.bdate_range("2020-01-01", periods=T).strftime("%Y-%m-%d")
    return {f"S{i}": pd.DataFrame({"date": d, "close": 100 * np.exp(np.cumsum(rng.normal(0, .01, T)))}) for i in range(N)}


def drop3(files, k="S1"):
    """파일 하나에서 중간 3일이 빠진 경우(WaveCorr 형태)."""
    g = dict(files); g[k] = files[k].drop(index=range(50, 53)).reset_index(drop=True)
    return g


def load_by_date(files):
    return pd.concat({k: f.set_index("date")["close"] for k, f in files.items()}, axis=1).sort_index().ffill()


def load_by_row(files):
    n = min(len(f) for f in files.values())
    d = files["S0"]["date"].values[:n]
    return pd.DataFrame({k: f["close"].values[:n] for k, f in files.items()}, index=d)


def softmax(z):
    e = np.exp(z.sub(z.max(axis=1), axis=0))
    return e.div(e.sum(axis=1), axis=0)


def momentum(px):
    return softmax(20 * px.pct_change(LOOK).fillna(0))


def peek(px):
    return softmax(20 * px.pct_change().shift(-1).fillna(0))      # 다음 날 수익을 입력으로 씀


def make_fitted_on_all(px_all):
    """학습 단계 누수: 전체 기간(미래 포함)으로 정한 고정 점수. 실행 때는 미래를 읽지 않는다."""
    score = np.log(px_all.iloc[-1] / px_all.iloc[0])
    return lambda px: softmax(pd.DataFrame(np.tile(score.values, (len(px), 1)), index=px.index, columns=px.columns))


def env_ok(w, R, c):
    v, hold = 1.0, np.zeros(w.shape[1])
    for x, r in zip(w, R):
        v *= (1 - c * np.abs(x - hold).sum()) * (1 + x @ r)
        hold = x * (1 + r) / (1 + x @ r)
    return v


def env_no_cost(w, R, c):
    return env_ok(w, R, 0.0)                                       # 설정은 받지만 떼지 않음


def env_target_diff(w, R, c):
    v, prev = 1.0, np.zeros(w.shape[1])
    for x, r in zip(w, R):
        v *= (1 - c * np.abs(x - prev).sum() / 2) * (1 + x @ r)    # 회전율을 절반만 셈
        prev = x
    return v


def main():
    rng = np.random.default_rng(1)
    raw = synth(); bad = drop3(raw)
    days = [raw["S0"]["date"][i] for i in (100, 150, 200, 250)]
    fut = lambda r, l, p: check_future(r, l, p, days, rng)
    # (이름, 통과 여부, 기대)
    rows = [
        ("날짜 정렬 | 정상 파일", check_alignment(raw) == [], True),
        ("날짜 정렬 | 한 파일에서 3일 빠짐", check_alignment(bad) == [], False),
        ("미래 정보 | 날짜로 합침, 과거 수익 사용", fut(raw, load_by_date, momentum), True),
        ("미래 정보 | 다음 날 수익을 입력에 씀", fut(raw, load_by_date, peek), False),
        ("미래 정보 | 3일 빠진 파일을 행 번호로 합침", fut(bad, load_by_row, momentum), False),
        ("미래 정보 | 3일 빠진 파일을 날짜로 합침", fut(bad, load_by_date, momentum), True),
        ("미래 정보 | 학습 단계에서만 미래를 씀(못 잡는 고장)", fut(raw, load_by_date, make_fitted_on_all(load_by_date(raw))), True),
        ("수수료 | 정상", check_cost(env_ok), True),
        ("수수료 | 설정만 있고 떼지 않음", check_cost(env_no_cost), False),
        ("수수료 | 회전율을 절반만 셈", check_cost(env_target_diff), False),
    ]
    for name, got, exp in rows:
        print(("일치  " if got == exp else "불일치"), "통과" if got else "걸림", "|", name)
    out = dict(synthetic=[dict(name=n, passed=bool(g), expected=e, match=bool(g == e)) for n, g, e in rows])

    d = HERE.parent / ".audit/wavecorr/src/data/can"
    if d.exists():
        fs = {}
        for p in sorted(d.glob("*.csv")):
            f = pd.read_csv(p); f = f.rename(columns={f.columns[0]: "date"})
            fs[p.stem] = f
        flagged = check_alignment(fs)
        out["wavecorr_public_files"] = dict(n_files=len(fs), flagged=flagged)
        print("WaveCorr 공개 파일", len(fs), "개 중 걸린 파일:", flagged)
    (HERE / "validity_checks_demo.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    assert all(r["match"] for r in out["synthetic"])


if __name__ == "__main__":
    main()
