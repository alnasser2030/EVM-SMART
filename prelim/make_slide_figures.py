"""Figures for the prelim slides, drawn at the size they appear on the slide (so 14 pt here is 14 pt on screen).

All numbers come from tpec2027/results (same model and data as the TPEC 2027 paper) and from the ten-year
weather check (tpec2027/model/run_years.py). Run from the repository root: python3 prelim/make_slide_figures.py
"""
import csv
import subprocess
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

REPO = Path(__file__).resolve().parents[1]
RES = REPO / "tpec2027" / "results"
OUT = Path(__file__).resolve().parent / "figs"
OUT.mkdir(exist_ok=True)

MAROON, GRAY, DARK, LIGHT = "#500000", "#707373", "#333333", "#C9C9C9"
PV_FILL, PV_EDGE = "#F3C766", "#C98F00"
UP, DOWN = "#3778C8", "#D9651A"            # +u (absorb PV), -d (step back): as in the paper's figures
BATT = "#2F6690"

plt.rcParams.update({
    "font.family": "Carlito", "font.size": 15, "axes.titlesize": 15, "axes.labelsize": 15,
    "xtick.labelsize": 13.5, "ytick.labelsize": 13.5, "legend.fontsize": 13.5,
    "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#8C8C8C",
    "axes.labelcolor": DARK, "xtick.color": "#4D4D4D", "ytick.color": "#4D4D4D", "text.color": DARK,
    "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.titlepad": 10,
    "mathtext.fontset": "custom", "mathtext.rm": "Carlito", "mathtext.it": "Carlito:italic",
    "mathtext.bf": "Carlito:bold", "legend.frameon": False, "savefig.dpi": 300,
})


def read(name):
    with open(RES / name) as f:
        return list(csv.DictReader(f))


def save(fig, name):
    fig.savefig(OUT / name, dpi=300, facecolor="white")
    plt.close(fig)
    print("wrote", name)


def hours_axis(ax):
    ax.set_xlim(0, 24)
    ax.set_xticks([0, 6, 12, 18, 24])
    ax.set_xticklabels(["00:00", "06:00", "12:00", "18:00", "24:00"])


# ---------------------------------------------------------------- one summer day (Jul 15, sized for 90%)
day = read("base_scenario_day.csv")
hr = np.array([int(r["hour"]) for r in day])
pv = np.array([float(r["pv_MW"]) for r in day])
up = np.array([float(r["eef_up_MW"]) for r in day])
dn = np.array([float(r["eef_down_MW"]) for r in day])
x = np.append(hr, 24) - 0.0
pv_c = np.append(pv, pv[0])

# Slide 3: a flat load under the sun
fig, ax = plt.subplots(figsize=(7.4, 4.6), constrained_layout=True)
ax.fill_between(x, pv_c, step=None, color=PV_FILL, alpha=0.9, lw=0)
ax.plot(x, pv_c, color=PV_EDGE, lw=1.6)
ax.plot([0, 24], [100, 100], color=MAROON, lw=3)
ax.text(0.4, 112, "AI data center: 100 MW, day and night", color=MAROON, fontsize=15, fontweight="bold")
ax.text(12, 334, "PV sized to the same annual energy", ha="center", color=PV_EDGE, fontsize=14)
hours_axis(ax)
ax.set_ylim(0, 360)
ax.set_ylabel("MW")
save(fig, "f03_flat_load.png")

# Slide 12: EEF over one day
fig, (a1, a2) = plt.subplots(1, 2, figsize=(12.3, 4.7), constrained_layout=True)
a1.fill_between(x, pv_c, color=PV_FILL, lw=0)
a1.plot(x, pv_c, color=PV_EDGE, lw=1.6, label="PV output $P_t$, sold to the grid")
a1.plot([0, 24], [100, 100], color=MAROON, lw=3, label="Data-center load $L_t$, all from the grid")
a1.legend(loc="upper left", handlelength=1.6)
a1.set_title("Power: the data center and its PV")
hours_axis(a1); a1.set_ylim(0, 380); a1.set_ylabel("MW")
a2.bar(hr + 0.5, up, width=0.85, color=UP, label="$+u_t$: absorb the PV")
a2.bar(hr + 0.5, -dn, width=0.85, color=DOWN, label="$-d_t$: step back by $L_t$")
a2.axhline(0, color="#8C8C8C", lw=1)
a2.legend(loc="upper left", handlelength=1.2)
a2.set_title("Flexible loads elsewhere on the grid: net shift")
hours_axis(a2); a2.set_ylim(-130, 290); a2.set_ylabel("MW")
save(fig, "f12_eef_day.png")

# ---------------------------------------------------------------- Saudi summer peak
years = [2020, 2021, 2022, 2023, 2024, 2025]
peaks = [62.3, 64.2, 65.3, 70.7, 74.8, 77.1]
fig, ax = plt.subplots(figsize=(7.4, 4.6), constrained_layout=True)
ax.bar(years, peaks, width=0.62, color=[LIGHT] * 5 + [MAROON])
for yv, pk in zip(years, peaks):
    ax.text(yv, pk + 1.2, f"{pk:.1f}", ha="center", fontsize=13.5, color=DARK)
ax.axhline(90, color=DARK, lw=1.4, ls=(0, (5, 4)))
ax.text(2019.6, 92, "Installed capacity, about 90 GW", fontsize=14, color=DARK)
ax.annotate("", xy=(2025.45, 90), xytext=(2025.45, 77.1), arrowprops=dict(arrowstyle="<->", color=MAROON, lw=1.6))
ax.text(2025.55, 83.5, "≈13 GW\nleft", color=MAROON, fontsize=14, va="center", fontweight="bold")
ax.set_xlim(2019.5, 2026.4); ax.set_ylim(0, 100)
ax.set_xticks(years)
ax.set_ylabel("Summer peak load (GW)")
save(fig, "f04_saudi_peak.png")

# ---------------------------------------------------------------- annual matching: three days in March
pv20 = np.loadtxt(REPO / "tpec2027/data/pv_riyadh_2020_local_per_kWp.csv")
cap = 100.0 * 8760 / pv20.sum()
d0 = (31 + 28 + 19) * 24
seg = cap * pv20[d0:d0 + 72]
t = np.arange(73)
seg = np.append(seg, seg[-1])
fig, ax = plt.subplots(figsize=(8.0, 4.7), constrained_layout=True)
ax.fill_between(t, seg, color=PV_FILL, lw=0, label="PV output")
ax.fill_between(t, np.minimum(seg, 100), color="#8FA9C9", lw=0, label="Matched in the same hour")
ax.plot([0, 72], [100, 100], color=MAROON, lw=3, label="Data-center load")
ax.set_xlim(0, 72); ax.set_ylim(0, 470)
ax.set_xticks([0, 12, 24, 36, 48, 60, 72])
ax.set_xticklabels(["Day 1", "12:00", "Day 2", "12:00", "Day 3", "12:00", ""])
ax.set_ylabel("MW")
ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, handlelength=1.4, columnspacing=1.2)
save(fig, "f18_annual_matching.png")

# ---------------------------------------------------------------- matching vs contracted flexibility
rows = read("cfe_vs_flex.csv")
fig, ax = plt.subplots(figsize=(8.0, 4.8), constrained_layout=True)
for D, col, lab, ls in (("8", MAROON, "Shifting duration 8 h (12 h is identical)", "-"), ("4", GRAY, "Shifting duration 4 h", (0, (5, 3)))):
    r = [q for q in rows if q["D_h"] == D]
    ax.plot([float(q["P_F_over_L"]) for q in r], [100 * float(q["cfe"]) for q in r], color=col, lw=3, ls=ls, label=lab)
ax.axhline(90, color="#9A9A9A", lw=1.2, ls=":")
ax.plot([2.03], [90], "o", color=MAROON, ms=9, zorder=5)
ax.annotate("90% needs 203 MW of flexibility\nfor a 100-MW data center", xy=(2.03, 90), xytext=(2.15, 66),
            fontsize=14, color=DARK, arrowprops=dict(arrowstyle="-", color="#7F7F7F", lw=1.2))
ax.text(0.12, 36.6, "Annual matching alone: 40.4%", fontsize=13.5, color=GRAY)
ax.text(3.95, 92.3, "ceiling 91.2%", fontsize=13.5, color=MAROON, ha="right")
ax.set_xlim(0, 4); ax.set_ylim(35, 100)
ax.set_xlabel("Contracted flexible power / data-center load  ($P^F/L$)")
ax.set_ylabel("Hourly matching (%)")
ax.legend(loc="lower right")
save(fig, "f19_cfe_vs_flex.png")

# ---------------------------------------------------------------- break-even price vs target
rows = read("targets.csv")
X = np.array([100 * float(r["target_cfe"]) for r in rows])
sh = np.array([float(r["eef8_shifted_MWh"]) for r in rows])
lo, mid, hi = (np.array([float(r[f"bess_cost_{c}_USDyr"]) for r in rows]) / sh / 1000 for c in ("low", "mid", "high"))
fig, ax = plt.subplots(figsize=(6.6, 4.8), constrained_layout=True)
ax.fill_between(X, lo, hi, color="#E9D3D3", lw=0, label="Battery cost US\\$124–338/kWh")
ax.plot(X, mid, color=MAROON, lw=3, label="Battery cost US\\$207/kWh (mid)")
ax.text(70, 0.040, "EEF is cheaper\nbelow the line", fontsize=14.5, color=DARK, ha="center")
ax.annotate("US$0.089", xy=(90, mid[-1]), xytext=(80.5, 0.112), fontsize=14, color=MAROON, fontweight="bold",
            arrowprops=dict(arrowstyle="-", color=MAROON, lw=1.2))
ax.set_xlim(50, 90); ax.set_ylim(0, 0.20)
ax.set_xlabel("Hourly-matching target (%)")
ax.set_ylabel("Break-even price (US$ per kWh shifted)")
ax.legend(loc="upper left")
save(fig, "f21_breakeven.png")

# ---------------------------------------------------------------- where EEF wins: cost vs target, cost vs size
rt = [r for r in read("scenarios_displacement.csv") if r["cost_GRID_USD_per_MWh"]]
rs = [r for r in read("scenarios_size.csv") if r["flex_pool"] == "unlimited"]
cols = {"GRID": (DARK, "Grid only"), "AM": (GRAY, "Annual matching"), "RE+BESS": (BATT, "PV + battery"), "EEF": (MAROON, "EEF")}
# one panel per slide: by matching target, then by data-center size
xt = np.array([float(r["displacement_pct"]) for r in rt])
fig, a1 = plt.subplots(figsize=(7.8, 4.9), constrained_layout=True)
a1.axvspan(85, 99.5, color="#F2E6E6", lw=0)
a1.text(92.2, 66.0, "EEF best\n85–99.5%", ha="center", fontsize=14, color=MAROON, fontweight="bold")
for k, (c, lab) in cols.items():
    y = np.array([float(r[f"cost_{k}_USD_per_MWh"]) for r in rt])
    a1.plot(xt, y, color=c, lw=3 if k == "EEF" else 2.2, label=lab)
a1.set_xlim(42, 99.5); a1.set_ylim(20, 72)
a1.set_xlabel("Hourly-matching target (%)"); a1.set_ylabel("Cost above the tariff (US$/MWh)")
a1.set_title("100-MW data center")
a1.legend(loc="upper left", ncol=2, fontsize=13)
save(fig, "f22a_by_target.png")

xs = np.array([float(r["dc_MW"]) for r in rs])
fig, a2 = plt.subplots(figsize=(7.8, 4.9), constrained_layout=True)
for k, (c, lab) in cols.items():
    y = np.array([float(r[f"cost_{k}_USD_per_MWh"]) for r in rs])
    a2.plot(xs, y, color=c, lw=3 if k == "EEF" else 2.2, label=lab)
a2.axvline(8, color="#9A9A9A", lw=1.2, ls=":")
a2.text(9.5, 64, "EEF cheapest from about 8 MW", fontsize=14, color=MAROON, fontweight="bold")
a2.set_xscale("log"); a2.set_xlim(0.1, 6000); a2.set_ylim(20, 72)
a2.set_xticks([0.1, 1, 10, 100, 1000, 6000]); a2.set_xticklabels(["0.1", "1", "10", "100", "1,000", "6,000"])
a2.set_xlabel("Data-center size (MW)"); a2.set_ylabel("Cost above the tariff (US$/MWh)")
a2.set_title("90% hourly-matching target")
a2.legend(loc="center right", fontsize=13)
save(fig, "f22b_by_size.png")

# ---------------------------------------------------------------- summer-evening load added to the grid
g = {float(r["dc_MW"]): r for r in read("grid_context_dc.csv")}
sizes = [1500.0, 6000.0]
fig, ax = plt.subplots(figsize=(7.6, 4.8), constrained_layout=True)
w = 0.26
for i, (k, c, lab) in enumerate((("evening_GRID_MW", DARK, "Grid only"), ("evening_RE+BESS_MW", BATT, "PV + battery"),
                                 ("evening_EEF_MW", MAROON, "EEF"))):
    vals = [float(g[s][k]) for s in sizes]
    pos = np.arange(2) + (i - 1) * w
    ax.bar(pos, vals, width=w * 0.92, color=c, label=lab)
    for p_, v in zip(pos, vals):
        ax.text(p_, v + 90, f"{v:,.0f}", ha="center", fontsize=13.5, color=DARK)
ax.text(0 - w, 1500 + 520, "1.9% of\npeak", ha="center", fontsize=12.5, color=GRAY)
ax.text(1 - w, 6000 - 1150, "7.8% of\npeak", ha="center", fontsize=12.5, color="white")
ax.set_xticks([0, 1]); ax.set_xticklabels(["1.5 GW (2030 national target)", "6 GW"])
ax.set_ylim(0, 6700); ax.set_ylabel("Load added, 19:00–23:00 in summer (MW)")
ax.legend(loc="upper left")
save(fig, "f23_evening.png")

# ---------------------------------------------------------------- ten weather years (Riyadh)
wa = [r for r in read("weather_years.csv") if r["site"] == "riyadh"]
wb = [r for r in read("weather_years_sizing.csv") if r["sizing"].endswith("1.05")]
yrs = [int(r["year"]) for r in wa]
fig, ax = plt.subplots(figsize=(7.2, 4.8), constrained_layout=True)
ax.axhline(90, color="#9A9A9A", lw=1.2, ls=":")
ax.plot(yrs, [float(r["eef_with_contract_pct"]) for r in wa], "o-", color=MAROON, mfc="white", mew=2, ms=8, lw=1.6,
        label="EEF, plant sized on 2020")
ax.plot(yrs, [float(r["eef_with_contract_pct"]) for r in wb], "o-", color=MAROON, ms=8, lw=2.4,
        label="EEF, plant sized on the ten-year mean + 5%")
ax.plot(yrs, [float(r["am_pct"]) for r in wa], "s-", color=GRAY, ms=7, lw=1.6, label="Annual matching")
ax.set_ylim(30, 100); ax.set_xticks(yrs); ax.set_xticklabels([str(y)[2:] for y in yrs])
ax.set_xlabel("Weather year (20xx), PVGIS-SARAH3"); ax.set_ylabel("Hourly matching (%)")
ax.text(2014, 92.0, "same 203-MW contract in every year", fontsize=13, color=GRAY)
ax.legend(loc="center left", bbox_to_anchor=(0, 0.47))
save(fig, "f24_weather_years.png")

# ---------------------------------------------------------------- three-layer figure (TikZ, page 1) and equations
subprocess.run(["pdftoppm", "-f", "1", "-l", "1", "-r", "400", "-png", "-singlefile",
                str(REPO / "tpec2027/figures/fig_eef_layers.pdf"), str(OUT / "f13_layers")], check=True)
print("wrote f13_layers.png")
# one panel per slide: (a) power, (b) control and data, (c) money and credits; the legend row is left out
from PIL import Image
_lay = Image.open(OUT / "f13_layers.png")
for nm, box_ in (("f13a_power", (0, 0, 947, 862)), ("f13b_control", (966, 0, 1911, 862)), ("f13c_money", (1930, 0, 2873, 862))):
    _lay.crop(box_).save(OUT / f"{nm}.png")
print("wrote f13a/b/c panels")
# first page of each TPEC 2027 paper (under review), for the paper slides
for nm, pdf in (("paper1_p1", "tpec2027/review_paper/eef_review_tpec2027.pdf"), ("paper2_p1", "tpec2027/paper/eef_tpec2027.pdf")):
    subprocess.run(["pdftoppm", "-f", "1", "-l", "1", "-r", "170", "-png", "-singlefile", str(REPO / pdf), str(OUT / nm)], check=True)
print("wrote paper first pages")

EQ = {
    "eq_cfe": r"""$\displaystyle \mathrm{CFE}=\frac{\sum_t \min(L_t,P_t)\;+\;\sum_t m_t}{\sum_t L_t}$""",
    "eq_lp": r"""$\begin{aligned}
\min\ & P^F\\[2pt]
\text{s.t. }& S_t=(1-\delta_t)\,S_{t-1}+\eta\,u_t-d_t\\
& 0\le u_t\le \min(P^F,\,[P_t-L_t]^+)\\
& 0\le d_t\le \min(P^F,\,[L_t-P_t]^+)\\
& 0\le S_t\le D\,P^F,\qquad S_t=0 \text{ at the end of each day}\\
& \textstyle\sum_t d_t\ \ge\ X\sum_t L_t-\sum_t \min(L_t,P_t)
\end{aligned}$""",
}
tex = OUT / "eq_build"
tex.mkdir(exist_ok=True)
for name, body in EQ.items():
    (tex / f"{name}.tex").write_text(
        "\\documentclass[border=4pt]{standalone}\n\\usepackage{amsmath}\n\\usepackage[sfdefault,lf]{carlito}\n"
        "\\usepackage[italic]{mathastext}\n\\usepackage{xcolor}\n\\begin{document}\\color[RGB]{51,51,51}\\fontsize{17}{22}\\selectfont\n"
        + body + "\n\\end{document}\n")
    subprocess.run(["pdflatex", "-interaction=batchmode", f"{name}.tex"], cwd=tex, check=True, stdout=subprocess.DEVNULL)
    subprocess.run(["pdftoppm", "-r", "400", "-png", "-singlefile", str(tex / f"{name}.pdf"), str(OUT / name)], check=True)
    print("wrote", name + ".png")
