"""Check: how much of the summer evening does the SAME EEF contract free when it is dispatched evening-first?

The planning LP (eef_model.eef_min_capacity) finds the least contracted power P_F that reaches the target X. It fixes
only the yearly total of down-shift, so when the shifted energy cannot cover a whole night it is indifferent to WHICH
night hours stay on the grid. At NEOM (PV x1.25, energy-neutral days from 09:00) this leaves part of the summer evening
(June-September, 18:00-02:00) on the grid in the paper's solution. Here the contract P_F and the target are kept, and the
down-shift is re-dispatched to favour summer-evening hours. Same calendar and evening mask as run_displacement.py.
The planning LP has many optimal dispatches, so its own evening share depends on the solver's choice among them
(NEOM: 94.1% in results/displacement_curve_neom.csv, 94.7% in this run); the evening-first share does not.

Writes results/evening_first_check.csv.  Run from tpec2027/model:  python3 check_evening_first.py
"""
import csv
from pathlib import Path

import numpy as np
import scipy.sparse as sp
from scipy.optimize import linprog

import eef_model as em

OUT = Path(__file__).resolve().parents[1] / "results"
T = em.T
DAYS = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
month = np.repeat(np.arange(1, 13), [24 * d for d in DAYS])
hour = np.arange(T) % 24
EVE = (month >= 6) & (month <= 9) & ((hour >= 18) | (hour <= 1))
X, D, ETA = 0.90, 8, 0.95
DESIGNS = (("riyadh", 1.0, 6), ("neom", 1.25, 9))       # the 90% designs of the two case studies


def cover(p, d):
    return float((p["direct"] + d)[EVE].sum() / p["load"][EVE].sum())


def evening_first(prof, P_F):
    """Same constraints as the planning LP with P_F fixed and sum(d) >= target; maximise down-shift on summer evenings."""
    sur, defi = prof["surplus"], prof["deficit"]
    start, end = em._window_starts()
    nv, iu, idd, iS = 3 * T, 0, T, 2 * T
    rows, cols, vals = [], [], []
    for t in range(T):
        rows += [t, t, t]; cols += [iS + t, iu + t, idd + t]; vals += [1.0, -ETA, 1.0]
        if not start[t]:
            rows.append(t); cols.append(iS + t - 1); vals.append(-1.0)
    A_eq = sp.csr_matrix((vals, (rows, cols)), shape=(T, nv))
    bounds = [(0, min(s, P_F)) for s in sur] + [(0, min(x, P_F)) for x in defi] + [(0, D * P_F)] * T
    for t in np.where(end)[0]:
        bounds[iS + t] = (0, 0)
    need = X * prof["load"].sum() - prof["direct"].sum()
    A_ub = sp.csr_matrix(([-1.0] * T, ([0] * T, list(range(idd, idd + T)))), shape=(1, nv))
    c = np.zeros(nv)
    c[idd:idd + T][EVE] = -1.0
    c[iu:iu + T] = 1e-6
    res = linprog(c, A_ub=A_ub, b_ub=[-need], A_eq=A_eq, b_eq=np.zeros(T), bounds=bounds, method="highs")
    assert res.status == 0, res.message
    d = res.x[idd:idd + T]
    return d, float((prof["direct"].sum() + d.sum()) / prof["load"].sum())


rows = []
for site, k, w in DESIGNS:
    em.WINDOW_START_HOUR = w
    p = em.base_profiles(k, site)
    base = em.eef_min_capacity(p, X, D, ETA)
    d_ef, cfe_ef = evening_first(p, base["P_F"])
    rows.append([site, k, w, round(base["P_F"] / 100, 3), round(100 * base["cfe"], 2), round(100 * cover(p, base["d"]), 1),
                 round(100 * cfe_ef, 2), round(100 * cover(p, d_ef), 1)])
    print(f"{site}: P_F {base['P_F'] / 100:.2f} MW per MW | summer evening freed {rows[-1][5]}% as solved, "
          f"{rows[-1][7]}% evening-first | hourly matching {rows[-1][4]}% -> {rows[-1][6]}%")
with open(OUT / "evening_first_check.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["site", "pv_multiple", "window_start_h", "flex_MW_per_MW", "cfe_pct_as_solved",
                "summer_evening_freed_pct_as_solved", "cfe_pct_evening_first", "summer_evening_freed_pct_evening_first"])
    w.writerows(rows)
