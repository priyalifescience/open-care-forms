"""Makes the handbook for one edition: one long PDF and one Word file with everything in the project.
Chapters, then every form (a guide page with the rule, the steps and an invented example, then the blank form),
then how forms are reviewed, how to help, and every field. Needs dist/<CODE>/pdf/ from make_pdf first."""
import datetime, io, json, pathlib, re
from pypdf import PdfReader, PdfWriter
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle as PS
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from common import CONTACT, COUNTRIES, ED, LEADS, PROJECT, REPO, ROOT, STATUS, blocks_with_values, field_list, nice, stamp

INK, GREEN, GREY, PALE = HexColor("#111111"), HexColor("#86BC24"), HexColor("#555555"), HexColor("#F3F4F0")
SPECIAL = {"pharmacist", "prescriber"}


def font():
    """A font with every European letter (Polish, Czech, Greek names in the country table). Falls back to Helvetica."""
    for reg, bold in (("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/arialbd.ttf"),
                      ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
                      ("/Library/Fonts/Arial Unicode.ttf", "/Library/Fonts/Arial Unicode.ttf")):
        if pathlib.Path(reg).exists() and pathlib.Path(bold).exists():
            pdfmetrics.registerFont(TTFont("HB", reg)); pdfmetrics.registerFont(TTFont("HB-Bold", bold))
            pdfmetrics.registerFontFamily("HB", normal="HB", bold="HB-Bold", italic="HB", boldItalic="HB-Bold")
            return "HB", "HB-Bold"
    return "Helvetica", "Helvetica-Bold"


# ---------------------------------------------------------------- the words, shared by the PDF and the Word file
def chapters(forms):
    """A list of chapters. Each is (title, blocks). A block is ("p", text) | ("ul", [texts]) | ("table", header, rows, widths)."""
    code, n, first = ED["code"], len(forms), sum(f["set"] == "first" for f in forms)
    released = sum(f["status"] == "released" for f in forms)
    groups = []
    for f in forms:
        if f["group"] not in groups: groups.append(f["group"])
    eu = code == "EU"
    C = []
    C.append(("About this handbook", [
        ("p", f"This handbook holds the whole of {PROJECT}, {ED['edition']}: {n} printable care forms for care homes, what each one is for, the rule behind it, how to fill it in, and an invented example. It also says how the forms are checked and released, and how you can help."),
        ("p", f"<b>Every form in this edition is a draft.</b> No nurse has reviewed them yet, so they are not for use with residents. {ED['not_approved']}" if not released else
              f"<b>{released} of {n} forms are released.</b> The others are drafts and are not for use with residents. {ED['not_approved']}"),
        ("p", f"{PROJECT} is a free, open-source project by {LEADS}. Sreepriya Prasannan, Founder & Editor of Priya Life Science, leads it. The forms and text may be used and changed under Creative Commons Attribution 4.0, and the code under Apache 2.0. The source is at {REPO}."),
        ("p", "Who it is for: nurses, healthcare assistants, persons in charge and managers of care homes for older people; residents and families who want to see what good records look like; and care software makers, who can import every field (see the last chapter)."),
        ("ul", [f"The EU core edition works in any EU country. Each form has a box at the top for your own national rule and a box at the bottom for how long to keep it.",
                "A country edition puts that country's rules, time limits and keeping periods into every form. Ireland has the first one.",
                "Both editions have the same forms, in the same order, with the same field names, so software and training work across borders."]),
    ]))
    C.append(("Five rules that keep the project safe", [
        ("ul", ["<b>No real people.</b> Examples use invented residents whose names contain the word Example. Never write about a real resident, colleague or care home when you review or test a form.",
                f"<b>No nurse, no release.</b> A form is released only after a registered nurse has reviewed that exact version and their name has been checked on {ED['nurse_register']}. Medicine, fire, infection, capacity, end-of-life and data protection forms also need a specialist. The build refuses any form that breaks this rule.",
                f"<b>Not official.</b> {ED['not_approved']} We never say that an authority has checked or approved a form, and we do not use their logos.",
                "<b>Each home decides.</b> The person in charge checks that a form suits the home and its policies. A form does not make a home compliant. It gives no medical or legal advice.",
                "<b>Your own work only.</b> Do not send your employer's forms or policies to the project."]),
    ]))
    how = [
        ("p", "Every form fits on one A4 page and can be used in four ways."),
        ("table", ["Way", "What you get"], [
            ["Fill in on the website", "Type in the boxes on the page, then print it, save it as a PDF, or save it to a file and open it again later. Nothing you type is sent anywhere or kept in the browser."],
            ["Write by hand", "Print it on A4. The boxes stretch to fill the page, large boxes have faint lines, and a wider left margin leaves room for the holes of a ring folder."],
            ["Type into a PDF", "The website makes a PDF with the home's name and logo. Type into the boxes, then save or print. Typing stops when a box is full, so nothing is hidden on paper."],
            ["Change the form", "Download the Word copy, then add, remove or rename parts to match your home and your rules."]], [32, 128]),
        ("p", "<b>Getting started.</b> Open the website, add the home's name and logo once, then print or download the forms you need. Nothing is uploaded: the website works on your own computer, without a login, and even without the internet."),
        ("p", "<b>Document control.</b> Set a document number, the approver, the date of issue and the review period once. The website then prints the document number, issue, dates and approver on every form, and keeps a document register you can download for Excel."),
        ("p", "<b>The green square.</b> A green square beside a box means the rule at the top of the form asks for it, or it is needed to meet that rule. Everything else is our suggestion."),
        ("p", "<b>The first 12 forms</b> come first because they match record problems that inspectors often find, or because staff use them every day: the resident summary and transfer sheet, the care plan and its review, the daily records, skin, notifications, complaints and staff files."),
    ]
    if eu: how += [("p", "<b>Your national rule.</b> In the EU core edition, write your own rule once in the box at the top of each form (for example the law and article, and any time limit), and how long your rules say to keep the record in the box at the bottom. Then copy the form. If your rules ask for more boxes, change the Word copy.")]
    how += [("p", "<b>Personal data.</b> Every completed form holds personal and health data. The GDPR applies in every EU country: keep forms locked away, share them only with people who need them, keep them only as long as your rules say, and record any breach. Form L03 helps with this.")]
    C.append(("How to use the forms", how))
    if eu:
        reg = json.loads((COUNTRIES / "registry.json").read_text(encoding="utf8"))
        rows = [[c["country"], c.get("level") or "Not yet checked", (c.get("inspectorate_en") or "Not yet checked") + (f" ({c['inspectorate_local']})" if c.get("inspectorate_local") else ""), c.get("main_law_en") or ""]
                for c in sorted(reg["countries"], key=lambda c: c["country"])]
        C.append(("Care home rules in each EU country", [
            ("p", "There is no single EU rule book for care homes. Each country, and in some countries each region, sets its own rules and runs its own inspections. What the EU does share is the GDPR for personal data, and a 2022 Council Recommendation that asks countries to improve access to good long-term care. The forms in this edition keep the questions that most rule books ask for, and leave the exact rule to you."),
            ("table", ["Country", "Who regulates", "Inspectorate", "Main law or rules"], rows, [24, 26, 60, 50]),
            ("p", reg.get("note") or ""),
            ("p", "<b>Make your country's edition.</b> Copy the folder countries/_template, fill in the profile (the inspectorate, the law, the nurse register), and for each form write only what differs: the rule, the time limits, how long to keep it, and any label your rules name. A registered nurse from your country then reviews the forms. The guide is in countries/README.md."),
        ]))
    else:
        src = (COUNTRIES / code / "SOURCES.md").read_text(encoding="utf8") if (COUNTRIES / code / "SOURCES.md").exists() else ""
        rows = [[re.sub(r"\*\*", "", c.strip()) for c in l.strip().strip("|").split("|")] for l in src.splitlines() if l.startswith("|") and not re.match(r"\|\s*-", l)][1:]
        limits = [l for l in src.split("\n\n") if l.startswith("**Limits.**") or l.startswith("Last check")]
        C.append((f"{ED['name']}: the rules behind the forms", [
            ("p", f"In {ED['name']}, care homes for older people are inspected by {ED['regulator']}. Every form in this edition names the regulation it is built on, the time limits that apply and how long to keep the record. {ED['law_line']}"),
            ("table", ["Source", "Used for"], rows, [100, 60]),
        ] + [("p", re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", l)) for l in limits]))
    C.append(("Data protection: GDPR and HIPAA", markdown(ROOT / "DATA-PROTECTION.md")))
    C.append(("All forms at a glance", [("table", ["Form", "What it is for", "Filled in by", "When"],
                                        [[f"{f['id']}  {f['title']}", f["purpose"], f["completed_by"], f["when"]] for f in forms], [52, 52, 28, 28])]))
    return C


def markdown(path):
    """The simple parts of a Markdown file (headings, paragraphs, tables) as handbook blocks. The first heading is the chapter title."""
    out = []
    for part in path.read_text(encoding="utf8").split("\n\n")[1:]:
        bold = lambda t: re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t.replace("&", "&amp;")).strip()
        if part.startswith("|"):
            rows = [[re.sub(r"\*\*", "", c.strip()) for c in l.strip().strip("|").split("|")] for l in part.strip().splitlines()]
            out.append(("table", rows[0], rows[2:], {2: [60, 100], 3: [90, 40, 30], 4: [52, 34, 24, 50]}[len(rows[0])]))
        else: out.append(("p", f"<b>{part[3:].strip()}</b>" if part.startswith("## ") else bold(part)))
    return out


def closing(forms):
    spec = [[f"{f['id']} {f['title']}", ", ".join(f["also_reviewed_by"])] for f in forms if f["also_reviewed_by"]]
    return [
        ("How a form is reviewed and released", [
            ("table", ["Status", "What it means"], [["Draft", "Written by the project. Not for use."], ["Open for comment", "Open for comment for four weeks, and tried with an invented resident."],
                                                    ["Nurse reviewed", "Comments answered. A registered nurse has signed the review sheet."], ["Released", "Free to use, version 1.0 or higher, with a next review date."],
                                                    ["Withdrawn", "Taken down the same day because of a safety problem. The reason is in the form's history."]], [36, 124]),
            ("ul", ["Answer every comment, and write down which ones were refused, and why.",
                    "The nurse signs a printed review sheet for that exact version. The project lead keeps the sheet. It is never published.",
                    f"With the nurse's agreement, check the name on {ED['nurse_register']}.",
                    "Fill in the review details in the form's file, raise the version to 1.0, set the status, add a line to its history and build. The build refuses the form if anything is missing, if the review date has passed, or if a needed specialist has not signed.",
                    "If the nurse does not want to be named, the name never goes into the public files.",
                    "If two reviewers disagree about safety, the form waits."]),
            ("p", "Forms that also need a specialist:"),
            ("table", ["Form", "Also reviewed by"], spec, [100, 60]),
            ("p", "A review is for one country. A nurse reviews a country edition against that country's rules; the EU core is never released by itself."),
        ]),
        ("How to help", [
            ("p", "Nurses, healthcare assistants, persons in charge, residents, families and advocates are all welcome. You do not need to know any code."),
            ("ul", ["<b>Review a form:</b> print it, fill it in for an invented resident, then use Review a form on the website. It makes a Word file on your computer. Email it to " + CONTACT + ".",
                    "<b>Add your country:</b> write a country profile and the overlays for your rules (see countries/README.md on GitHub). Give the official source for every rule.",
                    "<b>Translate:</b> a translation is a country overlay in another language. It needs a reviewer who reads both languages.",
                    "<b>Report something unsafe:</b> email " + CONTACT + " with the form number and the word SAFETY in the subject. If you are worried about a resident, tell the nurse in charge.",
                    "<b>Change a form:</b> edit its file in forms/ (or the country overlay), raise the version, change the example to match, build and run the tests. Every form must still fit on one page."]),
            ("p", "Please tell us if you work for a company that sells care software, forms or policies. We ask for comments by email, not on a public page, because someone must read each one first in case it holds a real person's details."),
        ]),
    ]


def example_parts(f):
    """The invented example as (label, text) pairs and small tables, in the order of the form."""
    out = []
    for b, v in blocks_with_values(f):
        t = b["type"]
        if t == "fields": out += [("kv", x["label"], y) for x, y in zip(b["fields"], v) if y]
        elif t == "text" and v: out.append(("kv", b["label"], v))
        elif t == "ticks" and v: out.append(("kv", b["label"], "Ticked: " + "; ".join(v)))
        elif t == "sign": out += [("kv", w, ", ".join(x for x in s if x)) for w, s in zip(b["who"], v) if any(s)]
        elif t == "table" and v and any(any(c for c in r) for r in v):
            cols = [c["label"] for c in b["columns"]]
            if "rows" in b: rows = [[r0[0]] + list(r) for r0, r in zip(b["rows"], v) if any(r)]
            else: rows, cols = [list(r) for r in v if any(r)], cols
            out.append(("table", cols, rows))
    return out


# ---------------------------------------------------------------- PDF
def pdf(forms, path, formdir):
    R, B = font()
    base = PS("b", fontName=R, fontSize=10, leading=14, spaceAfter=6, textColor=INK)
    sm = PS("s", parent=base, fontSize=8.6, leading=11.5, spaceAfter=0); smb = PS("sb", parent=sm, fontName=B)
    h1 = PS("h1", parent=base, fontName=B, fontSize=19, leading=24, spaceAfter=10, spaceBefore=0)
    h2 = PS("h2", parent=base, fontName=B, fontSize=13.5, leading=17, spaceAfter=6, spaceBefore=6)
    h3 = PS("h3", parent=base, fontName=B, fontSize=10.5, leading=14, spaceAfter=3, spaceBefore=6)
    bul = PS("bu", parent=base, leftIndent=12, bulletIndent=2)
    W = A4[0] - 34 * mm

    def tbl(header, rows, widths, hdr=True):
        tot = sum(widths); ws = [W * w / tot for w in widths]
        data = ([[Paragraph(h, smb) for h in header]] if hdr else []) + [[Paragraph(esc(c), sm) for c in r] for r in rows]
        t = Table(data, colWidths=ws, repeatRows=1 if hdr else 0)
        t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -1), .35, HexColor("#CFCFCF")), ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]
                              + ([("BACKGROUND", (0, 0), (-1, 0), HexColor("#EDEDED"))] if hdr else [])))
        return t

    def render(blocks):
        S = []
        for b in blocks:
            if b[0] == "p" and b[1]: S.append(Paragraph(b[1], base))
            elif b[0] == "ul": S += [Paragraph(x, bul, bulletText="\u2022") for x in b[1]]
            elif b[0] == "table" and b[2]: S += [tbl(b[1], b[2], b[3]), Spacer(1, 8)]
        return S

    def doc(story):
        buf = io.BytesIO(); SimpleDocTemplate(buf, pagesize=A4, leftMargin=17 * mm, rightMargin=17 * mm, topMargin=14 * mm, bottomMargin=11 * mm, invariant=1, title=PROJECT, author=LEADS).build(story)
        return buf.getvalue()

    def guide(f):
        S = [Paragraph(f"{f['id']}  {f['title']}", h1), Paragraph(f"<b>{esc(f['purpose'])}.</b>  Group: {esc(f['group'])}.  Status: {STATUS[f['status']]}, version {f['version']}.", base), Paragraph(esc(stamp(f)), PS("st", parent=sm, textColor=GREY, spaceAfter=5))]
        rb = f["rulebook"]
        S.append(tbl(["", ""], [["Filled in by", f["completed_by"]], ["When", f["when"]], ["Keep", f["keep"]], ["Based on", f["reference"]]], [28, 132], hdr=False))
        S += [Spacer(1, 6), Paragraph("The rule", h3), Paragraph(esc(rb["rule"]), base)]
        if rb.get("findings"): S += [Paragraph("What we found in inspection reports", h3), Paragraph(esc(rb["findings"]), base)]
        S += [Paragraph("What the form must hold", h3), Paragraph(esc(rb["must_hold"]), base), Paragraph("What we did", h3), Paragraph(esc(rb["what_we_did"]), base),
              Paragraph("How to fill it in", h3)] + [Paragraph(esc(x), bul, bulletText=f"{i}.") for i, x in enumerate(f["how_to_use"], 1)]
        if f.get("goes_with"): S.append(Paragraph(f"Goes with form {f['goes_with']}.", base))
        if f["also_reviewed_by"]: S.append(Paragraph(f"Before release this form also needs a review by: {', '.join(f['also_reviewed_by'])}.", base))
        S.append(Paragraph("Invented example", h3))
        kv = []
        for part in example_parts(f):
            if part[0] == "kv": kv.append([part[1], part[2]])
            else:
                if kv: S.append(tbl(["", ""], kv, [50, 110], hdr=False)); kv = []
                S += [Spacer(1, 3), tbl(part[1], part[2], [1] * len(part[1])), Spacer(1, 3)]
        if kv: S.append(tbl(["", ""], kv, [50, 110], hdr=False))
        return doc(S)

    date = nice(max(f["date"] for f in forms))
    released = sum(f["status"] == "released" for f in forms)
    cover = [Spacer(1, 40 * mm), Paragraph(PROJECT, PS("c1", parent=h1, fontSize=34, leading=40)), Paragraph("Handbook", PS("c2", parent=h1, fontSize=22, leading=28, textColor=GREY)),
             Paragraph(ED["edition"], PS("c3", parent=h2, fontSize=16)), Spacer(1, 6),
             Paragraph(f"{len(forms)} printable care forms for care homes, with the rule behind each one, how to fill it in, an invented example and the blank form.", base),
             Spacer(1, 10), Paragraph(f"By {LEADS}. {date}. Version {max(f['version'] for f in forms)} (draft).", base), Spacer(1, 30 * mm),
             Paragraph(("<b>Every form in this handbook is a draft.</b> No nurse has reviewed them yet. Do not use them with residents. " if not released else f"<b>{released} forms are released; the others are drafts.</b> ") + ED["not_approved"], base),
             Spacer(1, 6), Paragraph(f"Forms and text: CC BY 4.0. Code: Apache 2.0. Source: {REPO}. Contact: {CONTACT}.", sm)]
    chs, end = chapters(forms), closing(forms)
    groups = []
    for f in forms:
        if f["group"] not in groups: groups.append(f["group"])

    def contents(nums):
        rows = [[t, str(nums.get(t, ""))] for t, _ in chs]
        rows.append(["The forms", str(nums.get("The forms", ""))])
        for g in groups:
            rows.append([f"    {g}", str(nums.get("g:" + g, ""))])
            rows += [[f"        {f['id']}  {f['title']}", str(nums.get(f["id"], ""))] for f in forms if f["group"] == g]
        rows += [[t, str(nums.get(t, ""))] for t, _ in end] + [["Every field in every form", str(nums.get("fields", ""))]]
        t = Table([[Paragraph(esc(a).replace("    ", "&nbsp;&nbsp;&nbsp;&nbsp;"), sm), Paragraph(b, sm)] for a, b in rows], colWidths=[W - 18 * mm, 18 * mm])
        t.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), .25, HexColor("#E3E3E3")), ("TOPPADDING", (0, 0), (-1, -1), 1.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.5), ("ALIGN", (1, 0), (1, -1), "RIGHT")]))
        return doc([Paragraph("Contents", h1), t])

    fl = [[f["id"], l, t, "yes" if r else "", o] for f in forms for k, l, t, r, o in field_list(f)]
    parts = [("cover", doc(cover))]
    for t, blocks in chs: parts.append((t, doc([Paragraph(t, h1)] + render(blocks))))
    parts.append(("The forms", doc([Paragraph("The forms", h1), Paragraph(f"Each form has a guide page first, then the blank form exactly as it prints. There are {len(forms)} forms in {len(groups)} groups.", base)]
                                    + [Paragraph(f"{g}: " + ", ".join(f["id"] for f in forms if f["group"] == g), base) for g in groups])))
    for f in forms:
        parts.append((f["id"], guide(f))); parts.append((f["id"] + ":form", (formdir / f"{f['id']}.pdf").read_bytes()))
    for t, blocks in end: parts.append((t, doc([Paragraph(t, h1)] + render(blocks))))
    parts.append(("fields", doc([Paragraph("Every field in every form", h1), Paragraph(f"For care software makers: {len(fl)} fields. The same list is in field-list.csv, with the field keys. A green square on the form is shown here as yes.", base),
                                 tbl(["Form", "Field", "Type", "Rule", "Choices"], fl, [12, 62, 22, 10, 54])])))

    def assemble(nums):
        front = contents(nums); w = PdfWriter(); page = 0; starts = {}
        seq = [parts[0], ("contents", front)] + parts[1:]
        for name, data in seq:
            starts.setdefault(name, page + 1); w.append(io.BytesIO(data)); page = len(w.pages)
        return w, starts
    w, starts = assemble({})
    nums = dict(starts)
    for g in groups: nums["g:" + g] = starts[next(f["id"] for f in forms if f["group"] == g)]
    w, starts2 = assemble(nums)
    assert starts2 == starts, "the contents changed length between passes"
    # Bookmarks and a page number on every page.
    top = {t: w.add_outline_item(t, starts[t] - 1) for t, _ in chs}
    fo = w.add_outline_item("The forms", starts["The forms"] - 1)
    for g in groups:
        go = w.add_outline_item(g, nums["g:" + g] - 1, parent=fo)
        for f in forms:
            if f["group"] == g: w.add_outline_item(f"{f['id']} {f['title']}", starts[f["id"]] - 1, parent=go)
    for t, _ in end: w.add_outline_item(t, starts[t] - 1)
    w.add_outline_item("Every field in every form", starts["fields"] - 1)
    for i, p in enumerate(w.pages):
        if i == 0: continue
        b = io.BytesIO(); c = canvas.Canvas(b, pagesize=A4); c.setFont(R, 7); c.setFillColor(GREY)
        c.drawRightString(A4[0] - 12 * mm, A4[1] - 8 * mm, f"{PROJECT} handbook, {ED['edition']}  |  page {i + 1} of {len(w.pages)}"); c.save()
        p.merge_page(PdfReader(io.BytesIO(b.getvalue())).pages[0])
    w.add_metadata({"/Title": f"{PROJECT} handbook, {ED['edition']}", "/Author": LEADS, "/Subject": "Free, open care forms for care homes"})
    for p in w.pages: p.compress_content_streams()
    w.compress_identical_objects(remove_identicals=True, remove_orphans=True)      # the same font subset appears in every guide page
    w.write(path)
    return len(w.pages)


def esc(s): return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# ---------------------------------------------------------------- Word
def word(forms, path):
    from docx import Document
    from docx.enum.section import WD_SECTION
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Pt, RGBColor
    import make_word as mw
    d = Document(); mw.setup(d)
    for name, size in (("Heading 1", 18), ("Heading 2", 14), ("Heading 3", 11)):
        st = d.styles[name]; st.font.name = "Arial"; st.font.size = Pt(size); st.font.color.rgb = RGBColor(0x11, 0x11, 0x11); st.element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
    def para(text, size=10, bold=False, color=None):
        q = d.add_paragraph(); q.paragraph_format.space_after = Pt(5)
        for i, bit in enumerate(re.split(r"</?b>", text)):
            if bit: mw.put(q, re.sub(r"<[^>]+>", "", bit).replace("&amp;", "&"), size, bold or i % 2 == 1, color)
        return q
    def table(header, rows, widths):
        t, ws = mw.grid(d, widths)
        if header:
            for c, h in zip(mw.line(t, ws, header=True), header): mw.edges(c, True); mw.fill(c, "EDEDED"); mw.put(c.paragraphs[0], h, 8.5, True)
        for r in rows:
            for c, v in zip(mw.line(t, ws), r): mw.edges(c, True); mw.put(c.paragraphs[0], str(v), 8.5)
        mw.gap(d, 8)
    def blocks(bs):
        for b in bs:
            if b[0] == "p" and b[1]: para(b[1])
            elif b[0] == "ul":
                for x in b[1]: q = para("\u2022  " + x); q.paragraph_format.left_indent = Pt(12)
            elif b[0] == "table" and b[2]: table(b[1], b[2], b[3])
    def brk(): d.add_page_break()
    released = sum(f["status"] == "released" for f in forms)
    for _ in range(6): d.add_paragraph()
    para(PROJECT, 34, True); para("Handbook", 22, False, mw.GREY); para(ED["edition"], 16, True)
    para(f"{len(forms)} printable care forms for care homes, with the rule behind each one, how to fill it in, an invented example and the blank form.")
    para(f"By {LEADS}. {nice(max(f['date'] for f in forms))}. Version {max(f['version'] for f in forms)} (draft).")
    para(("<b>Every form in this handbook is a draft.</b> No nurse has reviewed them yet. Do not use them with residents. " if not released else "") + ED["not_approved"])
    para(f"Forms and text: CC BY 4.0. Code: Apache 2.0. Source: {REPO}. Contact: {CONTACT}.", 8.5)
    brk(); d.add_heading("Contents", 1)
    q = d.add_paragraph(); r = q.add_run()
    for tag, txt in (("begin", None), (None, 'TOC \\o "1-3" \\h \\z \\u'), ("separate", None), (None, "Right-click here and choose Update field to show the contents."), ("end", None)):
        if tag: e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), tag); r._r.append(e)
        elif txt.startswith("TOC"): e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = txt; r._r.append(e)
        else: e = OxmlElement("w:t"); e.text = txt; r._r.append(e)
    upd = OxmlElement("w:updateFields"); upd.set(qn("w:val"), "true"); d.settings.element.append(upd)
    for t, bs in chapters(forms): brk(); d.add_heading(t, 1); blocks(bs)
    brk(); d.add_heading("The forms", 1); para("Each form has a guide first, then the blank form. The blank form is the same as the single Word copy, so you can copy it out of this file and change it.")
    last = None
    for f in forms:
        if f["group"] != last: last = f["group"]; brk(); d.add_heading(last, 2)
        else: brk()
        d.add_heading(f"{f['id']}  {f['title']}", 3); rb = f["rulebook"]
        para(f"<b>{f['purpose']}.</b>  Status: {STATUS[f['status']]}, version {f['version']}.")
        table(None, [["Filled in by", f["completed_by"]], ["When", f["when"]], ["Keep", f["keep"]], ["Based on", f["reference"]]], [28, 132])
        para("<b>The rule.</b> " + rb["rule"])
        if rb.get("findings"): para("<b>What we found in inspection reports.</b> " + rb["findings"])
        para("<b>What the form must hold.</b> " + rb["must_hold"]); para("<b>What we did.</b> " + rb["what_we_did"])
        para("<b>How to fill it in.</b>")
        for i, x in enumerate(f["how_to_use"], 1): q = para(f"{i}.  {x}"); q.paragraph_format.left_indent = Pt(12)
        if f.get("goes_with"): para(f"Goes with form {f['goes_with']}.")
        if f["also_reviewed_by"]: para(f"Before release this form also needs a review by: {', '.join(f['also_reviewed_by'])}.")
        para("<b>Invented example.</b>"); kv = []
        for part in example_parts(f):
            if part[0] == "kv": kv.append([part[1], part[2]])
            else:
                if kv: table(None, kv, [50, 110]); kv = []
                table(part[1], part[2], [1] * len(part[1]))
        if kv: table(None, kv, [50, 110])
        para(stamp(f), 7.5, False, mw.GREY)
        brk(); mw.write_form(d, f)
        keep = "Keep for: ____________________" if ED.get("local_rule_boxes") else f"Keep: {f['keep']}."
        para(f"{keep}   When: {f['when']}.", 7, False, mw.GREY); para(stamp(f), 7, True, mw.GREY)
    for t, bs in closing(forms): brk(); d.add_heading(t, 1); blocks(bs)
    brk(); d.add_heading("Every field in every form", 1)
    fl = [[f["id"], l, t, "yes" if r else "", o] for f in forms for k, l, t, r, o in field_list(f)]
    para(f"For care software makers: {len(fl)} fields. The same list is in field-list.csv, with the field keys.")
    table(["Form", "Field", "Type", "Rule", "Choices"], fl, [12, 62, 22, 10, 54])
    p = d.core_properties; p.title = f"{PROJECT} handbook, {ED['edition']}"; p.author = LEADS; p.created = p.modified = datetime.datetime.fromisoformat(max(f["date"] for f in forms))
    d.save(path)


def make(forms, out):
    out.mkdir(parents=True, exist_ok=True)
    slug = re.sub(r"[^a-z0-9]+", "-", PROJECT.lower()).strip("-")
    live = [f for f in forms if f["status"] != "withdrawn"]
    p = out / f"{slug}-handbook-{ED['code']}.pdf"; w = out / f"{slug}-handbook-{ED['code']}.docx"
    pages = pdf(live, p, out.parent / "pdf"); word(live, w)
    (out / "index.html").write_text(f'<!DOCTYPE html><meta charset="utf-8"><meta name="robots" content="noindex"><title>{PROJECT} handbook</title>'
                                    f'<body style="font:16px Arial;margin:40px"><h1>{PROJECT} handbook, {ED["edition"]}</h1><p><a href="{p.name}">PDF ({pages} pages)</a></p><p><a href="{w.name}">Word</a></p><p><a href="../index.html">Back to the forms</a></p><iframe src="{p.name}" title="The handbook" style="width:100%;height:80vh;border:1px solid #bbb"></iframe>', encoding="utf8")
    return f"handbook {ED['code']}: {p.name} {pages} pages, {p.stat().st_size // 1024} KB; {w.name} {w.stat().st_size // 1024} KB"
