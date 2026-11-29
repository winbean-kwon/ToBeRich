"""판정 실행(시드) 민감도 — 탐색적. 절차: notes/verdict_seed_sensitivity_prereg.md (b467586).

저장소의 실행별 출력만 읽는다. 붓스트랩 B=10,000(대상마다 default_rng(20261129)), LOO 보조.
Usage: python3 replication/verdict_seed_sensitivity.py  -> replication/verdict_seed_sensitivity.json
"""
import json
import math
import pathlib
import sys

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "replication"))
B = 10_000
SEED = 20261129


def load(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def grade(r1, r2):
    return {2: "재현", 1: "부분 재현", 0: "미재현"}[int(r1) + int(r2)]


def thr(p, m):
    return math.ceil(p * m - 1e-9)


# ---------------- 대상별 판정 함수: idx(뽑힌 실행 인덱스 배열) -> dict(agg, R1, R2, verdict, ...) ----------------
def t_deeparies():
    j = load("replication/deeparies/judge_o1.json")
    rows = j["시드별"]
    vl = np.array([r["검증 손실"] for r in rows]); cagr = np.array([r["CAGR(%)"] for r in rows])
    mdd = np.array([r["MDD(%)"] for r in rows]); dji = np.array([r["^DJI CAGR(%)"] for r in rows])
    seeds = [r["시드"] for r in rows]

    def f(idx, p_need=None):
        idx = np.asarray(idx)
        sel = idx[np.argmin(vl[idx])]
        r1 = abs(cagr[sel] - 7.90) <= 0.87 and abs(abs(mdd[sel]) - 13.67) <= 5.0
        k = int((cagr[idx] > dji[idx]).sum())
        need = 7 if p_need is None else thr(0.7, len(idx))
        r2 = k >= need
        return dict(agg=float(cagr[sel]), R1=bool(r1), R2=bool(r2), verdict=grade(r1, r2), sel=seeds[sel])
    return f, len(rows), seeds


def t_alphamix():
    j = load("replication/alphamix_t2/judge_o1.json")
    st = j["stages"]; years = list(st)
    tr = {y: np.array([v["tr"] for v in st[y]["seeds"].values()]) for y in years}
    seeds = list(st[years[0]]["seeds"])
    for y in years:
        assert list(st[y]["seeds"]) == seeds

    def f(idx_by_year):
        n1 = n2 = 0; per = {}
        for y in years:
            m = float(tr[y][idx_by_year[y]].mean())
            r1 = abs(m - st[y]["paper_tr"]) <= st[y]["tol"]; r2 = m > st[y]["ew_tr"]
            n1 += r1; n2 += r2; per[y] = dict(mean=m, R1=bool(r1), R2=bool(r2))
        R1, R2 = n1 >= 2, n2 >= 2
        return dict(agg=per, R1=bool(R1), R2=bool(R2), verdict=grade(R1, R2), n_r1=n1, n_r2=n2)
    return f, years, seeds


def t_finrl():
    D = ROOT / "replication/finrl_t3/o1"
    from finrl_t3_run import ann_return, REPORTED, TOL
    b = pd.read_csv(D / "baselines_W0.csv", index_col="date")
    dji, mv = ann_return(b.dji_return) * 100, ann_return(b.minvar_return) * 100
    ar = {}
    for a in ("a2c", "ppo", "ddpg", "td3"):
        ar[a] = np.array([ann_return(pd.read_csv(D / f"{a}_W0_a_s{s}.csv", index_col="date").daily_return) * 100
                          for s in range(5)])

    def f_algo(a, idx, loo=False):
        x = ar[a][np.asarray(idx)]
        med = float(np.median(x))
        r1 = abs(med - REPORTED[a]) <= TOL[a]
        k = int(((x > dji) & (x > mv)).sum())
        r2 = k >= (thr(0.8, len(x)) if loo else 4)
        return dict(agg=med, R1=bool(r1), R2=bool(r2), verdict=grade(r1, r2))

    def lineage(gs):
        n = sum(g == "재현" for g in gs)
        return "재현" if n >= 3 else ("부분 재현" if n >= 1 else "미재현")
    return f_algo, lineage, list(ar), dict(dji=dji, mv=mv, ar={a: ar[a].tolist() for a in ar})


def t_mars(cond):
    j = load("data/mars_t4/judge_o1.json")
    rows = j[cond]["seeds"]; seeds = list(rows)
    cr = np.array([rows[s]["W240"]["CR"] for s in seeds]); sr = np.array([rows[s]["W240"]["SR"] for s in seeds])
    d = j["reference"]["DJI"]["W240"]

    def f(idx, loo=False):
        idx = np.asarray(idx)
        mc, ms = float(np.median(cr[idx])), float(np.median(sr[idx]))
        r1 = abs(mc - 29.5) <= 7.07 and abs(ms - 2.84) <= 0.715
        k = int(((cr[idx] > d["CR"]) & (sr[idx] > d["SR"])).sum())
        r2 = k >= thr(0.7, len(idx))
        return dict(agg=mc, agg_sr=ms, R1=bool(r1), R2=bool(r2), verdict=grade(r1, r2))
    return f, len(seeds), seeds


def t_ensemble():
    j = load("replication/funnel_f7/ensemble_judge_result.json")
    names = list(j["runs"]); s = np.array([j["runs"][k]["main"]["sharpe"] for k in names])

    def f(idx, loo=False):
        x = s[np.asarray(idx)]; m = float(x.mean())
        r1 = 0.885 <= m <= 1.715; r2 = int((x > 1.12).sum()) >= thr(0.7, len(x))
        return dict(agg=m, R1=bool(r1), R2=bool(r2), verdict=grade(r1, r2))
    return f, len(names), names


def t_rat():
    j = load("replication/funnel_f7/rat_f7_result.json")
    runs = j["P_runs"]; mtl = j["MTL"]
    a = np.array([r["fAPV"] for r in runs]); sr = np.array([r["SR_pct"] for r in runs]); cr = np.array([r["CR"] for r in runs])
    lo, hi = j["R1_A_range"]

    def f(idx, loo=False):
        idx = np.asarray(idx); m = float(a[idx].mean())
        r1s = "pass" if lo <= m <= hi else ("fail_low" if m < lo else "fail_high")
        k = int(((a[idx] > mtl["APV"]) & (sr[idx] > mtl["SR_pct"]) & (cr[idx] > mtl["CR"])).sum())
        r1, r2 = r1s == "pass", k >= thr(0.7, len(idx))
        return dict(agg=m, R1=bool(r1), R1_dir=r1s, R2=bool(r2), verdict=grade(r1, r2))
    return f, len(runs), [r["idx"] for r in runs]


def t_frontier():
    """속도용: 시드별 파레토 점은 시드마다 결정적이므로 한 번만 계산해 둔다(get_pareto_points가 회당 ~1초).
    회마다 뽑힌 순서대로 표지 k를 붙여 이어 붙이면 원 judge()가 만드는 입력과 같다. 같음은 main()에서
    원 표본 + 무작위 50회에 대해 fj.judge()와 대조한다(frontier_fastpath_check)."""
    import glob
    import funnel_f7x_frontier_judge as fj
    files = sorted(glob.glob(str(ROOT / "replication/f7x_frontier_backtests/DOW_30_RL_CNN_seeds_*_etc.csv")))
    dfs = [pd.read_csv(p) for p in files]
    for d in dfs:
        assert not d[["excess_return", "excess_risk"]].isna().any().any()
    orig_seeds = [int(d["seed"].iloc[0]) for d in dfs]
    pareto = [fj.get_pareto_points(d) for d in dfs]

    def f(idx, loo=False):
        fronts = []
        for k, i in enumerate(idx):
            fr = pareto[i].copy(); fr["seed"] = k; fronts.append(fr)
        xm, ym, _ = fj.mean_frontier(pd.concat(fronts, ignore_index=True))
        f_at = fj.interp(xm, ym, fj.R_EW)
        r1 = f_at is not None and abs(f_at - fj.F_REP) <= fj.HALF
        mean_dom = float(ym[xm <= fj.R_EW].max()) if (xm <= fj.R_EW).any() else None
        per = [float(fr.loc[fr["excess_risk"] <= fj.R_EW, "excess_return"].max()) if (fr["excess_risk"] <= fj.R_EW).any() else None
               for fr in fronts]
        n_above = sum(1 for v in per if v is not None and v > fj.EW_RET)
        need = thr(0.8, len(idx)) if loo else 4   # 원 judge(): n_above >= 4 (n=5)
        r2 = mean_dom is not None and mean_dom > fj.EW_RET and n_above >= need
        return dict(agg=f_at, R1=bool(r1), R2=bool(r2), pair=(bool(r1), bool(r2)))

    def slow(idx):
        parts = []
        for k, i in enumerate(idx):
            d = dfs[i].copy(); d["seed"] = k; parts.append(d)
        r = fj.judge(pd.concat(parts, ignore_index=True))
        return dict(agg=r["mean_frontier_at_R_EW"], R1=r["R1"] == "통과", R2=r["R2"] == "통과")
    f.slow = slow
    return f, len(dfs), orig_seeds


def t_mmb():
    from funnel_f7x_p2407_judge import metrics, read_acct
    j = load("replication/funnel_f7x_p2407_judge.json")
    ew = j["EW5_cost10bp"]["Sharpe"]
    seeds = [0, 1, 2, 3, 4]
    curves = [read_acct(ROOT / f"replication/p2407_runs/train_seed{s}/data/originate_ddpg.csv") for s in seeds]
    dates = curves[0]["date"]
    for c in curves:
        assert (c["date"].values == dates.values).all()
    mat = np.column_stack([c["account_value"].values for c in curves])
    ps = np.array([j["per_seed"][str(s)]["Sharpe"] for s in seeds])
    lo, hi = j["band_sharpe"]

    def f(idx, loo=False):
        idx = np.asarray(idx)
        mm = metrics(dates, mat[:, idx].mean(axis=1))["Sharpe"]
        r1 = lo <= mm <= hi
        k = int((ps[idx] > ew).sum())
        r2 = float(np.median(ps[idx])) > ew and k >= (thr(0.8, len(idx)) if loo else 4)
        return dict(agg=float(mm), R1=bool(r1), R2=bool(r2), pair=(bool(r1), bool(r2)))
    return f, 5, seeds


def t_simple(path, key, lo, hi, bar, p, need5):
    j = load(path); ps = j["per_seed"]; seeds = list(ps)
    x0 = np.array([ps[s][key] for s in seeds])

    def f(idx, loo=False):
        x = x0[np.asarray(idx)]; m = float(x.mean())
        r1 = lo <= m <= hi; k = int((x > bar).sum())
        r2 = k >= (thr(p, len(x)) if loo else need5)
        return dict(agg=m, R1=bool(r1), R2=bool(r2), pair=(bool(r1), bool(r2)))
    return f, len(seeds), seeds


# ---------------- 요약 ----------------
def summarize(draws, orig, key="verdict"):
    n = len(draws)
    out = {"R1_same": sum(d["R1"] == orig["R1"] for d in draws) / n,
           "R2_same": sum(d["R2"] == orig["R2"] for d in draws) / n,
           "joint_same": sum(d[key] == orig[key] for d in draws) / n}
    vals = [d[key] if key == "verdict" else str(d[key]) for d in draws]
    out["dist"] = {v: vals.count(v) / n for v in sorted(set(vals))}
    aggs = [d["agg"] for d in draws if isinstance(d["agg"], (int, float)) and d["agg"] is not None]
    if aggs:
        out["agg_p2.5_p97.5"] = [float(np.percentile(aggs, 2.5)), float(np.percentile(aggs, 97.5))]
        out["n_agg_none"] = n - len(aggs)
    js = out["joint_same"]
    out["label"] = "안정" if js >= 0.90 else ("중간" if js >= 0.60 else "취약")
    return out


def run_simple(name, f, n, labels, expect, key="verdict"):
    rng = np.random.default_rng(SEED)
    orig = f(np.arange(n))
    gate = all(orig[k] == v for k, v in expect.items())
    res = {"orig": {k: v for k, v in orig.items()}, "gate_pass": gate, "expect": expect}
    if not gate:
        res["status"] = "재계산 불일치"; return res
    draws = [f(rng.integers(0, n, n)) for _ in range(B)]
    res["boot"] = summarize(draws, orig, key)
    if name == "DeepAries":
        sel = [d["sel"] for d in draws]
        res["boot"]["selected_seed_share"] = {str(s): sel.count(s) / B for s in sorted(set(sel))}
    if name == "RAT":
        res["boot"]["R1_fail_high_share"] = sum(d["R1_dir"] == "fail_high" for d in draws) / B
        res["boot"]["R1_pass_share"] = sum(d["R1_dir"] == "pass" for d in draws) / B
    loo = []
    for i in range(n):
        idx = np.delete(np.arange(n), i)
        d = f(idx, True) if name != "DeepAries" else f(idx, p_need=True)
        loo.append({"dropped": str(labels[i]), "agg": d["agg"], "R1": d["R1"], "R2": d["R2"],
                    key: d[key] if key == "verdict" else list(d[key]), "changed": d[key] != orig[key]})
    res["loo"] = loo
    res["loo_changed"] = f"{sum(x['changed'] for x in loo)}/{n}"
    return res


def main():
    out = {"prereg": "notes/verdict_seed_sensitivity_prereg.md", "B": B, "rng_seed": SEED, "targets": {}}
    T = out["targets"]

    f, n, lab = t_deeparies()
    T["DeepAries"] = run_simple("DeepAries", f, n, lab, {"R1": False, "R2": False, "verdict": "미재현", "sel": 2})

    # AlphaMix+
    f, years, seeds = t_alphamix()
    orig = f({y: np.arange(5) for y in years})
    exp = {"R1": False, "R2": False, "verdict": "미재현", "n_r1": 1, "n_r2": 0}
    gate = all(orig[k] == v for k, v in exp.items())
    res = {"orig": orig, "gate_pass": gate, "expect": exp}
    if gate:
        rng = np.random.default_rng(SEED)
        draws = [f({y: rng.integers(0, 5, 5) for y in years}) for _ in range(B)]
        res["boot"] = summarize(draws, orig)
        res["boot"]["per_year_R1_same"] = {y: sum(d["agg"][y]["R1"] == orig["agg"][y]["R1"] for d in draws) / B for y in years}
        res["boot"]["per_year_R2_same"] = {y: sum(d["agg"][y]["R2"] == orig["agg"][y]["R2"] for d in draws) / B for y in years}
        rng = np.random.default_rng(SEED)
        dj = []
        for _ in range(B):
            ix = rng.integers(0, 5, 5); dj.append(f({y: ix for y in years}))
        res["boot_joint_seed_appendix"] = summarize(dj, orig)
        loo = []
        for y in years:
            for i in range(5):
                d = f({yy: (np.delete(np.arange(5), i) if yy == y else np.arange(5)) for yy in years})
                loo.append({"dropped": f"{y}/{seeds[i]}", "R1": d["R1"], "R2": d["R2"], "verdict": d["verdict"],
                            "n_r1": d["n_r1"], "changed": d["verdict"] != orig["verdict"]})
        res["loo"] = loo; res["loo_changed"] = f"{sum(x['changed'] for x in loo)}/15"
    else:
        res["status"] = "재계산 불일치"
    T["AlphaMix+"] = res

    # FinRL
    f_algo, lineage, algos, info = t_finrl()
    exp_algo = {"a2c": "부분 재현", "ppo": "재현", "ddpg": "부분 재현", "td3": "재현"}
    orig = {a: f_algo(a, np.arange(5)) for a in algos}
    gate = all(orig[a]["verdict"] == exp_algo[a] for a in algos) and lineage([orig[a]["verdict"] for a in algos]) == "부분 재현"
    res = {"orig": orig, "orig_lineage": lineage([orig[a]["verdict"] for a in algos]), "gate_pass": gate, "inputs": info}
    if gate:
        rng = np.random.default_rng(SEED)
        draws = []
        for _ in range(B):
            draws.append({a: f_algo(a, rng.integers(0, 5, 5)) for a in algos})
        res["boot"] = {a: summarize([d[a] for d in draws], orig[a]) for a in algos}
        lin = [lineage([d[a]["verdict"] for a in algos]) for d in draws]
        res["boot"]["lineage"] = {"same": lin.count("부분 재현") / B, "dist": {v: lin.count(v) / B for v in sorted(set(lin))}}
        loo = []
        for a in algos:
            for i in range(5):
                d = f_algo(a, np.delete(np.arange(5), i), loo=True)
                vs = [d["verdict"] if aa == a else orig[aa]["verdict"] for aa in algos]
                loo.append({"dropped": f"{a}/s{i}", "agg": d["agg"], "R1": d["R1"], "R2": d["R2"], "verdict": d["verdict"],
                            "changed": d["verdict"] != orig[a]["verdict"], "lineage": lineage(vs),
                            "lineage_changed": lineage(vs) != "부분 재현"})
        res["loo"] = loo
        res["loo_changed"] = {a: f"{sum(x['changed'] for x in loo if x['dropped'].startswith(a))}/5" for a in algos}
        res["loo_lineage_changed"] = f"{sum(x['lineage_changed'] for x in loo)}/20"
    else:
        res["status"] = "재계산 불일치"
    T["FinRL"] = res

    f, n, lab = t_mars("L")
    T["MARS L"] = run_simple("MARS L", f, n, lab, {"R1": False, "R2": False, "verdict": "미재현"})
    f, n, lab = t_mars("N")
    T["MARS N (병기)"] = run_simple("MARS N", f, n, lab, {"R1": True, "R2": True, "verdict": "재현"})
    f, n, lab = t_ensemble()
    T["Ensemble"] = run_simple("Ensemble", f, n, lab, {"R1": True, "R2": False, "verdict": "부분 재현"})
    f, n, lab = t_rat()
    T["RAT"] = run_simple("RAT", f, n, lab, {"R1": False, "R1_dir": "fail_high", "R2": True, "verdict": "부분 재현"})

    # 표 3
    f, n, lab = t_frontier()
    rng = np.random.default_rng(1)
    chk = [np.arange(n)] + [rng.integers(0, n, n) for _ in range(50)]
    mism = 0
    for ix in chk:
        a, b = f(ix), f.slow(ix)
        mism += not (a["R1"] == b["R1"] and a["R2"] == b["R2"] and
                     ((a["agg"] is None and b["agg"] is None) or (a["agg"] is not None and b["agg"] is not None and abs(a["agg"] - b["agg"]) < 1e-12)))
    out["frontier_fastpath_check"] = {"n_checked": len(chk), "mismatch": mism}
    assert mism == 0, mism
    T["(표3) FRONTIER"] = run_simple("FRONTIER", f, n, lab, {"R1": True, "R2": True}, key="pair")
    f, n, lab = t_mmb()
    T["(표3) MMB 5종목"] = run_simple("MMB", f, n, lab, {"R1": True, "R2": False}, key="pair")
    f, n, lab = t_simple("replication/funnel_f7x_wavecorr_judge.json", "SR", 1.435, 2.025, 1.14, 0.8, 4)
    T["(표3) WaveCorr"] = run_simple("WaveCorr", f, n, lab, {"R1": True, "R2": True}, key="pair")
    f, n, lab = t_simple("replication/margintrader_fix/judge_P.json", "sharpe", 0.7385, 0.8475, 0.79, 0.7, 4)
    T["(표3) Margin Trader"] = run_simple("MarginTrader", f, n, lab, {"R1": False, "R2": False}, key="pair")

    def conv(o):
        if isinstance(o, dict):
            return {str(k): conv(v) for k, v in o.items()}
        if isinstance(o, (list, tuple)):
            return [conv(v) for v in o]
        if isinstance(o, (np.bool_,)):
            return bool(o)
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, (np.floating,)):
            return float(o)
        return o
    (ROOT / "replication/verdict_seed_sensitivity.json").write_text(json.dumps(conv(out), ensure_ascii=False, indent=1), encoding="utf-8")
    for k, v in T.items():
        b = v.get("boot", {})
        if k == "FinRL":
            print(k, {a: (b[a]["R1_same"], b[a]["R2_same"], b[a]["joint_same"]) for a in algos}, b.get("lineage"), v.get("loo_changed"), v.get("loo_lineage_changed"))
        else:
            print(k, v["gate_pass"], {x: b.get(x) for x in ("R1_same", "R2_same", "joint_same", "label", "agg_p2.5_p97.5")}, v.get("loo_changed"))


if __name__ == "__main__":
    main()
