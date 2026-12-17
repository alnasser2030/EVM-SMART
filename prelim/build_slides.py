"""PhD preliminary examination slides (40 slides, 16:9) on the Texas A&M template. Run from the repository root:

    python3 prelim/make_slide_figures.py
    python3 prelim/build_slides.py
    soffice --headless --convert-to pdf --outdir prelim prelim/EEF_prelim_Nasser.pptx

Template: prelim/template/tamu_template.pptx (the Texas A&M slide masters used in Prof. Ehsani's group, with no slides).
Order as in prelim talks in Prof. Ehsani's group: introduction, outline, statement of the problem (background, prior
state of the art and its limitations, the gap, research questions), the new concept, what has been done so far, what
remains to be done, conclusion. Style as in the group: short topic titles, spoken first-person text ("This work is
about...", "So, we want..."), each prior method with its limitations, a "Challenge" slide before the new concept,
key numbers in callout boxes on the results; real figures from the model, native (editable) tables, no appendix.
"""
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

HERE = Path(__file__).resolve().parent
FIG = HERE / "figs"
OUT = HERE / "EEF_prelim_Nasser.pptx"
TEMPLATE = HERE / "template" / "tamu_template.pptx"

FONT = "Calibri"
MAROON = RGBColor(0x50, 0x00, 0x00)
DARK = RGBColor(0x33, 0x33, 0x33)
GRAY = RGBColor(0x70, 0x73, 0x73)
MID = RGBColor(0x59, 0x59, 0x59)
RULE = RGBColor(0xD0, 0xD0, 0xD0)
TINT = RGBColor(0xF4, 0xEA, 0xEA)          # light maroon tint for the one highlighted cell or column
PALE = RGBColor(0xF5, 0xF5, 0xF5)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
ON_MAROON = RGBColor(0xE8, 0xD3, 0xD3)    # light text on maroon
FADED = RGBColor(0x85, 0x40, 0x40)        # inactive progress marks on maroon
NAME = "Ali Awad Nasser"
TOTAL = 40

prs = Presentation(str(TEMPLATE))
assert round(Emu(prs.slide_width).inches, 2) == 13.33 and round(Emu(prs.slide_height).inches, 2) == 7.5
LAYOUT_TITLE = prs.slide_layouts.get_by_name("Title Slide")        # maroon photo with the A&M logo
LAYOUT_CONTENT = prs.slide_layouts.get_by_name("Title and Content")  # white, maroon title bar with the A&M logo
LAYOUT_CLOSE = prs.slide_layouts.get_by_name("Title Only")          # campus photo, white panel, A&M logo
cp = prs.core_properties
cp.author = cp.last_modified_by = NAME
cp.title = "External Energy Flexibility: PhD Preliminary Examination"
count = 0


# ------------------------------------------------------------------ helpers
def _run(p, text, size, color, bold=False, italic=False):
    r = p.add_run()
    r.text = text
    f = r.font
    f.name, f.size, f.bold, f.italic = FONT, Pt(size), bold, italic
    f.color.rgb = color
    return r


def _bullet(p, color=GRAY, indent=0.3):
    pPr = p._p.get_or_add_pPr()
    pPr.set("marL", str(int(Inches(indent))))
    pPr.set("indent", str(-int(Inches(indent))))
    clr = etree.SubElement(pPr, qn("a:buClr"))
    etree.SubElement(clr, qn("a:srgbClr")).set("val", str(color))
    etree.SubElement(pPr, qn("a:buFont")).set("typeface", "Arial")
    etree.SubElement(pPr, qn("a:buChar")).set("char", "•")


def text(slide, x, y, w, h, paras, size=20, color=DARK, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
         space=8, bullets=False, line=1.0):
    """paras: list of str or of lists of (text, dict) runs."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.02)
    tf.margin_top = tf.margin_bottom = Inches(0.02)
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(space)
        p.line_spacing = line
        runs = [(para, {})] if isinstance(para, str) else para
        for t, o in runs:
            _run(p, t, o.get("size", size), o.get("color", color), o.get("bold", False), o.get("italic", False))
        if bullets:
            _bullet(p)
    return tb


def _nostyle(shape):
    st = shape._element.find(qn("p:style"))
    if st is not None:
        shape._element.remove(st)


def _plain(shape, fill=None, line=None, width=1.0):
    st = shape._element.find(qn("p:style"))
    if st is not None:
        shape._element.remove(st)
    if fill is None:
        shape.fill.background()
    else:
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(width)


def box(slide, x, y, w, h, paras, fill=None, line=None, size=16, color=DARK, align=PP_ALIGN.LEFT,
        anchor=MSO_ANCHOR.TOP, width=1.0, shape=MSO_SHAPE.RECTANGLE, pad=0.12, space=4):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    _plain(s, fill, line, width)
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = 0.06
    tf = s.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(pad)
    tf.margin_top = tf.margin_bottom = Inches(pad * 0.7)
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(space)
        runs = [(para, {})] if isinstance(para, str) else para
        for t, o in runs:
            _run(p, t, o.get("size", size), o.get("color", color), o.get("bold", False), o.get("italic", False))
    return s


def arrow(slide, x1, y1, x2, y2, color=GRAY, width=1.75):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    _nostyle(c)
    c.line.color.rgb = color
    c.line.width = Pt(width)
    ln = c.line._get_or_add_ln()
    etree.SubElement(ln, qn("a:tailEnd")).attrib.update({"type": "triangle", "w": "med", "len": "med"})
    return c


def hline(slide, x1, x2, y, color=RULE, width=0.75):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y), Inches(x2), Inches(y))
    _nostyle(c)
    c.line.color.rgb = color
    c.line.width = Pt(width)
    return c


def picture(slide, name, x, y, w=None, h=None):
    kw = {}
    if w:
        kw["width"] = Inches(w)
    if h:
        kw["height"] = Inches(h)
    return slide.shapes.add_picture(str(FIG / name), Inches(x), Inches(y), **kw)


def _fill_ph(ph, lines, size, color=WHITE, bold=True, align=None, anchor=None):
    tf = ph.text_frame
    tf.clear()
    tf.word_wrap = True
    if anchor is not None:
        tf.vertical_anchor = anchor
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        if align is not None:
            p.alignment = align
        r = _run(p, line, size, color, bold=bold)
        r.font._rPr.set("spc", "0")          # the template's subtitle style adds wide letter spacing


def _drop_placeholders(slide, keep):
    for ph in list(slide.placeholders):
        if ph.placeholder_format.idx not in keep:
            ph._element.getparent().remove(ph._element)


def new_slide(title, section=None):
    """Content slide: the title sits in the template's maroon bar; the body starts below 1.4 in."""
    global count
    count += 1
    s = prs.slides.add_slide(LAYOUT_CONTENT)
    _drop_placeholders(s, keep={0})
    _fill_ph(s.shapes.title, [title], 24, anchor=MSO_ANCHOR.MIDDLE)
    text(s, 0.6, 7.03, 8.0, 0.3, [f"{NAME}  ·  PhD Preliminary Examination  ·  Texas A&M University"], size=10, color=GRAY, space=0)
    text(s, 11.73, 7.03, 1.0, 0.3, [f"{count} / {TOTAL}"], size=10, color=GRAY, align=PP_ALIGN.RIGHT, space=0)
    return s


def source(slide, t):
    text(slide, 0.6, 6.68, 12.1, 0.3, [t], size=10.5, color=GRAY, space=0)


def maroon_slide(title, sub=None, title_size=40):
    """Title, section and closing slides on the template's maroon layout."""
    global count
    count += 1
    s = prs.slides.add_slide(LAYOUT_TITLE)
    _drop_placeholders(s, keep={0, 1} if sub else {0})
    _fill_ph(s.shapes.title, [title], title_size, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    if sub:
        _fill_ph(s.placeholders[1], sub, 20, color=ON_MAROON, bold=False, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.TOP)
    return s


PARTS = [("Statement of the problem", ["AI data centers and the Saudi grid", "Prior state of the art and its limitations",
                                       "The gap and the research questions"]),
         ("Our new concept: External Energy Flexibility", ["How EEF works: one day, three layers, hourly accounting",
                                                          "Methodology: the planning model and the case study"]),
         ("What we have done so far", ["My earlier work", "Results for Riyadh and NEOM over ten weather years"]),
         ("What remains to be done", ["Chapters 4, 5 and 6", "Implementation in Saudi Arabia, and the timeline"]),
         ("Conclusion", ["Conclusions and expected contributions"])]


def callout(slide, x, y, w, h, paras, size=18):
    """Key result in a maroon box, as the group places key numbers on its result slides."""
    return box(slide, x, y, w, h, [[(t, {"bold": True, "color": WHITE})] if isinstance(t, str) else t for t in paras],
               fill=MAROON, size=size, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, pad=0.16,
               shape=MSO_SHAPE.ROUNDED_RECTANGLE)


def closing_slide(title, sub):
    global count
    count += 1
    s = prs.slides.add_slide(LAYOUT_CLOSE)
    _drop_placeholders(s, keep={0})
    _fill_ph(s.shapes.title, [title], 40, color=MAROON, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    r = s.shapes.title.text_frame.add_paragraph()
    r.alignment = PP_ALIGN.CENTER
    _run(r, sub, 22, GRAY)
    return s


def divider(k):
    """Section slide, as in the group's prelim talks: the section title alone on the maroon layout."""
    return maroon_slide(PARTS[k - 1][0])


def _cell_xml(cell, fill, top=None, bottom=None):
    tcPr = cell._tc.get_or_add_tcPr()
    for child in list(tcPr):
        tcPr.remove(child)
    for side, spec in (("L", None), ("R", None), ("T", top), ("B", bottom)):
        ln = etree.SubElement(tcPr, qn(f"a:ln{side}"))
        if spec is None:
            ln.set("w", "0")
            etree.SubElement(ln, qn("a:noFill"))
        else:
            wpt, col = spec
            ln.set("w", str(int(Pt(wpt))))
            sf = etree.SubElement(ln, qn("a:solidFill"))
            etree.SubElement(sf, qn("a:srgbClr")).set("val", str(col))
    if fill is None:
        etree.SubElement(tcPr, qn("a:noFill"))
    else:
        sf = etree.SubElement(tcPr, qn("a:solidFill"))
        etree.SubElement(sf, qn("a:srgbClr")).set("val", str(fill))


def table(slide, x, y, widths, rows, size=15, row_h=0.46, header=True, hl_col=None, hl_row=None, bold_col0=False,
          align_cols=None, color_fn=None, head_h=None):
    nr, nc = len(rows), len(rows[0])
    shp = slide.shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(sum(widths)), Inches(row_h * nr))
    tbl = shp.table
    tblPr = tbl._tbl.tblPr
    tblPr.set("firstRow", "0"); tblPr.set("bandRow", "0")
    sid = tblPr.find(qn("a:tableStyleId"))
    if sid is None:
        sid = etree.SubElement(tblPr, qn("a:tableStyleId"))
    sid.text = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"          # No Style, No Grid
    for j, w in enumerate(widths):
        tbl.columns[j].width = Inches(w)
    for i in range(nr):
        tbl.rows[i].height = Inches(head_h if (head_h and i == 0) else row_h)
        for j in range(nc):
            c = tbl.cell(i, j)
            val = rows[i][j]
            is_head = header and i == 0
            fill = None
            if hl_col is not None and j == hl_col and not is_head:
                fill = TINT
            if hl_row is not None and i == hl_row:
                fill = TINT
            top = (1.25, DARK) if i == 0 else None
            bottom = (1.25, DARK) if (i == nr - 1 or is_head) else (0.5, RULE)
            _cell_xml(c, fill, top=top, bottom=bottom)
            c.margin_left = c.margin_right = Inches(0.08)
            c.margin_top = c.margin_bottom = Inches(0.03)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf = c.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = (align_cols[j] if align_cols else (PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER))
            col = DARK
            if color_fn:
                col = color_fn(i, j, val) or DARK
            bold = is_head or (bold_col0 and j == 0) or (hl_row is not None and i == hl_row)
            if hl_col is not None and j == hl_col and is_head:
                col = MAROON
            _run(p, str(val), size, GRAY if is_head and col == DARK else col, bold=bold)
    return shp


def mark_color(i, j, v):
    if isinstance(v, str) and v.startswith("✗"):
        return MAROON
    return None


# ================================================================== Title
s = maroon_slide("External Energy Flexibility",
                 ["A Smart-Grid Supply Framework for Inflexible AI Data Centers",
                  "Balancing Reliability, Cost and Sustainability"], title_size=40)
text(s, 0.75, 5.85, 8.0, 1.3,
     [[(NAME, {"bold": True, "color": WHITE, "size": 16})], "Advisor: Prof. Mehrdad Ehsani",
      "Department of Electrical and Computer Engineering (ECEN)", "PhD Preliminary Examination  ·  Spring 2027"],
     size=13, color=ON_MAROON, space=1)

# ================================================================== Introduction
s = new_slide("Introduction")
text(s, 0.9, 1.75, 11.6, 4.8,
     ["This work is about a new way to give AI data centers clean energy in every hour: by contracting the flexibility "
      "of other loads on the grid",
      "In this presentation, I will state the problem, review the prior state of the art, present External Energy "
      "Flexibility (EEF), and compare it with grid supply, annual matching and batteries",
      "The case study is Saudi Arabia: Riyadh and NEOM",
      "I will close with what remains to be done before the final defense in October 2027"],
     size=24, color=DARK, bullets=True, space=20)

# ================================================================== Outline
s = new_slide("Outline of the Presentation")
cols = [(0.6, [0, 1]), (6.85, [2, 3, 4])]
for x, ks in cols:
    y = 1.6
    for k in ks:
        head, subs = PARTS[k]
        box(s, x, y, 5.9, 0.52, [[(f"{k + 1}   {head}", {"bold": True, "color": WHITE})]], fill=MAROON, size=18,
            anchor=MSO_ANCHOR.MIDDLE, pad=0.14)
        text(s, x + 0.15, y + 0.6, 5.7, 0.4 * len(subs), subs, size=16.5, color=DARK, bullets=True, space=4)
        y += 0.6 + 0.4 * len(subs) + 0.42

SEC = "Statement of the problem"
divider(1)
# ================================================================== Problem statement
s = new_slide("Statement of the Problem", SEC)
rows3 = [("Need", "A grid-connected AI data center is a constant load. It needs clean energy in every hour, with grid "
                  "reliability and at low cost."),
         ("Today", "Annual certificates are clean on paper only (40% of hours). A battery can match every hour but needs "
                   "1,320 MWh per 100 MW at 90%. The data center itself can shift only about 6% of its power."),
         ("Missing", "Large flexible loads on the grid could absorb the PV at noon and step back at night, but their "
                     "flexibility is bought only for system services and capacity.")]
for k, (a, b) in enumerate(rows3):
    y = 1.55 + k * 1.0
    text(s, 0.6, y, 1.7, 0.5, [a], size=19, color=MAROON)
    s.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True
    text(s, 2.3, y, 10.4, 0.95, [b], size=18, color=DARK)
box(s, 0.6, 4.75, 12.1, 1.45,
    [[("Problem:  ", {"bold": True, "color": MAROON}),
      ("no framework lets an inflexible data center use the flexibility of other grid loads for its own verifiable "
       "hourly clean supply, without storage and without reducing its reliability.", {"color": DARK})]],
    fill=TINT, line=None, size=20, anchor=MSO_ANCHOR.MIDDLE, pad=0.25)

# ================================================================== 3
s = new_slide("AI Data Centers: Large Loads That Never Rest", SEC)
picture(s, "f03_flat_load.png", 0.55, 1.45, w=7.4)
facts = [("415 → 945 TWh", "data centers worldwide, 2024 → 2030"),
         ("2.8 → 10–42 TWh", "data centers in Saudi Arabia, 2024 → 2030, with about 1.5 GW of capacity targeted"),
         ("≈ 6%", "of an AI facility's power can be curtailed at once")]
for k, (a, b) in enumerate(facts):
    y = 1.6 + k * 1.62
    text(s, 8.45, y, 4.3, 0.6, [a], size=30, color=MAROON)
    s.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True
    text(s, 8.45, y + 0.62, 4.3, 0.9, [b], size=16, color=MID)
source(s, "IEA, Energy and AI (2025); KAPSARC (2026); Saudi data-center strategy; 155,410-GPU production trace (arXiv 2609.05406). "
          "Chart: Riyadh, 15 July, PVGIS-SARAH3.")

# ================================================================== 4
s = new_slide("The Saudi Grid at the Summer Peak", SEC)
picture(s, "f04_saudi_peak.png", 0.55, 1.45, w=7.4)
facts = [("≈ 3 GW a year", "average growth of the summer peak, 2020–2025"),
         ("7.8% of the peak", "what one 6-GW data-center campus would add on summer evenings if supplied by the grid alone")]
for k, (a, b) in enumerate(facts):
    y = 1.75 + k * 2.0
    text(s, 8.45, y, 4.3, 0.6, [a], size=30, color=MAROON)
    s.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True
    text(s, 8.45, y + 0.62, 4.3, 1.2, [b], size=16, color=MID)
source(s, "Peaks 2020–2024: KAPSARC (2026); 2025 record: MEES (May 2026); installed capacity: Vision 2030 data. "
          "Margin = capacity − peak.")

# ================================================================== 5
s = new_slide("Today's Supply Options and Their Limitations", SEC)
rows = [["Supply option", "Reliability", "Low cost", "Clean every hour"],
        ["Grid supply", "✓  grid", "✓  tariff", "✗  0%"],
        ["Annual matching (certificates)", "✓  grid", "✓  low", "✗  40% of hours"],
        ["PV + battery", "✓  grid", "✗  1,320 MWh battery at 90%", "✓"],
        ["Data-center flexibility", "✓", "✓", "✗  only ≈ 6% is flexible"],
        ["On-site microgrid", "◐  sized for it", "✗  storage, hydrogen", "✓  but capped at 50 MW per site"]]
table(s, 0.6, 1.6, [3.6, 2.2, 3.1, 3.2], rows, size=17, row_h=0.62, bold_col0=True, color_fn=mark_color)
text(s, 0.6, 5.65, 12.1, 0.5, ["The three pillars must hold at the same time. None of today's options delivers all three."],
     size=19, color=DARK)
source(s, "Nasser and Ehsani, TPEC 2027 review (under review); SERA self-consumption framework (Nov 2026 update).")

# ================================================================== What is known
s = new_slide("Prior State of the Art: What Is Known", SEC)
rows = [["Research stream", "What is known", "What it does not cover"],
        ["A   Internal data-center flexibility",
         "Data centers can shift or curtail part of their load, but an AI facility can cut only about 6% of its power at once "
         "(Li 2026; Khanal et al. 2026)",
         "Too small to give a constant load clean supply every hour"],
        ["B   Hourly clean-energy matching",
         "Annual certificates overstate clean supply (Xu et al. 2024; Bjørn et al. 2022); hourly matching with generation and "
         "storage costs more as the share nears 100% (Riepin and Brown 2024)",
         "Uses only the buyer's own supply and storage"],
        ["C   Flexibility of other grid loads",
         "Desalination, cooling, pumping and industry can shift load: 7.1–29.9 GW in Saudi Arabia by 2030 (KAPSARC 2026)",
         "Bought only for system services and capacity, not for a consumer's hourly clean supply"]]
L = PP_ALIGN.LEFT
table(s, 0.6, 1.5, [3.0, 5.55, 3.55], rows, size=16.5, row_h=1.12, bold_col0=True, align_cols=[L, L, L], head_h=0.48)
text(s, 0.6, 5.85, 12.1, 0.5, ["Each part exists on its own. No study combines external flexibility with PV for an inflexible data center."],
     size=18, color=DARK)
source(s, "Chapter 2: 53 studies from 1,365 records (Crossref, IEEE Xplore, Semantic Scholar, arXiv, 2010–2026); "
          "Nasser and Ehsani, TPEC 2027 (under review).")

# ================================================================== 9 Closest studies
s = new_slide("Closest Studies and Their Limitations", SEC)
rows = [["Study", "Data center", "Means of matching or flexibility", "Reliability", "Cost", "Hourly", "Grid"],
        ["Riepin et al.", "Flexible", "Renewables, storage, own shifting", "–", "✓", "✓", "◐"],
        ["Xu et al.", "Large buyers", "Clean supply, storage, own demand response", "◐", "✓", "✓", "✓"],
        ["Hwang et al.", "Fixed load", "PV, wind, battery, certificates", "◐", "✓", "✓", "–"],
        ["Ludkovski et al.", "Fixed load", "Solar and wind PPA portfolio", "–", "✓", "✓", "–"],
        ["Yang et al.", "Flexible", "Co-located desalination, PV, storage", "–", "✓", "–", "◐"],
        ["Khanal et al.", "Firm or flexible", "Own shifting and curtailment", "◐", "✓", "–", "✓"],
        ["EEF (this work)", "Inflexible AI", "External loads by contract; PV sold to the grid", "✓", "✓", "✓", "✓"]]
L, C = PP_ALIGN.LEFT, PP_ALIGN.CENTER
table(s, 0.6, 1.5, [2.2, 1.75, 4.15, 1.35, 0.85, 0.95, 0.85], rows, size=15.5, row_h=0.52, bold_col0=True, hl_row=7,
      align_cols=[L, L, L, C, C, C, C])
text(s, 0.6, 5.85, 12.1, 0.4, ["✓ covered     ◐ partly, or only at system level     – not covered"], size=14, color=GRAY)
source(s, "Full comparison: Nasser and Ehsani, TPEC 2027 review (under review), Table III.")

# ================================================================== 10 Gap 2x2
s = new_slide("Challenge", SEC)
cx, cy, cw, ch = 3.55, 1.95, 4.45, 1.55
text(s, cx, 1.5, cw, 0.4, ["No external flexibility"], size=16, color=GRAY, align=PP_ALIGN.CENTER)
text(s, cx + cw + 0.15, 1.5, cw, 0.4, ["External flexibility"], size=16, color=GRAY, align=PP_ALIGN.CENTER)
text(s, 0.6, cy, 2.75, ch, ["No PV"], size=16, color=GRAY, align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)
text(s, 0.6, cy + ch + 0.15, 2.75, ch, ["PV sized to", "annual use"], size=16, color=GRAY, align=PP_ALIGN.RIGHT,
     anchor=MSO_ANCHOR.MIDDLE, space=0)
cells = [((0, 0), "Grid only", "Not clean; adds its full load to the peak", PALE, DARK),
         ((0, 1), "Capacity-only schemes, 2026", "Google–Voltus in PJM; New Jersey law. Grid room, but not clean", PALE, DARK),
         ((1, 0), "Annual matching", "Clean on paper: 40% of hours", PALE, DARK),
         ((1, 1), "EEF (this work)", "Clean every hour, grid room and grid reliability", MAROON, WHITE)]
for (r, c), a, b, fill, col in cells:
    box(s, cx + c * (cw + 0.15), cy + r * (ch + 0.15), cw, ch,
        [[(a, {"bold": True, "size": 19, "color": col})], [(b, {"size": 15.5, "color": col if col == WHITE else MID})]],
        fill=fill, anchor=MSO_ANCHOR.MIDDLE, align=PP_ALIGN.CENTER, pad=0.2, space=6)
text(s, 0.6, 5.35, 12.1, 0.9,
     [[("So, the data center needs both: the PV gives clean energy at the wrong hours, and flexibility outside the data "
        "center gives the timing. ", {}), ("No one has combined them.", {"bold": True, "color": MAROON})]], size=19, color=DARK)
source(s, "Google–Voltus 'Bring Your Own Capacity' agreement, PJM (June 2026); New Jersey Data Center Fair Share Act, P.L. 2026, c.32 (July 2026).")

# ================================================================== Research questions
s = new_slide("Research Questions", SEC)
box(s, 0.6, 1.45, 12.1, 1.05,
    [[("Main question:  ", {"bold": True, "color": MAROON}),
      ("How can External Energy Flexibility give a grid-connected, constant-load AI data center hourly clean supply "
       "with grid reliability and at minimum cost?", {"italic": True})]],
    fill=PALE, size=19, anchor=MSO_ANCHOR.MIDDLE, pad=0.2)
rows = [["", "Sub-question", "Chapter", "Status"],
        ["RQ1", "How can EEF be defined (actors, contracts, hourly accounting), and how does it compare with grid supply, "
                "annual matching and storage on reliability, cost and emissions?", "3", "Preliminary results"],
        ["RQ2", "How should EEF be controlled in operation, and how much matching survives forecast errors and partial "
                "delivery by the loads?", "4", "Proposed"],
        ["RQ3", "Under what conditions does EEF cost less than storage, and which contracts and accounting rule make it work?",
         "5", "Proposed"],
        ["RQ4", "At what scale does external flexibility run out, and what supply mix is best beyond it?", "6", "Proposed"]]
table(s, 0.6, 2.75, [0.85, 8.25, 1.1, 1.9], rows, size=15.5, row_h=0.72, bold_col0=True,
      align_cols=[PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.CENTER],
      color_fn=lambda i, j, v: MAROON if (j == 0 and i > 0) else None)
source(s, "Chapter 2 (literature review) is complete; Chapter 3 holds the preliminary results.")

SEC = "Our new concept: External Energy Flexibility"
divider(2)
# ================================================================== The concept
s = new_slide("External Energy Flexibility (EEF)", SEC)
text(s, 0.9, 1.6, 11.6, 1.7,
     ["So, we want clean supply in every hour for a data center that cannot be flexible itself, and without storage.",
      [("This entire work revolves around one idea: ", {}),
       ("the data center does not need to be flexible; other loads on the grid can be flexible for it.",
        {"bold": True, "color": MAROON})]],
     size=21, color=DARK, space=14)
text(s, 1.2, 3.45, 11.3, 2.2,
     ["The PV, sized to the data center's annual use, is sold to the grid",
      "Contracted flexible loads (desalination, district cooling, pumping, industry) absorb the PV at noon",
      "At night they step back by the data-center load, and the freed grid supply is credited to the data center, hour by hour"],
     size=20, color=DARK, bullets=True, space=10)
text(s, 0.9, 5.75, 11.6, 0.6, ["The data center never changes: the grid supplies it, so its reliability is the grid's."],
     size=20, color=DARK)

# ================================================================== 12 EEF in one day
s = new_slide("EEF Over One Day", SEC)
picture(s, "f12_eef_day.png", 0.5, 1.4, w=12.3)
text(s, 0.6, 6.2, 12.1, 0.45, ["The data center is never curtailed: its supply, and so its reliability, is the grid's."],
     size=18, color=DARK)
source(s, "Riyadh, 15 July; 100-MW data center, 477-MWp PV, 203 MW of contracted flexibility (90% design).")

# ================================================================== 13 Three layers
s = new_slide("EEF in Three Layers: Power, Control and Money", SEC)
picture(s, "f13_layers.png", 0.6, 1.45, w=12.1)
text(s, 0.6, 5.65, 12.1, 1.0,
     ["The control and data layer makes EEF a smart-grid service: the aggregator acts only on the flexible loads.",
      "Six contracts link the actors: supply, PV purchase, EEF service, flexibility, dispatch and settlement, registry."],
     size=16.5, color=DARK, bullets=True, space=6)

# ================================================================== 14 Accounting
s = new_slide("Hourly Accounting: Who Is Credited for What", SEC)
picture(s, "eq_cfe.png", 3.9, 1.5, h=1.0)
text(s, 1.2, 2.9, 11.0, 3.6,
     [[("min(Lₜ, Pₜ)", {"bold": True}), ("  PV output offset by the loads' reduction in the same hour", {})],
      [("mₜ", {"bold": True}), ("  night reduction by the flexible loads, metered against their baseline and credited to the data center", {})],
      "PV certificates go to the loads that absorb the PV, so nothing is counted twice",
      "If the loads fail to deliver, matching falls toward annual matching; the supply does not"],
     size=19, color=DARK, bullets=True, space=12)

# ================================================================== 15 Methodology
s = new_slide("Methodology", SEC)
stages = [("Data", "Hourly PV for 8,760 h (PVGIS-SARAH3, 2014–2023); tariff, PPA price, emission factor; battery costs"),
          ("Models", "Linear programs: least flexibility for a target, most matching for a contract; battery benchmark"),
          ("Experiments", "Four configurations; targets 42–99.9%; sizes 0.1 MW–1.5 GW; Riyadh and NEOM"),
          ("Evaluation", "Reliability, emissions, cost and grid impact; break-even price of flexibility"),
          ("Decisions", "When EEF wins, how to size it, and which Saudi rules it needs")]
bw, gap = 2.2, 0.27
for k, (a, b) in enumerate(stages):
    x = 0.6 + k * (bw + gap)
    box(s, x, 1.6, bw, 0.55, [[(a, {"bold": True, "color": WHITE})]], fill=MAROON, size=17, align=PP_ALIGN.CENTER,
        anchor=MSO_ANCHOR.MIDDLE, pad=0.05)
    box(s, x, 2.2, bw, 2.0, [b], fill=PALE, size=15, pad=0.14)
    if k < len(stages) - 1:
        arrow(s, x + bw + 0.03, 1.875, x + bw + gap - 0.03, 1.875)
text(s, 0.6, 4.65, 12.1, 1.5,
     [[("Tools  ", {"bold": True, "color": MAROON}), ("Python (NumPy, SciPy), the HiGHS linear-programming solver, the PVGIS API, Matplotlib", {})],
      [("Earlier work  ", {"bold": True, "color": MAROON}), ("genetic-algorithm sizing with MPC dispatch (INTELEC 2025); NSGA-II (TPEC 2026)", {})],
      [("Next  ", {"bold": True, "color": MAROON}), ("day-ahead scheduling with intraday MPC (Chapter 4); zonal network model (Chapter 6)", {})]],
     size=17, color=DARK, space=10)

# ================================================================== 16 LP
s = new_slide("The Planning Model: a Linear Program", SEC)
picture(s, "eq_lp.png", 0.75, 1.5, w=6.4)
text(s, 0.6, 4.55, 7.4, 2.0,
     [[("Why linear programming", {"bold": True, "color": MAROON})],
      "Global optimum, so the results are exact bounds",
      "A full year solves in seconds, so thousands of cases can be swept",
      "Each constraint is a physical or contractual limit"],
     size=17, color=DARK, space=7)
for p in s.shapes[-1].text_frame.paragraphs[1:]:
    _bullet(p)
sym = [("Pₜ, Lₜ", "PV output, data-center load"), ("uₜ, dₜ", "net up- and down-shift of the loads"),
       ("Sₜ", "energy shifted so far in the day"), ("Pᶠ", "contracted flexible power"),
       ("D, η", "shifting duration (8 h), efficiency (0.95)"), ("X", "hourly-matching target"),
       ("Battery", "same structure; minimize its energy E")]
for k, (a, b) in enumerate(sym):
    y = 1.6 + k * 0.62
    text(s, 8.55, y, 1.25, 0.5, [a], size=17, color=MAROON)
    s.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True
    text(s, 9.8, y, 3.0, 0.6, [b], size=15.5, color=MID)

# ================================================================== 17 Case and assumptions
s = new_slide("Case Study and Assumptions", SEC)
rows = [["", "Assumption"],
        ["Data center", "100 MW, constant, always on the grid; Riyadh, with NEOM as a second site"],
        ["PV plant", "477 MWp, fixed tilt, annual output equal to annual use; PVGIS-SARAH3"],
        ["Flexible loads", "One aggregated class; 8-h shifting; efficiency 0.95; each day energy-neutral from 06:00"],
        ["Battery", "US$124 / 207 / 338 per kWh (NREL 2025); round trip 0.9; 8%, 15 years"],
        ["Grid", "Tariff 0.18 SAR/kWh (US$0.048); emission factor 0.568 kg CO₂/kWh"],
        ["Cost rule", "Grid reinforcement US$125/kW-yr; carbon US$50/t; contract overhead US$0.25 M/yr"],
        ["Robustness", "Ten weather years (2014–2023); PV oversizing; efficiency 0.85; 4-h shifting"]]
table(s, 0.6, 1.5, [2.4, 9.7], rows, size=16.5, row_h=0.58, bold_col0=True,
      align_cols=[PP_ALIGN.LEFT, PP_ALIGN.LEFT])
source(s, "Sources: SERA and KAPSARC (tariff), Saudi DNA (emission factor), NREL ATB 2025 (battery). Full list: Chapter 3, Table 3.2.")

SEC = "What we have done so far"
divider(3)
# ================================================================== 7 Research path
s = new_slide("Our Earlier Work: From Microgrid to Smart Grid", SEC)
steps = [("2025  ·  INTELEC", "Off-grid DC microgrid with hydrogen, 1 MW, NEOM",
          "100% clean, but storage-heavy; it does not scale"),
         ("2026  ·  TPEC", "Review of grid-tied renewables, control and demand response for Saudi data centers",
          "Grid-tied PV with control exceeds 60% renewable without batteries"),
         ("2026  ·  TPEC", "Grid-tied PV with net billing, 1-GW Tier IV data center, NEOM",
          "50% renewable and no battery, but matched only over the year"),
         ("2027  ·  TPEC, under review", "Review of flexibility options, and External Energy Flexibility",
          "Hourly clean supply from flexibility outside the data center")]
bw, gap, x0 = 2.75, 0.33, 0.6
for k, (yr, what, lesson) in enumerate(steps):
    x = x0 + k * (bw + gap)
    last = k == len(steps) - 1
    box(s, x, 1.6, bw, 0.5, [[(yr, {"bold": True, "size": 15, "color": MAROON if last else DARK})]],
        fill=None, line=None, pad=0.02)
    box(s, x, 2.15, bw, 1.55, [what], fill=PALE if not last else TINT, line=None, size=15.5, pad=0.14)
    box(s, x, 3.85, bw, 1.3, [[(lesson, {"color": MAROON if last else MID, "bold": last})]], fill=None,
        line=MAROON if last else RULE, width=1.5 if last else 0.75, size=15, pad=0.14)
    if not last:
        arrow(s, x + bw + 0.04, 2.92, x + bw + gap - 0.04, 2.92)
text(s, 0.6, 5.55, 12.1, 0.9, ["Self-supply does not scale, and annual accounting is not hourly. The missing piece is flexibility "
                               "outside the data center, coordinated by the smart grid rather than a microgrid."], size=18, color=DARK)
source(s, "A. A. Nasser and M. Ehsani: IEEE INTELEC 2025; IEEE TPEC 2026 (two papers); IEEE TPEC 2027 (two papers, under review).")

# ================================================================== 18 Annual matching
s = new_slide("Results: Annual Matching", SEC)
picture(s, "f18_annual_matching.png", 0.55, 1.45, w=8.0)
text(s, 9.0, 1.75, 3.8, 0.9, ["40.4%"], size=54, color=MAROON)
s.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True
text(s, 9.0, 2.75, 3.8, 0.8, ["of consumption is matched in the same hour"], size=17, color=MID)
text(s, 9.0, 3.85, 3.8, 0.7, ["521.9 GWh/yr"], size=32, color=DARK)
s.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True
text(s, 9.0, 4.5, 3.8, 0.9, ["still comes from the grid's fossil mix, mostly at night"], size=17, color=MID)
source(s, "Riyadh, 100-MW data center, PV equal to annual use, 2020 weather; three days in March shown.")

# ================================================================== 19 CFE vs flex
s = new_slide("Results: Hourly Matching vs. Flexibility", SEC)
picture(s, "f19_cfe_vs_flex.png", 0.55, 1.45, w=8.0)
callout(s, 9.0, 1.6, 3.75, 1.25, ["90% needs 203 MW of flexibility", "for a 100-MW data center"], size=17)
text(s, 9.0, 3.1, 3.8, 3.4,
     ["Power, not duration, is the limit: 8 h and 12 h give the same result",
      "4 h needs about 1.7 times the power",
      "The ceiling comes from cloudy days, because each day must be energy-neutral"],
     size=17, color=DARK, bullets=True, space=12)
source(s, "Riyadh, 100-MW data center, 2020 weather.")

# ================================================================== 20 Pillars at 90%
s = new_slide("Results: The Three Pillars at 90%", SEC)
rows = [["", "Grid only", "Annual matching", "PV + battery", "EEF"],
        ["Supply of the data center", "grid", "grid", "grid", "grid"],
        ["Hourly matching (%)", "0", "40.4", "90", "90"],
        ["Emissions (kt CO₂/yr)", "498", "296", "49.8", "49.8"],
        ["New storage (MWh)", "0", "0", "1,320", "0"],
        ["Matching cost (US$ M/yr)", "0", "≈ 0", "38.7", "21.7*"],
        ["Evening load added (MW)", "100", "100", "6", "5"]]
table(s, 0.6, 1.5, [3.9, 2.0, 2.2, 2.0, 2.0], rows, size=17, row_h=0.5, bold_col0=True, hl_col=4)
callout(s, 1.4, 5.17, 10.5, 0.6, ["EEF: the battery's emissions with no storage, for US$21.7 M instead of US$38.7 M a year"], size=16.5)
text(s, 0.6, 5.95, 12.1, 0.6, ["* At US$0.05 per kWh shifted (US$10.9–32.6 M/yr for US$0.025–0.075). Emissions: hourly unmatched "
                               "energy × 0.568 kg CO₂/kWh (average factor)."], size=13, color=GRAY)
source(s, "Riyadh, 100-MW data center, 2020 weather. Nasser and Ehsani, TPEC 2027 (under review), Table IV.")

# ================================================================== 21 Break-even
s = new_slide("Results: Break-Even Price of Flexibility", SEC)
rows = [["Target", "Flexibility", "Battery"], ["60%", "63 MW", "501 MWh"], ["80%", "140 MW", "1,027 MWh"],
        ["90%", "203 MW", "1,320 MWh"]]
table(s, 0.6, 1.6, [1.5, 1.9, 2.0], rows, size=18, row_h=0.62, bold_col0=True)
callout(s, 0.6, 4.25, 5.4, 1.05, ["EEF is cheaper than storage below", "US$0.089 per kWh shifted"], size=17)
text(s, 0.6, 5.5, 5.4, 1.0, ["Range US$0.051–0.146 with the battery cost. The low case is close to the cloud-computing tariff of "
                              "US$0.048 per kWh."], size=15, color=MID)
picture(s, "f21_breakeven.png", 6.2, 1.45, w=6.6)
source(s, "Break-even = annual battery cost / energy shifted by EEF at the same target. Riyadh, 100 MW, 2020 weather.")

# ================================================================== 22 Where EEF wins
s = new_slide("Results: Where EEF Is the Best Option", SEC)
picture(s, "f22_where_wins.png", 0.95, 1.38, w=11.4)
callout(s, 2.1, 5.93, 9.1, 0.56, ["Best for 85–99.5% matching and from about 8 MW (below 85%, still the cheapest)"], size=16)
source(s, "Cost above the tariff, including grid reinforcement (US$125/kW-yr) and carbon (US$50/t). 'Best' also requires freeing ≥ 90% "
          "of the summer-evening load.")

# ================================================================== 23 Evening
s = new_slide("Results: The Summer Evening Peak", SEC)
picture(s, "f23_evening.png", 0.55, 1.45, w=7.6)
text(s, 8.65, 1.75, 4.1, 4.5,
     [[("6,000 MW", {"bold": True, "size": 30, "color": MAROON})],
      [("added at the summer-evening peak by a 6-GW campus on grid supply alone: 7.8% of the 2025 peak", {"color": MID})],
      [("45 MW", {"bold": True, "size": 30, "color": MAROON})],
      [("under EEF, leaving the margin to other growth", {"color": MID})]],
     size=16.5, color=DARK, space=10)
source(s, "Load added 19:00–23:00, June–September, at 90%. Linear scale-up of the 100-MW results; 2025 peak 77.1 GW.")

# ================================================================== 24 Robustness
s = new_slide("Results: NEOM and Ten Weather Years", SEC)
rows = [["", "Riyadh", "NEOM"], ["Annual matching", "40.4%", "41.5%"], ["Flexibility for 90%", "203 MW", "157 MW*"],
        ["Battery for 90%", "1,320 MWh", "1,223 MWh"], ["Break-even", "US$0.089", "US$0.086"]]
table(s, 0.6, 1.55, [2.4, 1.45, 1.45], rows, size=16.5, row_h=0.56, bold_col0=True)
text(s, 0.6, 4.45, 5.3, 0.4, ["* PV × 1.25 and the daily window from 09:00 at NEOM"], size=12.5, color=GRAY)
text(s, 0.6, 4.95, 5.3, 1.6, ["2020 was Riyadh's sunniest year of the decade. With PV sized on the ten-year mean + 5%, 90% is "
                              "reachable in 9 of 10 years with 183–241 MW. The break-even stays near US$0.09."], size=15.5, color=DARK)
picture(s, "f24_weather_years.png", 6.0, 1.45, w=6.75)
source(s, "PVGIS-SARAH3, 2014–2023 (the latest ten years available). NEOM: same contract reaches 89.0–90.2% in every year.")

SEC = "What remains to be done"
divider(4)
# ================================================================== 25 Limits (opens the proposed work)
s = new_slide("Limitations of the Preliminary Results", SEC)
rows = [["Limitation of the planning results", "Addressed in"],
        ["Perfect foresight; one generic flexible load", "Chapter 4: control under uncertainty, real load types"],
        ["Average emission factor", "Chapter 5: marginal emissions"],
        ["Cost of flexibility unknown (break-even only)", "Chapter 5: cost for each load type"],
        ["Hourly credits not yet in accounting standards", "Chapter 5: accounting rule and contracts"],
        ["One data center; no network limits", "Chapter 6: national scale and transmission limits"]]
table(s, 0.6, 1.6, [6.0, 6.1], rows, size=18, row_h=0.66, align_cols=[PP_ALIGN.LEFT, PP_ALIGN.LEFT])

# ================================================================== 26-28 Chapters


def chapter_slide(title, rq, method, expected, hyp, output):
    s = new_slide(title, SEC)
    text(s, 0.6, 1.45, 12.1, 0.4, [rq], size=16, color=GRAY)
    text(s, 0.6, 2.0, 6.6, 0.4, ["Methodology"], size=18, color=MAROON)
    s.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True
    text(s, 0.6, 2.5, 6.6, 3.9, method, size=17, color=DARK, bullets=True, space=10)
    box(s, 7.65, 2.0, 5.1, 3.75,
        [[("Expected outcome", {"bold": True, "color": MAROON, "size": 17})], [(expected, {})], [("", {"size": 6})],
         [("Hypothesis", {"bold": True, "color": MAROON, "size": 17})], [(hyp, {})], [("", {"size": 6})],
         [("Publication", {"bold": True, "color": MAROON, "size": 17})], [(output, {})]],
        fill=PALE, size=15.5, pad=0.22, space=3)


chapter_slide("Chapter 4: Control Under Uncertainty", "RQ2  ·  Will hourly matching survive real operation?",
              ["Day-ahead schedule of the flexible loads, corrected by intraday model-predictive control",
               "Forecast errors in PV output and partial delivery by the loads",
               "Real load types: desalination, district cooling with thermal storage, pumping",
               "Design on some weather years, test on the others"],
              "Matching between the planning bound (91.2%) and annual matching (40.4%), close to the bound",
              "H1: with day-ahead scheduling and MPC, EEF keeps most of its planned matching, and the data center's supply is never at risk",
              "Journal paper, IEEE Transactions on Smart Grid")
chapter_slide("Chapter 5: Conditions, Contracts and Accounting",
              "RQ3  ·  Conditions, contracts and accounting",
              ["Decision maps over flexibility price, battery cost, PV price and target",
               "Cost of flexibility for each load type",
               "Marginal versus average emissions on the Saudi grid",
               "Hourly accounting rule: baselines, additionality, no double counting",
               "Contracts for single-buyer and liberalized markets, compared with capacity-only schemes"],
              "A decision map and a contract set that a Saudi regulator can adopt",
              "H2: EEF beats storage wherever flexibility costs less than the battery's annual cost per kWh shifted",
              "Journal paper, Applied Energy")
chapter_slide("Chapter 6: Limits at National Scale", "RQ4  ·  How far can external flexibility go?",
              ["Several data centers competing for one flexibility pool",
               "Zonal model of the Saudi grid with transmission limits",
               "Best mix beyond saturation: EEF with storage and PV oversizing"],
              "First estimate: about 2 GW of flexibility per GW of data centers at 90%, so saturation at about 3.5–15 GW",
              "H3: external flexibility saturates only at multi-GW scale; beyond it, a hybrid of EEF and storage is least-cost",
              "Journal paper, IEEE Transactions on Sustainable Energy")

# ================================================================== 29 Implementation
s = new_slide("Implementing EEF in Saudi Arabia", SEC)
rows = [["Actor", "Role in EEF"],
        ["Data center", "Pays the tariff as today plus the EEF fee; sponsors the PV"],
        ["SPPC (single buyer)", "Buys all PV output under a power purchase agreement"],
        ["National Grid SA", "Checks the network and dispatches"],
        ["Aggregator", "Contracts, schedules and settles the flexible loads"],
        ["Flexible loads", "Absorb the PV at noon and step back at night"],
        ["SERA (regulator)", "Licenses the aggregator and sets the rules"]]
table(s, 0.6, 1.55, [2.45, 5.75], rows, size=16, row_h=0.6, bold_col0=True, align_cols=[PP_ALIGN.LEFT, PP_ALIGN.LEFT])
box(s, 9.0, 1.55, 3.75, 4.2,
    [[("What the rules still need", {"bold": True, "color": MAROON, "size": 18})],
     [("1   An aggregator licence", {})], [("2   A baseline and verification standard for flexible loads", {})],
     [("3   Hourly certificates for credited flexibility", {})], [("", {"size": 6})],
     [("No wheeling is needed: the single buyer already buys all the PV.", {"color": MID, "size": 15})]],
    fill=PALE, size=16.5, pad=0.22, space=8)
source(s, "Actors, contracts C1–C6 and regulatory gaps: dissertation Chapter 3 and the Saudi implementation framework.")

# ================================================================== 30 Timeline
s = new_slide("Timeline to the Final Defense", SEC)
months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct"]
gx, gw, lw = 4.2, 0.85, 3.5
for k, m in enumerate(months):
    text(s, gx + k * gw, 1.5, gw, 0.35, [m], size=14, color=GRAY, align=PP_ALIGN.CENTER)
hline(s, 0.6, gx + 10 * gw, 1.88, color=DARK, width=1.0)
tasks = [("Ch. 4   Control under uncertainty", 0, 5, MAROON),
         ("Ch. 5   Contracts and accounting", 3, 7, MAROON),
         ("Ch. 6   Limits at scale", 5, 8, MAROON),
         ("Journal papers (Ch. 4, 5, 6)", None, None, None),
         ("Dissertation writing", 6, 9, GRAY)]
RH = 0.56
for k, (lab, a, b, col) in enumerate(tasks):
    y = 2.05 + k * RH
    text(s, 0.6, y, lw, 0.42, [lab], size=15.5, color=DARK)
    if a is not None:
        bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(gx + a * gw + 0.04), Inches(y + 0.07), Inches((b - a) * gw - 0.08), Inches(0.28))
        _plain(bar, col)
    else:
        for m in (4, 6, 8):
            d = s.shapes.add_shape(MSO_SHAPE.DIAMOND, Inches(gx + m * gw + gw / 2 - 0.14), Inches(y + 0.06), Inches(0.28), Inches(0.28))
            _plain(d, MAROON)
for k, (lab, m) in enumerate((("Preliminary examination", 2.5), ("Final defense", 9.5))):
    y = 2.05 + (5 + k) * RH
    text(s, 0.6, y, lw, 0.42, [lab], size=15.5, color=DARK)
    s.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True
    d = s.shapes.add_shape(MSO_SHAPE.DIAMOND, Inches(gx + m * gw - 0.16), Inches(y + 0.04), Inches(0.32), Inches(0.32))
    _plain(d, DARK)
hline(s, 0.6, gx + 10 * gw, 6.08, color=RULE)
text(s, 0.6, 6.2, 12.1, 0.45,
     [[("Published  ", {"bold": True, "color": MAROON}), ("INTELEC 2025; TPEC 2026 (two)        ", {}),
       ("Under review  ", {"bold": True, "color": MAROON}), ("TPEC 2027 (two)        ", {}),
       ("Planned  ", {"bold": True, "color": MAROON}), ("three journal papers", {})]], size=15.5, color=DARK)

SEC = "Conclusion"
divider(5)
# ================================================================== Conclusions
s = new_slide("Conclusions")
text(s, 0.9, 1.7, 11.6, 4.9,
     ["External Energy Flexibility lets an inflexible AI data center reach hourly clean supply with the flexibility of "
      "other grid loads, without storage and without changing its grid reliability",
      "In Riyadh, it raises hourly matching from 40% (annual matching) to 90% with 203 MW of contracted flexibility, "
      "instead of a 1,320-MWh battery",
      "It costs less than storage while flexibility costs less than about US$0.09 per kWh shifted, and it frees the summer "
      "evening peak: 45 MW instead of 6,000 MW for a 6-GW campus",
      "The results hold at NEOM, and over ten weather years when the PV is sized on the ten-year mean",
      "The remaining work tests control under uncertainty, contracts and accounting, and limits at national scale "
      "(Chapters 4 to 6), for the final defense in October 2027"],
     size=20, color=DARK, bullets=True, space=12)

# ================================================================== 31 Contributions
s = new_slide("Expected Contributions", "Summary")
contrib = ["External Energy Flexibility: a smart-grid service in which a consumer contracts other loads' flexibility for its own hourly clean supply",
           "An hourly accounting rule and six contracts that make the credits verifiable",
           "A planning model and a three-pillar comparison with grid supply, annual matching and storage",
           "Control of EEF under forecast and delivery uncertainty",
           "Decision maps, limits at scale, and a framework for Saudi Arabia's single-buyer market"]
for k, c in enumerate(contrib):
    y = 1.6 + k * 0.95
    text(s, 0.75, y, 0.6, 0.6, [str(k + 1)], size=26, color=MAROON)
    s.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True
    text(s, 1.45, y + 0.06, 11.2, 0.85, [c], size=19, color=DARK)

# ================================================================== Thank you
closing_slide("Thank you", "Questions and discussion")

assert count == TOTAL, count
prs.save(OUT)
print("wrote", OUT.name, "with", count, "slides")
