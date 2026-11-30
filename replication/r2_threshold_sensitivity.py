"""R2 threshold sensitivity (exploratory; notes/r2_threshold_sensitivity_prereg.md).
Run: python3 replication/r2_threshold_sensitivity.py"""
import json
import pathlib
import statistics as st

ROOT = pathlib.Path(__file__).resolve().parents[1]
R = ROOT / "replication"
j = lambda p: json.load(open(p, encoding="utf-8"))

A = {"DeepAries": False, "MARS": False, "Ensemble": True, "RAT": False, "WaveCorr": True, "Adaptive DDPG": True,
     "Practical DRL": False, "Markowitz Meets Bellman": True, "HARLF": False, "Margin Trader": False}
A_FINRL = {"a2c": False, "ppo": True, "ddpg": False, "td3": True}
A_ALPHA = {"S2021": False, "S2020": False, "S2019": True}


def counts(wins, n, agg_win):
    return {"R2-maj": wins > n / 2, "R2-all": wins == n, "R2-agg": agg_win, "wins": wins, "n": n}


def grade(r1, r2):
    return {2: "reproduced", 1: "partially reproduced", 0: "not reproduced"}[int(r1) + int(r2)]


def main():
    u = {}
    d = j(R / "deeparies/runs/judge_o1.json")
    xs = [s["CAGR(%)"] for s in d["시드별"]]; dji = d["시드별"][0]["^DJI CAGR(%)"]
    u["DeepAries"] = {**counts(sum(x > dji for x in xs), len(xs), d["R1"]["선택 CAGR"] > dji), "R2-0": d["R2"]["통과"]}

    d = j(R / "alphamix_t2/judge_o1.json")
    yrs = {y: {**counts(s["n_beat_ew"], 5, s["tr_mean"] > s["ew_tr"]), "R2-0": s["R2"]} for y, s in d["stages"].items()}
    u["AlphaMix+"] = yrs

    d = j(R / "finrl_t3/o1/judge_W0.json")
    dj, mv = d["DJIA 연수익(%)"], d["Min-Var 연수익(%)"]
    u["FinRL"] = {a["algo"]: {**counts(a["DJIA·MinVar 모두 이긴 시드"], 5, a["중앙값"] > dj and a["중앙값"] > mv), "R2-0": bool(a["R2"])}
                  for a in d["알고리즘"]}

    d = j(ROOT / "data/mars_t4/judge_o1.json"); ref = d["reference"]["DJI"]["W240"]; L = d["L"]
    u["MARS"] = {**counts(L["beat_dji"], L["n_seeds"], L["median"]["CR"] > ref["CR"] and L["median"]["SR"] > ref["SR"]), "R2-0": L["R2"]}

    d = j(R / "funnel_f7/ensemble_judge_result.json")
    xs = [v["main"]["sharpe"] for v in d["runs"].values()]
    u["Ensemble"] = {**counts(sum(x > 1.12 for x in xs), 5, d["R1"]["mean_sharpe"] > 1.12), "R2-0": d["R2"]["pass"]}

    d = j(R / "funnel_f7/rat_f7_result.json")
    u["RAT"] = {**counts(d["P_summary"]["n_beat_MTL_all3"], 5, True), "R2-0": True}  # mean fAPV 378 >> MTL 19.69

    d = j(R / "funnel_f7x_wavecorr_judge.json"); xs = [v["SR"] for v in d["per_seed"].values()]
    u["WaveCorr"] = {**counts(sum(x > 1.14 for x in xs), 5, st.mean(xs) > 1.14), "R2-0": True}
    for name, f, bar in (("Adaptive DDPG", "funnel_f7x_li2019/judge.json", 0.91), ("Practical DRL", "funnel_f7x_xiong2018/judge.json", 1.27)):
        arm = j(R / f)["arms"]["P_orig"]; xs = [v["sr"] for v in arm["seeds"].values()]
        u[name] = {**counts(sum(x > bar for x in xs), 5, arm["mean_sr"] > bar), "R2-0": True}

    d = j(R / "funnel_f7x_p2407_judge.json"); xs = [v["Sharpe"] for v in d["per_seed"].values()]; ew = d["EW5_cost10bp"]["Sharpe"]
    u["Markowitz Meets Bellman"] = {**counts(sum(x > ew for x in xs), 5, d["mean_curve_metrics"]["Sharpe"] > ew), "R2-0": False}

    d = j(R / "funnel_f7x_harlf/judge.json"); xs = [v["sharpe"] for v in d["aux_meta_seeds"].values()]; bar = d["r2_threshold"]
    u["HARLF"] = {**counts(sum(x > bar for x in xs), 5, d["meta_metrics_seed1"]["sharpe"] > bar), "R2-0": bool(d["R2"])}

    d = j(R / "margintrader_fix/judge_P.json")
    u["Margin Trader"] = {**counts(d["R2"]["n_above"], 5, d["R1"]["mean_sharpe"] > 0.79), "R2-0": d["R2"]["pass"]}

    out = {"inputs": u, "papers": {}, "counts": {}}
    for p, v in u.items():
        g = {}
        for k in ("R2-0", "R2-maj", "R2-all", "R2-agg"):
            if p == "FinRL":
                n_rep = sum(grade(A_FINRL[a], v[a][k]) == "reproduced" for a in v)
                n_part = sum(grade(A_FINRL[a], v[a][k]) != "not reproduced" for a in v)
                g[k] = "reproduced" if n_rep >= 3 else ("partially reproduced" if n_rep >= 1 else "not reproduced")
                g[k + "_algos"] = {a: grade(A_FINRL[a], v[a][k]) for a in v}
            elif p == "AlphaMix+":
                g[k] = grade(sum(A_ALPHA.values()) >= 2, sum(v[y][k] for y in v) >= 2)
            else:
                g[k] = grade(A[p], v[k])
        out["papers"][p] = g
    for k in ("R2-0", "R2-maj", "R2-all", "R2-agg"):
        out["counts"][k] = {lab: sum(out["papers"][p][k] == lab for p in u) for lab in ("reproduced", "partially reproduced", "not reproduced")}
    (R / "r2_threshold_sensitivity.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=bool))
    for p in u:
        print(f"{p:26s}", "  ".join(f"{k}:{out['papers'][p][k][:4]}" for k in ("R2-0", "R2-maj", "R2-all", "R2-agg")))
    print(out["counts"]); print("FinRL algos:", {k: out["papers"]["FinRL"][k + "_algos"] for k in ("R2-all",)})


if __name__ == "__main__":
    main()
