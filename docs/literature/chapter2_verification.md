# Chapter 2 Draft v1 — Claim Verification Report (2026-11-17)

Method: every factual or numeric claim in `chapter2_draft_v1.md` was searched in the full text of its cited source (37 sources available as text). Status: ✅ matches source · ✏️ corrected in draft · ⚠️ needs action.

## Corrected (✏️)
| Section | Claim (before) | Source says | Fix |
|---|---|---|---|
| 2.3, 2.4 | UPS fast frequency services "over seconds to minutes" [7] | FFR with "full activation within a second or so" | Now "full activation within about a second" |
| 2.3 | Water stress a criterion "in arid regions" [35] | US study; "many solar-rich regions remain hydrologically constrained" | Rephrased accordingly |
| 2.4 | Workload shifting + local generation saves "up to 40%" [2] | "up to 40% under the Fort Collins Utilities charging scheme" | Added "under one utility's coincident-peak tariff" |
| 2.5 | "42% … may not reflect real-world mitigation" [12] | "If this trend continues, 42% … will not result in real-world mitigation" | Wording aligned |
| 2.5 | Hourly matching "at a cost premium" [10], [11] | [11]: 90–95% CFE has only a small premium over 100% annual matching; 100% CFE with PV, wind and batteries has a high premium | Nuance added (strengthens EEF motivation) |
| 2.7 | Marginal generator "the same across hours and regions" [38] | "the marginal generator for the most part in the various regions … does not change" → ToU pricing would not promote emission reduction | Wording aligned |
| 2.7 | Desalination "a major Saudi load" (no source) | — | Softened to "essential to Saudi water supply" |
| 2.7 | Emissions fall "as solar penetration rises" [23] | [23] projects a deeper duck curve; the emissions link is our inference | Marked as our inference, to be tested |

## Needs action (⚠️)
| Section | Issue | Action |
|---|---|---|
| 2.2 | Global/US demand figures cited via [22] (Yang et al.) and US share/wait times via [8] (Li et al.) are **secondary citations** — both papers quote IEA/LBNL reports | Replace with primary sources: IEA *Energy and AI* (2025) and LBNL *2024 U.S. Data Center Energy Usage Report* (both free; need network access to iea.org / lbl.gov or user download) |
| 2.2 | ~~[1] Masanet cited from abstract only~~ | ✏️ Dropped; replaced by the LBNL report (now [1]), which documents the same 2010s efficiency plateau for the U.S. |

✏️ Update: [28] Morstyn verified against the Oxford open-access copy — ">5 years" ✅; "grid defection" corrected from "on-site fossil generation" to "local microgrids with dedicated generation".
| 2.2 | ~~PUE sentence has no source~~ | ✏️ Resolved with LBNL report [40] |

## Verified (✅) — key numbers
[22] 240–340 TWh (2022), 1–1.3%, 176→580 TWh · [8] +300%, 4.4%, 6.7–12% by 2028, 7–10-year waits · [29] 258 estimates, 46 publications, 676 sources, 31% peer-reviewed, Amsterdam/London · [26] 155,410 GPUs, 55.8 MW, 6.35% · [15] ~20% without storage, non-linear beyond ~80% · [13] up to 35% bias · [23] duck curve ×3, ramps ×3.5–5.5, 7.1–29.9 GW, SPPC/NGSA · [36] 50% by 2030, 31/24/22% · [22] 86.5%, 17%, ESS at the substation, daily task totals · plus all qualitative descriptions in Sections 2.4–2.6, 2.8–2.9.

## Update — LBNL report [40] added
✏️ U.S. figures now cite the primary LBNL report (176 TWh = 4.4% in 2023; ~325–580 TWh = 6.7–12.0% in 2028; 74–132 GW at 50% utilization; AI training servers 80% operational time; PUE highest in hot, humid climates) — all verified in the report text. Li et al. [8] kept only for the 7–10-year utility wait times, now worded as "as reported in [8]". Global 2022 figure still cites Yang [22] until the IEA report is obtained.
Note: the uploaded copy is stamped "EMBARGOED REPORT: DO NOT DISTRIBUTE" (pre-release). Cite the public release (same report number and DOI) and confirm the numbers against it.

## Update — IEA report [40] added
✏️ Global figures now cite the primary IEA *Energy and AI* (2025) report (executive summary, pp. 13–15): 415 TWh ≈ 1.5% of world electricity in 2024; ~12%/yr growth since 2017 (>4× total demand growth); ~945 TWh by 2030 (AI the main driver); ~1,200 TWh by 2035 in the Base Case, 700–1,700 TWh across cases; typical AI-focused DC = 100,000 households, largest under construction 20×; comparable to aluminium smelters. All verified verbatim. The secondary citation of Yang [22] for 2022 global figures was removed. **No secondary citations remain in Section 2.2.**

---
# Draft v2 additions — verification (2026-11-17)

| Ref (v2 markdown no.) | Claim | Source checked | Status |
|---|---|---|---|
| [26] Li 2026 | Mean-calibrated flexibility share overstates dependable relief by 17%, 25%, 47% (1 h, 4 h, 24 h) | Full text (abstract) | ✅ |
| [42] Mendicino 2019 | CPPA = contract between renewable producer and end user; increasingly used; price and contract length are design variables | Abstract | ✅ |
| [43] Schmidt 2019 | LCOS falls by one-third by 2030 and one-half by 2050; Li-ion most cost-efficient for nearly all stationary applications from 2030 | Abstract | ✅ |
| [44] Hirth 2013 | Wind value 110% → 50–80% of average price as penetration 0 → 30%; solar similarly low at ~15%; European markets | Full text (open copy) | ✅ |
| [45] Valentini 2022 | Reliable baseline is a precondition for fair evaluation; structured review of CBL methods | Abstract | ✅ |
| [48] Amran 2020 | Large KSA investment in renewables; solar the leading resource (Vision 2030 review) | Abstract | ✅ |
| [23] KAPSARC | WTP for DR declines as activation hours increase | Full text | ✅ |
| [27] Khanal | Event-shape limits diminish the value of curtailment | Full text (abstract) | ✅ |
| [41] Arno 2012 | Tier 1 (least) to Tier 4 (most reliable); each tier removes single points of failure, Tier 4 none; reliability modeled per tier | Full text | ✅ ("basic capacity" wording removed — not in source) |
| [47] Hawkes 2010 | Grid-average factors can misstate the effect of demand-side interventions; specific generators respond to demand changes | Full text | ✅ |
| [46] Siler-Evans 2012 | Marginal factors vary by region and time of day | Supporting Information (figures of MEFs by NERC region and hour) | ✅ (claim narrowed to what the SI shows) |
| [49] GHG Protocol Scope 2 Guidance (2015) | Dual reporting: location-based and market-based | Standard knowledge; official document not opened | ⚠️ confirm against document |
| [50] GHG Protocol blog (2025) | Consultation opened Oct 2025 proposing hourly matching and deliverability | Search summaries of official page and PwC | ⚠️ confirm page text |
| [51] EnergyTag GC Scheme Standard v2 (2023) | Hourly certificates recording time of production standardized | Search summaries (CRU, I-REC) | ⚠️ confirm document |
| [52] U.S. ITA (trade.gov) | National Data Center Strategy, June 2025, ~1.5 GW by 2030 | Search summaries (trade.gov, Greenberg Traurig) | ⚠️ confirm page text |
| [53] NEOM newsroom (Feb 2025) | 1.5 GW net-zero AI campus at Oxagon; initially powered by thermal plants | Search summaries of NEOM release and news coverage | ⚠️ confirm page text |

Review-methodology numbers (Section 2.2): 1,365 records retrieved / 1,217 unique from the Crossref queries logged in this session; ~85 screened in detail; ~45 full texts examined; 53 references cited.


## Added 2026-11-25: Section 2.9, smart-grid context (refs [54]–[63])

Method: the bibliographic metadata of every new reference (authors, title, venue, volume, issue, pages, year and DOI) was checked against Crossref. The claims were checked against the publisher or agency pages. The ten references are foundational standards and surveys added outside the screened corpus.

| Ref | Claim in Section 2.9 | Check |
|---|---|---|
| [54] NIST SP 1108r4 (2021) | Smart grid adds information, communication and control across seven domains: generation (incl. DER), transmission, distribution, customer, markets, operations, service provider | ✅ The NIST page and SP 1108r4 list the seven-domain conceptual model |
| [55] IEEE Std 2030-2011 | Interoperability of the power, communications and IT layers | ✅ The standard's scope (its SGIRM has three perspectives) |
| [56] Fang et al. 2012 | Demand-side management and renewable integration are central smart-grid functions | ✅ Survey scope (smart infrastructure, management and protection systems) |
| [57] Siano 2014 | Demand response is a core smart-grid application | ✅ Title and scope |
| [58] Pudjianto et al. 2007 | A VPP pools distributed resources into one controllable portfolio | ✅ Title and scope |
| [59] Burger et al. 2017 | Fundamental value comes from economies of scale and scope and from risk management; other value is transitory or opportunistic | ✅ CEEPR working paper and RePEc abstract; wording aligned (✏️) |
| [60] Drgoňa et al. 2020 | MPC is the established method for operating flexible building loads under uncertainty | ✅ Review scope |
| [61] Hatziargyriou et al. 2007; [62] Ton & Smith 2012 | Microgrid definition: interconnected loads and DERs within clearly defined electrical boundaries, a single controllable entity, grid-connected or islanded | ✅ DOE definition (Ton & Smith; DOE Grid Deployment Office fact sheet) |
| [63] IEEE Std 2030.7-2017 | Specifies the microgrid controller that manages these modes | ✅ Title and scope. The DOI was corrected to 10.1109/IEEESTD.2018.8340204 |

Also corrected: Section 2.2 said "more than half" of the references date from 2024–2026. The figure script's count gives 25 of the 53 screened studies, so it now reads "nearly half (25 of 53)".

## Added 2026-11-29: Draft v3, chapter restructured around the problem (refs [64]–[89])
The chapter is now ordered problem → three pillars → means → gap. New sections: 2.4 *Grid Impact of Large Loads* and 2.8 *Cost*. Section 2.6 *Reliability* is expanded to cover the system and flexibility resources. The old Sections 2.8 and 2.9 are merged into 2.11 *External Flexibility*, which adds control under uncertainty and market design. Table 2.3, a coverage matrix of the three pillars, is new, and Section 2.14 maps the gap to RQ1–RQ4.

How the new references were checked: every DOI was resolved in Crossref, and the title, authors, venue, volume and pages match the reference list. The build fetches the BibTeX of each DOI from Crossref and stops if one fails. Claims were checked against:
- the abstract (OpenAlex) for [64], [65], [66], [67], [68], [75] and [77];
- the title and abstract scope only, with claims kept general, for [76], [78]–[82];
- secondary summaries, because the full text was not accessible, for [72], [73] and [74];
- the institutional pages or their coverage for the reports [69]–[71].

| Ref | Claim in the chapter | Checked against | Status |
|---|---|---|---|
| [64] Chen et al. 2026 | Challenges on three timescales: planning/interconnection, operation/markets, dynamics/stability | Abstract | ✅ |
| [65] Ginzburg-Ganz et al. 2025 | High power density, rapid large transients, power quality; adequacy and transmission planning strained by mismatched timelines | Abstract | ✅ |
| [66] Ela et al. 2026 | Large single loads, fast and clustered, outgrow existing market rules | Abstract | ✅ |
| [67] Johnson et al. 2026 | 2030 power-sector CO2 up to +28%; demand-weighted prices +6–29% nationally, up to +57% regionally; sensitive to gas prices | Abstract | ✅ |
| [68] Mohammadi et al. 2026 | Storage at chip, rack, facility (UPS) and grid levels for grid integration; AI load profiles differ from traditional ones | Abstract | ✅ |
| [69] NERC 2025 | July 10, 2024: 230-kV fault, ~1,500 MW of data-center load at 60 points/25 substations moved to backup via customer protection; recommends modeling and monitoring | NERC announcement and press coverage (nerc.com not reachable from this environment) | ✅ (secondary); read the PDF before publication |
| [70] Norris et al. 2025 | 76 GW (~10% of peak) at 0.25% average annual curtailment; 98 GW at 0.5%; 126 GW at 1%; 22 largest balancing areas | Duke report page and coverage | ✅ |
| [71] Martin & Peskoe 2025 | Review of nearly 50 proceedings; special contracts can shift costs to other customers | Harvard ELI page | ✅ |
| [72] Apostoleris et al. 2018 | PPA prices below 3 US¢/kWh; drivers: hardware, labour, cost of capital, low taxes, thin margins; hardware the largest | Abstract summaries | ✅ (secondary) |
| [73] Ziegler et al. 2019 | ~US$20/kWh storage energy cost for competitive baseload; energy capacity cost matters more than power; relaxing from all hours sharply cuts storage | Press releases (MIT, pv magazine) | ✅ (secondary) |
| [74] Sepulveda et al. 2018 | Firm low-carbon resources cut zero-CO2 system cost by 10–62%; wind, solar and batteries alone escalate cost near zero emissions | Abstract via Princeton portal and MIT News | ✅ |
| [75] Schachter et al. 2016 | DSR releases network capacity; value versus asset-heavy investment under load-growth uncertainty | Abstract | ✅ |
| [77] Silva et al. 2022 | PRISMA review of 218 articles; response depends on awareness of the market and targeted signals | Abstract | ✅ |
| [83] Alshehri et al. 2025 (KAPSARC) | 2.8 TWh (0.85%) in 2024 → 10.2–42.2 TWh by 2030; cloud tariff 0.18 SAR/kWh | Same source as the TPEC paper (`kapsarcdc`) | ✅ |
| [84]–[86] | ERCOT queue >233 GW → ~474 GW, ~90% data centers; 22 GW met study requirements by April 2026; SB 6 | As in `docs/implementation/eef_saudi_framework.md` (Texas lesson); figures differ across sources | ✅ with caveat in text |
| [87], [88] | Record peak 77.1 GW (2025); installed capacity ~90 GW | MEES summary (paywalled), vision2030.ai (secondary) | ⚠️ confirm against SERA annual statistics before publication |
| [89] | Abu Dhabi aggregator licensing framework, Nov 2026 | WAM news (as in TPEC paper 1 `adaggregator`) | ✅ |
