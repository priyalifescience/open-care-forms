"""Makes one fillable A4 PDF for each form, and one pack with a cover page."""
import io
from pypdf import PdfReader, PdfWriter
from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle as PS
from reportlab.lib.units import mm
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from common import CONTACT, ED, LEADS, PROJECT, STATUS, nice, stamp

INK, GREEN, GREY, LINE = HexColor("#111111"), HexColor("#86BC24"), HexColor("#555555"), HexColor("#8E8E8E")
PW, PH = A4
M, RIGHT = 18 * mm, 12 * mm      # the wider margin is on the left, for the holes of a ring folder
CW = PW - M - RIGHT
BOTTOM = 20 * mm


def row_mm(h, k): return max(6, min(h * k, max(14, h * 1.6)))      # table rows: room for one or more lines of handwriting
def text_mm(h, k): return max(h * .7, min(h * k, h * 2))
def field_mm(k): return max(6, min(6.3 * k, 8.5))


class Page:
    """k stretches the writing space, so that the form fills its page. measure=True never starts a new page."""
    def __init__(s, f, k=1, measure=False):
        s.f, s.k, s.measure, s.n, s.pages, s.buf = f, k, measure, 0, 0, io.BytesIO()
        s.c = canvas.Canvas(s.buf, pagesize=A4, invariant=1)
        s.c.setTitle(f"{f['id']} {f['title']}"); s.c.setAuthor(PROJECT); s.c.setSubject(f["reference"])
        s.start()

    def start(s):
        if s.pages: s.foot(); s.c.showPage()
        s.pages += 1
        c, y = s.c, PH - 15 * mm
        c.setFillColor(GREEN); c.rect(M, y - 11 * mm, 2 * mm, 11 * mm, stroke=0, fill=1)
        size = 15
        while c.stringWidth(s.f["title"], "Helvetica-Bold", size) > CW - 32 * mm: size -= .5
        c.setFillColor(INK); c.setFont("Helvetica-Bold", size); c.drawString(M + 5 * mm, y - 5.2 * mm, s.f["title"])
        c.setFont("Helvetica-Bold", 15); c.drawRightString(PW - RIGHT, y - 5.2 * mm, s.f["id"])
        c.setFont("Helvetica", 8); c.setFillColor(GREY)
        c.drawString(M + 5 * mm, y - 10 * mm, s.f["reference"] + ("  (continued)" if s.pages > 1 else ""))
        s.y = y - 15 * mm
        if ED.get("local_rule_boxes") and s.pages == 1:
            # EU core: the home writes its own national rule and keeping period here once, then copies the form.
            h, kw, a, b = 5.4 * mm, 38 * mm, "Our national rule:", "Keep for:"; yb = s.y - h + 1 * mm
            c.setFont("Helvetica", 7.5); c.setFillColor(GREY); c.drawString(M, yb + 1.6 * mm, a)
            x1 = M + c.stringWidth(a, "Helvetica", 7.5) + 1.5 * mm; x2 = PW - RIGHT - kw; xb = x2 - c.stringWidth(b, "Helvetica", 7.5) - 1.5 * mm
            c.drawString(xb, yb + 1.6 * mm, b)
            if not s.measure:
                for nm, tip, x, w in ((f"{s.f['id']}_rule", "Our national rule", x1, xb - 2.5 * mm - x1), (f"{s.f['id']}_keep", "How long to keep this record (our national rule)", x2, kw)):
                    c.acroForm.textfield(name=nm, tooltip=tip, x=x, y=yb, width=w, height=h, borderWidth=.5, borderColor=LINE, fillColor=white, textColor=INK, fontName="Helvetica", fontSize=8, fieldFlags="doNotScroll", maxlen=300)
            s.y = yb - 3 * mm
        if s.pages == 1 and '"required": true' in __import__("json").dumps(s.f["layout"]):
            c.setFillColor(GREEN); c.rect(M, s.y - .2 * mm, 2 * mm, 2 * mm, stroke=0, fill=1)
            c.setFillColor(GREY); c.setFont("Helvetica", 7.5); c.drawString(M + 3.2 * mm, s.y, f"Named in, or needed to meet, {ED['required_basis']}. Other fields are our suggestions."); s.y -= 4 * mm

    def foot(s):
        c = s.c; c.setFillColor(GREY); c.setFont("Helvetica", 6.8)
        keep = "Keep: see the box at the top." if ED.get("local_rule_boxes") else f"Keep: {s.f['keep']}."
        c.drawString(M, 12.5 * mm, f"{keep}   When: {s.f['when']}.")
        c.drawRightString(PW - RIGHT, 12.5 * mm, f"Page {s.pages}")
        t, size = stamp(s.f), 6.8
        while c.stringWidth(t, "Helvetica-Bold", size) > CW: size -= .1
        c.setFont("Helvetica-Bold", size); c.drawString(M, 9 * mm, t)

    def need(s, h):
        if s.y - h < BOTTOM and not s.measure: s.start()

    def label(s, t, x, y, w, required=False, size=7.8, bold=False):
        c = s.c
        if required: c.setFillColor(GREEN); c.rect(x, y, 1.7 * mm, 1.7 * mm, stroke=0, fill=1); x += 2.6 * mm; w -= 2.6 * mm
        font = "Helvetica-Bold" if bold else "Helvetica"
        c.setFillColor(INK); c.setFont(font, size); L = simpleSplit(t, font, size, w)
        for i, l in enumerate(L): c.drawString(x, y - i * size * 1.15, l)

    def box(s, tip, x, y, w, h, multi=False):
        s.n += 1
        s.c.acroForm.textfield(name=f"{s.f['id']}_{s.n}", tooltip=tip or "Entry", x=x, y=y, width=w, height=h, borderWidth=.5, borderColor=LINE, fillColor=white, textColor=INK,
                               fontName="Helvetica", fontSize=9 if h > 5 * mm else 8, fieldFlags="multiline doNotScroll" if multi else "doNotScroll", maxlen=4000)

    def row(s, fs):
        g = 3 * mm; ws = [(CW - g * (len(fs) - 1)) * f["width"] / sum(x["width"] for x in fs) for f in fs]
        nl = max(len(simpleSplit(f["label"], "Helvetica", 7.8, w - (2.6 * mm if f["required"] else 0))) for f, w in zip(fs, ws)); e = field_mm(s.k) * mm; h = nl * 3.2 * mm + 2.2 * mm + e; s.need(h); x = M
        for f, w in zip(fs, ws): s.label(f["label"], x, s.y - 3 * mm, w, f["required"]); s.box(f["label"], x, s.y - nl * 3.2 * mm - mm - e, w, e); x += w + g
        s.y -= h

    def fields(s, b): s.row(b["fields"])

    def text(s, b):
        h = text_mm(b["height_mm"], s.k) * mm; s.need(h + 5.5 * mm); s.label(b["label"], M, s.y - 3 * mm, CW, b["required"]); s.box(b["label"], M, s.y - 4.2 * mm - h, CW, h, True); s.y -= h + 5.8 * mm

    def ticks(s, b):
        s.need(11 * mm); s.label(b["label"], M, s.y - 3 * mm, CW, b["required"], bold=True); s.y -= 8.2 * mm; x = M
        for o in b["options"]:
            w = s.c.stringWidth(o, "Helvetica", 8.5) + 10.4 * mm
            if x + w > PW - RIGHT: x = M; s.y -= 5.5 * mm
            s.n += 1
            s.c.acroForm.checkbox(name=f"{s.f['id']}_{s.n}", tooltip=f"{b['label']}: {o}", x=x, y=s.y - .8 * mm, size=3.8 * mm, borderWidth=.6, borderColor=GREY, fillColor=white, checked=False, buttonStyle="check")
            s.c.setFillColor(INK); s.c.setFont("Helvetica", 8.5); s.c.drawString(x + 5.2 * mm, s.y, o); x += w
        s.y -= 3 * mm

    def note(s, b):
        L = simpleSplit(b["text"], "Helvetica", 8, CW - 5 * mm); h = len(L) * 3.5 * mm + 3 * mm; s.need(h + 1.5 * mm); s.y -= 1.5 * mm
        s.c.setFillColor(HexColor("#F3F4F0")); s.c.rect(M, s.y - h + mm, CW, h, stroke=0, fill=1); s.c.setFillColor(INK); s.c.setFont("Helvetica", 8)
        for i, l in enumerate(L): s.c.drawString(M + 2.5 * mm, s.y - 3 * mm - i * 3.5 * mm, l)
        s.y -= h + .5 * mm

    def heading(s, b): s.need(22 * mm); s.y -= 3.5 * mm; s.c.setFillColor(INK); s.c.setFont("Helvetica-Bold", 10); s.c.drawString(M, s.y, b["text"]); s.y -= 2 * mm

    def table(s, b):
        cols = b["columns"]; ws = [CW * c["width"] / sum(x["width"] for x in cols) for c in cols]
        rows = b.get("rows") or [[""] * len(cols)] * b["blank_rows"]; req = b.get("rows_required") or [False] * len(rows); rh = row_mm(b["row_height_mm"] if b["row_height_mm"] != 8 else 7, s.k)

        def head():
            nl = max(len(simpleSplit(c["label"], "Helvetica-Bold", 7.5, w - 4.5 * mm)) for c, w in zip(cols, ws)); h = nl * 3.1 * mm + 2.4 * mm; x = M
            s.c.setFillColor(HexColor("#EDEDED")); s.c.rect(M, s.y - h, CW, h, stroke=0, fill=1)
            for c, w in zip(cols, ws): s.label(c["label"], x + mm, s.y - 3.2 * mm, w - 2 * mm, c["required"], 7.5, True); x += w
            s.y -= h
        s.need(30 * mm); s.y -= 1.5 * mm; head()
        for r, q in zip(rows, req):
            nl = max([len(simpleSplit(v, "Helvetica", 8.2, w - 5 * mm)) for v, w in zip(r, ws) if v] or [1]); h = max(rh * mm, nl * 3.5 * mm + 2.6 * mm); x = M
            if s.y - h < BOTTOM and not s.measure: s.start(); head()
            for c, v, w in zip(cols, r, ws):
                if v:
                    s.c.setStrokeColor(LINE); s.c.setLineWidth(.5); s.c.rect(x, s.y - h, w, h, stroke=1, fill=0)
                    s.label(v, x + 1.2 * mm, s.y - h / 2 + (nl - 1) * 1.7 * mm - mm if nl < 3 else s.y - 3.6 * mm, w - 2.2 * mm, q, 8.2)
                else: s.box(f"{r[0]}: {c['label']}" if r[0] else c["label"], x, s.y - h, w, h, h > 9 * mm)
                x += w
            s.y -= h
        s.y -= 2 * mm

    def sign(s, b):
        s.need(len(b["who"]) * (5.4 + field_mm(s.k)) * mm)
        for w in b["who"]: s.row([{"label": l, "width": k, "required": False} for l, k in ((w + ": name", 2), ("Signature", 2), ("Date", 1))])

    def make(s):
        for b in s.f["layout"]: getattr(s, b["type"])(b)
        s.foot(); s.c.save(); return s.buf.getvalue(), s.pages, s.n


def best(f):
    """The largest stretch that still fits on one page."""
    lo, hi = .75, 3
    for _ in range(9):
        k = (lo + hi) / 2; p = Page(f, k, True); p.make(); lo, hi = (k, hi) if p.y >= BOTTOM else (lo, k)
    return lo


def cover(forms, first=2):
    b = PS("b", fontName="Helvetica", fontSize=10, leading=14, spaceAfter=5, textColor=INK); sm = PS("s", parent=b, fontSize=9, leading=12, spaceAfter=0); sh = PS("h", parent=sm, fontName="Helvetica-Bold")
    n = sum(f["status"] == "released" for f in forms)
    S = [Paragraph(f"{len(forms)} printable forms for nursing homes", PS("t", parent=b, fontName="Helvetica-Bold", fontSize=21, leading=26)),
         Paragraph(f"{PROJECT} (working name), {ED['edition']}. {nice(max(f['date'] for f in forms))}. By {LEADS}.", PS("g", parent=sm, textColor=GREY, spaceAfter=8)),
         Paragraph(f"<b>Not for use with residents.</b> No nurse has reviewed these forms yet. {ED['not_approved']}" if not n else
                   f"<b>{n} of {len(forms)} forms are released.</b> The others are drafts and are not for use with residents. {ED['not_approved']}", b), Spacer(1, 4)]
    rows, st, last = [["Page", "Form", "What it is for", "Status"]], [], None
    for p, f in enumerate(forms, first):
        if f["group"] != last:
            last = f["group"]; st += [("SPAN", (0, len(rows)), (-1, len(rows))), ("BACKGROUND", (0, len(rows)), (-1, len(rows)), HexColor("#F3F4F0"))]; rows.append([Paragraph(last, sh), "", "", ""])
        rows.append([Paragraph(str(p), sm), Paragraph(f"{f['id']}  {f['title']}", sm), Paragraph(f["purpose"], sm), Paragraph(STATUS[f["status"]], sm)])
    t = Table(rows, colWidths=[12 * mm, 66 * mm, 72 * mm, 26 * mm], repeatRows=1); t.setStyle(TableStyle([("FONT", (0, 0), (-1, 0), "Helvetica-Bold", 9), ("LINEBELOW", (0, 0), (-1, -1), .4, HexColor("#CFCFCF")), ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)] + st))
    S += [t, Spacer(1, 8)] + [Paragraph(x, b) for x in [
        "<b>To print:</b> A4, one side, actual size. You can also type into the boxes first.",
        "<b>Green square:</b> the rule named at the top of the form asks for this, or it is needed to meet the rule. Everything else is our suggestion.",
        *ED["cover_notes"],
        "<b>To review:</b> please use invented residents only, and never write about a real person.", f"<b>Contact:</b> {CONTACT}"]]
    buf = io.BytesIO(); SimpleDocTemplate(buf, pagesize=A4, leftMargin=17 * mm, rightMargin=17 * mm, topMargin=17 * mm, bottomMargin=14 * mm, invariant=1).build(S); return buf.getvalue()


def pack(forms, data, path):
    """One PDF with a contents list. The list can be longer than one page, so the page numbers are worked out twice."""
    front = cover(forms); n = len(PdfReader(io.BytesIO(front)).pages); front = cover(forms, n + 1); w = PdfWriter(); w.append(io.BytesIO(front))
    for f in forms: w.append(io.BytesIO(data[f["id"]][0]), outline_item=f"{f['id']} {f['title']}")
    w.add_metadata({"/Title": f"{PROJECT}, {ED['edition']}: {len(forms)} forms", "/Author": LEADS}); w.write(path)
    assert len(PdfReader(path).pages) == n + sum(data[f["id"]][1] for f in forms), "the page numbers in the contents list are wrong"


def make(forms, out):
    out.mkdir(parents=True, exist_ok=True); data = {f["id"]: Page(f, best(f)).make() for f in forms}
    for i, (b, _, _) in data.items(): (out / f"{i}.pdf").write_bytes(b)
    pack(forms, data, out / "all-forms.pdf"); pack([f for f in forms if f["set"] == "first"], data, out / "first-12-forms.pdf"); pack([f for f in forms if f["set"] == "daily"], data, out / "daily-sheets-healthcare-assistants.pdf")
    return {i: (p, n) for i, (_, p, n) in data.items()}
