"""Before/after figure: the two reproduced methods, per-seed test Sharpe ratio.

    python3 thesis/en/figures/make_before_after.py

Sources (stored results, nothing recomputed):
  replication/wavecorr_leak_inference.json        conditions G0 (original inputs) and FIX (date-aligned)
  replication/funnel_f7x_li2019/judge.json        arms P_orig and P_N (forced sales off)
"""
import json
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
INK, INK2, MUTED, GRID = "#0b0b0b", "#52514e", "#8a8984", "#e6e5e1"
S1, S2 = "#2a78d6", "#eb6834"
BOX = dict(fc="white", ec="none", pad=1)

wc = json.loads((ROOT / "replication/wavecorr_leak_inference.json").read_text())
li = json.loads((ROOT / "replication/funnel_f7x_li2019/judge.json").read_text())
wc_b = [v["SR"]["G0"] for v in wc["per_seed"].values()]
wc_a = [v["SR"]["FIX"] for v in wc["per_seed"].values()]
wc_ew = wc["runs"]["G0_1112"]["metrics_EW"]["SR"]
seeds = [str(i) for i in range(5)]
li_b = [li["arms"]["P_orig"]["seeds"][s]["sr"] for s in seeds]
li_a = [li["arms"]["P_N"]["seeds"][s]["sr"] for s in seeds]
li_ew = li["benchmarks"]["EW_daily_cost0"]["sr"]

TXT = {
    "en": dict(font=["DejaVu Sans"], y="Sharpe ratio (test period)", rep="Reported", ew="1/N",
               t=["WaveCorr", "Adaptive DDPG"],
               x=[["Inputs as\nreleased", "Two files\ndate-aligned"], ["Forced sales\nas released", "Forced sales\noff"]],
               foot="Dots: five seeds. Same trained models, evaluated twice. Labels: mean. Our runs; exploratory."),
    "ko": dict(font=["Apple SD Gothic Neo", "AppleGothic"], y="샤프 (시험 기간)", rep="논문 값", ew="1/N",
               t=["WaveCorr", "Adaptive DDPG"],
               x=[["공개 데이터\n그대로", "두 종목\n날짜 맞춤"], ["매도 규칙\n그대로", "매도 규칙\n끔"]],
               foot="점: 시드 5개. 같은 학습 모델을 두 번 평가. 숫자: 평균. 우리 실행, 탐색적."),
}


def draw(lang):
    T = TXT[lang]
    plt.rcParams.update({"font.family": T["font"], "font.size": 10, "pdf.fonttype": 42, "axes.unicode_minus": False})
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 3.9), sharey=True)
    for ax, title, xl, b, a, rep, ew in zip(
            axes, T["t"], T["x"], (wc_b, li_b), (wc_a, li_a), (1.73, 1.63), (wc_ew, li_ew)):
        for p, q in zip(b, a):
            ax.plot([0, 1], [p, q], color=MUTED, lw=1, alpha=.55, zorder=2)
        ax.plot([0] * 5, b, "o", ms=8, color=S1, mec="white", mew=1, zorder=3)
        ax.plot([1] * 5, a, "o", ms=8, mfc="white", mec=S2, mew=2, zorder=3)
        ax.text(-.13, np.mean(b), f"{np.mean(b):.2f}", ha="right", va="center", color=INK, fontsize=14, fontweight="bold", bbox=BOX, zorder=5)
        ax.text(1.13, np.mean(a), f"{np.mean(a):.2f}", ha="left", va="center", color=INK, fontsize=14, fontweight="bold", bbox=BOX, zorder=5)
        for val, lab, ls, x, ha in ((rep, T["rep"], ":", 1.58, "right"), (ew, T["ew"], "--", -.58, "left")):
            ax.axhline(val, color=INK2, lw=1.1, ls=ls, zorder=1)
            ax.text(x, val + .025, f"{lab} {val:.2f}", ha=ha, va="bottom", color=INK2, fontsize=9, bbox=BOX, zorder=4)
        ax.set_xlim(-.6, 1.6)
        ax.set_ylim(0, 2.15)
        ax.set_xticks([0, 1], xl, color=INK)
        ax.set_title(title, loc="left", fontweight="bold", color=INK, fontsize=11)
        ax.grid(axis="y", color=GRID, lw=.8)
        ax.set_axisbelow(True)
        ax.tick_params(length=0, colors=INK2)
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
        ax.spines["bottom"].set_color(MUTED)
    axes[0].set_ylabel(T["y"], color=INK2)
    fig.text(.5, .012, T["foot"], ha="center", color=INK2, fontsize=8.5)
    fig.tight_layout(rect=(0, .05, 1, 1), w_pad=2)
    for ext in ("pdf", "png"):
        fig.savefig(HERE / f"fig_before_after_{lang}.{ext}", dpi=300)
    plt.close(fig)


for lang in TXT:
    draw(lang)
print("WaveCorr %.3f -> %.3f, 1/N %.3f" % (np.mean(wc_b), np.mean(wc_a), wc_ew))
print("Adaptive DDPG %.3f -> %.3f, 1/N %.3f" % (np.mean(li_b), np.mean(li_a), li_ew))
