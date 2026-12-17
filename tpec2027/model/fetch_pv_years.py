"""Fetch ten weather years (2014-2023) of hourly PV from PVGIS 5.3 (PVGIS-SARAH3) for Riyadh and NEOM.

Same settings as the 2020 files used in the paper: fixed tilt (Riyadh 24 deg, azimuth 3 deg; NEOM 27 deg, azimuth 0 deg),
crystalline Si, 14% system loss, 1 kWp. The series is shifted from UTC to local time (UTC+3) and Feb 29 is removed,
as for the 2020 files. 2014-2023 are the latest ten years that PVGIS-SARAH3 provides.

Output: data/pv_<site>_2014_2023_local_per_kWp.csv (8760 rows, one column per year, kW per kWp).
Check: the 2020 column matches data/pv_<site>_2020_local_per_kWp.csv (max difference 0.002 kW/kWp).
"""
import json
import urllib.request
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SITES = {"riyadh": (24.71, 46.68, 24, 3), "neom": (27.40, 35.60, 27, 0)}
YEARS = range(2014, 2024)
URL = ("https://re.jrc.ec.europa.eu/api/v5_3/seriescalc?lat={lat}&lon={lon}&raddatabase=PVGIS-SARAH3"
       "&startyear=2014&endyear=2023&pvcalculation=1&peakpower=1&loss=14&angle={tilt}&aspect={az}&outputformat=json")


def fetch(site):
    lat, lon, tilt, az = SITES[site]
    with urllib.request.urlopen(URL.format(lat=lat, lon=lon, tilt=tilt, az=az), timeout=180) as r:
        hourly = json.load(r)["outputs"]["hourly"]
    stamps = [h["time"] for h in hourly]
    p = np.roll(np.array([h["P"] for h in hourly]) / 1000.0, 3)      # W -> kW per kWp; UTC -> UTC+3
    cols = []
    for y in YEARS:
        idx = [i for i, s in enumerate(stamps) if s.startswith(str(y)) and s[4:8] != "0229"]
        cols.append(p[idx])
    return np.column_stack(cols)


if __name__ == "__main__":
    for site in SITES:
        data = fetch(site)
        ref = np.loadtxt(ROOT / f"data/pv_{site}_2020_local_per_kWp.csv")
        print(site, "2020 check, max |diff| =", round(float(np.abs(data[:, 2020 - 2014] - ref).max()), 4))
        out = ROOT / f"data/pv_{site}_2014_2023_local_per_kWp.csv"
        np.savetxt(out, data, fmt="%.4f", delimiter=",", header=",".join(str(y) for y in YEARS), comments="")
        print("wrote", out.name)
