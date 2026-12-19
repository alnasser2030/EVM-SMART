"""Mock committee review of the prelim and expected questions with answers (PDF). Run from the repository root:

    python3 prelim/make_committee_qa.py

Writes prelim/EEF_prelim_committee_QA.pdf. All numbers come from Paper 2 (under review), the prelim deck and the
results in tpec2027/results (ten weather years, NEOM case, size sweep with the national flexible-load pool).
"""
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (KeepTogether, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle)

HERE = Path(__file__).resolve().parent
OUT = HERE / "EEF_prelim_committee_QA.pdf"
FONTS = Path("/usr/share/fonts/truetype/lato")
for name, f in (("Lato", "Lato-Regular.ttf"), ("Lato-Bold", "Lato-Bold.ttf"), ("Lato-Italic", "Lato-Italic.ttf"),
                ("Lato-BoldItalic", "Lato-BoldItalic.ttf")):
    pdfmetrics.registerFont(TTFont(name, str(FONTS / f)))
pdfmetrics.registerFontFamily("Lato", normal="Lato", bold="Lato-Bold", italic="Lato-Italic", boldItalic="Lato-BoldItalic")

MAROON = colors.HexColor("#500000")
DARK = colors.HexColor("#2B2B2B")
GRAY = colors.HexColor("#6B6E6E")
RULE = colors.HexColor("#D0D0D0")
TINT = colors.HexColor("#F4EAEA")
PALE = colors.HexColor("#F5F5F5")

ss = {
    "title": ParagraphStyle("title", fontName="Lato-Bold", fontSize=22, leading=27, textColor=MAROON, spaceAfter=6),
    "sub": ParagraphStyle("sub", fontName="Lato", fontSize=12.5, leading=17, textColor=DARK, spaceAfter=4),
    "meta": ParagraphStyle("meta", fontName="Lato", fontSize=10, leading=14, textColor=GRAY, spaceAfter=14),
    "h1": ParagraphStyle("h1", fontName="Lato-Bold", fontSize=16, leading=20, textColor=MAROON, spaceBefore=6, spaceAfter=8),
    "h2": ParagraphStyle("h2", fontName="Lato-Bold", fontSize=12.5, leading=16, textColor=MAROON, spaceBefore=10, spaceAfter=4),
    "body": ParagraphStyle("body", fontName="Lato", fontSize=10.3, leading=14.2, textColor=DARK, spaceAfter=5),
    "bullet": ParagraphStyle("bullet", fontName="Lato", fontSize=10.3, leading=14.2, textColor=DARK, leftIndent=14,
                             bulletIndent=3, spaceAfter=3),
    "q": ParagraphStyle("q", fontName="Lato-Bold", fontSize=11, leading=14.5, textColor=DARK, spaceBefore=9, spaceAfter=2),
    "why": ParagraphStyle("why", fontName="Lato-Italic", fontSize=9.3, leading=12.5, textColor=GRAY, spaceAfter=2),
    "ans": ParagraphStyle("ans", fontName="Lato", fontSize=10.3, leading=14.2, textColor=DARK, leftIndent=10, spaceAfter=2),
    "push": ParagraphStyle("push", fontName="Lato", fontSize=9.8, leading=13.5, textColor=DARK, leftIndent=10,
                           spaceAfter=4),
    "cell": ParagraphStyle("cell", fontName="Lato", fontSize=9.4, leading=12.3, textColor=DARK, alignment=TA_LEFT),
    "cellb": ParagraphStyle("cellb", fontName="Lato-Bold", fontSize=9.4, leading=12.3, textColor=DARK),
    "head": ParagraphStyle("head", fontName="Lato-Bold", fontSize=9.4, leading=12.3, textColor=GRAY),
}


def P(t, st="body"):
    return Paragraph(t, ss[st])


def bullets(items):
    return [Paragraph(t, ss["bullet"], bulletText="•") for t in items]


def grid(rows, widths, head=True, hl=None):
    data = [[P(c, "head" if (head and i == 0) else ("cellb" if j == 0 else "cell")) for j, c in enumerate(r)]
            for i, r in enumerate(rows)]
    t = Table(data, colWidths=[w * inch for w in widths], repeatRows=1 if head else 0)
    st = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 4),
          ("BOTTOMPADDING", (0, 0), (-1, -1), 4), ("LEFTPADDING", (0, 0), (-1, -1), 5),
          ("RIGHTPADDING", (0, 0), (-1, -1), 5), ("LINEABOVE", (0, 0), (-1, 0), 1.0, DARK),
          ("LINEBELOW", (0, -1), (-1, -1), 1.0, DARK), ("LINEBELOW", (0, 1), (-1, -2), 0.4, RULE)]
    if head:
        st.append(("LINEBELOW", (0, 0), (-1, 0), 1.0, DARK))
    for (r, c, col) in (hl or []):
        st.append(("BACKGROUND", (c, r), (c, r), col))
    t.setStyle(TableStyle(st))
    return t


def box(flow, fill=TINT):
    t = Table([[flow]], colWidths=[6.9 * inch])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), fill), ("LEFTPADDING", (0, 0), (-1, -1), 10),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 10), ("TOPPADDING", (0, 0), (-1, -1), 8),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 8)]))
    return t


TAG = {"Certain": "#500000", "Very likely": "#7A1F1F", "Likely": "#8A5A5A", "Possible": "#6B6E6E", "Hard": "#500000"}


def qa(code, q, tags, ans, push=None, why=None):
    tag = "  ".join(f'<font color="{TAG[t]}" size="8.6">[{t.upper()}]</font>' for t in tags)
    parts = [P(f'<font color="#500000">{code}</font>   {q}   {tag}', "q")]
    if why:
        parts.append(P("Why they ask: " + why, "why"))
    parts.append(P(ans, "ans"))
    if push:
        parts.append(P('<font name="Lato-Bold" color="#500000">If pushed: </font>' + push, "push"))
    return KeepTogether(parts)


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Lato", 8.5)
    canvas.setFillColor(GRAY)
    canvas.drawString(0.8 * inch, 0.5 * inch, "EEF preliminary examination  ·  mock committee review and expected questions")
    canvas.drawRightString(7.7 * inch, 0.5 * inch, f"{doc.page}")
    canvas.setStrokeColor(MAROON)
    canvas.setLineWidth(1.2)
    canvas.line(0.8 * inch, 10.45 * inch, 7.7 * inch, 10.45 * inch)
    canvas.restoreState()


story = []
# ================================================================== cover and verdict
story += [P("Preliminary Examination: Mock Committee Review", "title"),
          P("External Energy Flexibility: A Smart-Grid Supply Framework for Inflexible AI Data Centers", "sub"),
          P("Reviewed as the committee would: the 82-slide prelim deck, Paper 1 and Paper 2 (IEEE TPEC 2027, under review), "
            "the ten-weather-year check, the NEOM case, the size sweep, and the December checks that answer the first "
            "review (value thresholds, physical emissions, a no-forecast dispatch rule, evening-first dispatch, size "
            "limits). December 2026.", "meta")]

story += [P("1   Overall verdict", "h1"),
          box(P("<b>Pass, with recommendations.</b> The concept is new, clearly defined and well bounded, and the preliminary "
                "results are rigorous for a planning study. The December checks turn the main weaknesses into stated "
                "conditions: EEF beats the battery with no value assumed for grid room or carbon, but beats annual matching "
                "only where grid room (at least US$97/kW-yr) or hourly carbon (at least US$39/t) is valued; its physical "
                "carbon gain over annual matching needs a midday PV surplus; and a rule with no forecast keeps the matching "
                "within 2.7 points of the plan. The committee will still press on (1) whether real Saudi loads can deliver "
                "about 2 MW of daily shifting per MW at a price below the break-even, (2) whether hourly carbon claims "
                "deserve a value when the physical gain today is small, and (3) the scope of RQ2–RQ4 before October 2027.",
                "body")),
          Spacer(1, 10)]

story += [P("2   Evaluation by criterion", "h1"),
          P("Scores out of 10: the first review (before the December checks) and now.", "body"),
          grid([["Criterion", "Before", "Now", "What changed"],
                ["Problem statement", "9", "9", "Clear three-pillar framing; the Saudi summer-evening numbers make the need "
                 "concrete."],
                ["Novelty", "7", "8", "New slide sets EEF against Bring Your Own Capacity (2026): the novelty is the use "
                 "(daily, for hourly clean supply, with PV and a credit rule), not the resource."],
                ["Methodology", "6", "7", "Still an LP planning bound, but now with a no-forecast rule (within 2.7 points), "
                 "an evening-first check and a physical-emission check."],
                ["Results and their consistency", "7", "8", "One summer-evening metric everywhere; 'direct matching cost' "
                 "and 'total cost above the tariff' named apart; a cost build-up; the battery design difference footnoted."],
                ["Robustness", "7", "8", "Value map over flexibility price, grid room and carbon; size limits against the "
                 "contract fee and the usable pool share; two sites, ten years."],
                ["Presentation", "7", "7", "One idea per slide, but 82 slides: use the talk plan (Section 6)."],
                ["Proposed work and plan", "6", "7", "Each RQ split into core and extension; marginal emissions moved to "
                 "RQ4; RQ2 starts from a measured gap."]],
               [1.6, 0.6, 0.5, 4.2],
               hl=[(i, 2, TINT) for i in range(1, 8)])]

story += [P("3   Strengths the committee will recognize", "h1")] + bullets([
    "<b>A simple, new idea with a strong reliability argument.</b> The data center is always fully grid-supplied and is "
    "never controlled, so its reliability equals the grid's; the worst case of EEF is annual matching.",
    "<b>Transparent, reproducible model.</b> Public hourly PV (PVGIS-SARAH3), linear programs with exact optima, and "
    "per-MW results that hold at every size (checked at 10, 100 and 1,000 MW).",
    "<b>Derived choices.</b> The 90% target follows from the ceiling (91.2%) and the summer evening (99.2% freed); the size "
    "range follows from the contract fee (about 8 MW) and the national pool (3.5–4.5 GW in the low case).",
    "<b>Conditions shown, not hidden.</b> The value map gives the flexibility price, grid-room value and carbon price at "
    "which EEF wins; the physical-emission check gives the grid condition (midday factor below 95% of the night's).",
    "<b>Robustness.</b> Two climates, ten weather years (2014–2023), a dispatch rule with no forecast, PV oversizing, "
    "shifting efficiency, duration, contract fee and usable pool share.",
    "<b>A fair benchmark.</b> The battery is charged only for energy capacity and may pick its cheapest design, which "
    "favors storage, and the flexibility cost is reported as a break-even price instead of an assumed value.",
    "<b>Policy relevance.</b> In the single-buyer market no wheeling is needed; a 6-GW campus adds about 45 MW to the "
    "summer evening under EEF instead of 6,000 MW.",
    "<b>Anchored on announced projects.</b> Each case study ends on a real announced campus, HEXAGON (480 MW, Tier IV, "
    "Riyadh) and Oxagon (1.5 GW, NEOM); both lie inside the size range where EEF is the cheapest.",
    "<b>Output.</b> Two TPEC 2027 papers under review and three earlier publications."])

story += [P("4   Weaknesses: what was done, and what remains", "h1"),
          grid([["#", "Weakness (first review)", "Done in December", "Remains"],
                ["1", "Thin margin over annual matching (US$3.2/MWh) that flips with the flexibility price, R or carbon.",
                 "Stated as a condition: value map (slide 63) and cost build-up (slide 41). Against the battery the margin "
                 "is US$17.4/MWh and needs no value assumption.", "RQ3: flexibility cost per load type."],
                ["2", "Emissions accounted, not physical.", "Physical check (slide 64): today annual matching ≈ 0, EEF 15, "
                 "battery 31 kg/MWh; EEF beats annual matching once r &lt; 0.95.", "RQ4: marginal factors from national "
                 "dispatch, 2025 and 2030."],
                ["3", "Two evening metrics and two cost concepts.", "Summer evening (June–Sept, 18:00–02:00) everywhere, "
                 "Paper 2's 19:00–23:00 values in footnotes; 'direct matching cost' vs. 'total cost above the tariff'; "
                 "battery design footnoted.", "Keep the same wording in the proposal document."],
                ["4", "Dispatch degeneracy (evening hours left at NEOM).", "Evening-first dispatch frees 100% with the same "
                 "contract; the no-forecast rule frees 98–100% (slide 69).", "RQ2: evening priority in control."],
                ["5", "Novelty against BYOC.", "Slide 14 compares Google–Voltus BYOC with EEF row by row.",
                 "Quote only the primary releases."],
                ["6", "Weak bases for the contract fee and the pool.", "Size limits for fee US$0.1–1 M (3–34 MW) and usable "
                 "share 25–100% (0.9–19 GW).", "RQ4: data centers sharing one pool."],
                ["7", "Flexible-load realism and price unknown.", "Not closable with planning data; stated as the main "
                 "open risk.", "RQ2 (load types) and RQ3 (cost)."],
                ["8", "Length (82 slides) and three RQs in about seven months.", "Talk plan (Section 6); scope slide with "
                 "core and extension for each RQ (slide 75).", "Rehearse to 50 minutes."]],
               [0.25, 1.95, 2.95, 1.75])]

story += [P("5   Fix before the exam", "h1")] + bullets([
    "Prepare a one-day energy-balance sketch you can draw on the board (noon: PV, loads +, data center; night: loads −, "
    "data center). It answers B1 and B2 in one picture.",
    "Know both evening bases: the deck uses summer evenings (June–September, 18:00–02:00); Paper 2's Table IV uses "
    "19:00–23:00 all year (Riyadh battery 6 MW, EEF 5 MW per 100 MW).",
    "Know why the battery has two costs: US$38.7 M (Table IV, 13.2 MWh/MW, PV equal to annual use) and US$36.7 M (its "
    "cheapest design, 12.5 MWh/MW with PV 25% larger, used in the cost comparison).",
    "Confirm the exam length and use the talk plan in Section 6.",
    "Check which PDF was submitted to TPEC 2027 so the Paper 2 slide shows the submitted title.",
    "Quote only what the primary releases say: the Voltus release (June 2026, up to 100 MW in PJM; about 1 GW reported in "
    "October) and the New Jersey governor's release (Data Center Fair Share Act, July 2026). Do not claim the New Jersey "
    "law creates a flexibility program; that is not verified.",
    "Before the exam, re-check the status of the two announced projects (HEXAGON construction; Oxagon first phase, "
    "300 or 360 MW, and its start date) and update slides 48 and 61 if it has changed.",
    "Rehearse the hardest questions out loud: B1, F6, C1, F1 and H7."])

# ================================================================== talk plan
story += [P("6   Talk plan: about 50 minutes for 82 slides", "h1"),
          grid([["Part", "Slides", "Minutes", "How"],
                ["Title, abstract, outline", "1–3", "2", "Read the abstract in four sentences."],
                ["1  Statement of the problem", "4–18", "8", "Dividers in 5 s; spend time on the Challenge, BYOC and the "
                 "research questions."],
                ["2  New concept and method", "19–34", "9", "One-day figure and three layers in detail; Tools and Why LP "
                 "in 30 s each."],
                ["3  Case study 1: Riyadh", "35–48", "11", "The core results: pillars, cost build-up, break-even, map; "
                 "end on HEXAGON."],
                ["3  Case study 2: NEOM", "49–61", "5", "Only what differs: PV 25% larger, 09:00 start, evening; end on "
                 "Oxagon."],
                ["3  Both sites and Paper 2", "62–65", "5", "Value map and physical emissions: say the conditions plainly."],
                ["4  What remains", "66–77", "8", "Limitations table, RQ2 first test, scope slide, timeline."],
                ["5  Conclusion", "78–82", "2", "Five conclusions, contributions, publications."]],
               [1.9, 0.7, 0.7, 3.6]),
          Spacer(1, 4),
          P("If the slot is 40 minutes: show NEOM through its map and evening slides only, skip Tools and Why LP, and take "
            "the RQ hypothesis slides in 20 seconds each.", "why")]

# ================================================================== questions
story += [Spacer(1, 6), P("7   Expected questions and answers", "h1"),
          P("Answers are written to be spoken, in the first person, with the numbers from the deck. Tags give how likely "
            "the question is; 'Hard' marks the ones that can go badly. Riyadh numbers unless stated; 'per MW' means per MW "
            "of data center.", "body")]

story += [P("A.  Concept and novelty", "h2"),
          qa("A1", "In one sentence: what is EEF, and what is new about it?", ["Certain"],
             "EEF lets an inflexible AI data center get hourly clean supply without storage: it sponsors PV equal to its "
             "annual use, sells all of it to the grid, and contracts existing flexible loads to absorb that PV at midday and "
             "to cut their consumption by the data center's load at night. What is new is who uses the flexibility and for "
             "what. Until now, load flexibility is bought by the system operator for system services, or comes from inside "
             "the data center. Here a consumer contracts other loads' flexibility for its own hourly matching, under an "
             "accounting rule that ties each night reduction to PV absorbed by the same loads in the same day."),
          qa("A2", "Isn't this just demand response with a new name?", ["Very likely"],
             "It uses the same physical resource, but three things differ. The buyer: a consumer, not the grid operator. "
             "The product: hourly clean-supply credits for a named consumer, not peak reduction or reserves. The pattern: a "
             "scheduled shift in both directions every day, up at noon and down at night, rather than occasional events. "
             "Demand response also has no rule that links a reduction to a specific consumer's clean-supply claim; EEF adds "
             "that rule. My review (Paper 1) shows this cell, external flexibility for a buyer's hourly clean supply, is "
             "empty in the literature."),
          qa("A3", "Google and Voltus already let a data center pay other customers to be flexible. Hasn't this been done?",
             ["Very likely"],
             "Google–Voltus 'Bring Your Own Capacity' in PJM (June 2026, up to 100 MW of distributed resources, reported "
             "expanded to about 1 GW in October) is the closest practice, and slide 14 compares it row by row. It buys load "
             "reduction at system peaks so the data center gets grid capacity. It has no PV and no hourly accounting. EEF "
             "uses such a contract every day in both directions, pairs it with PV sold to the grid, and credits the shifted "
             "energy as hourly clean supply. Without PV, shifting only moves fossil consumption; without flexibility, PV is "
             "clean only on paper. BYOC shows the contract model is workable; it does not give hourly clean supply.",
             push="Capacity is MW of availability at a few peak hours; EEF buys energy shifted every day, about 434 GWh a "
                  "year per 100 MW at 90%. New Jersey's Data Center Fair Share Act (July 2026) makes data centers pay for "
                  "the grid capacity they use: it shows grid room has a price, but it is not a flexibility contract.",
             why="it is in the news; quote only the Voltus release and the governor's release."),
          qa("A4", "Why not make the data center itself flexible?", ["Likely"],
             "AI data centers have little to give: in a 155,410-GPU production trace only about 6% of facility power was "
             "immediately curtailable, and Tier III/IV operators will not risk their service levels. EEF never touches the "
             "data center, so its reliability equals the grid's. Where internal flexibility exists, it can be added on top "
             "and would reduce the external flexibility needed."),
          qa("A5", "What does the data center gain over annual matching, if it still buys all its power from the grid?",
             ["Likely"],
             "Two things. Hourly matching rises from 40.4% to 90%, so its clean-supply claim holds hour by hour, which is "
             "what 24/7 commitments and the hourly rules under consultation ask for. And it stops adding to the summer "
             "evening: 0.7 MW instead of 100 MW per 100 MW, in the hours the grid operator worries about. It pays for this: "
             "about US$21.7 M a year per 100 MW at US$0.05 per kWh shifted. In total cost above the tariff, EEF is US$28.0 "
             "per MWh against US$31.2 for annual matching, but only because grid room (US$125/kW-yr) and hourly carbon "
             "(US$50/t) are valued. With neither valued, annual matching is cheaper, and I say so (slide 63).",
             push="Against the battery the answer needs no such values: EEF reaches the same 90% for US$21.7 M instead of "
                  "US$38.7 M a year."),
          qa("A6", "Why is this a smart-grid contribution, and why in ECE?", ["Possible"],
             "EEF cannot exist without the smart-grid layers: interval metering for baselines, communication of set-points "
             "from the aggregator, day-ahead and intraday control, and settlement. It is a service across the customer, "
             "service-provider, operations and market domains, with no new grid hardware. The remaining work is control (RQ2, "
             "model-predictive control under uncertainty) and power systems (RQ4, a zonal model with transmission limits)."),
          qa("A7", "Isn't your flexibility model just the known 'virtual battery' model of aggregate loads?", ["Possible"],
             "Yes, the resource model has that form: power P<super>F</super>, energy D·P<super>F</super>, efficiency η, and I "
             "cite that literature. The contribution is not the model of the resource but its use: one consumer, for its own "
             "hourly clean supply, paired with PV sold to the grid, under a credit rule, compared with storage on three "
             "pillars.")]

story += [P("B.  Emissions and accounting (the hardest part)", "h2"),
          qa("B1", "Physically, does EEF reduce emissions, or only on paper?", ["Hard", "Very likely"],
             "I report both (slide 64). Under hourly accounting, EEF emits 57 kg CO<sub>2</sub> per MWh of load against 338 "
             "for annual matching; that is the 24/7 metric, the same one the battery is judged by. Physically, it depends on "
             "the midday marginal factor relative to the night's, r. Today thermal units are on the margin all day, r ≈ 1: "
             "exported PV displaces as much as the data center adds, so annual matching is physically about zero, EEF 15 "
             "kg/MWh and the battery 31, from shifting and storage losses. EEF beats annual matching physically once r falls "
             "below 0.95, which happens as midday PV surplus grows; at r = 0.5 it is 36 against 169 kg/MWh. KAPSARC expects "
             "the duck curve to deepen about threefold by 2030. RQ4 measures r with a national dispatch model for the 2025 "
             "and 2030 fleets. The summer-evening relief is physical today.",
             push="I do not claim a physical cut over annual matching today. I claim the battery's hourly result at lower "
                  "cost, physical evening relief now, and a physical carbon gain that grows with the midday PV surplus.",
             why="the 49.8 kt figure is easy to attack; slide 64 answers it with numbers."),
          qa("B2", "The loads get the PV certificates and the data center gets credits. Isn't that double counting?",
             ["Hard", "Likely"],
             "Take one day. The loads absorb the PV and give up the same amount of grid energy, so their total consumption "
             "is unchanged; the data center consumes exactly the grid energy they gave up. Fossil generation is the same as "
             "if neither the data center nor the PV existed, except in the unmatched hours and for small shifting losses. "
             "Two different things are recorded: certificates for the PV energy the loads absorbed, and hourly credits for "
             "the supply the loads freed. Each MWh of PV is claimed once, and the registry shows both. If a standard requires "
             "one party to hold everything, the contract can transfer the PV certificates to the data center; that changes "
             "no number in my results. The precise rule is part of RQ3.",
             push="Draw the noon and night balance on the board: noon, PV in, loads up, data center on; night, loads down by "
                  "exactly the data center's load."),
          qa("B3", "Why the average emission factor and not the marginal one?", ["Likely"],
             "I used the average factor, 0.568 kg CO<sub>2</sub>/kWh, because hourly marginal data for the Saudi grid are "
             "not public, and Paper 2 states this limitation. Marginal factors change the emission and carbon-cost numbers, "
             "but not the flexibility or battery sizes, nor the break-even price, which compares the two at the same "
             "matching. A first check with a two-level factor (midday r × 0.568, otherwise 0.568) gives the crossover "
             "r = 0.95 at both sites; RQ4 replaces it with factors from national dispatch."),
          qa("B4", "Is it additional? Would the loads have shifted anyway?", ["Possible"],
             "The PV is additional: it is built for this contract and sized to the data center's annual use. Credits count "
             "only verified deviations from a baseline, so a load that already shifts for its own reasons cannot be paid for "
             "it again. Baselines and additionality tests are part of RQ3."),
          qa("B5", "Do today's standards accept another customer's reduction as your clean supply?", ["Likely"],
             "Not yet, and I say so. The GHG Protocol's Scope 2 revision toward hourly matching is under consultation; "
             "granular-certificate schemes let storage time-shift certificates but do not yet recognize another customer's "
             "reduction. That is why RQ3 proposes the accounting rule and contracts; my results give the quantitative case "
             "for including it."),
          qa("B6", "How do you stop the loads from gaming their baselines?", ["Possible"],
             "Baselines with interval metering are the standard tool, and inflated baselines are their known weakness. EEF "
             "helps a little: each load must be energy-neutral over the day, so one-sided inflation shows up as a day that "
             "does not balance. The full baseline and verification method is part of RQ3.")]

story += [P("C.  The flexible loads", "h2"),
          qa("C1", "Which Saudi loads can do this, and is 2 MW of 8-hour shifting per MW realistic?",
             ["Hard", "Very likely"],
             "The model asks for 2.03 MW of flexible power per MW in Riyadh and 1.57 MW at NEOM, shifting up to 8 hours, "
             "with each day energy-neutral. Candidates are reverse-osmosis desalination with product-water storage, district "
             "cooling with chilled-water storage, water pumping and industry. KAPSARC estimates industrial demand-response "
             "potential at 7.1–29.9 GW by 2030. The pool, not the single plant, sets the limit: in the low case it covers "
             "data centers up to about 3.5 GW in Riyadh and 4.5 GW at NEOM, above the 1.5-GW national target, which needs "
             "about 3 GW of flexibility. Plant-level evidence for each load type is the job of RQ2.",
             push="The 8 hours is not the binding limit: 8 h and 12 h give the same result; power is the limit. With 4 h, "
                  "about 1.7 times the power is needed."),
          qa("C2", "Why a shifting efficiency of 0.95?", ["Possible"],
             "It represents the small losses of shifting a process with storage, such as extra pumping or chilled-water tank "
             "losses. At 0.85 the ceiling falls from 91.2% to 89.3%, and the break-even price per kWh shifted is unchanged. "
             "RQ2 uses efficiencies for each load type."),
          qa("C3", "What happens if the loads fail to deliver?", ["Likely"],
             "The data center's supply is never at risk, because it is always fully supplied by the grid. Only the matching "
             "falls, at worst to annual matching, 40.4%. The contract pays per verified kWh, so non-delivery is not paid, and "
             "penalties can be added. RQ2 quantifies partial delivery."),
          qa("C4", "Real loads have process limits and rebound. Isn't one aggregated class too optimistic?", ["Likely"],
             "Yes, one class is a planning simplification and gives a bound for a given total power. Real loads have minimum "
             "run times, ramp limits, storage sizes and rebound. RQ2 models three load types with their own limits; a diverse "
             "portfolio may behave close to one class, but that must be shown, not assumed."),
          qa("C5", "Why would the loads take part?", ["Possible"],
             "They are paid per kWh shifted, their energy bill is nearly unchanged because they move rather than add "
             "consumption, and they receive the PV certificates for the energy they absorb. For a desalination or "
             "district-cooling operator with spare storage, it is new revenue from existing assets.")]

story += [P("D.  Model and methodology", "h2"),
          qa("D1", "Why linear programming? Perfect foresight overstates the result.", ["Very likely"],
             "Linear programs give exact optima for a full year in seconds, so the results are bounds and thousands of cases "
             "can be swept, and every constraint is a physical or contractual limit. The price is perfect foresight, so 90% "
             "is a planning bound. A first test (slide 69): a simple rule with no forecast, using the 2020 contract in every "
             "year from 2014 to 2023, stays within 2.3–2.7 points of the plan in Riyadh and 1.8–2.1 at NEOM; with "
             "yesterday's PV as the forecast, within 0.06 points. RQ2 adds day-ahead scheduling and intraday MPC to close "
             "the rest. Control never touches the data center, so errors lower matching, not reliability."),
          qa("D2", "How did you validate the model?", ["Likely"],
             "Four checks. Two independent formulations, least flexibility for a target and most matching for a contract, "
             "agree. Re-solving at 10, 100 and 1,000 MW gives identical per-MW values, as linearity requires. The battery "
             "benchmark reproduces the known shape: its cost per kWh rises steeply as matching approaches 100% (from US$0.031 "
             "to US$0.068/kWh). And the results are stable over ten weather years, at a second site, and under a dispatch "
             "rule with no forecast. Field validation needs operating data, which is part of RQ2."),
          qa("D3", "Why a daily energy-neutral window, starting at 06:00?", ["Possible"],
             "Each load must return to its baseline energy within 24 hours, which is the realistic limit for processes with "
             "daily storage. Starting at 06:00, before the PV ramp, means the day's absorption comes before the night's "
             "reduction. The start hour (06:00 or 09:00) and the PV multiple are chosen by the same design search; at NEOM, "
             "90% uses 09:00 with the larger plant. Week-long windows are allowed only where no daily design reaches the "
             "target."),
          qa("D4", "Why can't EEF reach 100%?", ["Possible"],
             "Three reasons: the shifting loss, low-solar days when the PV cannot cover the following night, and the first "
             "hours of the year before any PV has been absorbed. The ceiling is 91.2% in Riyadh with PV equal to annual use; "
             "more PV raises it, to 93.1–93.7% with 25–50% more PV in Riyadh and to 98.4% at NEOM with 25% more."),
          qa("D5", "AI loads swing quickly. Is a constant load realistic?", ["Possible"],
             "The hourly energy of an AI campus is close to constant, and a constant load is the hardest case for covering "
             "the night. Fast swings of AI training are a real stability issue at the second-to-minute scale, handled by the "
             "data center's own UPS and storage; they do not change hourly accounting. A lower night load would need less "
             "flexibility."),
          qa("D6", "What about winter?", ["Possible"],
             "The 90% is an annual hourly score. Monthly matching goes from about 96% in June to 78% in December, for EEF and "
             "the battery alike: they stay within two points of each other in every month. Daily shifting cannot carry summer "
             "PV into winter nights; moderate PV oversizing helps above 90%.")]

story += [P("E.  Case studies, data and sizing", "h2"),
          qa("E1", "Why Riyadh and NEOM?", ["Likely"],
             "Two climates and two regions, each with an announced campus. Riyadh is the inland capital and the largest load "
             "center, where SDAIA began building HEXAGON (480 MW, Tier IV) in January 2026. NEOM–Oxagon is on the Red Sea "
             "coast, where DataVolt and NEOM agreed in February 2025 on a 1.5-GW AI campus. "
             "The same model and sizing rule at both show the results are not tied to one site: 2.03 against 1.57 MW of "
             "flexibility per MW, and a break-even of US$0.089 against US$0.086 per kWh."),
          qa("E2", "Why the year 2020?", ["Likely"],
             "2020 is the base year of Paper 2. For the proposal I checked every year from 2014 to 2023. In Riyadh, 2020 "
             "turned out to be the sunniest year, so I re-sized the PV on the ten-year mean plus 5%: 90% is then reached in "
             "9 of 10 years, with 1.83–2.41 MW per MW and a break-even near US$0.09. At NEOM, 2020 is a typical year, and the "
             "same contract gives 89.0–90.2% in every year."),
          qa("E3", "How did you size the system? Why 100 MW?", ["Very likely"],
             "Only the data-center size and the target are chosen; the rest follows. The data center is swept from 0.1 MW to "
             "6 GW. Because the models are linear, every result scales per MW; the figures are drawn per MW, and the target-by-size "
             "map shows the best option at every size. The "
             "PV produces the data center's annual energy: 4.77 MWp per MW in Riyadh, 5.85 at NEOM for 90%. The flexible "
             "power and the battery are model outputs, the least that reaches the target: 2.03 MW or 13.2 MWh per MW in "
             "Riyadh. Size enters only through the contract fee and the national pool. To show the results at real sizes, "
             "each case ends on an announced campus: HEXAGON, 480 MW, and Oxagon, 360 MW in its first phase and 1.5 GW in "
             "full."),
          qa("E4", "At what size does EEF work, and why does it stop?", ["Likely"],
             "At 90%, EEF is the cheapest option from about 8 MW in Riyadh and 8.5 MW at NEOM; below that, the fixed "
             "contract fee of US$0.25 M a year falls on too little energy (it already beats the battery from 1.6 MW). The "
             "lower limit moves with the fee: 3.3, 8.2, 16 or 33 MW for US$0.1, 0.25, 0.5 or 1 M a year. EEF stops when "
             "the national pool runs out: with all of the low estimate (7.1 GW) usable, at 3.5 GW in Riyadh and 4.5 GW at "
             "NEOM; if only half can be contracted, at 1.75 and 2.3 GW; with the high estimate (29.9 GW), at 7–15 and "
             "9.5–19 GW. Beyond the pool a battery covers the rest. Small sites can share one contract."),
          qa("E5", "Why 90%?", ["Very likely"],
             "It is derived. EEF is the best option for 85–99.5%. Within that range, 90% is the highest target reachable "
             "with PV equal to annual use (the Riyadh ceiling is 91.2%), the first that frees almost all of the summer "
             "evening (99.2%), and it costs only about 1% more than 80% while halving emissions."),
          qa("E6", "Why does NEOM need less flexibility per MW than Riyadh?", ["Possible"],
             "Because NEOM's 90% design has a 25% larger PV plant, which covers more of the day directly and leaves less to "
             "shift. With PV equal to annual use, NEOM cannot reach 90% at all (ceiling 89.5%).",
             push="At NEOM, on summer evenings (June–September, 18:00–02:00), the battery adds 4.8 MW and EEF 5.9 MW per "
                  "100 MW (Paper 2's basis, 19:00–23:00 all year: 4.4 and 5.5); both are small next to 100 MW on grid "
                  "supply."),
          qa("E7", "Why PV only? NEOM has good wind.", ["Possible"],
             "PV is the cheapest resource in Saudi Arabia and the hardest case, because it gives nothing at night. Wind "
             "would cover part of the night and cut the flexibility needed; EEF works with any variable source. A PV–wind "
             "mix is a natural extension of the decision maps in RQ3."),
          qa("E8", "How accurate is PVGIS-SARAH3?", ["Possible"],
             "It is a satellite-based, validated dataset widely used for planning. Any bias affects all four configurations "
             "alike, and the 5% PV margin and the ten-year check cover the year-to-year spread, which is larger."),
          qa("E10", "You show HEXAGON and Oxagon. Do you have their data?", ["Very likely"],
             "No, and I do not claim to. I use only what is announced publicly: the size, the site, the reliability tier and "
             "the phases. The load is taken as constant, the same assumption as in the case studies, and the results are the "
             "per-MW results of each site multiplied by the size, which is exact because the model is linear. So these "
             "slides show what EEF would mean at the scale of real projects, not their actual designs. For HEXAGON at 90%: "
             "974 MW of flexibility instead of 6.3 GWh of battery, US$104 M instead of US$186 M a year, and 3.6 MW on "
             "summer evenings instead of 480 MW.",
             push="HEXAGON is rated Tier IV. EEF never controls the data center, so it keeps its Tier IV supply; that is "
                  "the point of putting the flexibility outside it."),
          qa("E11", "Oxagon at 90% needs 8.8 GWp of PV. Is that realistic?", ["Likely"],
             "It is what 90% hourly matching of a 1.5-GW constant load needs with PV alone at NEOM: 5.85 MWp per MW. It is "
             "set by the hourly target, not by EEF: the battery option needs the same PV. Annual matching alone needs 7.0 "
             "GWp. The campus is phased, so the first phase (360 MW) needs about 2.1 GWp and 564 MW of flexibility. Wind "
             "would reduce the PV, and a PV–wind mix is a natural extension (E7)."),
          qa("E9", "At NEOM, EEF leaves more of the summer evening on the grid than the battery. Why?", ["Likely"],
             "At 90%, EEF leaves 5.9% of the summer-evening load (June–September, 18:00–02:00) on the grid and the battery "
             "4.8%; in Riyadh EEF leaves 0.7%. NEOM's design starts each energy-neutral day at 09:00, so the shifted energy "
             "must cover the whole night, and the planning LP fixes only the yearly total: it does not care which night "
             "hours stay on the grid. Keeping the same contract (1.57 MW per MW) and the same 90%, an evening-first "
             "dispatch frees 100% of the summer evening (check_evening_first.py). So the gap is a dispatch choice, not a "
             "physical limit, and dispatch priority is part of RQ2.",
             push="For a 6-GW campus that is 355 MW under EEF and 291 MW with a battery, against 6,000 MW on grid supply "
                  "alone (7.8% of the 2025 peak).")]

story += [P("F.  Costs", "h2"),
          qa("F1", "Where does US$0.05 per kWh shifted come from?", ["Hard", "Very likely"],
             "It is not a measured price: the cost of flexibility for these loads is unknown, which is why my main result is "
             "a break-even. EEF is cheaper than storage below US$0.089 per kWh shifted in Riyadh (US$0.051–0.146 across "
             "battery costs), about US$191–235 per kW-year. US$0.05 is a mid value used only in the cost tables, with a "
             "range of 0.025–0.075. RQ3 estimates the cost for each load type."),
          qa("F2", "Battery costs keep falling. What if they drop further?", ["Likely"],
             "I used NREL ATB 2025 for 2030: US$124, 207 and 338 per kWh. In the low case the break-even falls to about "
             "US$0.051 per kWh shifted, close to the data center's tariff of US$0.048, so cheap batteries narrow EEF's "
             "margin. Two points favor EEF: I charged the battery only for energy capacity, which favors storage, and EEF "
             "uses existing assets. Where batteries are cheap, a hybrid can be best, which RQ4 studies."),
          qa("F3", "Is selling the PV at cost realistic?", ["Possible"],
             "The PV plant is the same in annual matching, battery and EEF, so its cost cancels in the comparison. If the "
             "single buyer pays less than the plant's cost, the data center pays the difference in all three, and the "
             "ranking does not change."),
          qa("F4", "Reinforcement, carbon price and the contract fee are assumptions. Do they drive the result?",
             ["Very likely"],
             "Against annual matching, yes, and I show where (slide 63). At the base values EEF is US$3.2/MWh cheaper; it "
             "stays cheaper while flexibility costs less than US$56/MWh, grid room is worth at least US$97/kW-yr, or carbon "
             "at least US$39/t; with no carbon value, grid room must be worth US$222/kW-yr. Against the battery, no: both "
             "reach the same matching and free almost the same evening load, so grid room and carbon nearly cancel, and EEF "
             "wins below US$51–139/MWh shifted across battery costs. The contract fee sets only the minimum size, 3.3–33 MW "
             "for US$0.1–1 M a year."),
          qa("F6", "Your margin over annual matching is only US$3.2 per MWh. Isn't that within the noise?",
             ["Hard", "Very likely"],
             "Yes, against annual matching the result is conditional, so I show it as a map rather than one number. Annual "
             "matching pays almost nothing to match; EEF pays about US$25/MWh for matching and recovers it only through "
             "grid room and hourly carbon. Where those have no value, annual matching is cheaper. Two results do not depend "
             "on them: against the battery the margin is US$17.4/MWh, and each extra hour-matched MWh from 40% to 90% costs "
             "US$50 with EEF against US$85 with the battery. So EEF is the cheapest way to buy hourly matching; whether a "
             "grid should pay for hourly matching is a policy choice that RQ3 maps.",
             push="Grid room is not hypothetical: New Jersey's 2026 law makes data centers pay for the grid capacity they "
                  "use, and the Saudi summer evening is where the margin is thinnest.",
             why="the cost build-up (slide 41) makes the thin margin visible; better to own it."),
          qa("F7", "Why does the battery cost US$38.7 M in one table and US$36.7 M in another?", ["Possible"],
             "Table IV of Paper 2 uses the same PV, equal to annual use, for every option: the battery then needs 13.2 MWh "
             "per MW, US$38.7 M a year per 100 MW. In the cost comparison each option picks its cheapest design: for the "
             "battery that is 12.5 MWh per MW with PV 25% larger, US$36.7 M. Using the cheaper battery favors storage, so "
             "EEF's advantage in the cost slides is conservative."),
          qa("F5", "Who pays whom?", ["Possible"],
             "The data center pays the tariff for all its consumption, as today, plus the EEF fee per kWh shifted, and it "
             "sponsors the PV. The single buyer buys all the PV under a power purchase agreement. The aggregator pays the "
             "loads per kWh shifted. Grid purchases, US$42.0 M a year per 100 MW, are the same in all configurations.")]

story += [P("G.  Grid and implementation", "h2"),
          qa("G1", "The loads may be on the coast and the data center in Riyadh. What about the network?", ["Likely"],
             "Not modeled yet; it is a stated limitation and the core of RQ4, with a zonal model of the Saudi grid. Flows do "
             "change: at night the loads reduce elsewhere while the data center draws, and at midday the loads absorb PV the "
             "grid must deliver. If a corridor is congested, contracts can be limited to loads in the same zone as the data "
             "center or the PV."),
          qa("G2", "How would this work in the single-buyer market? Is it allowed today?", ["Likely"],
             "The single buyer makes it simpler: SPPC already buys all PV under purchase agreements, so no wheeling or retail "
             "competition is needed. What is missing is an aggregator licence, a baseline and verification standard, and "
             "hourly certificates, which SERA could add within today's structure. The proposal defines six contracts linking "
             "the actors."),
          qa("G3", "Would it work in Texas (ERCOT)?", ["Possible"],
             "Yes. It needs PV sold to the grid, loads that can be contracted, and hourly verification. In ERCOT a data center "
             "can buy a PV purchase agreement and contract flexibility through an aggregator or retail provider, and Texas "
             "already has large flexible industrial loads. The market design differs, with prices every 15 minutes, so the "
             "value of shifting and the contracts change. Contracts for liberalized markets are part of RQ3."),
          qa("G4", "Explain the 45-MW evening result.", ["Possible"],
             "It is the mean load added on summer evenings, June to September, 18:00–02:00, at 90%. A 6-GW campus on grid "
             "supply alone adds 6,000 MW "
             "to the summer evening, 7.8% of the 2025 peak of 77.1 GW and nearly half of the 13-GW margin; under EEF it adds "
             "about 45 MW, because the loads reduce by the data center's load in those hours. This effect is physical "
             "today."),
          qa("G5", "If many data centers adopt EEF, won't flexibility get expensive?", ["Likely"],
             "Yes, and the planning model does not capture that beyond the pool cap: it uses one price. As more data centers "
             "compete, the cheapest flexibility is used first and the price rises along a supply curve. RQ4 models several "
             "data centers sharing one pool, with 25–100% of it usable, and finds the best mix beyond saturation, including "
             "storage and PV oversizing. A first estimate puts saturation at 0.9–19 GW of data centers."),
          qa("G6", "Two announced projects would use half of the flexibility pool. Doesn't that limit EEF?",
             ["Likely"],
             "It is exactly why RQ4 exists. HEXAGON needs 974 MW and the full Oxagon campus 2.35 GW, together 3.3 GW: "
             "47% of the low estimate of the pool (7.1 GW) and 11% of the high one (29.9 GW). If only half of the low "
             "estimate can be contracted, the two projects alone nearly use it up. So the binding question at national "
             "scale is not cost but the pool and its usable share. RQ4 models data centers sharing one pool and the best mix "
             "beyond it, EEF with storage, and the phasing helps: Oxagon's first phase needs only 564 MW.")]

story += [P("H.  Proposed work, timeline and contributions", "h2"),
          qa("H1", "What is new in RQ2 compared with a standard MPC paper?", ["Likely"],
             "Standard MPC papers control a resource for the grid or for a price. RQ2 controls external loads for one "
             "consumer's hourly matching under a credit rule, where matching counts only if the absorbed PV and the "
             "reduction are verified for the same loads in the same day. The question is how much of the planning bound "
             "survives forecast errors and partial delivery, and how to split day-ahead and intraday decisions."),
          qa("H2", "Do you have data for real loads?", ["Likely"],
             "That is a real risk. The plan is to use published plant characteristics (desalination capacities and "
             "product-water storage, district-cooling plants with thermal storage) and to seek operating data through "
             "KAPSARC or the operators. If plant data are not available, I will use profiles calibrated to published "
             "capacities and state it."),
          qa("H3", "Can you finish RQ2–RQ4 by October 2027, and will you publish them?", ["Likely"],
             "Yes. Journal publication is not required before graduation, so the work goes into the dissertation, and the "
             "time is enough. The models and data pipeline are built, and RQ2 extends the existing program: RQ2 from January "
             "to May, RQ3 from April to July, RQ4 from June to August, and writing from July, with the defense in October. "
             "Each RQ has a core that goes into the dissertation and an extension that does not block the defense "
             "(slide 75). "
             "After graduation I plan journal versions, starting with an extended Paper 2 with the ten-year, NEOM and size "
             "analyses.",
             push="If the committee would like a submission before the defense, the extended Paper 2 is the first candidate, "
                  "because most of its new analyses are already done."),
          qa("H4", "What if the TPEC papers are rejected?", ["Possible"],
             "The work stands on its own, and the reviews would improve it. I would resubmit an extended version with the "
             "ten-year, NEOM and size analyses."),
          qa("H5", "In short: what are your contributions, and what has RQ1 answered?", ["Certain"],
             "RQ1 is answered for planning: EEF is defined, with actors, contracts and an hourly accounting rule; and at 90% "
             "it gives grid reliability, the battery's hourly-accounted emissions, and a lower cost than storage whenever "
             "flexibility costs less than about US$0.09 per kWh shifted, at both sites, over ten years, from about 8 MW to "
             "3.5–4.5 GW. Against annual matching it wins only where grid room or hourly carbon is valued, and its physical "
             "carbon gain needs a midday PV surplus. The full contribution adds control under uncertainty (RQ2), "
             "conditions, contracts and accounting (RQ3), and the limits and physical emissions at national scale (RQ4)."),
          qa("H6", "What if RQ2 shows matching drops a lot under uncertainty?", ["Possible"],
             "Then the result is still useful: it tells how much margin in contracted power or forecast quality is needed, "
             "and the worst case stays annual matching with grid reliability. The planning model can size the contract with "
             "that margin directly."),
          qa("H7", "What is the single biggest weakness of your work?", ["Likely"],
             "Two linked points. Against annual matching, EEF pays off only where grid room or hourly carbon claims are "
             "valued, and physically it equals annual matching on today's grid. And the cost of real flexibility is "
             "unknown. I show both as conditions, the value map and the physical-emission check, instead of hiding them; "
             "RQ3 measures the cost and RQ4 the marginal emissions.",
             why="a classic closing question; a calm, specific answer scores well.")]

# ================================================================== pitfalls and numbers
story += [P("8   What not to say", "h1")] + bullets([
    "Do not say the papers are accepted: they are <b>under review</b>.",
    "Do not claim a physical emission cut over annual matching today; say 'hourly-accounted, the same metric as "
    "storage; physical gain once midday emissions fall below 95% of the night's'.",
    "Do not say EEF is always cheaper than annual matching; say 'cheaper where grid room or hourly carbon is valued'.",
    "Do not say the New Jersey law creates a flexibility program; it makes data centers pay for grid capacity.",
    "Do not say you modeled the real HEXAGON or Oxagon designs, or that SDAIA or DataVolt took part; say 'applied to "
    "the announced sizes, with public specifications only'.",
    "Do not present US$0.05 per kWh as a known price; the result is the break-even.",
    "Do not describe the flexible-load pool as guaranteed; it is an estimate (7.1–29.9 GW).",
    "Do not describe the cases as '100-MW cases'; say 'per MW, from 0.1 MW to 6 GW'.",
    "Do not promise journal papers before the defense; say journal versions are planned after graduation.",
    "If you do not know: 'I have not analyzed that yet; it fits in RQx, and I expect ...'. Do not guess numbers."])

story += [KeepTogether([P("9   Key numbers", "h1"),
          grid([["Quantity (90% target, per MW of data center unless stated)", "Riyadh", "NEOM"],
                ["PV, MWp per MW", "4.77", "5.85 (4.68 × 1.25)"],
                ["Annual matching alone", "40.4%", "41.5%"],
                ["EEF ceiling with PV = annual use", "91.2%", "89.5%"],
                ["Flexibility for 60 / 80 / 90%", "0.63 / 1.40 / 2.03 MW", "0.58 / 1.34 / 1.57 MW"],
                ["Battery for 60 / 80 / 90%", "5.0 / 10.3 / 13.2 MWh", "4.7 / 10.0 / 12.2 MWh"],
                ["Cost per 100 MW at 90%: EEF vs. battery", "US$21.7 vs. 38.7 M/yr (56%)", "US$20.9 vs. 35.9 M/yr (58%)"],
                ["Break-even price (range)", "US$0.089 (0.051–0.146)/kWh", "US$0.086 (0.052–0.141)/kWh"],
                ["Total cost above tariff, US$/MWh: grid / AM / battery / EEF", "42.7 / 31.2 / 45.5 / 28.0",
                 "42.7 / 30.9 / 44.5 / 27.8"],
                ["EEF beats AM if flexibility ≤ / grid room ≥ / carbon ≥", "US$56/MWh, 97/kW-yr, 39/t",
                 "US$56.5/MWh, 96.5/kW-yr, 39/t"],
                ["EEF beats battery if flexibility ≤ (low / mid / high)", "US$51 / 85 / 139 per MWh", "US$51 / 85 / 140 per MWh"],
                ["Emissions per 100 MW, hourly accounting: grid / AM / 90%", "498 / 296 / 49.8 kt", "498 / 291 / 49.8 kt"],
                ["Physical today (r = 1), kg/MWh: AM / EEF / battery", "0 / 15 / 31", "crossover r = 0.95"],
                ["Summer-evening load added per 100 MW: EEF / battery", "0.7 / 4.1 MW", "5.9 / 4.8 MW"],
                ["No-forecast rule, ten years (gap to plan)", "83.7–87.3% (2.3–2.7 pts)", "87.0–88.3% (1.8–2.1 pts)"],
                ["Size limits: fee US$0.1–1 M; 25–100% of 7.1 GW", "3.3–33 MW; 0.87–3.5 GW", "3.4–34 MW; 1.1–4.5 GW"],
                ["Announced project", "HEXAGON, 480 MW", "Oxagon, 360 MW / 1.5 GW"],
                ["Flexibility, or battery", "974 MW, or 6.3 GWh", "564 MW / 2.35 GW, or 4.4 / 18.3 GWh"],
                ["Matching cost, EEF vs. battery (US$ M/yr)", "104 vs. 186", "75 vs. 129 / 313 vs. 539"],
                ["Share of the 7.1-GW pool", "14%", "8% / 33% (both projects: 47%)"],
                ["EEF is the best option (target)", "85–99.5%", "85–99.5%"],
                ["EEF is the cheapest (size, low pool 7.1 GW)", "≈ 8 MW to ≈ 3.5 GW", "≈ 8.5 MW to ≈ 4.5 GW"],
                ["Ten weather years", "90% in 9 of 10 years*", "89.0–90.2% every year"]],
               [3.2, 1.85, 1.85]),
          Spacer(1, 4),
          P("* With the PV sized on the ten-year mean + 5% (contract 1.83–2.41 MW per MW). Saudi grid: peak 77.1 GW (2025), "
            "about 90 GW installed, 13-GW margin; a 6-GW campus adds 6,000 MW on summer evenings on grid supply (7.8% of the "
            "peak) and about 45 MW under EEF. Tariff US$0.048/kWh; emission factor 0.568 kg CO<sub>2</sub>/kWh; battery "
            "US$124/207/338 per kWh (NREL ATB 2025); flexible-load pool 7.1–29.9 GW (KAPSARC); national data-center target "
            "1.5 GW by 2030.", "why")])]

doc = SimpleDocTemplate(str(OUT), pagesize=letter, leftMargin=0.8 * inch, rightMargin=0.8 * inch, topMargin=0.75 * inch,
                        bottomMargin=0.8 * inch, title="EEF prelim: mock committee review and expected questions",
                        author="Ali Awad Nasser")
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print("wrote", OUT)
