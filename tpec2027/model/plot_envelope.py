"""Operating envelope of EEF: the three curves that say where the model applies, where it is best, and why.

  (a) displacement curve: EEF's saving against the cheapest alternative (100 MW) and (a') the share of summer
      evenings freed. EEF works where it is the cheapest AND frees >= 90% of the summer-evening load; best at 90%.
  (b) size curve at 90%: EEF's saving against the cheapest alternative for three national pools of flexible load.
      Works from about 8 MW; within 10% of its full saving from about 80 MW; the pool sets the upper end.
  (c) PV selling-price curve: the developer's project IRR against the price SPPC pays for the EEF-linked PV.
      Suitable where the IRR reaches the 8% discount rate AND SPPC pays no more than it saves (NREP benchmark +
      reinforcement avoided, US$/kWh 0.025-0.031 for R = 100-150 US$/kW-yr); never above the DC's tariff.
Value case for (a) and (b): reinforcement US$125/kW-yr, carbon US$50/t, flexibility US$50/MWh, battery mid,
overhead US$0.25 M/yr (plot_displacement.py). Price curve: pv_price.py assumptions.

Writes results/envelope.csv and figures/fig_envelope.{pdf,png}.   Run:  python3 tpec2027/model/plot_envelope.py
"""
import contextlib
import csv
import io

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import brentq

import plot_displacement as pdp
with contextlib.redirect_stdout(io.StringIO()):
    import pv_price as pv

R, C = pdp.R_KW, 50.0
GREEN, INK, INK2, MUTED, GRIDC, BAND = "#1baf7a", "#0b0b0b", "#4a4a4a", "#8a8984", "#e4e3df", "#1baf7a"
POOLS = {"unlimited": (float("inf"), "-"), "29.9 GW": (29900.0, (0, (4, 2))), "7.1 GW": (7100.0, (0, (1.5, 1.5)))}
rows = []

# ------------------------------------------------------------------ (a) displacement
xs, sav, eve, works_x = [], [], [], []
for X in pdp.XS:
    k = pdp.costs(X, 100.0, R, C)
    alt = min(k["GRID"], k["AM"], k["Battery"])
    xs.append(100 * X); sav.append(alt - k["EEF"]); eve.append(100 * k["e"]["cov_e"])
    works_x.append(alt > k["EEF"] and k["e"]["cov_e"] >= 0.9)
    rows.append(["displacement", round(100 * X, 1), "", round(alt - k["EEF"], 2), round(100 * k["e"]["cov_e"], 1),
                 "yes" if works_x[-1] else "no"])
x_lo, x_hi = min(x for x, w in zip(xs, works_x) if w), max(x for x, w in zip(xs, works_x) if w)

# ------------------------------------------------------------------ (b) size at 90%
S = np.logspace(-1, np.log10(20000), 400)
size_sav = {}
for name, (pool, _) in POOLS.items():
    out = []
    for s in S:
        k = pdp.costs(0.90, float(s), R, C, pool=pool)
        out.append(min(k["GRID"], k["AM"], k["Battery"]) - k["EEF"])
    size_sav[name] = np.array(out)
plateau = size_sav["unlimited"][-1]


def size_saving(s, pool=float("inf")):
    k = pdp.costs(0.90, float(s), R, C, pool=pool)
    return min(k["GRID"], k["AM"], k["Battery"]) - k["EEF"]


pf = pdp.costs(0.90, 100.0, R, C)["e"]["pf"]                       # MW of flexibility per MW of data center
s_min = brentq(size_saving, 0.5, 100)                               # EEF becomes the cheapest
s_best = brentq(lambda s: size_saving(s) - 0.9 * plateau, 1, 5000)  # within 10% of the full saving
s_pool = {n: (pool / pf if pool < float("inf") else None) for n, (pool, _) in POOLS.items()}
s_end = {n: (brentq(lambda s: size_saving(s, pool), pool / pf, 1e6) if pool < float("inf") else None)
         for n, (pool, _) in POOLS.items()}
for name in POOLS:
    for s in (1, 8, 10, 80, 100, 1000, 1500, 3000, 3500, 4500, 6000, 10000, 15000, 20000):
        j = np.argmin(abs(S - s))
        rows.append([f"size ({name} pool)", round(float(S[j]), 1), "", round(float(size_sav[name][j]), 2), "",
                     "yes" if size_sav[name][j] > 0 else "no"])

# ------------------------------------------------------------------ (c) PV selling price
P = np.linspace(10.0, 50.0, 161)                     # US$/MWh


def irr(price, capex):
    cash = price * pv.energy - pv.FOM * pv.PV_MWP * 1000
    f = lambda r: (cash * (1 + r) ** -np.arange(1, pv.T + 1)).sum() - capex * pv.PV_MWP * 1000
    try:
        return 100 * brentq(f, -0.15, 0.6)
    except ValueError:
        return np.nan


CAPEX = {400: (INK, "-"), 500: (INK2, (0, (4, 2))), 600: (MUTED, (0, (1.5, 1.5)))}
irrs = {c: np.array([irr(p, c) for p in P]) for c in CAPEX}
fair_lo = pv.NREP + pv.FREED_MW * 1000 * 100 / pv.PV_MWH
fair_hi = pv.NREP + pv.FREED_MW * 1000 * 150 / pv.PV_MWH
p_min = brentq(lambda p: irr(p, 400) - 8.0, 15, 45)
P_BEST = 30.0
for c in CAPEX:
    for p in (13.6, 20.0, 25.0, round(pv.fair, 1), 30.0, 35.0, 40.0, 48.0):
        cash = p * pv.energy - pv.FOM * pv.PV_MWP * 1000
        cum = np.cumsum(cash) - c * pv.PV_MWP * 1000
        pb = int(np.argmax(cum >= 0)) + 1 if (cum >= 0).any() else ""
        rows.append([f"price (capex {c})", round(p / 1000, 4), pb, round(irr(p, c), 1), "", ""])
with open(pdp.RES / "envelope.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["curve", "x (displacement %, size MW, price US$/kWh)", "payback_simple_yr",
                "value (saving US$/MWh, or IRR %)", "summer_evenings_freed_pct", "works"])
    w.writerows(rows)

# ------------------------------------------------------------------ figure
plt.rcParams.update({"pdf.fonttype": 42, "ps.fonttype": 42})   # TrueType fonts in PDFs
plt.rcParams.update({"font.family": "serif", "font.serif": ["DejaVu Serif"], "font.size": 7.5,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": MUTED,
                     "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2})
fig = plt.figure(figsize=(7.16, 3.3))
gs = fig.add_gridspec(2, 3, height_ratios=[2.1, 1], hspace=.45, wspace=.42)
a1, a2 = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[1, 0])
b, c = fig.add_subplot(gs[:, 1]), fig.add_subplot(gs[:, 2])

for ax in (a1, a2):
    ax.axvspan(x_lo, x_hi, color=BAND, alpha=.12, lw=0)
    ax.axvline(90, color=INK, lw=.7, ls=(0, (3, 2)))
    ax.set_xlim(40, 100.5); ax.grid(axis="y", color=GRIDC, lw=.5); ax.set_axisbelow(True)
a1.plot(xs, [v / 1000 for v in sav], color=GREEN, lw=1.6, marker="o", ms=2.2)
a1.axhline(0, color=INK2, lw=.6)
a1.set_ylabel("Saving (US$/kWh)"); a1.yaxis.set_major_formatter(plt.FormatStrFormatter("%.3f")); a1.tick_params(labelbottom=False)
a1.set_title("(a) Displacement: works 85–99.5%,\nbest 90%", loc="left", fontsize=7.5)
a1.text(90.8, max(sav) * .95 / 1000, "90%", fontsize=6.4, color=INK, va="top")
a2.plot(xs, eve, color=GREEN, lw=1.6, marker="o", ms=2.2)
a2.axhline(90, color=INK2, lw=.6, ls=(0, (1.5, 1.5)))
a2.set_ylim(0, 105); a2.set_yticks([0, 50, 100]); a2.set_ylabel("Evenings\nfreed (%)")
a2.set_xlabel("Displacement target (%)", labelpad=1)

b.axvspan(s_min, s_end["7.1 GW"] or S[-1], color=BAND, alpha=.12, lw=0)
for name, (pool, ls) in POOLS.items():
    b.plot(S, size_sav[name] / 1000, color=GREEN, lw=1.6 if name == "unlimited" else 1.3, ls=ls, label=f"pool {name}")
b.axhline(0, color=INK2, lw=.6)
b.axvline(s_best, color=INK, lw=.7, ls=(0, (3, 2)))
b.set_xscale("log"); b.set_xlim(.1, 20000); b.set_ylim(-.006, .0055); b.yaxis.set_major_formatter(plt.FormatStrFormatter("%.3f"))
b.set_xticks([.1, 1, 10, 100, 1000, 10000]); b.set_xticklabels(["0.1", "1", "10", "100", "1k", "10k"])
b.set_xlabel("Data-center size (MW)", labelpad=1); b.set_ylabel("Saving vs the cheapest alternative (US$/kWh)")
b.set_title(f"(b) Size at 90%: works from ≈{s_min:.0f} MW,\nbest from ≈{s_best:.0f} MW", loc="left", fontsize=7.5)
b.text(s_best * 1.15, -.0022, f"within 10% of\nthe full saving\nfrom ≈{s_best:.0f} MW", fontsize=6, color=INK)
b.axvline(s_pool["7.1 GW"], color=INK2, lw=.6, ls=(0, (1.5, 1.5)))
b.text(s_pool["7.1 GW"] * .88, -.0041, f"7.1-GW\npool full\nat {s_pool['7.1 GW'] / 1000:.1f} GW", fontsize=5.6, color=INK2, ha="right", va="top")
b.text(.13, .0029, "overhead\ndominates\nbelow ≈8 MW", fontsize=6, color=INK2, va="top")
b.legend(fontsize=5.8, frameon=False, loc="upper left", handlelength=2.4)

pk = P / 1000
c.axvspan(p_min / 1000, fair_hi / 1000, color=BAND, alpha=.14, lw=0)
for cap, (col, ls) in CAPEX.items():
    c.plot(pk, irrs[cap], color=col, ls=ls, lw=1.3, label=f"US${cap}/kW")
c.axhline(8, color=INK2, lw=.6, ls=(0, (1.5, 1.5)))
c.text(.0102, 8.4, "8% discount rate", fontsize=6, color=INK2)
for x, lab in ((pv.NREP, "NREP\n0.0136"), (pv.TARIFF, "DC tariff\n0.048")):
    c.axvline(x / 1000, color=INK2, lw=.7, ls=(0, (3, 2)))
    c.text(x / 1000 + .0004, 17.2, lab, fontsize=6, color=INK2, va="top")
jb = np.argmin(abs(P - P_BEST))
c.scatter([P_BEST / 1000], [irrs[400][jb]], s=16, color=GREEN, zorder=5, edgecolor="white", lw=.6)
c.annotate(f"best ≈ 0.030 $/kWh\nIRR {irrs[400][jb]:.1f}%, payback 10 yr;\nSPPC pays ≤ what it saves",
           (P_BEST / 1000, irrs[400][jb]), (.0305, 1.2), fontsize=6, color=INK,
           arrowprops=dict(arrowstyle="-", color=INK2, lw=.6))
c.set_xlim(.010, .050); c.set_ylim(0, 18)
c.legend(fontsize=5.8, frameon=False, loc="upper left", bbox_to_anchor=(.1, .84), handlelength=2.2, title="PV capex",
         title_fontsize=5.8, alignment="left")
c.set_xticks([.01, .02, .03, .04, .05])
c.set_xlabel("PV selling price (US$/kWh)", labelpad=1); c.set_ylabel("Developer's project IRR (%)")
c.set_title(f"(c) PV price: suitable {p_min / 1000:.3f}–{fair_hi / 1000:.3f}\n$/kWh, best ≈ 0.030", loc="left", fontsize=7.5)
for ax in (b, c):
    ax.grid(axis="y", color=GRIDC, lw=.5); ax.set_axisbelow(True)
for ext in ("pdf", "png"):
    fig.savefig(pdp.ROOT / "figures" / f"fig_envelope.{ext}", dpi=300, bbox_inches="tight")

print(f"displacement works {x_lo:.1f}-{x_hi:.1f}%")
print(f"size: works from {s_min:.1f} MW; within 10% of the plateau ({plateau:.2f}) from {s_best:.0f} MW; "
      f"pool binds at {', '.join(f'{n}: {v / 1000:.1f} GW' for n, v in s_pool.items() if v)}; "
      f"EEF stops being cheapest at {', '.join(f'{n}: {v / 1000:.1f} GW' for n, v in s_end.items() if v)}")
print(f"price: IRR = 8% at {p_min:.1f} (capex 400); fair {pv.fair:.1f} ({fair_lo:.1f}-{fair_hi:.1f}); "
      f"best {P_BEST:.0f}: IRR {irrs[400][jb]:.1f}% (400), {irrs[500][jb]:.1f}% (500), {irrs[600][jb]:.1f}% (600)")
