"""R1 criterion sensitivity (exploratory; pre-registration notes/r1_criterion_sensitivity_prereg.md).

Re-judges the 12 papers of Table 6.2 under alternative value criteria (B: 95% t-interval of the
run mean contains the reported value; C: reported value within [min, max] of runs; D: aggregate
within 10% of the reported value). R2 is unchanged. Writes replication/r1_criterion_sensitivity.json.
Run: python3 replication/r1_criterion_sensitivity.py
"""
import json
import pathlib
import statistics as st

from scipy import stats

ROOT = pathlib.Path(__file__).resolve().parents[1]
R = ROOT / "replication"


def j(p):
    return json.load(open(p, encoding="utf-8"))


def units():
    """Return list of (paper, unit, reported, band_half, aggregate, runs, R2)."""
    u = []
    d = j(R / "deeparies/runs/judge_o1.json")
    xs = [s["CAGR(%)"] for s in d["시드별"]]
    u.append(("DeepAries", "", 7.90, 0.87, d["R1"]["선택 CAGR"], xs, d["R2"]["통과"]))

    d = j(R / "alphamix_t2/judge_o1.json")
    for y in ("S2021", "S2020", "S2019"):
        s = d["stages"][y]
        xs = [v["tr"] for v in s["seeds"].values()]
        u.append(("AlphaMix+", y, s["paper_tr"], s["tol"], s["tr_mean"], xs, s["R2"]))

    d = j(R / "finrl_t3/o1/judge_W0.json")
    for a in d["알고리즘"]:
        xs = a["seed별 연수익(%)"]
        u.append(("FinRL", a["algo"], a["보고값"], a["허용폭"], a["중앙값"], xs, bool(a["R2"])))

    d = j(ROOT / "data/mars_t4/judge_o1.json")
    xs = [v["W240"]["CR"] for v in d["L"]["seeds"].values()]
    u.append(("MARS", "L", 29.50, 7.07, st.median(xs), xs, False))

    d = j(R / "funnel_f7/ensemble_judge_result.json")
    xs = [v["main"]["sharpe"] for v in d["runs"].values()]
    u.append(("Ensemble", "", 1.30, 0.415, d["R1"]["mean_sharpe"], xs, d["R2"]["pass"]))

    d = j(R / "funnel_f7/rat_f7_result.json")
    xs = [v["fAPV"] for v in d["P_runs"]]
    u.append(("RAT", "", 156.53, 68.42, d["P_summary"]["mean_fAPV"], xs, d["R2"] == "pass"))

    d = j(R / "funnel_f7x_wavecorr_judge.json")
    xs = [v["SR"] for v in d["per_seed"].values()]
    u.append(("WaveCorr", "", 1.73, 0.295, st.mean(xs), xs, True))

    for name, f, rep, half in (("Adaptive DDPG", "funnel_f7x_li2019/judge.json", 1.63, 0.36),
                               ("Practical DRL", "funnel_f7x_xiong2018/judge.json", 1.77, 0.25)):
        d = j(R / f)
        arm = d["arms"]["P_orig"]
        xs = [v["sr"] for v in arm["seeds"].values()]
        u.append((name, "", rep, half, arm["mean_sr"], xs, True))

    d = j(R / "funnel_f7x_p2407_judge.json")
    xs = [v["Sharpe"] for v in d["per_seed"].values()]
    agg = d["mean_curve_metrics"]["Sharpe"] if isinstance(d.get("mean_curve_metrics"), dict) and "Sharpe" in d["mean_curve_metrics"] else 1.81
    u.append(("Markowitz Meets Bellman", "", 2.03, 0.525, agg, xs, False))

    d = j(R / "funnel_f7x_harlf/judge.json")
    xs = [v["sharpe"] for v in d["aux_meta_seeds"].values()]
    u.append(("HARLF", "", 0.80, 0.085, d["meta_metrics_seed1"]["sharpe"], xs, bool(d["R2"])))

    d = j(R / "margintrader_fix/judge_P.json")
    xs = [v["sharpe"] for v in d["per_seed"].values()]
    u.append(("Margin Trader", "", 0.793, 0.0545, d["R1"]["mean_sharpe"], xs, d["R2"]["pass"]))
    return u


def crit(rep, half, agg, xs):
    n = len(xs)
    m, s = st.mean(xs), st.stdev(xs)
    t = float(stats.t.ppf(0.975, n - 1))
    lo, hi = m - t * s / n ** 0.5, m + t * s / n ** 0.5
    return {
        "A": abs(agg - rep) <= half + 1e-12,
        "B": lo <= rep <= hi,
        "C": min(xs) <= rep <= max(xs),
        "D": abs(agg - rep) <= 0.10 * abs(rep) + 1e-12,
        "ci": [lo, hi], "min": min(xs), "max": max(xs), "n": n, "agg": agg,
    }


def grade(r1, r2):
    return {2: "reproduced", 1: "partially reproduced", 0: "not reproduced"}[int(r1) + int(r2)]


def main():
    rows = []
    # A is Table 6.2's R1 as judged (unrounded seed values); recomputing it from the rounded values
    # stored in some judge files would flip FinRL DDPG, which lies outside its band by < 0.01 points.
    A_OFFICIAL = {("DeepAries", ""): False, ("AlphaMix+", "S2021"): False, ("AlphaMix+", "S2020"): False,
                  ("AlphaMix+", "S2019"): True, ("FinRL", "a2c"): False, ("FinRL", "ppo"): True,
                  ("FinRL", "ddpg"): False, ("FinRL", "td3"): True, ("MARS", "L"): False,
                  ("Ensemble", ""): True, ("RAT", ""): False, ("WaveCorr", ""): True,
                  ("Adaptive DDPG", ""): True, ("Practical DRL", ""): False,
                  ("Markowitz Meets Bellman", ""): True, ("HARLF", ""): False, ("Margin Trader", ""): False}
    for paper, unit, rep, half, agg, xs, r2 in units():
        c = crit(rep, half, agg, xs)
        c["A_recomputed"] = c["A"]
        c["A"] = A_OFFICIAL[(paper, unit)]
        rows.append({"paper": paper, "unit": unit, "reported": rep, "R2": r2, **c})

    out = {"units": rows, "papers": {}}
    papers = []
    for r in rows:
        if r["paper"] not in papers:
            papers.append(r["paper"])
    for p in papers:
        us = [r for r in rows if r["paper"] == p]
        g = {}
        for k in "ABCD":
            if p == "FinRL":
                n_rep = sum(grade(r[k], r["R2"]) == "reproduced" for r in us)
                g[k] = "reproduced" if n_rep >= 3 else ("partially reproduced" if n_rep >= 1 else "not reproduced")
            elif p == "AlphaMix+":
                r1 = sum(r[k] for r in us) >= 2
                r2 = sum(r["R2"] for r in us) >= 2
                g[k] = grade(r1, r2)
            else:
                g[k] = grade(us[0][k], us[0]["R2"])
        out["papers"][p] = g
    pre = ["DeepAries", "AlphaMix+", "FinRL", "MARS"]
    out["counts"] = {}
    for k in "ABCD":
        cnt = {lab: sum(out["papers"][p][k] == lab for p in papers) for lab in ("reproduced", "partially reproduced", "not reproduced")}
        cnt["S1_no_preselected_fully_reproduced"] = all(out["papers"][p][k] != "reproduced" for p in pre)
        cnt["S2_reproduced_at_most_3"] = cnt["reproduced"] <= 3
        out["counts"][k] = cnt
    (R / "r1_criterion_sensitivity.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    for p in papers:
        print(f"{p:26s}", "  ".join(f"{k}:{out['papers'][p][k][:4]}" for k in "ABCD"))
    for k in "ABCD":
        print(k, out["counts"][k])


if __name__ == "__main__":
    main()
