"""PV selling price for EEF: what recovers the developer's cost, what is fair to SPPC, and the payback.

Per 100 MW of data center at 90% displacement (Riyadh, PV = annual use, fixed tilt, CF 20.96%):
  PV plant 477 MWp, 876 GWh/yr sold to SPPC; flexibility payments US$50/MWh x 434.3 GWh shifted = US$21.7 M/yr;
  contract overhead US$0.25 M/yr; reinforcement avoided against GRID/AM: 99.3 MW x US$125/kW-yr = US$12.4 M/yr.

Three prices bound the window (US$/MWh of PV sold):
  floor     the developer's PV LCOE (capex x discount rate below), the price that recovers the PV investment
  fair      the NREP benchmark (US$13.6) + the reinforcement EEF saves the grid, per MWh of PV: SPPC pays what it saves
  neutral   LCOE + flexibility + overhead per MWh of PV: the price at which EEF costs the data center nothing over GRID
  ceiling   the data center's own tariff, US$48 (above it, other consumers would subsidize the data center)
Payback: years until cumulative cash (revenue - O&M [- flexibility - overhead]) repays the PV capex, simple and at 8%.

Assumptions (stated, not sourced to a Saudi project): PV capex US$400/550/700 per kWp (IRENA 2024 global average
US$691/kW); fixed O&M US$10/kW-yr; degradation 0.5%/yr; life = PPA term = 25 years.
Writes results/pv_price.csv.   Run:  python3 tpec2027/model/pv_price.py
"""
import csv

import numpy as np

import eef_model as em

T = 25                                   # years: PPA term (NREP PPAs are 25 years) and PV life used in the model
PV_MWP, PV_MWH = 477.06, 876_000.0       # per 100 MW of data center
SHIFTED_MWH, PI_FLEX, F_OVH = 434_260.0, 50.0, 0.25e6
FREED_MW, R_KW = 99.3, 125.0             # summer-evening load freed by EEF at 90% (vs GRID/AM); reinforcement US$/kW-yr
NREP, TARIFF = em.P_PPA, em.P_BUY        # US$13.6 and US$48 per MWh
FOM, DEG = 10.0, 0.005                   # US$/kW-yr; per year
CAPEX = {"low 400": 400.0, "mid 550": 550.0, "high 700": 700.0}
RATES = (0.06, 0.08, 0.10)

energy = PV_MWH * (1 - DEG) ** np.arange(T)          # MWh in years 1..T
flex_per_mwh = (PI_FLEX * SHIFTED_MWH + F_OVH) / PV_MWH
reinf_per_mwh = FREED_MW * 1000 * R_KW / PV_MWH
fair = NREP + reinf_per_mwh


def lcoe(capex, r):
    disc = (1 + r) ** -np.arange(1, T + 1)
    cost = capex * PV_MWP * 1000 + (FOM * PV_MWP * 1000 * disc).sum()
    return cost / (energy * disc).sum()


def payback(capex, price, r, with_flex=False):
    cash = price * energy - FOM * PV_MWP * 1000 - ((PI_FLEX * SHIFTED_MWH + F_OVH) if with_flex else 0.0)
    out = []
    for rate in (0.0, r):                              # simple, then discounted at the project rate
        cum = np.cumsum(cash * (1 + rate) ** -np.arange(1, T + 1)) - capex * PV_MWP * 1000
        out.append(int(np.argmax(cum >= 0)) + 1 if (cum >= 0).any() else "not within 25")
    return out


rows = []
for name, capex in CAPEX.items():
    for r in RATES:
        lc = lcoe(capex, r)
        neutral = lc + flex_per_mwh
        pb_fair = payback(capex, fair, r)
        pb_neutral = payback(capex, neutral, r, with_flex=True)
        rows.append([name, int(100 * r), round(lc, 1), round(fair, 1), round(neutral, 1), round(TARIFF, 1),
                     "yes" if lc <= fair else "no", pb_fair[0], pb_fair[1]])
with open(em.ROOT / "results" / "pv_price.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["capex_USD_per_kWp", "discount_pct", "lcoe_floor", "fair_price_NREP_plus_reinforcement",
                "dc_neutral_price", "ceiling_tariff", "fair_price_recovers_cost", "payback_at_fair_simple_yr",
                "payback_at_fair_discounted_yr"])
    w.writerows(rows)

print(f"flexibility + overhead per MWh of PV: {flex_per_mwh:.1f}; reinforcement avoided per MWh of PV: {reinf_per_mwh:.1f}")
print(f"fair price = {NREP:.1f} + {reinf_per_mwh:.1f} = {fair:.1f} US$/MWh ({fair * 3.75 / 10:.1f} halalas/kWh); ceiling {TARIFF:.1f}")
print("capex | rate | LCOE floor | DC-neutral price | fair recovers? | payback at fair: simple / at the discount rate")
for r in rows:
    print(f"{r[0]:8s} | {r[1]:2d}% | {r[2]:5.1f} | {r[4]:5.1f} | {r[6]:3s} | {r[7]} / {r[8]}")
# DC's extra cost over GRID at the fair price, PV at the benchmark cost, and the battery route
extra = (PI_FLEX * SHIFTED_MWH + F_OVH - (fair - NREP) * PV_MWH) / 1e6
print(f"DC extra cost over GRID at the fair price (PV cost = benchmark): {extra:.1f} M$/yr = {extra * 1e6 / 876e3:.1f} US$/MWh of DC load"
      f" (battery route: 38.7 M$/yr)")
print("each US$1/MWh of price: %.2f M$/yr per 100 MW" % (PV_MWH / 1e6))
