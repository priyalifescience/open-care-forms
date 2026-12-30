"""Checks the PDFs people type in: the ones in dist/pdf, and the ones the website made during site_check.mjs.
EDITION=IE python tests/pdf_check.py <the folder that site_check.mjs filled>   (EDITION defaults to EU)"""
import io, pathlib, sys
from pypdf import PdfReader, PdfWriter
root = pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0, str(root / "build"))
import os
from common import load, use
ED = os.environ.get("EDITION", "EU"); use(ED)

out, fails = pathlib.Path(sys.argv[1]), 0
TYPED = "Seán O'Example (test) 5 €"


def ok(name, value):
    global fails
    if not value: print("FAIL", name)
    fails += not value


def look(name, file, form, own):
    r = PdfReader(file); boxes = [a.get_object() for a in r.pages[0].get("/Annots", [])]
    texts = [b for b in boxes if b["/FT"] == "/Tx"]; ticks = [b for b in boxes if b["/FT"] == "/Btn"]
    ok(f"{name}: one page", len(r.pages) == 1)
    ok(f"{name}: every box has its own name and a spoken label", len({b["/T"] for b in boxes}) == len(boxes) and all(b.get("/TU") for b in boxes))
    ok(f"{name}: all tick boxes are there", len(ticks) == sum(len(b.get("options", [])) for b in form["layout"]))
    ok(f"{name}: typing stops when a box is full", all(int(b.get("/Ff", 0)) & 1 << 23 for b in texts))
    R = [[float(v) for v in b["/Rect"]] for b in boxes]
    ok(f"{name}: boxes are inside the page", all(x0 >= 48 and y0 >= 40 and x1 <= 574 and y1 <= 820 for x0, y0, x1, y1 in R))
    ok(f"{name}: no box covers another", not any(a[0] < b[2] - .5 and b[0] < a[2] - .5 and a[1] < b[3] - .5 and b[1] < a[3] - .5 for i, a in enumerate(R) for b in R[i + 1:]))
    ok(f"{name}: boxes are tall enough", min(y1 - y0 for (x0, y0, x1, y1), b in zip(R, boxes) if b["/FT"] == "/Tx") >= 4.6 * 72 / 25.4)
    text = " ".join(r.pages[0].extract_text().split())
    ok(f"{name}: title and draft line", form["title"] in text and "Not for use with residents" in text)
    if own:
        ok(f"{name}: the home's name, line and logo", "Example House <b>& Co" in text and "Document 12, issued by" in text and len(r.pages[0].images) == 1)
        at = []; r.pages[0].extract_text(visitor_text=lambda s, cm, tm, *_: s.strip() and at.append((tm[4] + 1, tm[5] + 2)))
        ok(f"{name}: no printed words inside a box", len(at) > 10 and not any(b["/FT"] == "/Tx" and x0 < x < x1 and y0 < y < y1 for (x0, y0, x1, y1), b in zip(R, boxes) for x, y in at))
    w = PdfWriter(); w.append(r)
    w.update_page_form_field_values(w.pages[0], {**{b["/T"]: TYPED for b in texts}, **{b["/T"]: "/Yes" for b in ticks}}, auto_regenerate=False)
    s = io.BytesIO(); w.write(s); back = PdfReader(s).get_fields()
    ok(f"{name}: keeps what is typed and ticked", all(back[b["/T"]].get("/V") == TYPED for b in texts) and all(back[b["/T"]].get("/V") == "/Yes" for b in ticks))
    return len(boxes)


total = 0
for form in load():
    a = look(form["id"] + " in dist", root / "dist" / ED / "pdf" / (form["id"] + ".pdf"), form, False)
    made = [p for p in out.glob(form["id"] + " *DRAFT.pdf")]
    ok(form["id"] + ": the website made one", len(made) == 1)
    b = look(form["id"] + " from the website", made[0], form, True); total += b
    ok(f"{form['id']}: same boxes in both ({a}, {b})", a == b)
print(f"{total} boxes checked in each set.", "ALL PASS" if not fails else f"{fails} FAILED"); sys.exit(bool(fails))
