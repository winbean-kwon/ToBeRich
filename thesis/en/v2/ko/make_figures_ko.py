"""Korean-label versions of the thesis figures, for the v2 Korean companion.

Run: python3 thesis/en/v2/ko/make_figures_ko.py
Reuses the English figure scripts unchanged (same data, same drawing); only the visible
labels and the output names (*_ko.pdf/png in thesis/en/figures/) differ. The English
figures and replication/r1_continuous_figure.json are not touched.
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[4]
FIG = ROOT / "thesis/en/figures"
FONT = '["Apple SD Gothic Neo", "AppleGothic"]'


def patched(path, subs):
    src = path.read_text(encoding="utf-8")
    for old, new in subs:
        assert src.count(old) >= 1, (path.name, old)
        src = src.replace(old, new)
    return src


# ---- Figures 4.1 and 5.1
src = patched(FIG / "make_figures.py", [
    ('"font.family": "sans-serif"', f'"font.family": {FONT}, "axes.unicode_minus": False'),
    ('HERE / f"{name}.{ext}"', 'HERE / f"{name}_ko.{ext}"'),
    ('"F0  Not eligible"', '"F0  자격 없음"'),
    ('"F1  No official code found"', '"F1  공식 코드 못 찾음"'),
    ('"F1  Link dead"', '"F1  링크 끊김"'),
    ('"F1  Third-party code only"', '"F1  제3자 코드만 있음"'),
    ('"F1  Full text unavailable"', '"F1  전문 구할 수 없음"'),
    ('"F2  Incomplete code"', '"F2  코드 불완전"'),
    ('"F3  No test period stated"', '"F3  시험 기간 명시 없음"'),
    ('"F4  Data not obtainable"', '"F4  자료를 얻을 수 없음"'),
    ('"F5  Not executable"', '"F5  실행 불가"'),
    ('"F5  Not tested"', '"F5  시험 안 함"'),
    ('"F6  Over compute budget"', '"F6  계산 예산 초과"'),
    ('"F7  Verdict reached"', '"F7  판정 도달"'),
    ('"Earlier list (n = 52)"', '"기존 목록 (52편)"'),
    ('"Title search (n = 12)"', '"제목 검색 (12편)"'),
    ('"Supplementary (n = 5)"', '"보충 (5편)"'),
    ('"Number of papers (each counted once, at the first stage not passed)"',
     '"논문 수(각 논문은 처음 통과하지 못한 단계에서 한 번만 셈)"'),
    ('"W0 (paper\'s test year)\\nJul 2020–Jun 2021"', '"W0 (논문의 시험 연도)\\n2020년 7월–2021년 6월"'),
    ('"W1\\nJul 2018–Jun 2019"', '"W1\\n2018년 7월–2019년 6월"'),
    ('"W2\\nJul 2019–Jun 2020"', '"W2\\n2019년 7월–2020년 6월"'),
    ('{"우위": "adv.", "열위": "disadv.", "불확정": "indet."}', '{"우위": "우위", "열위": "열위", "불확정": "판단 불가"}'),
    ('"Δ: annualized log growth minus daily equal weight (percentage points per year)"',
     '"Δ: 연율 로그 성장에서 매일 재조정 동일 비중을 뺀 값(연 %포인트)"'),
])
ns = {"__file__": str(FIG / "make_figures.py"), "__name__": "figs_ko"}
exec(compile(src, "make_figures_ko", "exec"), ns)
ns["figure1"]()
ns["figure2"]()

# ---- Figure 4.2
src = patched(ROOT / "replication/r1_continuous_figure.py", [
    ("import matplotlib.pyplot as plt",
     f"import matplotlib.pyplot as plt\nplt.rcParams.update({{'font.family': {FONT}, 'axes.unicode_minus': False, 'pdf.fonttype': 42}})"),
    ("'Our aggregate relative to the reported value (%)'", "'보고값 대비 우리 집계값(%)'"),
    ("ax.plot([], [], 'o', color=c, label=k)",
     "ax.plot([], [], 'o', color=c, label={'reproduced': '재현', 'partially reproduced': '부분 재현', 'not reproduced': '미재현'}[k])"),
    ("'fig_r1_continuous')", "'fig_r1_continuous_ko')"),
    ("json.dump(rows, open(os.path.join(ROOT, 'replication', 'r1_continuous_figure.json'), 'w'), indent=1)", "pass"),
    ("for w in rows:\n    print(", "for w in []:\n    print("),
])
exec(compile(src, "r1_continuous_figure_ko", "exec"),
     {"__file__": str(ROOT / "replication/r1_continuous_figure.py"), "__name__": "r1_ko"})
print("ok")
