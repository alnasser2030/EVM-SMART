"""NEOM as a second, separate case study: the per-target results and the matching-vs-flexibility curves.

Same model and assumptions as Riyadh (100 MW, D = 8 h, efficiency 0.95, 2020 weather). With PV equal to annual use
and the window from 06:00, NEOM's EEF ceiling is 89.5%, so targets above it use PV x1.25 with the window from 09:00
(as in run_base.py and Paper 2).

Writes to tpec2027/results/:
  targets_neom.csv        per target (50-90%): design, least flexible power, energy shifted, least battery,
                          battery annual cost (low/mid/high) and break-even price of flexibility
  cfe_vs_flex_neom.csv    maximum hourly matching vs contracted flexible power, for PV x1.0 (06:00) and x1.25 (09:00)
Run:  python3 tpec2027/model/run_neom_case.py
"""
import csv
from pathlib import Path

import numpy as np

import eef_model as em

OUT = Path(__file__).resolve().parents[1] / "results"
SITE, D = "neom", 8.0
DESIGNS = {"pv1.0_w06": (1.0, 6), "pv1.25_w09": (1.25, 9)}


def profile(design):
    k, w = DESIGNS[design]
    em.WINDOW_START_HOUR = w
    return em.base_profiles(k, SITE)


# ---------------------------------------------------------------- per target
rows = []
for X in (0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90):
    design = "pv1.0_w06" if X <= 0.85 else "pv1.25_w09"
    prof = profile(design)
    e = em.eef_min_capacity(prof, X, D)
    b = em.bess_min_energy(prof, X)
    shifted = e["d"].sum()
    cost = {c: em.bess_annual_cost(b["E"], c) for c in ("low", "mid", "high")}
    rows.append([X, design, round(prof["cap_mw"], 2), round(e["P_F"], 2), round(shifted, 1), round(b["E"], 2),
                 *[round(cost[c], 1) for c in ("low", "mid", "high")],
                 *[round(cost[c] / shifted, 2) for c in ("low", "mid", "high")]])
    print(f"{X:.2f} {design:11s} PF={e['P_F']:7.2f} MW  E={b['E']:8.1f} MWh  BE mid={cost['mid'] / shifted:6.2f} $/MWh")
with open(OUT / "targets_neom.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["target_cfe", "design", "pv_MWp", "eef8_P_MW", "eef8_shifted_MWh", "bess_E_MWh",
                "bess_cost_low_USDyr", "bess_cost_mid_USDyr", "bess_cost_high_USDyr",
                "breakeven_low_USD_per_MWh", "breakeven_mid_USD_per_MWh", "breakeven_high_USD_per_MWh"])
    w.writerows(rows)

# ---------------------------------------------------------------- matching vs contracted flexible power
curve = []
for design in DESIGNS:
    prof = profile(design)
    for r in np.round(np.arange(0.0, 4.01, 0.2), 2):
        res = em.eef_max_cfe(prof, float(r) * em.L_MW, D)
        curve.append([design, r, round(100 * res["cfe"], 3)])
    print(design, "max at 4 L:", curve[-1][2])
with open(OUT / "cfe_vs_flex_neom.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["design", "P_F_over_L", "cfe_pct"])
    w.writerows(curve)
em.WINDOW_START_HOUR = 6
