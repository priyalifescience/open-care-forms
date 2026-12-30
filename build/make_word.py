"""Makes one Word copy of each form. A home can change it freely."""
from docx import Document
from docx.enum.table import WD_ROW_HEIGHT_RULE
from docx.enum.text import WD_LINE_SPACING, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Mm, Pt, RGBColor
import datetime
from common import ED, LEADS, PROJECT, stamp

INK, GREY, GREEN = RGBColor(0x11, 0x11, 0x11), RGBColor(0x55, 0x55, 0x55), RGBColor(0x86, 0xBC, 0x24)


def el(tag, **a):
    e = OxmlElement("w:" + tag)
    for k, v in a.items(): e.set(qn("w:" + k), str(v))
    return e


def put(q, text, size=8, bold=False, color=None):
    r = q.add_run(text); r.bold = bold; r.font.size = Pt(size)
    if color: r.font.color.rgb = color


def gap(d, pt=5):
    q = d.add_paragraph(); q.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY; q.paragraph_format.line_spacing = Pt(pt); put(q, "", 1)


def edges(c, on):
    b = el("tcBorders")
    for k in ("top", "left", "bottom", "right"): b.append(el(k, val="single" if on else "nil", sz=4, space=0, color="8E8E8E"))
    c._tc.get_or_add_tcPr().append(b)


def fill(c, color): c._tc.get_or_add_tcPr().append(el("shd", val="clear", color="auto", fill=color))


def grid(d, widths, total=18.0):
    t = d.add_table(rows=0, cols=len(widths)); t.autofit = False; ws = [Cm(x * total / sum(widths)) for x in widths]; m = el("tblCellMar")
    for side in ("left", "right"): m.append(el(side, w=60, type="dxa"))
    t._tbl.tblPr.append(m)
    for g, x in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), ws): g.set(qn("w:w"), str(int(x / 635)))
    return t, ws


def line(t, ws, h=None, header=False):
    r = t.add_row(); r._tr.get_or_add_trPr().append(el("cantSplit"))
    if header: r._tr.get_or_add_trPr().append(el("tblHeader"))
    if h: r.height = Mm(h); r.height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST
    for c, x in zip(r.cells, ws): c.width = x
    return r.cells


def label(q, t, required=False, size=8, bold=False):
    if required: put(q, "\u25A0 ", 6, color=GREEN)
    put(q, t, size, bold)


def setup(d):
    s = d.sections[0]; s.page_width, s.page_height = Mm(210), Mm(297); s.left_margin, s.right_margin = Cm(1.8), Cm(1.2); s.top_margin = s.bottom_margin = Cm(1.2); s.header_distance = s.footer_distance = Cm(.6)
    n = d.styles["Normal"]; n.font.name = "Arial"; n.font.size = Pt(8.5); n.font.color.rgb = INK; n.element.rPr.rFonts.set(qn("w:eastAsia"), "Arial"); n.paragraph_format.space_after = n.paragraph_format.space_before = Pt(0); n.paragraph_format.line_spacing = 1
    return s


def make_one(f, path):
    d = Document(); s = setup(d)
    put(s.header.paragraphs[0], "[Name of centre and logo]", 8, color=GREY)
    write_form(d, f)
    q = s.footer.paragraphs[0]
    keep = "Keep for: ____________________" if ED.get("local_rule_boxes") else f"Keep: {f['keep']}."
    for x in (f"{keep}   When: {f['when']}.\n", stamp(f) + "\n", "This is a Word copy. The centre may have changed it."): put(q, x, 6.5, color=GREY)
    p = d.core_properties; p.title = f"{f['id']} {f['title']}"; p.author = LEADS; p.comments = ""; p.created = p.modified = datetime.datetime.fromisoformat(f["date"]); d.save(path)


def write_form(d, f):
    """The form itself, added to any document: the single Word copy and the handbook both use it."""
    q = d.add_paragraph(); q.paragraph_format.tab_stops.add_tab_stop(Cm(18), WD_TAB_ALIGNMENT.RIGHT); put(q, f["title"], 14, True); put(q, "\t" + f["id"], 14, True)
    put(d.add_paragraph(), f["reference"] + (".   Our national rule: ________________________   Keep for: ____________" if ED.get("local_rule_boxes") else ""), 7.5, color=GREY)
    if '"required": true' in __import__("json").dumps(f["layout"]): label(d.add_paragraph(), f"Named in, or needed to meet, {ED['required_basis']}. Other fields are our suggestions.", True, 7)
    gap(d)

    def row(fs):
        t, ws = grid(d, [x["width"] for x in fs])
        for c, x in zip(line(t, ws), fs): edges(c, False); c.paragraphs[0].paragraph_format.space_after = Pt(1.5); label(c.paragraphs[0], x["label"], x["required"])
        for c in line(t, ws, 6): edges(c, True)
        gap(d)
    for b in f["layout"]:
        k = b["type"]
        if k == "fields": row(b["fields"])
        elif k == "sign":
            for who in b["who"]: row([{"label": l, "width": w, "required": False} for l, w in ((who + ": name", 2), ("Signature", 2), ("Date", 1))])
        elif k == "text":
            t, ws = grid(d, [1]); c = line(t, ws)[0]; edges(c, False); c.paragraphs[0].paragraph_format.space_after = Pt(1.5); label(c.paragraphs[0], b["label"], b["required"]); edges(line(t, ws, b["height_mm"])[0], True); gap(d)
        elif k == "ticks":
            label(d.add_paragraph(), b["label"], b["required"], 8, True); q = d.add_paragraph()
            for o in b["options"]: put(q, "\u2610\u00A0", 10); put(q, o.replace(" ", "\u00A0"), 8.5); put(q, "    ", 8.5)
            gap(d)
        elif k == "note": t, ws = grid(d, [1]); c = line(t, ws)[0]; edges(c, False); fill(c, "F3F4F0"); put(c.paragraphs[0], b["text"]); gap(d)
        elif k == "heading": put(d.add_paragraph(), b["text"], 10, True)
        elif k == "table":
            cols = b["columns"]; rows = b.get("rows") or [[""] * len(cols)] * b["blank_rows"]; req = b.get("rows_required") or [False] * len(rows); t, ws = grid(d, [c["width"] for c in cols])
            for c, x in zip(line(t, ws, header=True), cols): edges(c, True); fill(c, "EDEDED"); label(c.paragraphs[0], x["label"], x["required"], 7.5, True)
            for r, need in zip(rows, req):
                for c, v in zip(line(t, ws, b["row_height_mm"]), r):
                    edges(c, True)
                    if v: label(c.paragraphs[0], v, need, 8.5)
            gap(d)


def make(forms, out):
    out.mkdir(parents=True, exist_ok=True)
    for f in forms: make_one(f, out / f"{f['id']}.docx")
