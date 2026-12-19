"""When is EEF the cheapest? Value assumptions behind the 90% result, for both case studies.

Paper 2 compares four configurations on the cost above the grid tariff (eq. 2):
    c_j = C^M_j / E  +  R (1 - rho_j) / 8.76  +  kappa * EF * (1 - X_j)  +  F_j / (8760 S)
  C^M_j   matching cost: 0 (GRID, AM), battery annuity (RE+BESS), pi * shifted energy (EEF)
  R       grid reinforcement on the summer-evening load not freed (US$/kW-yr), rho_j = share freed
  kappa   carbon price on hourly-unmatched energy (US$/t), EF = 0.568 t/MWh (average factor)
  F       EEF contract overhead (US$/yr), S = data-center size (MW)
Every term is linear in pi, R and kappa, so the boundaries "EEF = annual matching" and "EEF = battery" are straight
lines in the (R, pi) plane for each kappa. This script writes:
  results/cost_buildup.csv        cost components of each configuration at 90% (100 MW), both sites
  results/value_thresholds.csv    break-even flexibility price vs R, for kappa = 0, 25, 50, 75 and battery low/mid/high
  results/value_summary.csv       the single thresholds quoted in the proposal
  results/size_limits_sensitivity.csv  smallest size vs the contract fee F; largest size vs the usable share of the pool
Run from tpec2027/model:  python3 value_sensitivity.py
"""
import csv
from pathlib import Path

import numpy as np

import plot_displacement as pdp

RES = Path(__file__).resolve().parents[1] / "results"
X, S = 0.90, 100.0
E = 8760.0                      # MWh/yr per MW of data center
F = pdp.F_CONTRACT * 1e6        # US$/yr per contract
EF = pdp.EF


def parts(site, R=pdp.R_KW, kappa=50.0, pi=50.0, case="mid"):
    ph, amx = pdp.load_phys(site), pdp.AM_SITE[site]
    e, b = pdp.best(X, R, ph)
    sh = e["shifted"] * 1e3 / 100.0 / E          # MWh shifted per MWh of load (GWh per 100 MW -> per MWh)
    bat = pdp.em.bess_annual_cost(b["E"], case) / (100.0 * E)   # US$/MWh of load
    return dict(
        GRID=dict(matching=0.0, fee=0.0, reinforcement=R / 8.76, carbon=kappa * EF),
        AM=dict(matching=0.0, fee=0.0, reinforcement=R / 8.76, carbon=kappa * EF * (1 - amx)),
        BATTERY=dict(matching=bat, fee=0.0, reinforcement=R / 8.76 * (1 - b["cov_b"]), carbon=kappa * EF * (1 - X)),
        EEF=dict(matching=pi * sh, fee=F / (8760 * S), reinforcement=R / 8.76 * (1 - e["cov_e"]), carbon=kappa * EF * (1 - X)),
    ), dict(sh=sh, rho_e=e["cov_e"], rho_b=b["cov_b"], amx=amx, E_b=b["E"], pf=e["pf"])


def pi_vs_am(site, R, kappa):
    """Flexibility price (US$/MWh shifted) at which EEF costs the same as annual matching."""
    p, k = parts(site, R, kappa, 0.0)
    am = sum(p["AM"].values())
    eef0 = sum(p["EEF"].values())                 # EEF without the flexibility payment
    return (am - eef0) / k["sh"]


def pi_vs_battery(site, R, case):
    p, k = parts(site, R, 0.0, 0.0, case)
    return (sum(p["BATTERY"].values()) - sum(p["EEF"].values())) / k["sh"]


if __name__ == "__main__":
    rows = []
    for site in ("riyadh", "neom"):
        p, k = parts(site)
        for cfg, d in p.items():
            rows.append([site, cfg, *[round(d[c], 2) for c in ("matching", "fee", "reinforcement", "carbon")],
                         round(sum(d.values()), 2), round(sum(d.values()) * E * S / 1e6, 2)])
    with open(RES / "cost_buildup.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["site", "config", "matching_USD_per_MWh", "contract_fee_USD_per_MWh", "reinforcement_USD_per_MWh",
                    "carbon_USD_per_MWh", "total_USD_per_MWh", "total_MUSD_per_yr_100MW"])
        w.writerows(rows)

    Rg = np.arange(0, 201, 5)
    th = []
    for site in ("riyadh", "neom"):
        for R in Rg:
            th.append([site, R, *[round(pi_vs_am(site, R, kp), 2) for kp in (0, 25, 50, 75)],
                       *[round(pi_vs_battery(site, R, c), 2) for c in ("low", "mid", "high")]])
    with open(RES / "value_thresholds.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["site", "R_USD_per_kW_yr", "pi_eq_AM_kappa0", "pi_eq_AM_kappa25", "pi_eq_AM_kappa50", "pi_eq_AM_kappa75",
                    "pi_eq_battery_low", "pi_eq_battery_mid", "pi_eq_battery_high"])
        w.writerows(th)

    summ = []
    for site in ("riyadh", "neom"):
        p, k = parts(site)
        # thresholds at the base values (R 125, kappa 50, pi 50, battery mid)
        R_min = next(R for R in np.arange(0, 400, 0.5) if pi_vs_am(site, R, 50.0) >= 50.0)
        kap_min = next(kp for kp in np.arange(0, 400, 0.5) if pi_vs_am(site, 125.0, kp) >= 50.0)
        R_min_k0 = next(R for R in np.arange(0, 1000, 0.5) if pi_vs_am(site, R, 0.0) >= 50.0)
        per_matched = {"EEF": 50.0 + F / (8760 * S) / k["sh"],
                       "battery": sum(parts(site)[0]["BATTERY"].values()) - parts(site)[0]["BATTERY"]["reinforcement"]
                       - parts(site)[0]["BATTERY"]["carbon"]}
        per_matched["battery"] /= (X - k["amx"])
        per_matched["EEF_per_extra_matched"] = (p["EEF"]["matching"] + p["EEF"]["fee"]) / (X - k["amx"])
        summ += [
            [site, "EEF advantage over annual matching (US$/MWh)", round(sum(p["AM"].values()) - sum(p["EEF"].values()), 2)],
            [site, "EEF advantage over the battery, mid cost (US$/MWh)", round(sum(p["BATTERY"].values()) - sum(p["EEF"].values()), 2)],
            [site, "Max flexibility price to beat annual matching, base values (US$/MWh shifted)", round(pi_vs_am(site, 125.0, 50.0), 1)],
            [site, "Max flexibility price to beat the battery, low/mid/high (US$/MWh shifted)",
             "/".join(str(round(pi_vs_battery(site, 125.0, c), 1)) for c in ("low", "mid", "high"))],
            [site, "Min grid reinforcement to beat annual matching at pi 50, kappa 50 (US$/kW-yr)", R_min],
            [site, "Min carbon price to beat annual matching at pi 50, R 125 (US$/t)", kap_min],
            [site, "Min grid reinforcement to beat annual matching with no carbon value (US$/kW-yr)", R_min_k0],
            [site, "EEF cost per extra hour-matched MWh, 40% -> 90% (US$/MWh)", round(per_matched["EEF_per_extra_matched"], 1)],
            [site, "Battery cost per extra hour-matched MWh, 40% -> 90%, mid (US$/MWh)", round(per_matched["battery"], 1)],
        ]
    with open(RES / "value_summary.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["site", "quantity", "value"])
        w.writerows(summ)
    # size limits: smallest size (contract fee F) and largest size (usable share of the national flexible-load pool)
    lim = []
    for site in ("riyadh", "neom"):
        p, k = parts(site)
        margin = sum(p["AM"].values()) - (sum(p["EEF"].values()) - p["EEF"]["fee"])      # US$/MWh before the fee
        for Fm in (0.1, 0.25, 0.5, 1.0):
            lim.append([site, "min size (MW) for contract fee US$M/yr", Fm, round(Fm * 1e6 / (8760 * margin), 1)])
        for pool in (7100.0, 29900.0):
            for share in (0.25, 0.5, 1.0):
                lim.append([site, f"max size (GW) for usable share of the {pool / 1000:g}-GW pool", share,
                            round(share * pool / k["pf"] / 1000, 2)])
    with open(RES / "size_limits_sensitivity.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["site", "quantity", "parameter", "value"])
        w.writerows(lim)
    for r in lim:
        print(r)
    for r in rows:
        print(r)
    for r in summ:
        print(r)
