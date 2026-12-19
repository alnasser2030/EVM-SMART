"""Does EEF need a PV forecast? A simple rule versus the perfect-foresight LP, with the same contract, ten weather years.

The planning LPs see the whole year in advance. In operation, the data-center load is flat and known, so the only
uncertainty is PV. This script runs a rule that uses NO PV forecast, only the clock (sunrise and sunset):
  * absorb: in each hour with PV surplus, the contracted loads absorb  u_t = min(P_F, surplus_t, room_t / eta),
    where the stored energy is capped by the data-center load still to come in the dark hours of the same window
    (so the window always closes energy-neutral) and by D * P_F;
  * step back: in each hour with a deficit, they step back  d_t = min(P_F, deficit_t, stored energy).
Dark hours are the hours with no PV in any of the ten years (astronomical night), not a forecast.
The contract P_F is the 2020 design of each case study (Riyadh 2.03 MW per MW, NEOM 1.57 with PV x1.25 from 09:00),
kept fixed for 2014-2023, as in run_years.py. The LP with the same contract and perfect foresight is the benchmark.

Rule B adds the simplest forecast (persistence: yesterday's PV at the same hour) to estimate the daylight deficit still
to come; when PV turns out higher than forecast, part of the absorbed energy cannot be returned within the window, and
that share is reported (it is extra consumption by the contracted loads, not credited).

Writes results/rule_dispatch.csv. Run from tpec2027/model:  python3 check_rule_dispatch.py
"""
import csv
from pathlib import Path

import numpy as np

import eef_model as em

ROOT = Path(__file__).resolve().parents[1]
YEARS = list(range(2014, 2024))
X, D, ETA = 0.90, 8, 0.95
DAYS = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
month = np.repeat(np.arange(1, 13), [24 * d for d in DAYS])
hour = np.arange(em.T) % 24
EVE = (month >= 6) & (month <= 9) & ((hour >= 18) | (hour <= 1))


def prof(pv):
    L = np.full(em.T, em.L_MW)
    return dict(pv=pv, load=L, direct=np.minimum(L, pv), surplus=np.maximum(pv - L, 0), deficit=np.maximum(L - pv, 0))


def rule(p, P_F, dark, pv_fc=None):
    """pv_fc: None = no forecast (rule A); otherwise a PV forecast used only to estimate the daylight deficit still to
    come in the window (rule B, persistence: yesterday's PV)."""
    start, end = em._window_starts()
    u, d = np.zeros(em.T), np.zeros(em.T)
    S, left = 0.0, 0.0
    # dark-hour load still to come in the window, from each hour on (exclusive)
    rest = np.zeros(em.T)
    acc = 0.0
    need = p["load"] if pv_fc is None else np.maximum(p["load"] - pv_fc, 0.0)
    for t in range(em.T - 1, -1, -1):
        rest[t] = acc
        if pv_fc is None:
            acc = 0.0 if start[t] else acc + (p["load"][t] if dark[t] else 0.0)
        else:
            acc = 0.0 if start[t] else acc + need[t]
    for t in range(em.T):
        if start[t]:
            left += S
            S = 0.0
        if p["surplus"][t] > 0:
            cap = min(D * P_F, rest[t])
            u[t] = max(0.0, min(P_F, p["surplus"][t], (cap - S) / ETA))
            S += ETA * u[t]
        elif p["deficit"][t] > 0:
            d[t] = min(P_F, p["deficit"][t], S)
            S -= d[t]
    left += S
    return u, d, left


def cover(p, d):
    return float((p["direct"] + d)[EVE].sum() / p["load"][EVE].sum())


rows = []
for site, k, wh in (("riyadh", 1.0, 6), ("neom", 1.25, 9)):
    years = np.loadtxt(ROOT / f"data/pv_{site}_2014_2023_local_per_kWp.csv", delimiter=",", skiprows=1)
    dark = (years.max(axis=1) <= 0.0)
    ref = np.loadtxt(ROOT / em.SITES[site])
    cap = k * em.L_MW * em.T / ref.sum()
    em.WINDOW_START_HOUR = wh
    P_F = em.eef_min_capacity(prof(cap * ref), X, D)["P_F"]
    for j, y in enumerate(YEARS):
        p = prof(cap * years[:, j])
        lp = em.eef_max_cfe(p, P_F, D)
        u, d, left = rule(p, P_F, dark)
        cfe_rule = float((p["direct"].sum() + d.sum()) / p["load"].sum())
        fc = cap * np.roll(years[:, j], 24)                       # persistence: yesterday's PV, same hour
        uB, dB, leftB = rule(p, P_F, dark, fc)
        cfe_B = float((p["direct"].sum() + dB.sum()) / p["load"].sum())
        rows.append([site, y, round(P_F / em.L_MW, 3), round(100 * lp["cfe"], 2), round(100 * cfe_rule, 2),
                     round(100 * (lp["cfe"] - cfe_rule), 2), round(100 * cover(p, lp["d"]), 1), round(100 * cover(p, d), 1),
                     round(left, 3), round(100 * cfe_B, 2), round(100 * cover(p, dB), 1),
                     round(100 * leftB / (ETA * uB.sum()), 2)])
        print(rows[-1])
em.WINDOW_START_HOUR = 6
with open(ROOT / "results" / "rule_dispatch.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["site", "year", "flex_MW_per_MW", "cfe_lp_perfect_foresight_pct", "cfe_rule_no_forecast_pct", "gap_points",
                "summer_evening_freed_lp_pct", "summer_evening_freed_rule_pct", "energy_left_at_window_end_MWh",
                "cfe_rule_persistence_pct", "summer_evening_freed_persistence_pct", "persistence_unreturned_share_pct"])
    w.writerows(rows)
