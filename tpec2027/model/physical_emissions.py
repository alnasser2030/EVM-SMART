"""Physical versus accounted emissions of the four configurations at 90%, for both case studies.

Paper 2 reports emissions by hourly ACCOUNTING: unmatched energy x the average factor 0.568 t/MWh. Physically, what
matters is the marginal generator each hour. Saudi Arabia's grid is almost all thermal today, so the marginal factor
changes little between noon and night; with 100-130 GW of variable renewables planned for 2030, midday PV will
increasingly exceed demand, and midday energy that would otherwise be curtailed has a marginal factor near zero.

This script uses the hourly dispatch of each configuration and a marginal factor
    MEF_t = r * m   in midday hours (the site's PV, sized to annual use, exceeds the data-center load)
    MEF_t = m       in all other hours,             m = 0.568 t/MWh
and computes the physical emissions caused by the data center and its contracts:
    GRID  sum MEF_t * L_t
    AM    sum MEF_t * (L_t - P_t)
    EEF   sum MEF_t * (L_t - P_t + u_t - d_t)       (u, d: net up/down shift of the contracted loads)
    BESS  sum MEF_t * (L_t - P_t + ch_t - dis_t)
r = 1: flat marginal factor (today's thermal grid); r = 0: all midday surplus would otherwise be curtailed.
The same 90% designs as Table IV of Paper 2 are used (Riyadh: PV = annual use for both; NEOM: PV x1.25 from 09:00).

For NEOM, EEF and the battery use a PV plant 25% larger than annual matching; the extra PV cuts emissions in any
configuration, so the effect of shifting alone is measured against annual matching with the same PV (AM_samePV).

Writes results/physical_emissions.csv and results/physical_emissions_summary.csv. Run from tpec2027/model:  python3 physical_emissions.py
"""
import csv
from pathlib import Path

import numpy as np

import eef_model as em

RES = Path(__file__).resolve().parents[1] / "results"
M = em.EF_GRID
X, D = 0.90, 8
DESIGNS = {"riyadh": (1.0, 6), "neom": (1.25, 9)}
RS = np.round(np.arange(0.0, 1.301, 0.05), 2)

rows, summary = [], []
for site, (k, w) in DESIGNS.items():
    em.WINDOW_START_HOUR = 6
    p1 = em.base_profiles(1.0, site)                       # annual matching: PV = annual use
    mid = p1["pv"] > p1["load"]                            # midday hours (same set for every configuration)
    em.WINDOW_START_HOUR = w
    pk = em.base_profiles(k, site)
    e = em.eef_min_capacity(pk, X, D)
    b = em.bess_min_energy(pk, X)
    L = p1["load"]
    flows = {"GRID": L, "AM": L - p1["pv"], "AM_samePV": L - pk["pv"], "EEF": L - pk["pv"] + e["u"] - e["d"],
             "BESS": L - pk["pv"] + b["ch"] - b["dis"]}
    acc = {"GRID": M * L.sum(), "AM": M * (L - p1["direct"]).sum(),
           "EEF": M * (1 - e["cfe"]) * L.sum(), "BESS": M * (L - pk["direct"] - b["dis"]).sum()}
    for r in RS:
        mef = np.where(mid, r * M, M)
        rows.append([site, r, *[round(float((mef * flows[c]).sum()) / 1e3, 1) for c in ("GRID", "AM", "AM_samePV", "BESS", "EEF")]])
    # shifting effect alone: EEF against annual matching with the SAME PV plant
    cross = next((r for r in np.arange(1.3, -0.001, -0.005)
                  if (np.where(mid, r * M, M) * flows["EEF"]).sum() < (np.where(mid, r * M, M) * flows["AM_samePV"]).sum()), None)
    summary.append([site, *[round(acc[c] / 1e3, 1) for c in ("GRID", "AM", "BESS", "EEF")], round(float(cross), 3),
                    round(float(e["u"].sum() / 1e3), 1), round(float(e["d"].sum() / 1e3), 1), int(mid.sum())])
    print(site, "accounted kt:", {c: round(v / 1e3, 1) for c, v in acc.items()}, "| EEF below AM for r <", round(float(cross), 3),
          "| shifted up/down GWh:", round(float(e["u"].sum() / 1e3), 1), round(float(e["d"].sum() / 1e3), 1), "| midday h:", int(mid.sum()))
    for rr in (1.0, 0.5, 0.0):
        r_ = [q for q in rows if q[0] == site and abs(q[1] - rr) < 1e-9][0]
        print(f"   r={rr}: physical kt GRID {r_[2]}  AM {r_[3]}  AM same PV {r_[4]}  BESS {r_[5]}  EEF {r_[6]}")

with open(RES / "physical_emissions.csv", "w", newline="") as fh:
    wr = csv.writer(fh)
    wr.writerow(["site", "r_midday_over_other", "GRID_kt_per_100MW", "AM_kt_per_100MW", "AM_samePV_kt_per_100MW",
                 "BESS_kt_per_100MW", "EEF_kt_per_100MW"])
    wr.writerows(rows)
with open(RES / "physical_emissions_summary.csv", "w", newline="") as fh:
    wr = csv.writer(fh)
    wr.writerow(["site", "accounted_GRID_kt", "accounted_AM_kt", "accounted_BESS_kt", "accounted_EEF_kt",
                 "r_below_which_shifting_cuts_emissions", "eef_up_GWh", "eef_down_GWh", "midday_hours"])
    wr.writerows(summary)
