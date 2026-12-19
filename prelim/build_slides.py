"""PhD preliminary examination slides (16:9) on the Texas A&M template. Run from the repository root:

    python3 prelim/make_slide_figures.py
    python3 prelim/build_slides.py
    soffice --headless --convert-to pdf --outdir prelim prelim/EEF_prelim_Nasser.pptx

Template: prelim/template/tamu_template.pptx (the Texas A&M slide masters used in Prof. Ehsani's group, with no slides).
Order as in prelim talks in Prof. Ehsani's group: abstract, outline, statement of the problem (background, prior
state of the art and its limitations, the gap, research questions), the new concept, what has been done so far, what
remains to be done, conclusion. Style as in the group: short topic titles, spoken first-person text ("This work is
about...", "So, we want..."), each prior method with its limitations, a "Challenge" slide before the new concept,
key numbers in callout boxes on the results; real figures from the model, native (editable) tables, no appendix.
One idea per slide and one figure per slide with a short explanation, so no slide is crowded; numbered section
dividers that list the topics of the section, and the section name in the footer of every slide.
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
PAGE_NUMBERS = []          # filled with "k / N" once the deck is complete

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


def new_slide(title, sec=None):
    """Content slide: the title sits in the template's maroon bar; the body starts below 1.4 in.
    sec: section number (1-5), shown in the footer so the audience always knows where the talk is."""
    global count
    count += 1
    s = prs.slides.add_slide(LAYOUT_CONTENT)
    _drop_placeholders(s, keep={0})
    _fill_ph(s.shapes.title, [title], 24, anchor=MSO_ANCHOR.MIDDLE)
    if sec:
        text(s, 0.6, 7.03, 9.0, 0.3, [[(f"{sec}   {PARTS[sec - 1][0]}", {"bold": True, "color": MAROON})]], size=10.5, space=0)
    else:
        text(s, 0.6, 7.03, 9.0, 0.3, [f"{NAME}  ·  PhD Preliminary Examination  ·  Texas A&M University"], size=10, color=GRAY, space=0)
    pn = text(s, 11.73, 7.03, 1.0, 0.3, [""], size=10, color=GRAY, align=PP_ALIGN.RIGHT, space=0)
    PAGE_NUMBERS.append(pn.text_frame.paragraphs[0].runs[0])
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


PARTS = [("Statement of the Problem", ["AI data centers and the Saudi grid", "Prior work and its limitations",
                                       "The challenge and the research questions (Paper 1)"]),
         ("Our New Concept: External Energy Flexibility", ["The idea, and how EEF works over one day",
                                                          "Three layers and hourly accounting",
                                                          "Methodology, the two case studies and sizing"]),
         ("What We Have Done So Far", ["Case study 1: Riyadh, applied to HEXAGON (480 MW)",
                                       "Case study 2: NEOM, applied to the Oxagon campus (1.5 GW)",
                                       "Both sites: when EEF wins, physical emissions, and Paper 2"]),
         ("What Remains to Be Done", ["Limitations of the preliminary results", "Proposed work: RQ2, RQ3 and RQ4",
                                      "Scope, implementation in Saudi Arabia, and the timeline"]),
         ("Conclusion", ["Conclusions", "Expected contributions", "Publications"])]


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


def paper_slide(n, short, title, venue, does, finding, sec):
    """A submitted paper: its first page, what it does, and its main finding (as the group shows its papers)."""
    s = new_slide(f"Paper {n}: {short}", sec)
    pic = picture(s, f"paper{n}_p1.png", 0.6, 1.42, h=5.2)
    pic.line.color.rgb = RULE
    pic.line.width = Pt(0.75)
    x, w = 5.15, 7.6
    text(s, x, 1.5, w, 1.1, [title], size=19, color=DARK)
    s.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True
    text(s, x, 2.62, w, 0.4, [[("A. A. Nasser and M. Ehsani  ·  " + venue + "  ·  ", {"color": MID}),
                               ("Under review", {"bold": True, "color": MAROON})]], size=16)
    text(s, x, 3.2, w, 0.4, ["What this paper does"], size=17, color=MAROON)
    s.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True
    text(s, x, 3.62, w, 1.8, does, size=16.5, color=DARK, bullets=True, space=6)
    callout(s, x, 5.55, w, 0.95, finding, size=16.5)
    return s


def divider(k):
    """Section slide on the maroon layout: part number, section title, and the topics of the section."""
    s = maroon_slide(PARTS[k - 1][0], PARTS[k - 1][1])
    text(s, 1.0, 2.88, 11.33, 0.45, [f"PART {k} OF {len(PARTS)}"], size=17, color=ON_MAROON, align=PP_ALIGN.CENTER)
    for p in s.placeholders[1].text_frame.paragraphs:
        p.runs[0].font.size = Pt(19)
    return s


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

# ================================================================== Abstract
s = new_slide("Abstract")
abstract = [("Problem", "AI data centers are large, constant loads. Annual matching leaves their nights on fossil power, "
                        "and batteries are costly."),
            ("Idea", "External Energy Flexibility (EEF): PV sold to the grid, and contracted flexible loads that absorb it "
                     "at noon and step back by the data-center load at night."),
            ("Results", "In Riyadh and NEOM: 90% hourly matching with 2.03 MW of flexibility per MW of data center (1.57 at "
                        "NEOM) instead of 13.2 MWh of battery. Cheaper than the battery below about US$0.09 per kWh "
                        "shifted; cheaper than annual matching only where grid room and hourly carbon have value."),
            ("Remaining", "RQ2–RQ4: control under uncertainty, contracts and accounting, and limits at national scale. "
                          "Final defense in October 2027.")]
ys = [1.55, 2.65, 3.75, 5.3]
for k, (a_, b_) in enumerate(abstract):
    text(s, 0.9, ys[k], 2.2, 0.6, [a_], size=21, color=MAROON)
    s.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True
    text(s, 3.1, ys[k] + 0.02, 9.6, 1.3, [b_], size=19.5, color=DARK)
    if k < len(abstract) - 1:
        hline(s, 0.9, 12.7, ys[k + 1] - 0.15)

# ================================================================== Outline: one row per section
s = new_slide("Outline of the Presentation")
for k, (head, subs) in enumerate(PARTS):
    y = 1.5 + k * 1.04
    box(s, 0.6, y + 0.17, 5.4, 0.62, [[(f"{k + 1}    {head}", {"bold": True, "color": WHITE})]], fill=MAROON, size=17,
        anchor=MSO_ANCHOR.MIDDLE, pad=0.16)
    text(s, 6.3, y, 6.4, 0.96, subs, size=15.5, color=DARK, bullets=True, space=0, anchor=MSO_ANCHOR.MIDDLE)
    if k < len(PARTS) - 1:
        hline(s, 6.3, 12.7, y + 1.0)

# =========================================================================================== 1 Statement of the Problem
divider(1)
s = new_slide("Statement of the Problem", 1)
text(s, 0.9, 1.75, 11.5, 1.0, ["A grid-connected AI data center is a constant load. It needs clean energy in every hour, "
                               "with grid reliability and at low cost."], size=22, color=DARK)
box(s, 0.9, 3.0, 11.5, 2.3,
    [[("Problem:  ", {"bold": True, "color": MAROON}),
      ("no framework lets an inflexible data center use the flexibility of other grid loads for its own verifiable "
       "hourly clean supply, without storage and without reducing its reliability.", {"color": DARK})]],
    fill=TINT, size=24, anchor=MSO_ANCHOR.MIDDLE, pad=0.35)

# ------------------------------------------------------------------ the load
s = new_slide("AI Data Centers: Large Loads That Never Rest", 1)
picture(s, "f03_flat_load.png", 0.55, 1.45, w=8.0)
text(s, 8.95, 1.8, 3.8, 4.5,
     ["The data center uses the same power day and night, at any size (shown per MW)",
      "PV sized to the same annual energy gives power only around noon",
      "So, the PV alone covers only about 40% of the consumption in the same hour"],
     size=19, color=DARK, bullets=True, space=16)
source(s, "Riyadh, 15 July, PVGIS-SARAH3; per MW of data center (4.77 MWp of PV per MW), so it holds at every size.")

s = new_slide("AI Data Centers Are Growing Fast", 1)
facts = [("415 → 945 TWh", "data centers worldwide, 2024 → 2030"),
         ("2.8 → 10–42 TWh", "data centers in Saudi Arabia, 2024 → 2030, with about 1.5 GW of capacity targeted"),
         ("≈ 6%", "of an AI facility's power can be curtailed at once")]
for k, (a, b) in enumerate(facts):
    x = 0.6 + k * 4.1
    text(s, x, 2.0, 3.9, 0.8, [a], size=34, color=MAROON, align=PP_ALIGN.CENTER)
    s.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True
    text(s, x + 0.2, 2.95, 3.5, 1.4, [b], size=18, color=MID, align=PP_ALIGN.CENTER)
hline(s, 0.6, 12.7, 4.75)
text(s, 0.6, 5.0, 12.1, 0.6, ["So, the load is large, it is growing, and it cannot be flexible itself."], size=22, color=DARK,
     align=PP_ALIGN.CENTER)
source(s, "IEA, Energy and AI (2025); KAPSARC (2026); Saudi data-center strategy; 155,410-GPU production trace (arXiv 2609.05406).")

# ------------------------------------------------------------------ the grid
s = new_slide("The Saudi Grid at the Summer Peak", 1)
picture(s, "f04_saudi_peak.png", 0.55, 1.45, w=8.0)
facts = [("≈ 3 GW a year", "average growth of the summer peak, 2020–2025"),
         ("7.8% of the peak", "what one 6-GW data-center campus would add on summer evenings if supplied by the grid alone")]
for k, (a, b) in enumerate(facts):
    y = 1.8 + k * 2.1
    text(s, 8.95, y, 3.8, 0.6, [a], size=28, color=MAROON)
    s.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True
    text(s, 8.95, y + 0.62, 3.8, 1.3, [b], size=17, color=MID)
source(s, "Peaks 2020–2024: KAPSARC (2026); 2025 record: MEES (May 2026); installed capacity: Vision 2030 data. "
          "Margin = capacity − peak.")

# ------------------------------------------------------------------ today's options
s = new_slide("Today's Supply Options and Their Limitations", 1)
rows = [["Supply option", "Reliability", "Low cost", "Clean every hour"],
        ["Grid supply", "✓  grid", "✓  tariff", "✗  0%"],
        ["Annual matching (certificates)", "✓  grid", "✓  low", "✗  40% of hours"],
        ["PV + battery", "✓  grid", "✗  13.2 MWh/MW at 90%", "✓"],
        ["Data-center flexibility", "✓", "✓", "✗  only ≈ 6% is flexible"],
        ["On-site microgrid", "◐  sized for it", "✗  large on-site storage", "✓  but capped at 50 MW per site"]]
table(s, 0.6, 1.6, [3.6, 2.2, 3.1, 3.2], rows, size=18, row_h=0.66, bold_col0=True, color_fn=mark_color)
text(s, 0.6, 5.8, 12.1, 0.5, ["So, the three pillars must hold at the same time, and none of today's options delivers all three."],
     size=20, color=DARK)
source(s, "Nasser and Ehsani, TPEC 2027 review (under review); SERA self-consumption framework (Nov 2026 update).")


# ------------------------------------------------------------------ prior work: one stream per slide, with its limitation
def prior_slide(letter, name, known, limitation, src):
    s = new_slide(f"Prior Work {letter}: {name}", 1)
    text(s, 0.9, 1.65, 11.5, 0.5, ["What is known"], size=20, color=MAROON)
    s.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True
    text(s, 0.9, 2.2, 11.5, 1.4, known, size=21, color=DARK, bullets=True, space=14)
    box(s, 0.9, 3.85, 11.5, 1.35, [[("Limitation:  ", {"bold": True, "color": MAROON}), (limitation, {})]],
        fill=TINT, size=22, anchor=MSO_ANCHOR.MIDDLE, pad=0.3)
    source(s, src)


prior_slide("A", "Data-Center Flexibility",
            ["Data centers can shift or curtail part of their own load",
             "An AI facility can cut only about 6% of its power at once"],
            "too small to give a constant load clean supply in every hour.",
            "Li (2026); Khanal et al. (2026). Literature review (Paper 1): 53 studies from 1,365 records, 2010–2026, "
            "in three streams (A, B, C).")
prior_slide("B", "Hourly Clean-Energy Matching",
            ["Annual certificates overstate clean supply",
             "Hourly matching with generation and storage costs more as the share nears 100%"],
            "uses only the buyer's own supply and storage.",
            "Xu et al. (2024); Bjørn et al. (2022); Riepin and Brown (2024).")
prior_slide("C", "Flexibility of Other Grid Loads",
            ["Desalination, district cooling, water pumping and industry can shift their load",
             "7.1–29.9 GW of such flexibility in Saudi Arabia by 2030"],
            "bought only for system services and capacity, not for a consumer's hourly clean supply.",
            "KAPSARC (2026).")

# ------------------------------------------------------------------ closest studies
s = new_slide("Closest Studies and Their Limitations", 1)
rows = [["Study", "Data center", "Means of matching or flexibility", "Reliability", "Cost", "Hourly", "Grid"],
        ["Riepin et al.", "Flexible", "Renewables, storage, own shifting", "–", "✓", "✓", "◐"],
        ["Xu et al.", "Large buyers", "Clean supply, storage, own demand response", "◐", "✓", "✓", "✓"],
        ["Hwang et al.", "Fixed load", "PV, wind, battery, certificates", "◐", "✓", "✓", "–"],
        ["Ludkovski et al.", "Fixed load", "Solar and wind PPA portfolio", "–", "✓", "✓", "–"],
        ["Yang et al.", "Flexible", "Co-located desalination, PV, storage", "–", "✓", "–", "◐"],
        ["Khanal et al.", "Firm or flexible", "Own shifting and curtailment", "◐", "✓", "–", "✓"],
        ["EEF (this work)", "Inflexible AI", "External loads by contract; PV sold to the grid", "✓", "✓", "✓", "✓"]]
L, C = PP_ALIGN.LEFT, PP_ALIGN.CENTER
table(s, 0.6, 1.5, [2.2, 1.75, 4.15, 1.35, 0.85, 0.95, 0.85], rows, size=16, row_h=0.54, bold_col0=True, hl_row=7,
      align_cols=[L, L, L, C, C, C, C])
text(s, 0.6, 5.95, 12.1, 0.4, ["✓ covered     ◐ partly, or only at system level     – not covered"], size=14, color=GRAY)
source(s, "Full comparison: Nasser and Ehsani, TPEC 2027 review (under review), Table III.")

# ------------------------------------------------------------------ closest practice
s = new_slide("Closest Practice: Bring Your Own Capacity", 1)
rows = [["", "Google–Voltus, PJM (2026)", "EEF (this work)"],
        ["What is bought", "Load reduction by distributed resources", "Daily shifting: absorb at noon, step back at night"],
        ["When it is used", "At system peaks, when the grid needs capacity", "Every day, hour by hour"],
        ["What it gives the data center", "Grid capacity, so it can connect", "Hourly clean supply and grid room"],
        ["PV", "None", "Sized to annual use, sold to the single buyer"],
        ["Hourly accounting", "None", "Shifted energy credited hour by hour"],
        ["Size", "Up to 100 MW, reported ≈ 1 GW", "2.03 MW per MW of data center at 90%"]]
table(s, 0.6, 1.5, [3.4, 4.2, 4.5], rows, size=17, row_h=0.56, bold_col0=True, hl_col=2,
      align_cols=[PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.LEFT])
callout(s, 1.2, 5.6, 10.9, 0.8, ["So, contracting other loads for a data center already exists, for capacity only.",
                                 "EEF uses such a contract every day, for hourly clean supply."], size=17)
source(s, "Voltus press release (June 2026): three-year agreement for up to 100 MW of distributed resources in PJM; "
          "reported expanded to about 1 GW (trade press, Oct 2026).")

# ------------------------------------------------------------------ challenge
s = new_slide("Challenge", 1)
cx, cy, cw, ch = 3.55, 1.95, 4.45, 1.55
text(s, cx, 1.5, cw, 0.4, ["No external flexibility"], size=16, color=GRAY, align=PP_ALIGN.CENTER)
text(s, cx + cw + 0.15, 1.5, cw, 0.4, ["External flexibility"], size=16, color=GRAY, align=PP_ALIGN.CENTER)
text(s, 0.6, cy, 2.75, ch, ["No PV"], size=16, color=GRAY, align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)
text(s, 0.6, cy + ch + 0.15, 2.75, ch, ["PV sized to", "annual use"], size=16, color=GRAY, align=PP_ALIGN.RIGHT,
     anchor=MSO_ANCHOR.MIDDLE, space=0)
cells = [((0, 0), "Grid only", "Not clean; adds its full load to the peak", PALE, DARK),
         ((0, 1), "Bring Your Own Capacity, 2026", "Google–Voltus in PJM: grid room, but not clean", PALE, DARK),
         ((1, 0), "Annual matching", "Clean on paper: 40% of hours", PALE, DARK),
         ((1, 1), "EEF (this work)", "Clean every hour, grid room and grid reliability", MAROON, WHITE)]
for (r, c), a, b, fill, col in cells:
    box(s, cx + c * (cw + 0.15), cy + r * (ch + 0.15), cw, ch,
        [[(a, {"bold": True, "size": 19, "color": col})], [(b, {"size": 15.5, "color": col if col == WHITE else MID})]],
        fill=fill, anchor=MSO_ANCHOR.MIDDLE, align=PP_ALIGN.CENTER, pad=0.2, space=6)
text(s, 0.6, 5.35, 12.1, 0.9,
     [[("So, the data center needs both: the PV gives clean energy at the wrong hours, and flexibility outside the data "
        "center gives the timing. ", {}), ("No one has combined them.", {"bold": True, "color": MAROON})]], size=19, color=DARK)
source(s, "Google–Voltus 'Bring Your Own Capacity': up to 100 MW of distributed resources in PJM (June 2026), reported "
          "expanded to about 1 GW (Oct 2026).")

# ------------------------------------------------------------------ research questions
s = new_slide("Main Research Question", 1)
box(s, 1.0, 1.9, 11.3, 2.0,
    [[("How can External Energy Flexibility give a grid-connected, constant-load AI data center hourly clean supply "
       "with grid reliability and at minimum cost?", {"italic": True})]],
    fill=PALE, size=26, anchor=MSO_ANCHOR.MIDDLE, align=PP_ALIGN.CENTER, pad=0.35)
for k, (a, b) in enumerate((("Reliability", "as the grid's"), ("Cost", "at a minimum"), ("Sustainability", "clean in every hour"))):
    x = 1.0 + k * 3.85
    box(s, x, 4.5, 3.6, 1.2, [[(a, {"bold": True, "color": MAROON, "size": 21})], [(b, {"color": MID})]],
        line=MAROON, width=1.25, size=17, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, space=2)
text(s, 1.0, 5.85, 11.3, 0.4, ["The three pillars must hold at the same time"], size=16, color=GRAY, align=PP_ALIGN.CENTER)

s = new_slide("Research Sub-Questions", 1)
rows = [["", "Sub-question", "Output", "Status"],
        ["RQ1", "How can EEF be defined (actors, contracts, hourly accounting), and how does it compare with grid supply, "
                "annual matching and storage on reliability, cost and emissions?", "Papers 1 and 2 (TPEC 2027)",
         "Preliminary results"],
        ["RQ2", "How should EEF be controlled in operation, and how much matching survives forecast errors and partial "
                "delivery by the loads?", "Dissertation", "Proposed"],
        ["RQ3", "Under what conditions does EEF cost less than storage, and which contracts and accounting rule make it work?",
         "Dissertation", "Proposed"],
        ["RQ4", "At what scale does external flexibility run out, and what supply mix is best beyond it?", "Dissertation",
         "Proposed"]]
table(s, 0.6, 1.55, [0.9, 7.2, 2.1, 1.9], rows, size=17.5, row_h=1.0, bold_col0=True, head_h=0.48,
      align_cols=[PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.CENTER],
      color_fn=lambda i, j, v: MAROON if (j == 0 and i > 0) else None)
source(s, "The literature review is complete (Paper 1); RQ1 has preliminary results (Paper 2).")

paper_slide(1, "A Review of Flexibility Options",
            "Reliable, Low-Cost and 24/7 Carbon-Free Power for AI Data Centers: A Review of Flexibility Options with a "
            "Saudi Perspective", "IEEE TPEC 2027",
            ["A structured search of 1,365 records gives 53 studies in three streams",
             "Scores the supply options and the closest studies on reliability, cost, hourly clean supply and grid impact",
             "Defines External Energy Flexibility and derives the four research questions"],
            ["No study covers all four criteria, and none contracts the flexibility",
             "of other grid loads for an inflexible data center"], 1)

# =========================================================================================== 2 Our New Concept
divider(2)
s = new_slide("External Energy Flexibility (EEF)", 2)
text(s, 0.9, 1.75, 11.5, 1.0, ["So, we want clean supply in every hour for a data center that cannot be flexible itself, "
                               "and without storage."], size=22, color=DARK)
box(s, 0.9, 2.95, 11.5, 1.9,
    [[("This entire work revolves around one idea: ", {"color": DARK}),
      ("the data center does not need to be flexible; other loads on the grid can be flexible for it.",
       {"bold": True, "color": MAROON})]],
    fill=TINT, size=25, anchor=MSO_ANCHOR.MIDDLE, pad=0.35)
text(s, 0.9, 5.2, 11.5, 0.8, ["The data center itself never changes: the grid supplies it, so its reliability is the grid's."],
     size=22, color=DARK)

s = new_slide("How EEF Works: Three Steps", 2)
steps = [("1   Sell the PV", "The PV, sized to the data center's annual use, is sold to the grid (the single buyer)"),
         ("2   Absorb at noon", "Contracted flexible loads (desalination, cooling, pumping, industry) use more power while "
                                "the PV produces"),
         ("3   Step back at night", "The same loads use less power at night, by the data-center load; the freed supply is "
                                    "credited to the data center, hour by hour")]
bw, gap = 3.75, 0.43
for k, (a, b) in enumerate(steps):
    x = 0.6 + k * (bw + gap)
    box(s, x, 1.75, bw, 0.65, [[(a, {"bold": True, "color": WHITE})]], fill=MAROON, size=19, anchor=MSO_ANCHOR.MIDDLE, pad=0.18)
    box(s, x, 2.45, bw, 2.1, [b], fill=PALE, size=19.5, pad=0.22)
    if k < len(steps) - 1:
        arrow(s, x + bw + 0.05, 3.5, x + bw + gap - 0.05, 3.5)
text(s, 0.6, 5.05, 12.1, 0.6, ["The data center pays the tariff as today, plus an EEF fee for the service."], size=20, color=DARK)

s = new_slide("EEF Over One Day", 2)
picture(s, "f12_eef_day.png", 0.87, 1.38, w=11.6)
text(s, 0.9, 5.9, 5.7, 0.7, ["Left: the data center takes all its power from the grid, and the PV is sold to the grid"],
     size=16.5, color=DARK)
text(s, 6.95, 5.9, 5.7, 0.7, ["Right: the flexible loads absorb the PV at noon and step back by the data-center load at night"],
     size=16.5, color=DARK)
source(s, "Riyadh, 15 July; per MW of data center: 4.77 MWp of PV and 2.03 MW of contracted flexibility (90% design).")


def layer_slide(title, fig, points, src=None):
    s = new_slide(title, 2)
    picture(s, fig, 0.6, 1.45, h=5.15)
    text(s, 6.45, 1.7, 6.3, 4.8, points, size=18.5, color=DARK, bullets=True, space=14)
    if src:
        source(s, src)
    return s


layer_slide("EEF Layer 1: Power", "f13a_power.png",
            ["All PV output Pₜ goes to the grid, the single buyer; over the year it equals the data-center load",
             "The data center takes all its load Lₜ from the grid, like any other customer",
             "The flexible loads absorb the PV at noon (+uₜ) and step back by Lₜ at night (−dₜ)",
             "Nothing changes in the data center's own connection"])
layer_slide("EEF Layer 2: Control and Data", "f13b_control.png",
            ["An EEF aggregator acts on the flexible loads only; the data center is never curtailed",
             "It uses the PV forecast and the meter data; the grid operator checks the network",
             "Four time scales: planning (years), day-ahead schedule (24 h), intraday MPC (minutes), settlement (monthly)",
             "This layer makes EEF a smart-grid service"])
layer_slide("EEF Layer 3: Money and Credits", "f13c_money.png",
            ["The data center pays the tariff for all its load, as today, plus an EEF fee π per kWh shifted",
             "The grid buys the PV; the aggregator pays the flexible loads per kWh shifted, so their energy bill is nearly unchanged",
             "The registry gives the hourly credits mₜ to the data center and the PV certificates to the flexible loads",
             "Six contracts link the actors"],
            "Contracts: supply, PV purchase, EEF service, flexibility, dispatch and settlement, registry.")

# ------------------------------------------------------------------ accounting
s = new_slide("Hourly Accounting: Who Is Credited for What", 2)
picture(s, "eq_cfe.png", 3.9, 1.5, h=1.0)
text(s, 1.2, 2.9, 11.0, 3.6,
     [[("min(Lₜ, Pₜ)", {"bold": True}), ("  PV output offset by the loads' reduction in the same hour", {})],
      [("mₜ", {"bold": True}), ("  night reduction by the flexible loads, metered against their baseline and credited to the data center", {})],
      "PV certificates go to the loads that absorb the PV, so nothing is counted twice",
      "If the loads fail to deliver, matching falls toward annual matching; the supply does not"],
     size=19.5, color=DARK, bullets=True, space=14)

# ------------------------------------------------------------------ methodology
s = new_slide("Methodology", 2)
stages = [("Data", "Hourly PV for 8,760 h (PVGIS-SARAH3, 2014–2023); tariff, PPA price, emission factor; battery costs"),
          ("Models", "Linear programs: least flexibility for a target, most matching for a contract; battery benchmark"),
          ("Experiments", "Four configurations; targets 42–99.9%; sizes 0.1 MW–6 GW; two case studies: Riyadh and NEOM"),
          ("Evaluation", "Reliability, emissions, cost and grid impact; break-even price of flexibility"),
          ("Decisions", "When EEF wins, how to size it, and which Saudi rules it needs")]
bw, gap = 2.2, 0.27
for k, (a, b) in enumerate(stages):
    x = 0.6 + k * (bw + gap)
    box(s, x, 1.75, bw, 0.6, [[(a, {"bold": True, "color": WHITE})]], fill=MAROON, size=18, align=PP_ALIGN.CENTER,
        anchor=MSO_ANCHOR.MIDDLE, pad=0.05)
    box(s, x, 2.42, bw, 2.75, [b], fill=PALE, size=16.5, pad=0.16)
    if k < len(stages) - 1:
        arrow(s, x + bw + 0.03, 2.05, x + bw + gap - 0.03, 2.05)
text(s, 0.6, 5.55, 12.1, 0.6, ["Checked over ten weather years (2014–2023), and for PV size, efficiency and shifting duration."],
     size=18, color=DARK)

s = new_slide("Tools", 2)
rows3 = [("Modeling", "Python with NumPy and SciPy: the planning model and all scenario runs"),
         ("Solver", "HiGHS linear-programming solver, through SciPy"),
         ("Data", "PVGIS API: hourly PV from PVGIS-SARAH3 for Riyadh and NEOM, 2014–2023"),
         ("Figures", "Matplotlib")]
for k, (a, b) in enumerate(rows3):
    y = 1.75 + k * 1.15
    text(s, 0.9, y, 2.4, 0.6, [a], size=21, color=MAROON)
    s.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True
    text(s, 3.3, y, 9.4, 1.1, [b], size=21, color=DARK)
    if k < len(rows3) - 1:
        hline(s, 0.9, 12.7, y + 0.95)

# ------------------------------------------------------------------ planning model
s = new_slide("The Planning Model: a Linear Program", 2)
picture(s, "eq_lp.png", 0.75, 1.55, w=6.6)
text(s, 0.75, 4.75, 7.2, 1.2, ["In words: find the least contracted flexible power Pᶠ that reaches the hourly-matching "
                               "target X in a full year."], size=19, color=DARK)
sym = [("Pₜ, Lₜ", "PV output, data-center load"), ("uₜ, dₜ", "net up- and down-shift of the loads"),
       ("Sₜ", "energy shifted so far in the day"), ("Pᶠ", "contracted flexible power"),
       ("D, η", "shifting duration (8 h), efficiency (0.95)"), ("X", "hourly-matching target"),
       ("Battery", "same structure; minimize its energy E")]
for k, (a, b) in enumerate(sym):
    y = 1.6 + k * 0.66
    text(s, 8.55, y, 1.25, 0.5, [a], size=17, color=MAROON)
    s.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True
    text(s, 9.8, y, 3.0, 0.6, [b], size=16, color=MID)

s = new_slide("Why Linear Programming?", 2)
text(s, 0.9, 1.85, 11.5, 3.2,
     ["Global optimum, so the results are exact bounds",
      "A full year (8,760 hours) solves in seconds, so thousands of cases can be swept",
      "Each constraint is a physical or contractual limit"],
     size=24, color=DARK, bullets=True, space=22)
box(s, 0.9, 4.75, 11.5, 1.05, [[("Limitation:  ", {"bold": True, "color": MAROON}),
                               ("perfect foresight. RQ2 adds forecast errors and real-time control.", {})]],
    fill=TINT, size=20, anchor=MSO_ANCHOR.MIDDLE, pad=0.3)

# ------------------------------------------------------------------ the two case studies
s = new_slide("Two Case Studies: Riyadh and NEOM", 2)
sites = [("Case study 1:  Riyadh", ["Inland desert, 24.71° N, 46.68° E", "The capital and the largest load center",
                                    "PV capacity factor 20.96%", "PV: 4.77 MWp per MW of data center"]),
         ("Case study 2:  NEOM–Oxagon", ["Red Sea coast, 27.40° N, 35.60° E", "A 1.5-GW AI campus is announced here",
                                         "PV capacity factor 21.37%", "PV: 4.68 MWp per MW (5.85 for 90%)"])]
for k, (head, pts) in enumerate(sites):
    x = 0.6 + k * 6.2
    box(s, x, 1.55, 5.9, 0.62, [[(head, {"bold": True, "color": WHITE})]], fill=MAROON, size=20, anchor=MSO_ANCHOR.MIDDLE,
        pad=0.2)
    box(s, x, 2.17, 5.9, 2.65, [], fill=PALE)
    text(s, x + 0.25, 2.4, 5.4, 2.3, pts, size=19, color=DARK, bullets=True, space=10)
text(s, 0.6, 5.1, 12.1, 1.2,
     ["Two climates, one model: data centers from 0.1 MW to 6 GW, the same tariff and costs, and the same sizing rule",
      "Weather: 2020 (the base year of Paper 2), checked against every year from 2014 to 2023"],
     size=18, color=DARK, bullets=True, space=8)
source(s, "Hourly PV: PVGIS-SARAH3, fixed tilt. NEOM campus: Paper 1, ref. [53].")

s = new_slide("How the System Is Sized", 2)
rows = [["", "Riyadh", "NEOM", "How it is set"],
        ["Data center", "0.1 MW – 6 GW", "0.1 MW – 6 GW", "Swept from a small site to a multi-GW campus"],
        ["PV plant", "4.77 MWp per MW", "5.85 MWp per MW*", "Annual PV output = annual use of the data center"],
        ["Target", "90%", "90%", "Inside EEF's best range (85–99.5%); near Riyadh's ceiling (91.2%)"],
        ["Flexible power", "2.03 MW per MW", "1.57 MW per MW", "Model output: the least power that reaches the target"],
        ["Battery", "13.2 MWh per MW", "12.2 MWh per MW", "Model output: the least energy that reaches it (benchmark)"],
        ["Shifting", "8 h", "8 h", "4–12 h tested; efficiency 0.95; each day energy-neutral"]]
table(s, 0.6, 1.5, [1.95, 2.1, 2.1, 5.95], rows, size=16.5, row_h=0.62, bold_col0=True,
      align_cols=[PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.LEFT])
text(s, 0.6, 5.95, 12.1, 0.6, ["* At NEOM, PV equal to annual use (4.68 MWp per MW) reaches at most 89.5%, so 90% uses a PV "
                               "plant 25% larger, with each day starting at 09:00."], size=14, color=GRAY)
source(s, "The models are linear, so these ratios hold at every size; size enters only through the contract overhead and "
          "the national pool of flexible loads.")

s = new_slide("The System at Different Data-Center Sizes", 2)
rows = [["Data-center size", "PV", "Flexibility", "PV", "Flexibility"],
        ["1 MW", "4.8 MWp", "2.0 MW", "5.9 MWp", "1.6 MW"],
        ["10 MW", "48 MWp", "20 MW", "59 MWp", "16 MW"],
        ["100 MW", "477 MWp", "203 MW", "585 MWp", "157 MW"],
        ["1 GW", "4.8 GWp", "2.0 GW", "5.9 GWp", "1.6 GW"],
        ["1.5 GW (2030 national target)", "7.2 GWp", "3.0 GW", "8.8 GWp", "2.4 GW"],
        ["6 GW", "28.6 GWp", "12.2 GW†", "35.1 GWp", "9.4 GW†"]]
text(s, 5.15, 1.45, 3.8, 0.4, ["Riyadh"], size=18, color=MAROON, align=PP_ALIGN.CENTER)
s.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True
text(s, 8.95, 1.45, 3.8, 0.4, ["NEOM"], size=18, color=MAROON, align=PP_ALIGN.CENTER)
s.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True
hline(s, 5.25, 8.85, 1.9, color=MAROON, width=1.25)
hline(s, 9.05, 12.65, 1.9, color=MAROON, width=1.25)
table(s, 0.75, 1.98, [4.4, 1.9, 1.9, 1.9, 1.9], rows, size=17, row_h=0.55, bold_col0=True)
text(s, 0.75, 6.0, 11.8, 0.5, ["† More than today's national pool of flexible loads (7.1 GW): a battery covers the rest."],
     size=14, color=GRAY)
source(s, "At 90% hourly matching. PV and flexibility needed at each size; what each size costs follows in Part 3.")

s = new_slide("Assumptions for Both Case Studies", 2)
rows = [["", "Assumption"],
        ["Data center", "0.1 MW – 6 GW, constant, always on the grid; figures drawn per MW of data center"],
        ["PV plant", "Fixed tilt; annual output equal to annual use; PVGIS-SARAH3, 2020"],
        ["Flexible loads", "One aggregated class; 8-h shifting; efficiency 0.95; each day energy-neutral"],
        ["Battery", "US$124 / 207 / 338 per kWh (NREL 2025); round trip 0.9; 8%, 15 years"],
        ["Grid", "Tariff 0.18 SAR/kWh (US$0.048); emission factor 0.568 kg CO₂/kWh"],
        ["Cost rule", "Grid reinforcement US$125/kW-yr; carbon US$50/t; contract overhead US$0.25 M/yr"],
        ["Flexible-load pool", "7.1 GW (low) or 29.9 GW (high) in Saudi Arabia; beyond it, a battery covers the rest"]]
table(s, 0.6, 1.5, [2.6, 9.5], rows, size=17, row_h=0.6, bold_col0=True, align_cols=[PP_ALIGN.LEFT, PP_ALIGN.LEFT])
source(s, "Sources: SERA and KAPSARC (tariff, flexible-load pool), Saudi DNA (emission factor), NREL ATB 2025 (battery). "
          "Full list: Paper 2 and the proposal document.")

# =========================================================================================== 3 What We Have Done So Far
divider(3)


def case_divider(n, site, subs):
    """Lighter divider inside Part 3, one for each case study."""
    s = maroon_slide(f"Case Study {n}: {site}", subs)
    text(s, 1.0, 2.88, 11.33, 0.45, [f"PART 3  ·  CASE STUDY {n} OF 2"], size=17, color=ON_MAROON, align=PP_ALIGN.CENTER)
    for p in s.placeholders[1].text_frame.paragraphs:
        p.runs[0].font.size = Pt(19)
    return s


def big_number(s, x, pairs):
    """Key numbers stacked beside a figure: (number, size, explanation)."""
    y = 1.75
    for num, size, expl in pairs:
        text(s, x, y, 3.8, 0.9, [num], size=size, color=MAROON if size > 40 else DARK)
        s.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True
        y += 1.0 if size > 40 else 0.65
        text(s, x, y, 3.8, 0.9, [expl], size=17, color=MID)
        y += 1.1


def fig_slide(title, fig, w, co, pts, src, co_size=18, co_h=1.15):
    """One figure, one key number in a callout, and two or three short points."""
    s = new_slide(title, 3)
    picture(s, fig, 0.55, 1.45, w=w)
    x = 0.55 + w + 0.4
    cw = 12.75 - x
    callout(s, x, 1.65, cw, co_h, co, size=co_size)
    text(s, x, 1.65 + co_h + 0.3, cw, 6.5 - (1.95 + co_h), pts, size=17, color=DARK, bullets=True, space=12)
    source(s, src)
    return s


def applied_slide(title, facts, rows, widths, note, co, src):
    """A case study applied to an announced project: public facts on the left, the per-MW results scaled to its size
    on the right (the model is linear, so no new run is needed)."""
    s = new_slide(title, 3)
    box(s, 0.6, 1.5, 3.85, 3.95,
        [[("Announced project", {"bold": True, "color": MAROON, "size": 18})]] + [[(f, {})] for f in facts] +
        [[("", {"size": 6})], [("Only public specifications are used; the load is taken as constant.",
                                 {"color": MID, "size": 14})]],
        fill=PALE, size=16.5, pad=0.22, space=7)
    table(s, 4.75, 1.5, widths, rows, size=15.5, row_h=0.5, bold_col0=True, hl_col=len(rows[0]) - 1,
          align_cols=[PP_ALIGN.LEFT] + [PP_ALIGN.CENTER] * (len(rows[0]) - 1))
    text(s, 4.75, 1.5 + 0.5 * len(rows) + 0.1, sum(widths), 0.6, [note], size=14, color=MID)
    callout(s, 1.2, 5.8, 10.9, 0.7, co, size=17)
    source(s, src)
    return s


# ------------------------------------------------------------------ case study 1: Riyadh
case_divider(1, "Riyadh", ["Inland desert  ·  PV capacity factor 20.96%",
                           "Data centers of 0.1 MW – 6 GW  ·  PV 4.77 MWp per MW  ·  2020 weather",
                           "Applied to an announced campus: HEXAGON, 480 MW"])

s = new_slide("Riyadh: Annual Matching", 3)
picture(s, "f18_annual_matching.png", 0.55, 1.45, w=8.0)
big_number(s, 9.0, [("40.4%", 54, "of consumption is matched in the same hour"),
                    ("59.6%", 32, "still comes from the grid's fossil mix, mostly at night")])
source(s, "Riyadh, PV equal to annual use, 2020 weather; three days in March, per MW of data center. "
          "The shares are the same at every size.")

fig_slide("Riyadh: Hourly Matching vs. Flexibility", "f19_cfe_vs_flex.png", 8.0,
          ["90% needs 2.03 MW of flexibility", "per MW of data center"],
          ["Power, not duration, is the limit: 8 h and 12 h give the same result",
           "4 h needs about 1.7 times the power",
           "The ceiling (91.2%) comes from cloudy days, because each day must be energy-neutral"],
          "Riyadh, 2020 weather. Flexibility per MW of data center: the same at every size.", co_size=17, co_h=1.25)

s = new_slide("Riyadh: Flexibility vs. Battery Size", 3)
text(s, 1.87, 1.45, 9.6, 0.4, ["Per MW of data center"], size=16, color=GRAY, align=PP_ALIGN.CENTER)
rows = [["Hourly-matching target", "Contracted flexibility", "Battery"], ["60%", "0.63 MW", "5.0 MWh"],
        ["80%", "1.40 MW", "10.3 MWh"], ["90%", "2.03 MW", "13.2 MWh"]]
table(s, 1.87, 1.9, [3.2, 3.2, 3.2], rows, size=22, row_h=0.78, bold_col0=True, hl_row=3)
callout(s, 1.9, 5.15, 9.5, 0.85, ["At 90%: 2.03 MW of flexibility instead of 13.2 MWh of battery"], size=20)
source(s, "Riyadh, 2020 weather. Each value is the least that reaches the target: power for flexibility, energy for the battery. "
          "For 100 MW: 203 MW or 1,320 MWh.")

s = new_slide("Riyadh: The Three Pillars at 90%", 3)
rows = [["Per 100 MW of data center", "Grid only", "Annual matching", "PV + battery", "EEF"],
        ["Supply of the data center", "grid", "grid", "grid", "grid"],
        ["Hourly matching (%)", "0", "40.4", "90", "90"],
        ["Emissions, hourly accounting (kt CO₂/yr)", "498", "296", "49.8", "49.8"],
        ["New storage (MWh)", "0", "0", "1,320", "0"],
        ["Direct matching cost (US$ M/yr)", "0", "≈ 0", "38.7", "21.7*"],
        ["Summer-evening load added (MW)", "100", "100", "4.1", "0.7"]]
table(s, 0.6, 1.5, [4.3, 1.85, 2.15, 1.9, 1.9], rows, size=17, row_h=0.5, bold_col0=True, hl_col=4)
callout(s, 1.4, 5.17, 10.5, 0.6, ["EEF: the battery's hourly matching with no storage, at 56% of its direct cost (US$21.7 M vs. 38.7 M a year)"], size=16.5)
text(s, 0.6, 5.9, 12.1, 0.7, ["* At US$0.05 per kWh shifted (US$10.9–32.6 M/yr for US$0.025–0.075). Emissions: hourly unmatched "
                              "energy × 0.568 kg CO₂/kWh. Summer evening: June–September, 18:00–02:00 (Paper 2 reports "
                              "19:00–23:00 all year: 6 and 5 MW)."], size=13, color=GRAY)
source(s, "Riyadh, 2020 weather; every value scales with size. Nasser and Ehsani, TPEC 2027 (under review), Table IV.")

fig_slide("Riyadh: Where the Cost Comes From", "f25_cost_buildup.png", 7.6,
          ["At 90%, EEF costs US$28.0", "per MWh, the lowest of the four"],
          ["Annual matching pays nothing to match, but keeps the evening load and 60% of the hours unmatched",
           "EEF pays for flexibility and its contract fee, and removes almost all the rest",
           "EEF is US$3.2/MWh below annual matching and US$17.4 below the battery"],
          "Riyadh, 90%, 100 MW; US$50/MWh shifted, US$125/kW-yr, US$50/t. Battery: cheapest design, 12.5 MWh/MW "
          "(US$36.7 M/yr); Table IV: 13.2 MWh (US$38.7 M).",
          co_size=17, co_h=1.25)

fig_slide("Riyadh: Break-Even Price of Flexibility", "f21_breakeven.png", 7.0,
          ["EEF is cheaper than storage below", "US$0.089 per kWh shifted"],
          ["Break-even: the battery's annual cost divided by the energy EEF shifts at the same target",
           "Range US$0.051–0.146 with the battery cost",
           "The low case is close to the cloud-computing tariff of US$0.048 per kWh"],
          "Riyadh, 2020 weather. The break-even is the same at every size.")

fig_slide("Riyadh: Best Option by Matching Target", "f22a_by_target.png", 7.8,
          ["From 100 MW up, EEF is best", "for 85–99.5% hourly matching"],
          ["Per MWh, the grid, annual matching and the battery cost the same at every size",
           "EEF adds a fixed contract fee (US$0.25 M a year), so its cost falls with size",
           "At 1 MW, EEF costs more than annual matching; 100 MW and 1 GW overlap",
           "All targets and sizes together: two slides on"],
          "Cost above the tariff, with grid reinforcement (US$125/kW-yr) and carbon (US$50/t). 'Best' also requires freeing "
          "≥ 90% of the summer-evening load.")

fig_slide("Riyadh: EEF at Different Data-Center Sizes", "f22b_by_size.png", 7.8,
          ["At 90%, EEF is the cheapest", "from about 8 MW to 3.5 GW"],
          ["Lower limit set by the contract fee: 3.3, 8.2 or 33 MW for US$0.1, 0.25 or 1 M a year",
           "Upper limit set by the pool: 2.03 MW per MW, so 7.1 GW lasts to 3.5 GW (1.75 GW if only half can be contracted)",
           "Beyond it, a battery covers the rest; the larger pool (29.9 GW) lasts to about 15 GW"],
          "Riyadh, 90% target. Cost above the tariff, with grid reinforcement (US$125/kW-yr) and carbon (US$50/t).")

fig_slide("Riyadh: Best Option at Every Target and Size", "f22c_size_map.png", 7.8,
          ["EEF is best for 85–99.5%,", "from about 8–11 MW", "to about 3–5 GW"],
          ["Below about 10 MW: annual matching, because the contract fee falls on little energy",
           "Below 85%: EEF is the cheapest, but it leaves part of the summer evening on the grid",
           "Above the dashed line, today's pool (7.1 GW) runs out; the larger pool (29.9 GW) keeps EEF best to 6 GW"],
          "Riyadh, 2020 weather; 14 targets (42–99.5%), sizes 0.1 MW–6 GW. Base values: flexibility US$50/MWh, "
          "US$125/kW-yr, US$50/t, contract fee US$0.25 M/yr.", co_size=17, co_h=1.4)

s = new_slide("Riyadh: The Summer Evening Peak", 3)
picture(s, "f23_evening.png", 0.55, 1.45, w=7.6)
text(s, 8.65, 1.75, 4.1, 4.5,
     [[("6,000 MW", {"bold": True, "size": 30, "color": MAROON})],
      [("added at the summer-evening peak by a 6-GW campus on grid supply alone: 7.8% of the 2025 peak", {"color": MID})],
      [("45 MW", {"bold": True, "size": 30, "color": MAROON})],
      [("under EEF, leaving the margin to other growth", {"color": MID})]],
     size=17, color=DARK, space=10)
source(s, "Mean load added on summer evenings (June–September, 18:00–02:00), at 90%. Per-MW results scaled to each size; "
          "2025 peak 77.1 GW.")

fig_slide("Riyadh: Ten Weather Years", "f24_weather_years.png", 7.4,
          ["90% in 9 of 10 years,", "with the PV sized on the", "ten-year mean + 5%"],
          ["Paper 2 used one weather year (2020); this check, new in the proposal, uses 2014–2023",
           "2020 was Riyadh's sunniest year of the decade",
           "Contract needed: 1.83–2.41 MW per MW, depending on the year",
           "The break-even stays near US$0.09 per kWh"],
          "PVGIS-SARAH3, 2014–2023 (the latest ten years available).", co_size=17, co_h=1.4)

# per-MW results of this case study x 480 MW (Table IV designs: 202.9 MW and 1,319.5 MWh per 100 MW)
applied_slide("Riyadh Applied: HEXAGON, a 480-MW Tier IV Campus",
              ["HEXAGON, government data center of SDAIA, Riyadh", "Up to 480 MW", "Uptime Tier IV",
               "Foundation stone: January 2026"],
              [["At 90% hourly matching", "PV + battery", "EEF"],
               ["PV", "2.29 GWp", "2.29 GWp"],
               ["New storage", "6.3 GWh", "0"],
               ["Contracted flexibility", "0", "974 MW"],
               ["Direct matching cost (US$ M/yr)", "186", "104"],
               ["Summer-evening load added (MW)", "20", "3.6"],
               ["Emissions, hourly accounting (kt CO₂/yr)", "239", "239"]],
              [3.95, 1.95, 1.95],
              "On grid supply alone: 480 MW on summer evenings and 2,390 kt CO₂/yr. EEF uses 14% of today's "
              "flexibility pool (7.1 GW).",
              ["Tier IV stays Tier IV: EEF never controls the data center"],
              "SDAIA announcement, January 2026 (Saudi Gazette; W.Media). Per-MW results of this case study × 480 MW; "
              "at this size the contract fee is negligible.")

# ------------------------------------------------------------------ case study 2: NEOM
case_divider(2, "NEOM", ["Red Sea coast  ·  PV capacity factor 21.37%",
                         "Data centers of 0.1 MW – 6 GW  ·  PV 5.85 MWp per MW  ·  2020 weather",
                         "Applied to an announced campus: Oxagon, 1.5 GW"])

s = new_slide("NEOM: Annual Matching", 3)
picture(s, "n18_annual_matching.png", 0.55, 1.45, w=8.0)
big_number(s, 9.0, [("41.5%", 54, "of consumption is matched in the same hour"),
                    ("58.5%", 32, "still comes from the grid's fossil mix, mostly at night")])
source(s, "NEOM–Oxagon, PV equal to annual use, 2020 weather; three days in March, per MW of data center. "
          "The shares are the same at every size.")

fig_slide("NEOM: Hourly Matching vs. Flexibility", "n19_cfe_vs_flex.png", 8.0,
          ["90% needs 1.57 MW of flexibility", "per MW, with the PV 25% larger"],
          ["With PV equal to annual use, EEF reaches at most 89.5%",
           "So the PV is 25% larger (5.85 MWp per MW), and each day starts at 09:00: NEOM lies 11° west of Riyadh",
           "The ceiling then rises to 98.4%"],
          "NEOM–Oxagon, 2020 weather. Flexibility per MW of data center: the same at every size.", co_size=17, co_h=1.25)

s = new_slide("NEOM: Flexibility vs. Battery Size", 3)
text(s, 1.87, 1.45, 9.6, 0.4, ["Per MW of data center"], size=16, color=GRAY, align=PP_ALIGN.CENTER)
rows = [["Hourly-matching target", "Contracted flexibility", "Battery"], ["60%", "0.58 MW", "4.7 MWh"],
        ["80%", "1.34 MW", "10.0 MWh"], ["90%*", "1.57 MW", "12.2 MWh"]]
table(s, 1.87, 1.9, [3.2, 3.2, 3.2], rows, size=22, row_h=0.78, bold_col0=True, hl_row=3)
callout(s, 1.9, 5.15, 9.5, 0.85, ["At 90%: 1.57 MW of flexibility instead of 12.2 MWh of battery"], size=20)
text(s, 1.87, 6.1, 9.6, 0.4, ["* PV 25% larger at 90%; PV equal to annual use at 60% and 80%."], size=13, color=GRAY)
source(s, "NEOM–Oxagon, 2020 weather. Each value is the least that reaches the target. For 100 MW: 157 MW or 1,223 MWh.")

s = new_slide("NEOM: The Three Pillars at 90%", 3)
rows = [["Per 100 MW of data center", "Grid only", "Annual matching", "PV + battery", "EEF"],
        ["Supply of the data center", "grid", "grid", "grid", "grid"],
        ["Hourly matching (%)", "0", "41.5", "90", "90"],
        ["Emissions, hourly accounting (kt CO₂/yr)", "498", "291", "49.8", "49.8"],
        ["New storage (MWh)", "0", "0", "1,223", "0"],
        ["Direct matching cost (US$ M/yr)", "0", "≈ 0", "35.9", "20.9*"],
        ["Summer-evening load added (MW)", "100", "100", "4.8", "5.9"]]
table(s, 0.6, 1.5, [4.3, 1.85, 2.15, 1.9, 1.9], rows, size=17, row_h=0.5, bold_col0=True, hl_col=4)
callout(s, 1.4, 5.17, 10.5, 0.6, ["EEF: the battery's hourly matching with no storage, at 58% of its direct cost (US$20.9 M vs. 35.9 M a year)"], size=16.5)
text(s, 0.6, 5.9, 12.1, 0.7, ["* At US$0.05 per kWh shifted (US$10.4–31.3 M/yr for US$0.025–0.075). Battery at US$207/kWh; both "
                              "use the PV 25% larger. Summer evening: June–September, 18:00–02:00 (19:00–23:00 all year: "
                              "4.4 and 5.5 MW)."], size=13, color=GRAY)
source(s, "NEOM–Oxagon, 2020 weather; every value scales with size. Same method as Table IV of Paper 2 (run_base.py).")

fig_slide("NEOM: Where the Cost Comes From", "n25_cost_buildup.png", 7.6,
          ["At 90%, EEF costs US$27.8", "per MWh, the lowest of the four"],
          ["Almost the same build-up as in Riyadh (US$28.0)",
           "EEF pays less for flexibility here (1.57 MW per MW), but leaves more of the evening (US$0.8 of reinforcement)",
           "EEF is US$3.1/MWh below annual matching and US$16.7 below the battery"],
          "NEOM–Oxagon, 90%, 100 MW; US$50/MWh shifted, US$125/kW-yr, US$50/t. Battery (12.2 MWh/MW) and EEF use the "
          "PV 25% larger, as in the pillars table.", co_size=17, co_h=1.25)

fig_slide("NEOM: Break-Even Price of Flexibility", "n21_breakeven.png", 7.0,
          ["EEF is cheaper than storage below", "US$0.086 per kWh shifted"],
          ["Range US$0.052–0.141 with the battery cost",
           "Almost the same as in Riyadh (US$0.089)",
           "The break-even hardly moves with the target, so it is a property of the site"],
          "NEOM–Oxagon, 2020 weather. The break-even is the same at every size.")

fig_slide("NEOM: Best Option by Matching Target", "n22a_by_target.png", 7.8,
          ["From 100 MW up, EEF is best", "for 85–99.5% hourly matching"],
          ["The same range as in Riyadh",
           "At 1 MW, the contract fee puts EEF above annual matching; at 10 MW, EEF is best for most targets from 85% up",
           "All targets and sizes together: two slides on"],
          "Cost above the tariff, with grid reinforcement (US$125/kW-yr) and carbon (US$50/t). 'Best' also requires freeing "
          "≥ 90% of the summer-evening load.")

fig_slide("NEOM: EEF at Different Data-Center Sizes", "n22b_by_size.png", 7.8,
          ["At 90%, EEF is the cheapest", "from about 8.5 MW to 4.5 GW"],
          ["Each MW needs 1.57 MW of flexibility, less than in Riyadh (2.03 MW), so today's pool (7.1 GW) lasts to 4.5 GW",
           "If only half the pool can be contracted: 2.3 GW, or 9.5 GW with the larger pool (29.9 GW)",
           "Lower limit 3.4–34 MW for a contract fee of US$0.1–1 M a year"],
          "NEOM–Oxagon, 90% target. Cost above the tariff, with grid reinforcement (US$125/kW-yr) and carbon (US$50/t).")

fig_slide("NEOM: Best Option at Every Target and Size", "n22c_size_map.png", 7.8,
          ["EEF is best for 85–99.5%,", "from about 7–12 MW", "to about 3.5–6 GW"],
          ["The same picture as in Riyadh, shifted to larger sizes: NEOM needs less flexibility per MW",
           "Below about 10 MW: annual matching; below 85%: EEF is the cheapest, but the evening is not freed",
           "With the larger pool (29.9 GW), EEF stays best up to 6 GW"],
          "NEOM–Oxagon, 2020 weather; 14 targets (42–99.5%), sizes 0.1 MW–6 GW. Base values: flexibility US$50/MWh, "
          "US$125/kW-yr, US$50/t, contract fee US$0.25 M/yr.", co_size=17, co_h=1.4)

s = new_slide("NEOM: The Summer Evening Peak", 3)
picture(s, "n23_evening.png", 0.55, 1.45, w=7.6)
text(s, 8.65, 1.75, 4.1, 4.5,
     [[("6,000 MW", {"bold": True, "size": 30, "color": MAROON})],
      [("added at the summer-evening peak by a 6-GW campus on grid supply alone: 7.8% of the 2025 peak", {"color": MID})],
      [("355 MW", {"bold": True, "size": 30, "color": MAROON})],
      [("under EEF, close to the battery (291 MW); dispatched evening-first, the same contract frees the whole evening",
        {"color": MID})]],
     size=17, color=DARK, space=10)
source(s, "NEOM–Oxagon, 90%, PV × 1.25. Mean load added on summer evenings (June–September, 18:00–02:00); 2025 peak "
          "77.1 GW. Evening-first: same contract and target (check_evening_first.py).")

fig_slide("NEOM: Ten Weather Years", "n24_weather_years.png", 7.4,
          ["89.0–90.2% in every year,", "with the same contract"],
          ["The PV and the contract (1.57 MW per MW) are sized on 2020, then kept unchanged for 2014–2023",
           "2020 is a typical year at NEOM, not the sunniest",
           "Holding exactly 90% in every year needs 1.56–1.61 MW per MW"],
          "PVGIS-SARAH3, 2014–2023 (the latest ten years available).", co_size=17, co_h=1.25)

# per-MW results of this case study x 360 MW and x 1,500 MW (156.7 MW and 1,223.1 MWh per 100 MW, PV x 1.25)
applied_slide("NEOM Applied: the 1.5-GW Oxagon Campus",
              ["AI campus of DataVolt at Oxagon, NEOM", "1.5 GW; US$5 billion agreement, February 2025",
               "First phase 300–360 MW, expected in 2028", "100 MW of it developed with HUMAIN"],
              [["At 90% hourly matching", "Phase 1, 360 MW", "Full, 1.5 GW"],
               ["PV (25% larger)", "2.1 GWp", "8.8 GWp"],
               ["Contracted flexibility", "564 MW", "2.35 GW"],
               ["or battery", "4.4 GWh", "18.3 GWh"],
               ["Matching cost, EEF vs. battery (US$ M/yr)", "75 vs. 129", "313 vs. 539"],
               ["Summer evening: grid only → EEF (MW)", "360 → 21", "1,500 → 89"],
               ["Share of today's flexibility pool", "8%", "33%"]],
              [3.95, 1.95, 1.95],
              "Evening-first dispatch frees the whole summer evening with the same contract; the flexibility can be "
              "contracted phase by phase.",
              ["Oxagon alone would need a third of today's flexibility pool;", "with HEXAGON, almost half (RQ4)"],
              "NEOM newsroom: DataVolt agreement (Feb 2025); HUMAIN–DataVolt, 100 of 360 MW. Per-MW results of this "
              "case study × size; pool 7.1 GW (KAPSARC).")

# ------------------------------------------------------------------ comparison and Paper 2
s = new_slide("Riyadh vs. NEOM", 3)
rows = [["At 90%, per MW of data center", "Riyadh", "NEOM"],
        ["PV", "4.77 MWp", "5.85 MWp"],
        ["Annual matching (no flexibility)", "40.4%", "41.5%"],
        ["Flexibility", "2.03 MW", "1.57 MW"],
        ["Battery (the alternative)", "13.2 MWh", "12.2 MWh"],
        ["EEF cost as a share of the battery's", "56%", "58%"],
        ["Total cost: EEF vs. annual matching (US$/MWh)", "28.0 vs. 31.2", "27.8 vs. 30.9"],
        ["Summer-evening load added: EEF vs. battery", "0.7% vs. 4.1%", "5.9% vs. 4.8%"],
        ["Break-even price of flexibility", "US$0.089/kWh", "US$0.086/kWh"],
        ["EEF is the cheapest, by size", "≈ 8 MW to ≈ 3.5 GW", "≈ 8.5 MW to ≈ 4.5 GW"],
        ["Ten weather years", "90% in 9 of 10 years*", "89.0–90.2% every year"]]
table(s, 1.15, 1.42, [4.9, 3.15, 3.15], rows, size=15.5, row_h=0.4, bold_col0=True,
      align_cols=[PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.CENTER])
callout(s, 1.6, 5.95, 10.1, 0.55, ["The same conclusion at both sites, from about 8 MW to 3.5–4.5 GW"], size=17)
source(s, "Summer evening: June–September, 18:00–02:00 (0% at both sites if EEF is dispatched evening-first). "
          "* PV sized on the ten-year mean + 5%. Size range with today's pool (7.1 GW).")

fig_slide("When Does EEF Beat Annual Matching and the Battery?", "f26_value_map.png", 7.6,
          ["Against the battery: robust", "Against annual matching:", "only with grid and carbon value"],
          ["Battery: EEF wins below US$51–139 per MWh shifted (low–high battery cost), with or without grid and carbon value",
           "Annual matching: EEF wins only if grid room is worth ≥ US$97/kW-yr or hourly carbon ≥ US$39/t",
           "Each extra hour-matched MWh costs US$50 with EEF and US$85 with the battery"],
          "Riyadh, 90%, 100 MW; NEOM within 1%. Base case: US$50/MWh, US$125/kW-yr, US$50/t. New Jersey's Data Center "
          "Fair Share Act (July 2026) already makes data centers pay for the grid capacity they use.", co_size=17, co_h=1.4)

fig_slide("Accounted vs. Physical Emissions", "f27_physical_emissions.png", 7.6,
          ["Physical gain over annual", "matching once midday emissions", "fall below 95% of the night's"],
          ["Hourly accounting: 57 kg CO₂ per MWh of load with EEF vs. 338 with annual matching",
           "Today, thermal units are on the margin all day: annual matching ≈ 0, EEF 15, battery 31 (shifting losses)",
           "The gain grows with the midday PV surplus (duck curve 3× deeper by 2030); RQ4 measures it"],
          "Riyadh, 90%. Marginal factor 0.568 t/MWh, and r × 0.568 in midday hours when the PV exceeds the load; crossover "
          "r = 0.95 at both sites. Duck curve: KAPSARC (2026).", co_size=17, co_h=1.4)

paper_slide(2, "External Energy Flexibility",
            "External Energy Flexibility: Reliable, Low-Cost and 24/7 Carbon-Free Power for AI Data Centers in Saudi Arabia",
            "IEEE TPEC 2027",
            ["Defines the actors, the hourly accounting rule and the control architecture of EEF",
             "Formulates linear programs and compares EEF with grid supply, annual matching and PV with batteries",
             "Sweeps targets of 42–99.9% and sizes of 0.1 MW–1.5 GW in Riyadh, and repeats the analysis at NEOM"],
            ["At 90%: 2.03 MW of flexibility per MW instead of 13.2 MWh of battery,",
             "and cheaper whenever flexibility costs less than US$0.089 per kWh"], 3)

# =========================================================================================== 4 What Remains to Be Done
divider(4)
s = new_slide("Limitations of the Preliminary Results", 4)
rows = [["Limitation", "First check, done in this proposal", "Remaining work"],
        ["Perfect foresight", "Rule with no forecast: within 2.7 points of the plan, ten years, both sites",
         "RQ2: day-ahead scheduling and MPC"],
        ["Evening use depends on the dispatch", "Evening-first dispatch frees the whole summer evening, same contract",
         "RQ2: evening priority in control"],
        ["Emissions by accounting only", "Physical emissions: EEF gains once midday emissions fall below 95% of the night's",
         "RQ4: marginal factors from national dispatch"],
        ["Cost of flexibility unknown", "Value map: beats the battery below US$51–139/MWh; annual matching needs grid or carbon value",
         "RQ3: cost for each load type"],
        ["Hourly credits not in standards", "Capacity contracts with other loads already exist (BYOC, 2026)",
         "RQ3: accounting rule and contracts"],
        ["One data center; usable pool unknown", "Size limits for fee and pool share: 3–34 MW up to 0.9–19 GW",
         "RQ4: data centers sharing one pool"]]
table(s, 0.6, 1.5, [3.3, 5.3, 3.5], rows, size=15, row_h=0.68, head_h=0.45,
      align_cols=[PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.LEFT], bold_col0=True,
      color_fn=lambda i, j, v: MAROON if (j == 2 and i > 0) else None)
source(s, "Checks: check_rule_dispatch.py, check_evening_first.py, physical_emissions.py, value_sensitivity.py.")


def proposed_slides(rq, name, question, method, hyp, expected, output, between=None):
    """Two slides per research question still to answer: the question and the methodology, then the hypothesis and
    the expected outcome. Named by research question, as in the proposal document (the dissertation chapters come later)."""
    s = new_slide(f"{rq}: {name}", 4)
    box(s, 0.6, 1.5, 12.1, 0.95, [[("Question   ", {"bold": True, "color": MAROON}), (question, {"italic": True})]],
        fill=PALE, size=20, anchor=MSO_ANCHOR.MIDDLE, pad=0.25)
    text(s, 0.9, 2.8, 11.5, 0.5, ["Methodology"], size=20, color=MAROON)
    s.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True
    text(s, 0.9, 3.35, 11.5, 3.2, method, size=20, color=DARK, bullets=True, space=10)
    if between:
        between()
    s = new_slide(f"{rq}: Hypothesis and Expected Outcome", 4)
    box(s, 0.6, 1.6, 12.1, 1.3, [[("Hypothesis:  ", {"bold": True, "color": MAROON}), (hyp, {})]],
        fill=TINT, size=21, anchor=MSO_ANCHOR.MIDDLE, pad=0.3)
    for k, (a, b) in enumerate((("Expected outcome", expected), ("Output", output))):
        y = 3.35 + k * 1.45
        text(s, 0.9, y, 3.0, 0.6, [a], size=20, color=MAROON)
        s.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True
        text(s, 3.9, y, 8.8, 1.2, [b], size=20, color=DARK)


def rq2_first_test():
    s = new_slide("RQ2: A First Test Without Perfect Foresight", 4)
    text(s, 0.6, 1.5, 12.1, 0.75,
         [[("A simple rule with no forecast:  ", {"bold": True, "color": MAROON}),
           ("absorb the PV surplus up to the contract while the night ahead can return it; step back by the deficit "
            "at night.", {})]], size=18, color=DARK)
    rows = [["2014–2023, contract fixed on 2020", "Riyadh", "NEOM"],
            ["Plan with perfect foresight", "86.1–90.0%", "89.0–90.2%"],
            ["Rule with no forecast", "83.7–87.3%", "87.0–88.3%"],
            ["Gap to the plan", "2.3–2.7 points", "1.8–2.1 points"],
            ["Rule with yesterday's PV as the forecast", "within 0.06 points", "equal to the plan"],
            ["Summer evening freed by the rule", "98–100%", "≈ 100%"]]
    table(s, 1.5, 2.45, [4.9, 2.6, 2.6], rows, size=18, row_h=0.5, bold_col0=True, hl_row=3)
    callout(s, 1.5, 5.6, 10.1, 0.75, ["Most of the planned matching survives without a forecast;",
                                      "RQ2 closes the last 2–3 points"], size=17)
    source(s, "2020 PV and contract (2.03 and 1.57 MW per MW) in every year. With yesterday's PV, 0.1–0.2% of the shifted "
              "energy in Riyadh is not returned the same day.")


proposed_slides("RQ2", "Control Under Uncertainty",
               "How should EEF be controlled in operation, and how much matching survives forecast errors and partial "
               "delivery by the loads?",
               ["Day-ahead schedule of the flexible loads, corrected by intraday model-predictive control",
                "Forecast errors in PV output and partial delivery by the loads",
                "Real load types: desalination, district cooling with thermal storage, pumping",
                "Evening priority: free the summer evening first, with the same contract",
                "Design on some weather years, test on the others (2014–2023)"],
               "with day-ahead scheduling and MPC, EEF comes within 1 point of the plan, and the data center's supply is never at risk.",
               "Matching between the no-forecast rule (83.7–87.3% in Riyadh) and the plan (86.1–90.0%), close to the plan",
               "Dissertation section; journal version after graduation (IEEE Transactions on Smart Grid)",
               between=rq2_first_test)
proposed_slides("RQ3", "Conditions, Contracts and Accounting",
               "Under what conditions does EEF cost less than storage, and which contracts and accounting rule make it work?",
               ["Decision maps over flexibility price, battery cost, grid-room value and carbon value (first map done)",
                "Cost of flexibility for each load type, from Saudi operating data",
                "Hourly accounting rule: baselines, additionality, no double counting",
                "Contracts for single-buyer and liberalized markets, compared with Bring Your Own Capacity"],
               "EEF beats storage wherever flexibility costs less than the battery per kWh shifted, and annual matching "
               "only where grid room or hourly carbon is paid for.",
               "A decision map, with the values of grid room and carbon at which EEF pays, and a contract set that a "
               "Saudi regulator can adopt",
               "Dissertation section; journal version after graduation (Applied Energy)")
proposed_slides("RQ4", "Limits at National Scale",
               "At what scale does external flexibility run out, and what supply mix is best beyond it?",
               ["Several data centers sharing one pool: HEXAGON and Oxagon alone need 3.3 GW, 47% of today's 7.1 GW",
                "Marginal emission factors from a national dispatch model, 2025 and 2030 fleets",
                "Zonal model of the Saudi grid with transmission limits",
                "Best mix beyond saturation: EEF with storage and PV oversizing"],
               "external flexibility saturates only at GW scale; beyond it, a hybrid of EEF and storage is least-cost.",
               "Saturation size (first estimate 0.9–19 GW, by pool and usable share), and EEF's physical carbon gain with "
               "the 2025 and 2030 fleets",
               "Dissertation section; journal version after graduation (IEEE Transactions on Sustainable Energy)")

# ------------------------------------------------------------------ scope control
s = new_slide("Scope for October 2027: Core and Extension", 4)
rows = [["", "Core: in the dissertation", "Extension: if time allows, or journal"],
        ["RQ2", "Day-ahead scheduling and MPC with PV forecast errors and partial delivery; three load types; 2014–2023",
         "Stochastic or robust control; price-responsive loads"],
        ["RQ3", "Decision maps; hourly accounting rule; contracts for the single-buyer market",
         "Contracts for liberalized markets; cost data from operators"],
        ["RQ4", "Data centers sharing one pool; marginal emissions from national dispatch",
         "Zonal transmission limits; 2030 fleet scenarios"]]
table(s, 0.6, 1.55, [0.9, 6.2, 5.0], rows, size=17, row_h=1.0, head_h=0.5,
      align_cols=[PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.LEFT], hl_col=1,
      color_fn=lambda i, j, v: MAROON if (j == 0 and i > 0) else None)
text(s, 0.6, 5.35, 12.1, 0.9,
     ["Each RQ ends in a dissertation section by its date on the timeline. The core of each RQ uses the model and data "
      "already built; the extensions do not block the defense."], size=18, color=DARK)

# ------------------------------------------------------------------ implementation
s = new_slide("Implementing EEF in Saudi Arabia", 4)
rows = [["Actor", "Role in EEF"],
        ["Data center", "Pays the tariff as today plus the EEF fee; sponsors the PV"],
        ["SPPC (single buyer)", "Buys all PV output under a power purchase agreement"],
        ["National Grid SA", "Checks the network and dispatches"],
        ["Aggregator", "Contracts, schedules and settles the flexible loads"],
        ["Flexible loads", "Absorb the PV at noon and step back at night"],
        ["SERA (regulator)", "Licenses the aggregator and sets the rules"]]
table(s, 0.6, 1.55, [2.45, 5.75], rows, size=16.5, row_h=0.62, bold_col0=True, align_cols=[PP_ALIGN.LEFT, PP_ALIGN.LEFT])
box(s, 9.0, 1.55, 3.75, 4.3,
    [[("What the rules still need", {"bold": True, "color": MAROON, "size": 18})],
     [("1   An aggregator licence", {})], [("2   A baseline and verification standard for flexible loads", {})],
     [("3   Hourly certificates for credited flexibility", {})], [("", {"size": 6})],
     [("No wheeling is needed: the single buyer already buys all the PV.", {"color": MID, "size": 15})]],
    fill=PALE, size=16.5, pad=0.22, space=8)
source(s, "Actors, contracts C1–C6 and regulatory gaps: Paper 2, the proposal document and the Saudi implementation framework.")

# ------------------------------------------------------------------ timeline
s = new_slide("Timeline to the Final Defense", 4)
months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct"]
gx, gw, lw = 4.2, 0.85, 3.5
for k, m in enumerate(months):
    text(s, gx + k * gw, 1.5, gw, 0.35, [m], size=14, color=GRAY, align=PP_ALIGN.CENTER)
hline(s, 0.6, gx + 10 * gw, 1.88, color=DARK, width=1.0)
tasks = [("RQ2   Control under uncertainty", 0, 5, MAROON),
         ("RQ3   Contracts and accounting", 3, 7, MAROON),
         ("RQ4   Limits at scale", 5, 8, MAROON),
         ("Dissertation writing", 6, 9, GRAY)]
RH = 0.64
for k, (lab, a, b, col) in enumerate(tasks):
    y = 2.05 + k * RH
    text(s, 0.6, y, lw, 0.42, [lab], size=15.5, color=DARK)
    bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(gx + a * gw + 0.04), Inches(y + 0.07), Inches((b - a) * gw - 0.08), Inches(0.28))
    _plain(bar, col)
for k, (lab, m) in enumerate((("Preliminary examination", 2.5), ("Final defense", 9.5))):
    y = 2.05 + (len(tasks) + k) * RH
    text(s, 0.6, y, lw, 0.42, [lab], size=15.5, color=DARK)
    s.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True
    d = s.shapes.add_shape(MSO_SHAPE.DIAMOND, Inches(gx + m * gw - 0.16), Inches(y + 0.04), Inches(0.32), Inches(0.32))
    _plain(d, DARK)
hline(s, 0.6, gx + 10 * gw, 6.08, color=RULE)
text(s, 0.6, 6.2, 12.1, 0.45,
     [[("Under review  ", {"bold": True, "color": MAROON}), ("TPEC 2027 (two)        ", {}),
       ("After graduation  ", {"bold": True, "color": MAROON}), ("journal versions of the RQ2–RQ4 work", {})]], size=15.5, color=DARK)

# =========================================================================================== 5 Conclusion
divider(5)
s = new_slide("Conclusions", 5)
text(s, 0.9, 1.65, 11.6, 5.0,
     ["EEF lets an inflexible AI data center go from 40% to 90% hourly matching with the flexibility of other grid "
      "loads, without storage: 2.03 MW per MW in Riyadh and 1.57 at NEOM, instead of 13.2 MWh of battery",
      "It beats the battery below about US$0.09 per kWh shifted, with no value assumed for grid room or carbon",
      "It beats annual matching only where grid room (≥ US$97/kW-yr) or hourly carbon (≥ US$39/t) is valued; its "
      "physical carbon gain needs a midday PV surplus",
      "The result holds at two sites, over ten weather years, from about 8 MW to 3.5–4.5 GW (HEXAGON, 480 MW, and "
      "Oxagon, 1.5 GW, lie inside), and within 2.7 points of the plan without a forecast",
      "Remaining: control, contracts and accounting, and limits at scale (RQ2–RQ4); final defense in October 2027"],
     size=20, color=DARK, bullets=True, space=14)

s = new_slide("Expected Contributions", 5)
contrib = ["External Energy Flexibility: a smart-grid service in which a consumer contracts other loads' flexibility for its own hourly clean supply",
           "An hourly accounting rule and six contracts that make the credits verifiable",
           "A planning model and a three-pillar comparison with grid supply, annual matching and storage, in accounted and physical emissions",
           "Control of EEF under forecast and delivery uncertainty",
           "Decision maps for the value of flexibility, grid room and carbon; limits at scale; a framework for Saudi Arabia's single-buyer market"]
for k, c in enumerate(contrib):
    y = 1.6 + k * 0.95
    text(s, 0.75, y, 0.6, 0.6, [str(k + 1)], size=26, color=MAROON)
    s.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True
    text(s, 1.45, y + 0.06, 11.2, 0.85, [c], size=19, color=DARK)

# ------------------------------------------------------------------ publications: a list only, the talk covers EEF
s = new_slide("Publications", 5)
AU = "A. A. Nasser and M. Ehsani, "
groups = [("Under review: this research", [
              ("“Reliable, Low-Cost and 24/7 Carbon-Free Power for AI Data Centers: A Review of Flexibility Options with "
               "a Saudi Perspective,”", "IEEE TPEC 2027, under review."),
              ("“External Energy Flexibility: Reliable, Low-Cost and 24/7 Carbon-Free Power for AI Data Centers in "
               "Saudi Arabia,”", "IEEE TPEC 2027, under review.")]),
          ("Published: earlier work", [
              ("“Techno-Economic Optimization of a Grid-Tied PV System with Virtual Storage for a 1 GW Tier IV Data "
               "Center in NEOM, KSA,”", "IEEE TPEC 2026."),
              ("“A Review of Grid-Tied Renewable Energy Integration for Large-Scale Data Centers in Saudi Arabia: Virtual "
               "Storage, Advanced Control, and Demand Response,”", "IEEE TPEC 2026."),
              ("“Two-Stage Optimization of a DC Microgrid with Green Hydrogen for 1 MW Data Center Operation in NEOM, "
               "Saudi Arabia,”", "IEEE INTELEC 2025.")])]
y, n = 1.5, 0
for head, items in groups:
    text(s, 0.75, y, 11.9, 0.4, [head], size=17, color=MAROON)
    s.shapes[-1].text_frame.paragraphs[0].runs[0].font.bold = True
    y += 0.45
    for title, venue in items:
        n += 1
        text(s, 0.75, y, 0.55, 0.4, [f"[{n}]"], size=15, color=GRAY)
        text(s, 1.3, y, 11.4, 0.7, [[(AU, {}), (title + " ", {}), (venue, {"color": GRAY})]], size=15, color=DARK, space=0)
        y += 0.64
    y += 0.14
text(s, 0.75, y, 11.9, 0.7, [[("After graduation:  ", {"bold": True, "color": MAROON, "size": 17}),
                              ("journal versions of the RQ2–RQ4 work (IEEE Transactions on Smart Grid, Applied Energy, "
                               "IEEE Transactions on Sustainable Energy)", {})]], size=15, color=DARK)

# ================================================================== Thank you
closing_slide("Thank you", "Questions and discussion")

# page numbers "k / N": content slides in the order they were made, numbered out of the full deck
k = 0
for i, sl in enumerate(prs.slides, 1):
    if sl.slide_layout.name == LAYOUT_CONTENT.name:
        PAGE_NUMBERS[k].text = f"{i} / {count}"
        k += 1
assert k == len(PAGE_NUMBERS)
prs.save(OUT)
print("wrote", OUT.name, "with", count, "slides")
