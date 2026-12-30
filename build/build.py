"""Builds every edition into dist/<CODE>/ from forms/*.json and countries/<CODE>/, plus dist/index.html (all editions
and countries) and the handbooks.
    python build/build.py            everything
    python build/build.py --check    checks only
    python build/build.py --fast     skips the handbooks (quicker while editing a form)"""
import base64, csv, json, shutil, sys
from common import CONTACT, COUNTRIES, DIST, LEADS, PROJECT, REPO, ROOT, STATUS, editions, field_list, load, problems, stamp, use

codes = editions()
bad = []
for code in codes:
    use(code); forms = load()
    bad += [f"[{code}] {p}" for f in forms for p in problems(f)]
    if len({f["id"] for f in forms}) != len(forms) or [f["order"] for f in forms] != list(range(1, len(forms) + 1)): bad.append(f"[{code}] form numbers must be unique, and order must run 1, 2, 3")
if bad: print("NOT BUILT:", *bad, sep="\n  "); sys.exit(1)
print(f"{len(load('EU'))} forms checked in {len(codes)} editions ({', '.join(codes)}): no problems.")
if "--check" in sys.argv: sys.exit(0)

import make_excel, make_pdf, make_word
if DIST.exists(): shutil.rmtree(DIST)
page = (ROOT / "site/template.html").read_text(encoding="utf8"); assert page.count("/*DATA*/") == 1
# Fonts and logo go inside the page, so one file works anywhere and never loads anything.
b64 = lambda p: base64.b64encode((ROOT / "site" / p).read_bytes()).decode()
page = page.replace("/*FONTS*/", "".join(f"@font-face{{font-family:{n};src:url(data:font/woff2;base64,{b64('fonts/' + f)}) format('woff2');font-weight:{w}}}" for n, f, w in (("Lora", "Lora-var-latin.woff2", "400 700"), ("Jakarta", "Jakarta-latin.woff2", "200 800"))))
page = page.replace("/*LOGO*/", "data:image/svg+xml;base64," + b64("guide/priya-life-science.svg"))
built = []
for code in codes:
    ed = use(code); forms = load(); out = DIST / code
    live = [f for f in forms if f["status"] != "withdrawn"]
    info = make_pdf.make(live, out / "pdf"); make_word.make(live, out / "word")
    for i, (pages, n) in info.items(): assert pages == 1, f"[{code}] {i} is {pages} pages long. Every form must fit on one page."
    with open(out / "field-list.csv", "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh); w.writerow(["form", "form title", "version", "field", "label", "type", "named in or needed for the rule", "choices"])
        for f in forms: w.writerows([f["id"], f["title"], f["version"], k, l, t, "yes" if r else "no", o] for k, l, t, r, o in field_list(f))
    make_excel.make(live, out / "document-control.xlsx")
    data = {"project": PROJECT, "contact": CONTACT, "repo": REPO, "leads": LEADS, "status": STATUS, "ed": dict(ed), "forms": [{**f, "stamp": stamp(f)} for f in forms]}
    (out / "index.html").write_text(page.replace("/*DATA*/", json.dumps(data, ensure_ascii=False).replace("</", "<\\/")), encoding="utf8", newline="\n")
    released = sum(f["status"] == "released" for f in forms)
    built.append((code, ed["name"], ed["edition"], len(live), released))
    print(f"dist/{code}/ built: {len(live)} PDF and Word forms, {sum(n for _, n in info.values())} fillable boxes, {released} released")

if "--fast" not in sys.argv:
    import make_handbook
    for code in codes:
        use(code); print(make_handbook.make(load(), DIST / code / "handbook"))
# Last, because the home page shows the size of every download.
import make_home
make_home.make(built, json.loads((COUNTRIES / "registry.json").read_text(encoding="utf8")), DIST / "index.html")
print("dist/ done.")
