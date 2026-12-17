"""Ten weather years (2014-2023): does the 90% result hold beyond the 2020 weather year?

(A) results/weather_years.csv: the 2020 design (Riyadh: 477 MWp, window 06:00; NEOM: PV x1.25, window 09:00) built
    once and run on each weather year: annual matching, EEF ceiling, matching with the 2020 flexibility contract,
    flexibility and battery needed for 90%, break-even price.
(B) results/weather_years_sizing.csv: Riyadh with PV sized on the ten-year mean (x1.00 and x1.05).
Run fetch_pv_years.py first. D = 8 h and eta = 0.95 throughout, as in the paper.
"""
import csv
from pathlib import Path

import numpy as np

import eef_model as em

ROOT = Path(__file__).resolve().parents[1]
YEARS = list(range(2014, 2024))
X = 0.9


def prof(pv):
    L = np.full(em.T, em.L_MW)
    return dict(pv=pv, load=L, direct=np.minimum(L, pv), surplus=np.maximum(pv - L, 0), deficit=np.maximum(L - pv, 0))


def evaluate(pv_kwp, cap, contract):
    p = prof(cap * pv_kwp)
    ceil = em.eef_max_cfe(p, 1000.0, 8)["cfe"]
    fixed = em.eef_max_cfe(p, contract, 8)["cfe"]
    e = em.eef_min_capacity(p, X, 8) if ceil > X + 1e-4 else None
    b = em.bess_min_energy(p, X)
    be = em.bess_annual_cost(b["E"], "mid") / e["d"].sum() / 1000 if (e and b) else float("nan")
    return dict(pv_over_load_pct=100 * p["pv"].sum() / p["load"].sum(), eef_ceiling_pct=100 * ceil,
                eef_with_contract_pct=100 * fixed, flex_for_90_MW=e["P_F"] if e else float("nan"),
                bess_for_90_MWh=b["E"] if b else float("nan"), breakeven_usd_per_kWh=be)


def main():
    rows_a, rows_b = [], []
    for site, k, wh in (("riyadh", 1.0, 6), ("neom", 1.25, 9)):
        years = np.loadtxt(ROOT / f"data/pv_{site}_2014_2023_local_per_kWp.csv", delimiter=",", skiprows=1)
        ref = np.loadtxt(ROOT / em.SITES[site])
        cap_am = em.L_MW * em.T / ref.sum()                       # annual-matching plant sized on 2020
        em.WINDOW_START_HOUR = wh
        contract = em.eef_min_capacity(prof(k * cap_am * ref), X, 8)["P_F"]
        for j, y in enumerate(YEARS):
            pv = years[:, j]
            am = np.minimum(em.L_MW, cap_am * pv).sum() / (em.L_MW * em.T)
            r = evaluate(pv, k * cap_am, contract)
            rows_a.append(dict(site=site, year=y, cf_pct=100 * pv.sum() / em.T, am_pct=100 * am,
                               contract_MW=contract, **r))
        if site == "riyadh":
            mean_kwp = years.sum(axis=0).mean()
            for margin in (1.0, 1.05):
                cap = margin * em.L_MW * em.T / mean_kwp
                for j, y in enumerate(YEARS):
                    rows_b.append(dict(site=site, sizing=f"ten-year mean x{margin:.2f}", pv_MWp=cap, year=y,
                                       **evaluate(years[:, j], cap, contract)))
    em.WINDOW_START_HOUR = 6
    for name, rows in (("weather_years.csv", rows_a), ("weather_years_sizing.csv", rows_b)):
        with open(ROOT / "results" / name, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows([{k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()} for r in rows])
        print("wrote", name)
    for r in rows_a + rows_b:
        print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items()})


if __name__ == "__main__":
    main()
