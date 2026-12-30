"""Makes dist/index.html: every edition, and every EU country with its inspectorate (from countries/registry.json)."""
import html
from common import CONTACT, LEADS, PROJECT, REPO

CSS = """body{font:16px/1.5 Arial,Helvetica,sans-serif;color:#111;margin:0;background:#fafaf8}main{max-width:1080px;margin:0 auto;padding:28px 20px 60px}
h1{font-size:30px;margin:0 0 6px}h2{font-size:21px;margin:36px 0 10px}.lead{font-size:18px;color:#333;max-width:760px}.warn{background:#fff6d6;border-left:5px solid #e0b400;padding:12px 16px;margin:18px 0;max-width:820px}
.bar{height:6px;background:#86BC24}.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px}.card{background:#fff;border:1px solid #ddd;border-left:6px solid #86BC24;padding:14px 16px;border-radius:4px}
.card a{font-weight:bold;font-size:18px;color:#111}.card p{margin:6px 0 0;color:#444;font-size:14px}table{border-collapse:collapse;width:100%;background:#fff;font-size:14px}th,td{border-bottom:1px solid #e3e3e3;text-align:left;padding:7px 8px;vertical-align:top}
th{background:#f0f0ec}.tag{display:inline-block;font-size:12px;padding:1px 7px;border-radius:9px;background:#eee}.tag.ok{background:#e6f2d3}.small{font-size:13px;color:#555}a{color:#2a5b00}footer{margin-top:40px;font-size:13px;color:#555}"""


def e(x): return html.escape(str(x or ""))


def make(built, reg, path):
    cards = []
    for code, name, edition, n, released in built:
        what = "Neutral forms for any EU country, with a box on each form for your own national rule." if code == "EU" else f"The forms with {e(name)}'s national rules in place."
        cards.append(f'<div class="card"><a href="{code}/index.html">{e(edition)}</a><p>{what}</p><p>{n} forms, {released} released. '
                     f'<a href="{code}/handbook/index.html">Handbook (PDF and Word)</a></p></div>')
    rows = []
    editions = {b[0] for b in built}
    for c in sorted(reg["countries"], key=lambda c: c["country"]):
        ed = f'<a class="tag ok" href="{c["iso2"]}/index.html">{e(c["iso2"])} edition</a>' if c["iso2"] in editions else '<span class="tag">Profile wanted</span>'
        insp = f'<a href="{e(c["inspectorate_url"])}" rel="noopener">{e(c["inspectorate_en"])}</a>' if str(c.get("inspectorate_url", "")).startswith("http") else e(c.get("inspectorate_en") or "Not yet checked")
        law = f'<a href="{e(c["main_law_url"])}" rel="noopener">{e(c["main_law_en"])}</a>' if str(c.get("main_law_url", "")).startswith("http") else e(c.get("main_law_en") or "")
        lvl = e(c.get("level") or "")
        rows.append(f"<tr><td><strong>{e(c['country'])}</strong></td><td>{ed}</td><td>{lvl}</td><td>{insp}<div class='small'>{e(c.get('inspectorate_local'))}</div></td><td>{law}</td></tr>")
    page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>{e(PROJECT)}: free care forms for care homes in the EU</title><style>{CSS}</style></head><body><div class="bar"></div><main>
<h1>{e(PROJECT)}</h1><p class="lead">Free, open care forms for care homes in every EU country. Print a form to write on, type into a PDF, or change it in Word. No login, and nothing is sent anywhere.</p>
<div class="warn"><strong>Every form here is a draft.</strong> No nurse has reviewed them yet. Do not use them with residents. They are not official forms of any authority, and no inspectorate or government has approved them.</div>
<h2>Choose an edition</h2><div class="cards">{''.join(cards)}</div>
<h2>Every EU country</h2><p>Care homes for older people are inspected by a different body in each country, and in some countries by each region. This table says who, with the law that sets the rules. A country gets its own edition when someone writes its profile and a registered nurse from that country reviews the forms. <a href="{REPO}/blob/main/countries/README.md">How to add your country</a>.</p>
<table><thead><tr><th>Country</th><th>Edition</th><th>Who regulates</th><th>Inspectorate</th><th>Main law or rules</th></tr></thead><tbody>{''.join(rows)}</tbody></table>
<p class="small">{e(reg.get('note'))}</p>
<footer>{e(PROJECT)} is a working name. By {e(LEADS)}. Forms and text: CC BY 4.0. Code: Apache 2.0. <a href="{REPO}">Source code</a>. Contact: {e(CONTACT)}. Never send anything about a real resident, colleague or care home.</footer>
</main></body></html>"""
    path.write_text(page, encoding="utf8", newline="\n")
