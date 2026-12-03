"""합격선 시험: 실력 없는 포트폴리오의 우연 통과율과 검출력.

규칙은 notes/benchmark_passline_prereg.md. 학습된 정책의 성과 파일은 읽지 않는다.

    python3 replication/benchmark_passline.py synth   # 합성 자료로 작동 확인
    python3 replication/benchmark_passline.py run     # 실제 가격, 1회
"""
import gzip
import hashlib
import io
import json
import pathlib
import sys

import numpy as np
import pandas as pd
from scipy import stats

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "benchmark_passline.json"
C = 0.001            # 비용
B, NB = 21, 12       # 블록 21일, 창 하나 = 12블록(252일)
POOL = 2000          # 부류별 포트폴리오 수
TRIALS = 4000        # 칸마다 시행 수
SEEDS = (3, 5, 10, 20)
WINDOWS = (1, 3, 5, 8, 12)
DELTAS = (0.0236, 0.05)   # 검출할 우위(연 로그 성장)
FP_MAX, POWER_MIN = 0.05, 0.80
RNG = 20261203
L, M = 126, 400       # 귀무 시장: 날짜 블록 길이, 시장 수
S_MAIN = 5           # 선택에 쓰는 시드 수(고르지 않음)


def real_returns():
    raw = gzip.decompress((HERE / "finrl_t3" / "data" / "snapshot.csv.gz").read_bytes())
    assert hashlib.md5(raw).hexdigest() == "a4d0b008c5055781f5e518b108fc2532"
    df = pd.read_csv(io.BytesIO(raw))
    tcol = "time" if "time" in df.columns else "date"
    px = df.pivot_table(index=tcol, columns="tic", values="close").sort_index()
    px = px.dropna(axis=1)
    return (px.values[1:] / px.values[:-1] - 1.0), px.shape[1], [str(px.index[0]), str(px.index[-1])]


def null_market(R, rng, days):
    """종목 평균수익을 같게 한 뒤 날짜를 126일 블록으로 재표집(종목 간 상관 유지)."""
    R = R - R.mean(0) + R.mean()
    s = rng.integers(0, len(R), -(-days // L))
    return R[((s[:, None] + np.arange(L)) % len(R)).ravel()[:days]]


def synth_returns(rng, days=3100, n=28, spread=0.0):
    """합성 종목. spread = 종목별 연 기대수익의 표준편차."""
    m = rng.normal(0.0004, 0.010, (days, 1))
    return m + rng.normal(0, 0.012, (days, n)) + rng.normal(0, spread / 252, (1, n))


def ew_log(R):
    """매일 1/N, 드리프트 회전율 비용."""
    n = R.shape[1]
    g = R.mean(1)
    drift = (1 + R) / n / (1 + g)[:, None]
    return np.log1p(g) + np.log1p(-C * np.abs(drift - 1 / n).sum(1))


def fixed_log(R, w):
    """고정 비중 w(K, n), 매일 재조정 -> (일, K)."""
    g = R @ w.T
    out = np.empty_like(g)
    for k in range(w.shape[0]):
        d = w[k] * (1 + R) / (1 + g[:, k])[:, None]
        out[:, k] = np.log1p(g[:, k]) + np.log1p(-C * np.abs(d - w[k]).sum(1))
    return out


def monthly_log(R, rng, a):
    """블록마다 새 무작위 비중, 블록 안에서는 매일 재조정."""
    T, n = R.shape
    w = np.repeat(rng.dirichlet(np.full(n, a), T // B), B, axis=0)
    g = (R * w).sum(1)
    d = w * (1 + R) / (1 + g)[:, None]
    nxt = np.vstack([w[1:], w[-1:]])
    return np.log1p(g) + np.log1p(-C * np.abs(d - nxt).sum(1))


def bh_log(R):
    """창마다 1/N으로 사서 보유."""
    out = []
    for s in range(0, len(R), B * NB):
        v = np.cumprod(1 + R[s:s + B * NB], 0).mean(1)
        out.append(np.diff(np.log(np.r_[1.0, v])))
    return np.concatenate(out)


def blocks(x, W):
    """(일, ...) -> (창, 블록, ...) 합."""
    return x.reshape((W, NB, B) + x.shape[1:]).sum(2)


def rule_now(D):
    """현행: D(시행, 시드, 창, 블록). 창별 시드 80% 이상 > 0, 마지막 창 포함, 창의 2/3 이상."""
    adv = (D.sum(3) > 0).mean(1) >= 0.8 - 1e-9
    return adv[:, -1] & (adv.mean(1) >= 2 / 3 - 1e-9)


def rule_t(D):
    """시드 평균의 블록 합에 t 검정, 양측 95% 구간 하한 > 0(단측 2.5%)."""
    x = D.mean(1).reshape(D.shape[0], -1)
    k = x.shape[1]
    sd = x.std(1, ddof=1)
    t = np.where(sd > 0, x.mean(1) / np.where(sd > 0, sd, 1) * np.sqrt(k), 0)
    return t > stats.t.ppf(0.975, k - 1)


def rule_both(D):
    """t 검정 통과 + 시드 평균이 양수인 창이 2/3 이상."""
    return rule_t(D) & ((D.mean(1).sum(2) > 0).mean(1) >= 2 / 3 - 1e-9)


RULES = {"now": rule_now, "t": rule_t, "both": rule_both}


def draw(kind, pool, rng, S, W, total, trials):
    """시행별 (시드, 창, 블록). 연속한 W개 창을 무작위 위치에서 고른다."""
    start = rng.integers(0, total - W + 1, trials)
    win = start[:, None] + np.arange(W)                      # (시행, 창)
    P = pool.shape[2]
    if kind == "same_all":         # 시드·창 모두 같은 포트폴리오
        idx = np.broadcast_to(rng.integers(0, P, (trials, 1, 1)), (trials, S, W))
    elif kind == "same_seeds":     # 시드는 같고 창마다 새로
        idx = np.broadcast_to(rng.integers(0, P, (trials, 1, W)), (trials, S, W))
    elif kind == "same_windows":   # 시드마다 다르고 창에서는 유지
        idx = np.broadcast_to(rng.integers(0, P, (trials, S, 1)), (trials, S, W))
    else:                          # 모두 독립
        idx = rng.integers(0, P, (trials, S, W))
    return pool.transpose(0, 2, 1)[win[:, None, :], idx]     # (시행, 시드, 창, 블록)


def analyse(R, trials=TRIALS, pool_n=POOL, seed=0):
    rng = np.random.default_rng(RNG + seed)
    total = len(R) // (B * NB)
    R = R[len(R) - total * B * NB:]                          # 끝에서부터 맞춘다
    n = R.shape[1]
    ew = ew_log(R)
    classes = {}
    for a in (1, 10):
        w = rng.dirichlet(np.full(n, a), pool_n)
        p = blocks(fixed_log(R, w) - ew[:, None], total)
        for kind in ("same_all", "same_seeds", "same_windows", "indep"):
            classes[f"fixed_a{a}_{kind}"] = (kind, p)
        m = np.stack([monthly_log(R, rng, a) for _ in range(pool_n)], 1)
        mb = blocks(m - ew[:, None], total)
        for kind in ("same_all", "same_windows"):
            classes[f"monthly_a{a}_{kind}"] = (kind, mb)
    classes["buy_hold"] = ("same_all", blocks((bh_log(R) - ew)[:, None], total))
    res = []
    for W in [w for w in WINDOWS if w <= total]:
        for S in SEEDS:
            for name, (kind, pool) in classes.items():
                D = draw(kind, pool, rng, S, W, total, trials)
                net = D - pool.mean()      # 비용 등 평균 손실을 뺀 뒤 우위를 더한다(1/N 대비 순우위)
                for r, f in RULES.items():
                    row = dict(rule=r, W=W, S=S, cls=name, fp=float(f(D).mean()))
                    for d in DELTAS:
                        row[f"power_{d}"] = float(f(net + d / NB).mean())
                    res.append(row)
    return pd.DataFrame(res), total


def null_run(R, markets, trials, pool_n, offset=0):
    """귀무 시장마다 통과율·검출력을 구해 평균과 시장 간 표준오차를 낸다."""
    days = len(R) // (B * NB) * (B * NB)
    out = []
    for m in range(markets):
        rng = np.random.default_rng([RNG, 7, offset + m])
        d, total = analyse(null_market(R, rng, days), trials, pool_n, seed=1 + offset + m)
        out.append(d)
    g = pd.concat(out).groupby(["rule", "W", "S", "cls"])
    df = g.mean(numeric_only=True)
    df["fp_se"] = g["fp"].std() / np.sqrt(markets)
    return df.reset_index(), total


def choose(df):
    """시드 5개에서 통과율 최댓값 <= 5%, 5%p 검출력 최솟값 >= 80%. 창 수 -> 통과율 -> t 순."""
    df = df[df.cls != "buy_hold"]
    g = df.groupby(["rule", "W", "S"]).agg(
        fp_max=("fp", "max"), fp_se_max=("fp_se", "max"),
        p236=(f"power_{DELTAS[0]}", "min"), p5=(f"power_{DELTAS[1]}", "min")).reset_index()
    ok = g[(g.S == S_MAIN) & (g.fp_max <= FP_MAX) & (g.p5 >= POWER_MIN)]
    ok = ok.assign(pref=ok.rule != "t").sort_values(["W", "fp_max", "pref"])
    return g, (None if ok.empty else ok.iloc[0].drop("pref").to_dict())


def main(mode):
    if mode == "synth":
        for spread in (0.0, 0.08):
            dfs = []
            for k in range(40):
                R = synth_returns(np.random.default_rng(100 + k), spread=spread)
                dfs.append(null_run(R, 5, 100, 100, offset=1000 * k)[0])
            df = pd.concat(dfs).groupby(["rule", "W", "S", "cls"]).mean(numeric_only=True).reset_index()
            g, best = choose(df)
            print("기대수익 차이", spread)
            print(g[g.S == S_MAIN].round(3).to_string())
            print("선택:", best)
            print("t 통과율 최댓값 <= 5%:", bool(g[(g.rule == "t") & (g.S == S_MAIN)].fp_max.max() <= FP_MAX))
    elif mode == "run":
        assert not OUT.exists(), "이미 실행함"
        R, n, span = real_returns()
        assert n == 28, n
        df, total = null_run(R, M, 100, 100)
        g, best = choose(df)
        path, _ = analyse(R)                       # 실제 경로: 따로 적고 선택에 쓰지 않음
        OUT.write_text(json.dumps(dict(n_assets=n, span=span, windows=total, chosen=best,
                                       summary=g.to_dict("records"), detail=df.to_dict("records"),
                                       actual_path=path.to_dict("records")),
                                  ensure_ascii=False, indent=1), encoding="utf-8")
        print(g.round(3).to_string())
        print("선택:", best)


if __name__ == "__main__":
    main(sys.argv[1])
