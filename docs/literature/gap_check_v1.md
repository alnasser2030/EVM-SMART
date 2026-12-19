# Gap Check v1: EEF against 2026 developments

Date: 2026-12-06 · Status: findings from a discussion session; **no paper or chapter has been changed yet**.
Previous version: `gap_check_v0.md` (2026-11-15/16).

## 1. The gap as stated in the papers

- **Paper 1** (review, §V-D) states that no study (i) treats a constant-load AI data center as inflexible, (ii) pairs it with grid-injected PV sized to its annual consumption, and (iii) achieves hourly clean supply by contracting the flexibility of external loads already on the grid, evaluated jointly on reliability, cost and sustainability.
- **Paper 1, positioning model (Fig. 3):** the cell "Other loads on the grid × Buyer's hourly clean supply" is the only empty cell. The cell below it says "Limit: not linked to a buyer's supply".
- **Paper 1, synthesis and conclusion:** "the large flexibility of other grid loads is procured only for system services".
- **Paper 2, introduction:** "their flexibility is procured by system operators for system services, not by a consumer to secure its own clean supply."

## 2. Verdict

**The core of the gap holds, but one supporting claim is out of date.** In 2025–2026, industry and US state law began linking other customers' flexibility to a specific data center, **for capacity and grid room only**. No study or arrangement was found that uses external flexibility for **hourly clean supply**, pairs it with PV sold to the grid, evaluates it against storage, or applies it in a single-buyer market.

### What still holds

- No peer-reviewed study was found that uses the flexibility of external loads to give a specific inflexible data center hourly clean supply.
- No such study compares that option with storage, or applies it in a single-buyer market.
- 2026 arXiv papers on data-center flexibility all use the data center's **internal** flexibility. Examples:
  - arXiv 2604.05376 (defer or shift);
  - arXiv 2611.19073 (flexible interconnection; mentions BYOC as an input to interconnection studies);
  - arXiv 2606.25098, 2605.14714 and 2605.18517;
  - arXiv 2609.05406, which is already cited as r26.

### What is out of date: external flexibility for a specific data center already exists (capacity only)

1. **Google and Voltus, "Bring Your Own Capacity" (BYOC)**
   - Voltus introduced the concept in 2025: data-center developers pay other utility customers to reduce use at peak, instead of flexing their own load.
   - Google signed the first large BYOC deal on **2 June 2026**. It is a three-year agreement under which Voltus aggregates up to **100 MW per year** of distributed resources in PJM (batteries, smart thermostats and other flexible assets from homes and businesses) and pays the participants. Google committed to 100% carbon-free capacity, with no fossil backup.
   - Secondary reports (Utility Dive, Latitude Media, Baxtel) describe an **October 2026 expansion of about 1,070 MW through 2040**. This needs to be checked against the companies' releases.
   - **Purpose:** capacity and interconnection. It is **not** hourly energy matching.
2. **New Jersey Data Center Fair Share Act** (S731/A796, P.L. 2026, c.32), **signed 7 July 2026**
   - It directs the BPU to create a **voluntary program in which large data centers fund verified demand flexibility by other customers on the same utility system**.
   - The **capacity value is credited to the participating data center**. The same reduction may not be counted in other programs, and verified reductions are to be reflected in PJM's load forecast.
   - The BPU issued an RFI and held a stakeholder meeting on 4 Nov 2026, and has 12 months to set standards.
   - **Purpose:** capacity and cost allocation. There is no hourly clean-energy element in the excerpts seen.
3. **Context**
   - RMI suggests pairing interruptible service with off-site flexibility such as VPPs, and using hourly matching in large-load tariffs.
   - ACEEE reports early examples of building efficiency and flexibility helping to meet data-center load.
   - Secondary sources report that in January 2026 PJM's Board outlined "bring your own generation" and "connect and manage" pathways for large loads.

**Verification status:** the primary pages (`pub.njleg.state.nj.us`, `blog.google`, `voltus.co`, `utilitydive.com`) could not be opened from the session because the network policy blocks them. The facts above come from consistent search results across several outlets. Check the statute text and the Google/Voltus releases before citing them.

**December 2026 re-check (search results only; primary pages still blocked):**
- **BYOC: confirmed by several outlets** (Voltus press page, Public Power, ESG Today, Energy-Storage.news, Utility Dive). Confirmed: the agreement was announced 2 June 2026, runs three years, covers up to 100 MW of distributed resources in PJM, and is for capacity. The October 2026 expansion (about 1,070 MW more, reported 22–23 October) appears in several trade reports but not yet in a company release seen here.
- **New Jersey act: partly confirmed.** Confirmed: S731/A796 was signed on 7 July 2026 (governor's release) and makes data centers pay for the grid capacity they use through their own rate class. **Not confirmed in the re-check:** the voluntary program in which data centers fund other customers' demand flexibility (item 2 above). Until the statute text is read, the prelim deck cites New Jersey only for "data centers pay for the grid capacity they use" (the value of grid room). It does not cite it as a flexibility scheme.
- Deck change: the Challenge slide's capacity-only cell now names only Google–Voltus. A new slide, "Closest Practice: Bring Your Own Capacity", compares BYOC with EEF row by row.

## 3. Refined gap statement

> Contracted flexibility of other customers has recently begun to be funded on behalf of specific data centers, but only for capacity [BYOC; NJ]. No study uses it for **hourly clean supply** of an **inflexible** data center, by pairing it with **PV sold to the grid**; models it and compares it with storage on reliability, cost and sustainability; or applies it in a **single-buyer** market.

Suggested sentence for the papers:

> Recent arrangements let a data center fund other customers' flexibility for capacity [BYOC, NJ]. EEF pairs that flexibility with PV sold to the grid, so that the shifted consumption delivers hourly clean supply, not only grid room.

## 4. Positioning: a 2 × 2 view (candidate for the papers)

|  | No external flexibility | With external flexibility |
|---|---|---|
| **No PV** | GRID: not clean; adds the full load to the peak | **BYOC / NJ**: grid room; not clean |
| **With PV (sized to annual use)** | AM: clean on paper only; 40.4% hourly | **EEF**: 90% hourly; grid room; grid reliability |

- PV supplies the clean energy, but at the wrong hours. That is annual matching.
- External flexibility supplies the timing, but no clean energy. That is BYOC.
- Both are needed. Shifting load from night to noon without PV only moves fossil consumption to noon.

## 5. EEF compared with annual and hourly matching

EEF is not an alternative to hourly matching. It is a **new means of achieving it**. It starts from annual matching (the same PV plant) and reaches hourly matching without storage. Its worst case is annual matching, with reliability unchanged.

Paper 2 numbers: 100 MW data center in Riyadh, 90% target.

|  | Annual matching | Hourly matching with battery | EEF |
|---|---|---|---|
| PV plant | 477 MWp | same | same |
| Night covered by | grid (fossil) | battery | other loads reducing their use |
| Hourly matching | 40.4% | 90% | 90% (max 91.2%) |
| New infrastructure | none | 1,320 MWh battery | none (203 MW of contracted flexibility) |
| Emissions (kt CO₂/yr) | 296 | 49.8 | 49.8 |
| Reliability | grid | grid | grid |
| Cost | lowest, but not clean hourly | escalates near 100% | cheaper than the battery below ≈ US$0.089/kWh shifted |
| Summer-evening load | not freed | freed | freed (a 6-GW DC adds 45 MW) |

**Key equivalence:** at night, a battery injecting 100 MW and other loads reducing by 100 MW have the same effect on the grid. In EEF the supply is **displaced, not stored**.

## 6. EEF compared with BYOC

| | BYOC (Google–Voltus, NJ) | EEF |
|---|---|---|
| PV | none | sized to annual consumption, sold to the grid |
| When flexibility is used | peak or emergency hours | every day: absorb PV at noon (+u_t), reduce by L_t at night (−d_t) |
| What is bought | MW of availability (capacity) | kWh shifted, energy-neutral (≈ 435 GWh/yr for 100 MW at 90%; derived as (0.90 − 0.404) × 876 GWh) |
| Purpose | capacity, faster interconnection | hourly clean supply; grid room is a by-product |
| Market | PJM capacity market | single buyer (SPPC); no capacity market or wheeling needed |
| Payment to the loads | availability payment | fee per kWh shifted; the loads receive the PV certificates and their energy bill is nearly unchanged |

## 7. EEF as a smart-grid service: what is new

**Smart grid** means the power grid plus metering, communication and control, so that resources in every domain can be coordinated, including consumers (NIST domains, r54). EEF cannot exist without these layers: the aggregator's set-points (u_t, d_t), metered verification against baselines (m_t), renewable integration and demand response across the customer, service-provider, operations and market domains. EEF is a smart-grid service, **not a microgrid**: it uses the whole grid, needs no new grid hardware and never controls the data center.

**What already existed:** demand response, aggregators and VPPs, smart meters, MPC and LP. Flexibility was bought by the system operator for the grid and, from 2026, by data centers for capacity (BYOC).

**What EEF adds:**

1. **A new beneficiary and purpose.** A single consumer buys other loads' flexibility for its own hourly clean supply.
2. **A new pairing.** PV sold to the grid is combined with daily energy-neutral shifting by other loads, forming a virtual battery dedicated to one consumer.
3. **An hourly accounting rule.**
   - The night reductions are credited to the data center (m_t).
   - The PV certificates go to the loads that absorb the PV.
   - Nothing is counted twice.
4. **A complete service design.**
   - The actors and the six contracts C1–C6.
   - Four-stage control: planning, day-ahead, intraday MPC and settlement.
   - The data center is never controlled, so its reliability equals the grid's.
5. **Quantified conditions.**
   - EEF is the best option for 85–99.5% hourly matching and from about 8 MW to 1.5 GW.
   - It needs 203 MW of flexibility instead of 1,320 MWh of batteries.
   - It breaks even with storage at about US$0.089/kWh shifted.
   - A 6-GW data center adds 45 MW to the summer-evening peak under EEF, against 7.8% of the Saudi peak on grid supply alone.
6. **A single-buyer setting.** It works in Saudi Arabia, where the role of demand response is undefined.

## 8. Weaknesses a committee or reviewers will raise

1. **Emissions are the biggest risk.** The 49.8 kt is accounting-based and uses average emission factors. In Saudi Arabia the marginal unit changes little with load timing (r38), so the physical reduction from shifting may be much smaller, except where PV would otherwise be curtailed. A marginal (consequential) emissions analysis is needed.
2. **Accounting legitimacy.** Current standards (GHG Protocol Scope 2, the EnergyTag GC standard) let storage time-shift certificates but do not recognize another customer's reduction as the buyer's clean supply. The m_t credits are a proposal and need a rigorous rule for baselines, additionality and double counting. EnergyTag's Oct 2026 note on Spain's data-center decree also warns about rewarding load shifted into zero-price hours.
3. **Is the flexibility real?** The model assumes 203 MW shifting up to 8 h every day, as one generic class, with perfect foresight. Real load data (desalination, district cooling) with their process limits and rebound are needed.
4. **Flexibility cost is unknown.** Only a break-even price is reported. Estimates are needed for each type of load.
5. **The network is not modeled.** Flexible loads may sit on the coast and the data center in Riyadh, so a transmission-constrained check is needed.
6. **The novelty window is narrowing.** BYOC spread within months, and "BYOC plus hourly CFE" may appear soon. A journal version of Paper 2 should be published quickly.

**Related work to cite so the mechanism is not over-claimed:** virtual-battery models of aggregate load flexibility (e.g., Hao et al., IEEE Trans. Power Syst., 2015; to verify), and EU renewable energy communities that count hourly shared energy with flexible members (e.g., Italy's CER scheme). The novelty is who procures the flexibility and for what, not load shifting itself.

## 9. Proposed edits (not yet made)

- **Paper 1:**
  - revise the Fig. 3 cell "Limit: not linked to a buyer's supply";
  - revise "procured only for system services" in the synthesis and conclusion;
  - stop claiming grid room as new;
  - add the BYOC and NJ references;
  - consider the 2 × 2 view.
- **Paper 2:** add one sentence and two references in the introduction to set EEF apart from BYOC and NJ.
- **Chapters 2 and 3:** make the same changes.
- If the TPEC papers were already submitted (deadline 30 Nov 2026), make these changes in the camera-ready version or the response to reviewers. Each paper must stay at 6 pages.

## 10. PhD status and priorities

| Chapter | RQ | Status |
|---|---|---|
| 2 Review | — | done (Paper 1) |
| 3 Planning model | RQ1 | done (Paper 2) |
| 4 Control under uncertainty | RQ2 | not started |
| 5 Conditions, contracts, accounting | RQ3 | partial (break-even only) |
| 6 Limits at scale | RQ4 | not started |

A paper-based PhD usually expects at least one journal paper. Confirm the TAMU ECE rules with the advisor.

**Priorities:**
1. Marginal-emissions analysis.
2. A journal version of Paper 2 with the BYOC distinction and the 2 × 2 view.
3. Chapter 4.

## Sources

- Google blog, Voltus agreement: https://blog.google/company-news/outreach-and-initiatives/sustainability/voltus-agreement/
- Voltus press, BYOC with Google: https://www.voltus.co/press/voltus-google-bring-your-own-capacity-pjm
- Utility Dive, Google–Voltus VPP in PJM: https://www.utilitydive.com/news/google-voltus-vpp-virtual-power-pjm/833717/
- Latitude Media, Google is Voltus' first BYOC customer: https://www.latitudemedia.com/news/google-is-voltus-first-bring-your-own-capacity-customer/
- Energy-Storage.news, 100 MW VPP agreement: https://www.energy-storage.news/google-signs-100mw-distributed-energy-resource-vpp-agreement-with-voltus-for-pjm/
- MIT Technology Review, VPPs and data centers (3 Jun 2026): https://www.technologyreview.com/2026/06/03/1138350/virtual-power-plants-data-centers/
- NJ P.L. 2026, c.32 (statute): https://pub.njleg.state.nj.us/Bills/2026/PL26/32_.HTM
- NJ BPU, Data Center Fair Share Act RFI: https://www.nj.gov/bpu/pdf/publicnotice/Webposting-Notice-EO26080463-%20Data%20Center%20Fair%20Share%20Act%20RFI.pdf
- NJ Governor, signing (7 Jul 2026): https://www.nj.gov/governor/news/2026/20260707a.shtml
- Jersey Vindicator (29 Oct 2026): https://jerseyvindicator.org/2026/10/29/who-will-pay-for-data-centers-growing-electricity-demands-in-nj/
- RMI, new ways to power data centers: https://rmi.org/new-ways-to-power-data-centers-and-other-large-energy-users/
- ACEEE, buildings' flexibility and data-center loads: https://www.aceee.org/news/early-examples-show-efficiency-and-demand-flexibility-in-buildings-can-help-meet-data-center-loads/
- EnergyTag, hourly matching for batteries: https://energytag.org/projects/hourly-matching-for-utility-scale-batteries/
- EnergyTag, Spain's data-center decree (29 Oct 2026): https://energytag.org/wp-content/uploads/2026/10/20261029-FINAL-Getting-Spains-Data-Center-Decree-Right_-Hourly-Matching-That-Cuts-Emissions-and-Costs-2.pdf
- arXiv 2604.05376: https://arxiv.org/html/2604.05376v1
- arXiv 2611.19073: https://arxiv.org/pdf/2611.19073
