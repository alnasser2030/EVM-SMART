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
import sys

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tpec2027" / "model"))
import plot_displacement as pdp            # the cost rule of Paper 2 (same as run_scenarios.py)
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
DAY_MW = 100.0                              # base_scenario_day.csv is for 100 MW; plotted per MW of data center
pv = np.array([float(r["pv_MW"]) for r in day]) / DAY_MW
up = np.array([float(r["eef_up_MW"]) for r in day]) / DAY_MW
dn = np.array([float(r["eef_down_MW"]) for r in day]) / DAY_MW
PER_MW = "MW per MW of data center"
x = np.append(hr, 24) - 0.0
pv_c = np.append(pv, pv[0])

# Slide 3: a flat load under the sun
fig, ax = plt.subplots(figsize=(7.4, 4.6), constrained_layout=True)
ax.fill_between(x, pv_c, step=None, color=PV_FILL, alpha=0.9, lw=0)
ax.plot(x, pv_c, color=PV_EDGE, lw=1.6)
ax.plot([0, 24], [1, 1], color=MAROON, lw=3)
ax.text(0.4, 1.12, "AI data center: the same load day and night", color=MAROON, fontsize=15, fontweight="bold")
ax.text(12, 3.34, "PV sized to the same annual energy", ha="center", color=PV_EDGE, fontsize=14)
hours_axis(ax)
ax.set_ylim(0, 3.6)
ax.set_ylabel(PER_MW)
save(fig, "f03_flat_load.png")

# Slide 12: EEF over one day
fig, (a1, a2) = plt.subplots(1, 2, figsize=(12.3, 4.7), constrained_layout=True)
a1.fill_between(x, pv_c, color=PV_FILL, lw=0)
a1.plot(x, pv_c, color=PV_EDGE, lw=1.6, label="PV output $P_t$, sold to the grid")
a1.plot([0, 24], [1, 1], color=MAROON, lw=3, label="Data-center load $L_t$, all from the grid")
a1.legend(loc="upper left", handlelength=1.6)
a1.set_title("Power: the data center and its PV")
hours_axis(a1); a1.set_ylim(0, 3.8); a1.set_ylabel(PER_MW)
a2.bar(hr + 0.5, up, width=0.85, color=UP, label="$+u_t$: absorb the PV")
a2.bar(hr + 0.5, -dn, width=0.85, color=DOWN, label="$-d_t$: step back by $L_t$")
a2.axhline(0, color="#8C8C8C", lw=1)
a2.legend(loc="upper left", handlelength=1.2)
a2.set_title("Flexible loads elsewhere on the grid: net shift")
hours_axis(a2); a2.set_ylim(-1.3, 2.9); a2.set_ylabel(PER_MW)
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
cap = 8760 / pv20.sum()                     # MWp of PV per MW of data center (4.77)
d0 = (31 + 28 + 19) * 24
seg = cap * pv20[d0:d0 + 72]
t = np.arange(73)
seg = np.append(seg, seg[-1])
fig, ax = plt.subplots(figsize=(8.0, 4.7), constrained_layout=True)
ax.fill_between(t, seg, color=PV_FILL, lw=0, label="PV output")
ax.fill_between(t, np.minimum(seg, 1), color="#8FA9C9", lw=0, label="Matched in the same hour")
ax.plot([0, 72], [1, 1], color=MAROON, lw=3, label="Data-center load")
ax.set_xlim(0, 72); ax.set_ylim(0, 4.7)
ax.set_xticks([0, 12, 24, 36, 48, 60, 72])
ax.set_xticklabels(["Day 1", "12:00", "Day 2", "12:00", "Day 3", "12:00", ""])
ax.set_ylabel(PER_MW)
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
ax.annotate("90% needs 2.03 MW of flexibility\nper MW of data center", xy=(2.03, 90), xytext=(2.15, 66),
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

# ---------------------------------------------------------------- where EEF wins: cost vs target, cost vs size (each site)
cols = {"GRID": (DARK, "Grid only"), "AM": (GRAY, "Annual matching"), "RE+BESS": (BATT, "PV + battery"), "EEF": (MAROON, "EEF")}
OVERHEAD = 0.25e6 / 8760          # EEF contract overhead, US$/yr spread over the energy of a 1-MW data center (US$/MWh x MW)


def by_target(csv_name, out, title):
    """Cost vs target. GRID, annual matching and PV + battery cost the same per MWh at every size (linear models);
    EEF carries the fixed contract overhead, so it is drawn at three sizes (100 MW and 1 GW overlap)."""
    rt = [r for r in read(csv_name) if r["cost_GRID_USD_per_MWh"]]
    xt = np.array([float(r["displacement_pct"]) for r in rt])
    fig, a1 = plt.subplots(figsize=(7.8, 4.9), constrained_layout=True)
    for k in ("GRID", "AM", "RE+BESS"):
        c, lab = cols[k]
        a1.plot(xt, [float(r[f"cost_{k}_USD_per_MWh"]) for r in rt], color=c, lw=2.2, label=lab + " (any size)")
    eef100 = np.array([float(r["cost_EEF_USD_per_MWh"]) for r in rt]) - OVERHEAD / 100.0     # CSV is at 100 MW
    for S, ls, lw, lab in ((1.0, (0, (1.2, 1.6)), 2.6, "EEF, 1 MW"), (10.0, (0, (5, 2.5)), 2.6, "EEF, 10 MW"),
                           (100.0, "-", 3.2, "EEF, 100 MW – 1 GW")):
        a1.plot(xt, eef100 + OVERHEAD / S, color=MAROON, lw=lw, ls=ls, label=lab)
    a1.set_xlim(42, 99.5); a1.set_ylim(20, 72)
    a1.set_xlabel("Hourly-matching target (%)"); a1.set_ylabel("Cost above the tariff (US$/MWh)")
    a1.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, fontsize=12.5, handlelength=1.8, columnspacing=1.0)
    save(fig, out)


def size_map(site, out, pool=7100.0):
    """Best option for every hourly-matching target and data-center size (the same cost rule as Paper 2:
    reinforcement US$125/kW-yr, carbon US$50/t, flexibility US$50/MWh shifted, battery mid, overhead US$0.25 M/yr).
    'EEF best' = EEF cheapest AND >= 90% of the summer-evening load freed. Above the pool line, the national pool of
    flexible loads (low estimate 7.1 GW) is used up and a battery covers the rest (EEF + storage)."""
    ph, amx = pdp.load_phys(site), pdp.AM_SITE[site]
    xs = np.array(sorted(ph))
    ss = np.logspace(-1, np.log10(6000), 220)
    code = {"AM": 0, "Battery": 1, "EEF_eve": 2, "EEF": 3}
    Z = np.zeros((len(ss), len(xs)))
    pool_line = []
    for j, X in enumerate(xs):
        for i, S in enumerate(ss):
            k = pdp.costs(X, S, pdp.R_KW, 50.0, ph=ph, am_x=amx, pool=pool)
            cost = {"GRID": k["GRID"], "AM": k["AM"], "Battery": k["Battery"], "EEF": k["EEF"]}
            ch = min(cost, key=cost.get)
            if ch == "EEF":
                f, e, b = k["f"], k["e"], k["b"]
                ch = "EEF" if f * e["cov_e"] + (1 - f) * b["cov_b"] >= 0.9 else "EEF_eve"
            Z[i, j] = code[ch]
        pf = pdp.best(X, pdp.R_KW, ph)[0]["pf"]
        pool_line.append(pool / pf if pf > 0 else 1e9)
    xp = 100 * xs                                                          # targets in %
    xe = np.concatenate([[40.0], (xp[1:] + xp[:-1]) / 2, [100.0]])
    se = np.concatenate([[ss[0]], np.sqrt(ss[1:] * ss[:-1]), [ss[-1]]])
    from matplotlib.colors import ListedColormap
    cmap = ListedColormap(["#D9D9D9", "#5B8FC7", "#D98C8C", MAROON])        # palette checked for colour-blind separation
    fig, ax = plt.subplots(figsize=(7.8, 4.9), constrained_layout=True)
    ax.pcolormesh(xe, se, Z, cmap=cmap, vmin=-0.5, vmax=3.5, shading="flat", edgecolors="none", rasterized=True)
    pl = np.array(pool_line)
    ax.fill_between(np.repeat(xe, 2)[1:-1], np.repeat(pl, 2), 6000, facecolor="none", edgecolor="white",
                    hatch="///", lw=0)
    ax.plot(np.repeat(xe, 2)[1:-1], np.repeat(pl, 2), color=DARK, lw=1.4, ls=(0, (4, 2)))
    ax.set_yscale("log"); ax.set_xlim(40, 100); ax.set_ylim(0.1, 6000)
    ax.set_yticks([0.1, 1, 10, 100, 1000, 6000]); ax.set_yticklabels(["0.1", "1", "10", "100", "1,000", "6,000"])
    ax.set_xticks([40, 50, 60, 70, 80, 90, 100])
    ax.set_xlabel("Hourly-matching target (%)"); ax.set_ylabel("Data-center size (MW)")
    from matplotlib.patches import Patch
    hand = [Patch(color=MAROON, label="EEF best"), Patch(color="#D98C8C", label="EEF cheapest, evening not freed"),
            Patch(color="#5B8FC7", label="PV + battery"), Patch(color="#D9D9D9", label="Annual matching"),
            Patch(facecolor="#BFBFBF", edgecolor="white", hatch="///", label="Pool of 7.1 GW used up")]
    ax.legend(handles=hand, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, fontsize=12.5, handlelength=1.4,
              columnspacing=1.0)
    ax.text(92, 120, "EEF\nbest", color="white", fontsize=16, fontweight="bold", ha="center", va="center")
    ax.text(66, 300, "EEF cheapest,\nevening not freed", color=DARK, fontsize=13.5, ha="center", va="center")
    ax.text(72, 0.6, "Annual matching", color=DARK, fontsize=14, ha="center", va="center")
    save(fig, out)
    return Z, xs, ss, pl


def by_size(csv_name, out, title):
    """Cost at 90% vs data-center size. Lower limit: the fixed contract overhead; upper limit: the national pool of
    flexible loads (KAPSARC low estimate 7.1 GW), beyond which the rest is met by a battery (EEF + storage)."""
    rows = read(csv_name)
    unl = [r for r in rows if r["flex_pool"] == "unlimited"]
    low = [r for r in rows if r["flex_pool"].startswith("low")]
    xs = np.array([float(r["dc_MW"]) for r in unl])
    am = float(unl[-1]["cost_AM_USD_per_MWh"])
    eef_inf = float(unl[-1]["cost_EEF_USD_per_MWh"]) - OVERHEAD / xs[-1]
    s_lo = OVERHEAD / (am - eef_inf)                                   # EEF and annual matching cost the same
    flex_per_mw = 1000 * float(unl[-1]["flex_contracted_GW"]) / xs[-1]
    s_hi = 7100.0 / flex_per_mw                                        # the low national pool is used up
    fig, ax = plt.subplots(figsize=(7.8, 4.9), constrained_layout=True)
    ax.axvspan(s_lo, s_hi, color="#F2E6E6", lw=0)
    for k in ("GRID", "AM", "RE+BESS"):
        c, lab = cols[k]
        ax.plot(xs, [float(r[f"cost_{k}_USD_per_MWh"]) for r in unl], color=c, lw=2.2, label=lab)
    ax.plot(xs, [float(r["cost_EEF_USD_per_MWh"]) for r in unl], color=MAROON, lw=3, label="EEF, enough flexible loads")
    ax.plot(xs, [float(r["cost_EEF_USD_per_MWh"]) for r in low], color=MAROON, lw=2.4, ls=(0, (1.2, 1.6)),
            label="EEF, national pool 7.1 GW")
    ax.text(np.sqrt(s_lo * s_hi), 66.5, "EEF is the cheapest", ha="center", fontsize=14, color=MAROON, fontweight="bold")
    ax.text(s_lo * 1.08, 23.0, f"≈ {round(s_lo * 2) / 2:g} MW", fontsize=13.5, color=MAROON)
    ax.text(s_hi * 0.93, 23.0, f"≈ {s_hi / 1000:.1f} GW", fontsize=13.5, color=MAROON, ha="right")
    ax.set_xscale("log"); ax.set_xlim(0.1, 6000); ax.set_ylim(20, 72)
    ax.set_xticks([0.1, 1, 10, 100, 1000, 6000]); ax.set_xticklabels(["0.1", "1", "10", "100", "1,000", "6,000"])
    ax.set_xlabel("Data-center size (MW)"); ax.set_ylabel("Cost above the tariff (US$/MWh)")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, fontsize=12.5, handlelength=1.6, columnspacing=1.0)
    save(fig, out)
    return s_lo, s_hi, flex_per_mw


by_target("scenarios_displacement.csv", "f22a_by_target.png", "Riyadh")
size_r = by_size("scenarios_size.csv", "f22b_by_size.png", "Riyadh, 90% hourly-matching target")
by_target("scenarios_displacement_neom.csv", "n22a_by_target.png", "NEOM")
size_n = by_size("scenarios_size_neom.csv", "n22b_by_size.png", "NEOM, 90% hourly-matching target")
map_r = size_map("riyadh", "f22c_size_map.png")
map_n = size_map("neom", "n22c_size_map.png")
print("EEF cheapest from / low pool used up at (MW), flexibility per MW:", [round(v, 2) for v in size_r], [round(v, 2) for v in size_n])

# ---------------------------------------------------------------- summer-evening load added to the grid
def evening_fig(vals, out):
    """vals: {config: [MW at 1.5 GW, MW at 6 GW]} for 'GRID', 'RE+BESS', 'EEF' (90% target, Jun-Sep 19:00-23:00)."""
    fig, ax = plt.subplots(figsize=(7.6, 4.8), constrained_layout=True)
    w = 0.26
    for i, (k, c, lab) in enumerate((("GRID", DARK, "Grid only"), ("RE+BESS", BATT, "PV + battery"), ("EEF", MAROON, "EEF"))):
        pos = np.arange(2) + (i - 1) * w
        ax.bar(pos, vals[k], width=w * 0.92, color=c, label=lab)
        for p_, v in zip(pos, vals[k]):
            ax.text(p_, v + 90, f"{v:,.0f}", ha="center", fontsize=13.5, color=DARK)
    ax.text(0 - w, 1500 + 520, "1.9% of\npeak", ha="center", fontsize=12.5, color=GRAY)
    ax.text(1 - w, 6000 - 1150, "7.8% of\npeak", ha="center", fontsize=12.5, color="white")
    ax.set_xticks([0, 1]); ax.set_xticklabels(["1.5 GW (2030 national target)", "6 GW"])
    ax.set_ylim(0, 6700); ax.set_ylabel("Load added, summer evenings (MW)")
    ax.legend(loc="upper left")
    save(fig, out)


g = {float(r["dc_MW"]): r for r in read("grid_context_dc.csv")}
evening_fig({k: [float(g[s_][f"evening_{k}_MW"]) for s_ in (1500.0, 6000.0)] for k in ("GRID", "RE+BESS", "EEF")},
            "f23_evening.png")
gn = {float(r["dc_MW"]): r for r in read("scenarios_size_neom.csv") if r["flex_pool"] == "unlimited"}
evening_fig({k: [float(gn[s_][f"evening_grid_load_{k}_MW"]) for s_ in (1500.0, 6000.0)] for k in ("GRID", "RE+BESS", "EEF")},
            "n23_evening.png")

# ---------------------------------------------------------------- where the cost comes from (value_sensitivity.py)
def cost_buildup(site, out):
    rows = [r for r in read("cost_buildup.csv") if r["site"] == site]
    order = [("GRID", "Grid only"), ("AM", "Annual matching"), ("BATTERY", "PV + battery"), ("EEF", "EEF")]
    by = {r["config"]: r for r in rows}
    fig, ax = plt.subplots(figsize=(7.8, 4.7), constrained_layout=True)
    comps = (("matching", "Matching payment (battery, or flexibility + contract fee)", MAROON, "white"),
             ("reinforcement", "Grid reinforcement on the evening load left", "#7A7A7A", "white"),
             ("carbon", "Carbon on hourly-unmatched energy", "#CFCFCF", DARK))
    for i, (k, lab) in enumerate(order):
        r = by[k]
        vals = {"matching": float(r["matching_USD_per_MWh"]) + float(r["contract_fee_USD_per_MWh"]),
                "reinforcement": float(r["reinforcement_USD_per_MWh"]), "carbon": float(r["carbon_USD_per_MWh"])}
        left = 0.0
        for c, clab, col, tcol in comps:
            v = vals[c]
            ax.barh(i, v, left=left, height=0.58, color=col, edgecolor="white", lw=1.5, label=clab if i == 0 else None)
            if v >= 4:
                ax.text(left + v / 2, i, f"{v:.1f}", ha="center", va="center", fontsize=13, color=tcol)
            left += v
        ax.text(left + 0.8, i, f"{left:.1f}", va="center", fontsize=15, fontweight="bold", color=DARK)
    ax.set_yticks(range(4)); ax.set_yticklabels([lab for _, lab in order]); ax.invert_yaxis()
    ax.set_xlim(0, 54); ax.set_xlabel("Cost above the tariff (US$ per MWh of data-center load)")
    ax.spines["left"].set_visible(False); ax.tick_params(axis="y", length=0)
    hand, labs = ax.get_legend_handles_labels()
    ax.legend(hand, labs, loc="lower center", bbox_to_anchor=(0.45, 1.0), ncol=1, fontsize=12.5, handlelength=1.2)
    save(fig, out)


cost_buildup("riyadh", "f25_cost_buildup.png")
cost_buildup("neom", "n25_cost_buildup.png")

# ---------------------------------------------------------------- when EEF beats annual matching and the battery
th = [r for r in read("value_thresholds.csv") if r["site"] == "riyadh"]
Rv = np.array([float(r["R_USD_per_kW_yr"]) for r in th])
fig, ax = plt.subplots(figsize=(7.8, 4.9), constrained_layout=True)
k50 = np.array([float(r["pi_eq_AM_kappa50"]) for r in th])
bm = np.array([float(r["pi_eq_battery_mid"]) for r in th])
ax.fill_between(Rv, 0, np.clip(np.minimum(k50, bm), 0, None), color="#F2E6E6", lw=0)
LAB_DY = {"US$75/t": 4.5, "battery mid": -4.5, "US$25/t": 2.5, "battery low": -1.5, "no carbon value": -3.5}
for col_, lab, lw_, ls_ in (("pi_eq_AM_kappa0", "no carbon value", 2.0, (0, (5, 2.5))), ("pi_eq_AM_kappa25", "US$25/t", 1.6, "-"),
                            ("pi_eq_AM_kappa50", "US$50/t", 3.0, "-"), ("pi_eq_AM_kappa75", "US$75/t", 1.6, "-")):
    y = np.array([float(r[col_]) for r in th])
    ax.plot(Rv, y, color=MAROON, lw=lw_, ls=ls_)
    ax.text(Rv[-1] + 2, y[-1] + LAB_DY.get(lab, 0), lab, va="center", fontsize=12.5, color=DARK)
for col_, lab in (("pi_eq_battery_low", "battery low"), ("pi_eq_battery_mid", "battery mid"), ("pi_eq_battery_high", "battery high")):
    y = np.array([float(r[col_]) for r in th])
    ax.plot(Rv, y, color=BATT, lw=2.2 if "mid" in col_ else 1.4, ls=(0, (2, 2)))
    ax.text(Rv[-1] + 2, y[-1] + LAB_DY.get(lab, 0), lab, va="center", fontsize=12.5, color=DARK)
ax.add_patch(plt.Rectangle((100, 25), 50, 50, fill=False, ec=DARK, lw=1.2, ls=(0, (3, 2))))
ax.text(100, 77, "ranges in Paper 2", fontsize=12, color=DARK)
ax.plot([125], [50], "o", color=MAROON, ms=10, mec="white", mew=1.5, zorder=5)
ax.annotate("base case", xy=(123.5, 49.3), xytext=(97, 40), ha="right", va="center", fontsize=12.5,
            color=MAROON, fontweight="bold", arrowprops=dict(arrowstyle="-", color=MAROON, lw=1.0))
ax.text(197, 9, "EEF cheapest of all four at US$50/t\n(below the US$50/t and battery-mid lines)",
        ha="right", fontsize=12.5, color=MAROON)
ax.set_xlim(0, 200); ax.set_ylim(0, 160)
ax.set_xlabel("Value of grid room R (US$ per kW-yr of evening load avoided)")
ax.set_ylabel("Flexibility price (US$/MWh shifted)")
ax.text(0, 163, "Lines: price at which EEF costs the same as annual matching (maroon) or the battery (blue)",
        fontsize=12.5, color=GRAY)
save(fig, "f26_value_map.png")

# ---------------------------------------------------------------- accounted vs physical emissions
pe = [r for r in read("physical_emissions.csv") if r["site"] == "riyadh"]
rr = np.array([float(r["r_midday_over_other"]) for r in pe])
KG = 1e6 / 876000.0          # kt/yr per 100 MW  ->  kg CO2 per MWh of data-center load
fig, ax = plt.subplots(figsize=(7.8, 4.9), constrained_layout=True)
ax.axvspan(0.9, 1.1, color="#EFEFEF", lw=0)
ax.text(1.0, 560, "today: thermal\nunits on the\nmargin all day", ha="center", va="top", fontsize=12.5, color=DARK)
ax.annotate("", xy=(0.05, 520), xytext=(0.5, 520), arrowprops=dict(arrowstyle="->", color=DARK, lw=1.2))
ax.text(0.275, 532, "more midday PV surplus", ha="center", fontsize=12.5, color=DARK)
for k, c, lab in (("AM_kt_per_100MW", GRAY, "Annual matching"), ("BESS_kt_per_100MW", BATT, "PV + battery"),
                  ("EEF_kt_per_100MW", MAROON, "EEF")):
    y = np.array([float(r[k]) for r in pe]) * KG
    ax.plot(rr, y, color=c, lw=3 if "EEF" in k else 2.2, label=lab)
ax.plot([0, 0], [296.4 * KG, 49.8 * KG], "o", color=DARK, ms=7, zorder=5, clip_on=False)
ax.text(0.02, 296.4 * KG + 20, "= hourly accounting (338)", ha="right", fontsize=12.5, color=DARK)
ax.text(0.02, 22, "= hourly accounting (57)", ha="right", va="center", fontsize=12.5, color=DARK)
ax.plot([0.95], [(49.8 - 36.8 * 0.95) * KG], "o", color=MAROON, ms=7, zorder=5)
ax.annotate("below r = 0.95, EEF emits\nless than annual matching", xy=(0.93, 17 * KG), xytext=(0.56, 100),
            fontsize=12.5, color=MAROON, va="center", arrowprops=dict(arrowstyle="-", color=MAROON, lw=1.0))
ax.set_xlim(1.2, 0); ax.set_ylim(-25, 580)
ax.set_xlabel("Midday marginal emission factor ÷ night factor  (r)")
ax.set_ylabel("Physical emissions (kg CO₂ per MWh of load)")
ax.legend(loc="center left", bbox_to_anchor=(0.0, 0.55))
save(fig, "f27_physical_emissions.png")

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
ax.text(2014, 92.0, "same contract (2.03 MW per MW) in every year", fontsize=13, color=GRAY)
ax.legend(loc="center left", bbox_to_anchor=(0, 0.47))
save(fig, "f24_weather_years.png")

# ---------------------------------------------------------------- NEOM, the second case study (same model and assumptions)
pvn = np.loadtxt(REPO / "tpec2027/data/pv_neom_2020_local_per_kWp.csv")
capn = 8760 / pvn.sum()                     # MWp of PV per MW of data center (4.68)
segn = np.append(capn * pvn[d0:d0 + 72], capn * pvn[d0 + 71])
fig, ax = plt.subplots(figsize=(8.0, 4.7), constrained_layout=True)
ax.fill_between(t, segn, color=PV_FILL, lw=0, label="PV output")
ax.fill_between(t, np.minimum(segn, 1), color="#8FA9C9", lw=0, label="Matched in the same hour")
ax.plot([0, 72], [1, 1], color=MAROON, lw=3, label="Data-center load")
ax.set_xlim(0, 72); ax.set_ylim(0, 4.7)
ax.set_xticks([0, 12, 24, 36, 48, 60, 72])
ax.set_xticklabels(["Day 1", "12:00", "Day 2", "12:00", "Day 3", "12:00", ""])
ax.set_ylabel(PER_MW)
ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, handlelength=1.4, columnspacing=1.2)
save(fig, "n18_annual_matching.png")

cn = read("cfe_vs_flex_neom.csv")
fig, ax = plt.subplots(figsize=(8.0, 4.8), constrained_layout=True)
for dsg, col, lab, ls in (("pv1.25_w09", MAROON, "PV × 1.25, window from 09:00", "-"),
                          ("pv1.0_w06", GRAY, "PV = annual use, window from 06:00", (0, (5, 3)))):
    r = [q for q in cn if q["design"] == dsg]
    ax.plot([float(q["P_F_over_L"]) for q in r], [float(q["cfe_pct"]) for q in r], color=col, lw=3, ls=ls, label=lab)
tn = {r["target_cfe"]: r for r in read("targets_neom.csv")}
pf90 = float(tn["0.9"]["eef8_P_MW"]) / 100
ax.axhline(90, color="#9A9A9A", lw=1.2, ls=":")
ax.plot([pf90], [90], "o", color=MAROON, ms=9, zorder=5)
ax.annotate(f"90% needs {pf90:.2f} MW of flexibility\nper MW, with PV × 1.25", xy=(pf90, 90), xytext=(1.9, 66),
            fontsize=14, color=DARK, arrowprops=dict(arrowstyle="-", color="#7F7F7F", lw=1.2))
ax.text(0.12, 37.6, "Annual matching alone: 41.5%", fontsize=13.5, color=GRAY)
ax.text(3.95, 86.0, "ceiling 89.5% with PV = annual use", fontsize=13.5, color=GRAY, ha="right")
ax.set_xlim(0, 4); ax.set_ylim(35, 100)
ax.set_xlabel("Contracted flexible power / data-center load  ($P^F/L$)")
ax.set_ylabel("Hourly matching (%)")
ax.legend(loc="lower right")
save(fig, "n19_cfe_vs_flex.png")

rows_n = read("targets_neom.csv")
Xn = np.array([100 * float(r["target_cfe"]) for r in rows_n])
lo_n, mid_n, hi_n = (np.array([float(r[f"breakeven_{c}_USD_per_MWh"]) for r in rows_n]) / 1000 for c in ("low", "mid", "high"))
fig, ax = plt.subplots(figsize=(6.6, 4.8), constrained_layout=True)
ax.fill_between(Xn, lo_n, hi_n, color="#E9D3D3", lw=0, label="Battery cost US\\$124–338/kWh")
ax.plot(Xn, mid_n, color=MAROON, lw=3, label="Battery cost US\\$207/kWh (mid)")
ax.text(70, 0.040, "EEF is cheaper\nbelow the line", fontsize=14.5, color=DARK, ha="center")
ax.annotate(f"US${mid_n[-1]:.3f}", xy=(90, mid_n[-1]), xytext=(80.5, 0.112), fontsize=14, color=MAROON, fontweight="bold",
            arrowprops=dict(arrowstyle="-", color=MAROON, lw=1.2))
ax.set_xlim(50, 90); ax.set_ylim(0, 0.20)
ax.set_xlabel("Hourly-matching target (%)")
ax.set_ylabel("Break-even price (US$ per kWh shifted)")
ax.legend(loc="upper left")
save(fig, "n21_breakeven.png")

wn = [r for r in read("weather_years.csv") if r["site"] == "neom"]
yrs_n = [int(r["year"]) for r in wn]
fig, ax = plt.subplots(figsize=(7.2, 4.8), constrained_layout=True)
ax.axhline(90, color="#9A9A9A", lw=1.2, ls=":")
ax.plot(yrs_n, [float(r["eef_with_contract_pct"]) for r in wn], "o-", color=MAROON, ms=8, lw=2.4,
        label="EEF, contract 1.57 MW per MW, PV × 1.25")
ax.plot(yrs_n, [float(r["am_pct"]) for r in wn], "s-", color=GRAY, ms=7, lw=1.6, label="Annual matching")
ax.set_ylim(30, 100); ax.set_xticks(yrs_n); ax.set_xticklabels([str(y)[2:] for y in yrs_n])
ax.set_xlabel("Weather year (20xx), PVGIS-SARAH3"); ax.set_ylabel("Hourly matching (%)")
ax.text(2014, 92.0, "same contract (1.57 MW per MW) in every year", fontsize=13, color=GRAY)
ax.legend(loc="center left", bbox_to_anchor=(0, 0.47))
save(fig, "n24_weather_years.png")

# ---------------------------------------------------------------- three-layer figure (TikZ, page 1) and equations
_lb = OUT / "layers_build"
_lb.mkdir(exist_ok=True)
(_lb / "fig_eef_layers.tex").write_text((REPO / "tpec2027/figures/fig_eef_layers.tex").read_text()
                                        .replace("{$L_t$ = 100 MW}", "{$L_t$, any size}"))
subprocess.run(["pdflatex", "-interaction=batchmode", "fig_eef_layers.tex"], cwd=_lb, check=True, stdout=subprocess.DEVNULL)
subprocess.run(["pdftoppm", "-f", "1", "-l", "1", "-r", "400", "-png", "-singlefile",
                str(_lb / "fig_eef_layers.pdf"), str(OUT / "f13_layers")], check=True)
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
