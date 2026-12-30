"""Makes the three pages around the forms: dist/index.html (home), dist/guide.html (how to use it, with the video) and
dist/about.html. The pictures are in site/guide/, made by tools/record_guide.mjs. The video is made apart by Priya Life Science."""
import html, shutil
from common import CONTACT, LEADS, PROJECT, REPO, ROOT

CSS = """*{box-sizing:border-box}body{font:17px/1.6 Arial,Helvetica,sans-serif;color:#111;margin:0;background:#fff}.in{max-width:1160px;margin:0 auto;padding:0 24px}
a{color:#111;text-decoration-color:#86BC24;text-decoration-thickness:2px;text-underline-offset:3px}:focus-visible{outline:3px solid #111;outline-offset:2px}
.note{background:#111;color:#fff;font-size:14px;padding:9px 0}header{border-bottom:1px solid #e3e4df}header .in{display:flex;flex-wrap:wrap;gap:6px 28px;align-items:center;padding-top:16px;padding-bottom:16px}
.name{font-weight:bold;font-size:20px;text-decoration:none;border-left:6px solid #86BC24;padding-left:10px;margin-right:auto}.name small{display:block;font-weight:normal;font-size:13px;color:#5c625d}
nav{display:flex;flex-wrap:wrap;gap:4px 22px}nav a{text-decoration:none;padding:6px 0;border-bottom:3px solid transparent}nav a:hover{border-color:#ddd}nav a[aria-current]{border-color:#86BC24;font-weight:bold}
h1{font-size:44px;line-height:1.1;letter-spacing:-1px;margin:0 0 16px}h2{font-size:28px;line-height:1.2;margin:0 0 12px}h3{font-size:19px;margin:0 0 6px}p{margin:0 0 14px;max-width:68ch}.lead{font-size:20px;color:#3f4541}
section{padding:52px 0}.soft{background:#f4f5f1}.two{display:grid;grid-template-columns:1fr 1.1fr;gap:48px;align-items:center}.shot{width:100%;height:auto;border:1px solid #cfd1ca;box-shadow:0 12px 34px rgba(0,0,0,.12);background:#fff;display:block}
.btn{display:inline-block;font-weight:bold;font-size:16px;padding:12px 20px;border:1px solid #111;border-radius:4px;text-decoration:none;margin:0 8px 10px 0;background:#fff}.btn:hover{background:#f4f5f1}.go{background:#86BC24;border-color:#86BC24}.go:hover{background:#78a91f}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:20px 28px;margin-top:22px}.grid>div{border-top:3px solid #86BC24;padding-top:12px}.grid p{font-size:16px;color:#3f4541;margin:0}
.eds{display:grid;grid-template-columns:1fr 1fr;gap:20px}.ed{background:#fff;border:1px solid #d9dbd4;border-top:5px solid #86BC24;padding:22px 24px}.ed ul{margin:0 0 16px;padding-left:20px;font-size:16px}
table{border-collapse:collapse;width:100%;font-size:15px;background:#fff}th,td{border-bottom:1px solid #e3e3e3;text-align:left;padding:8px 10px;vertical-align:top}th{background:#f0f0ec}.scroll{overflow-x:auto}.tag{white-space:nowrap}.small{font-size:14px;color:#5c625d}
details{border:1px solid #d9dbd4;padding:14px 18px;background:#fff;margin:0 0 10px}summary{font-weight:bold;cursor:pointer}video{width:100%;height:auto;border:1px solid #cfd1ca;background:#000;display:block}
.step{display:grid;grid-template-columns:1fr 1.35fr;gap:36px;align-items:start;padding:34px 0;border-top:1px solid #e3e4df}.step b.n{display:inline-block;background:#111;color:#fff;border-radius:50%;width:34px;height:34px;line-height:34px;text-align:center;margin-bottom:10px}
footer{background:#111;color:#ddd;font-size:14px;padding:30px 0;margin-top:0}footer a{color:#fff}footer p{max-width:none;margin:0 0 6px}
@media(max-width:900px){.two,.eds,.step{grid-template-columns:1fr;gap:24px}.grid{grid-template-columns:1fr 1fr}h1{font-size:34px}section{padding:36px 0}}@media(max-width:560px){.grid{grid-template-columns:1fr}.in{padding:0 16px}h1{font-size:30px}}"""


def e(x): return html.escape(str(x or ""))


def page(path, here, title, desc, body, released):
    note = f"{released} forms are released. The others are drafts and are not for use with residents." if released else "Every form is a draft. No nurse has reviewed them yet. Do not use them with residents. Not an official form of any authority."
    nav = "".join(f'<a href="{u}"{" aria-current=page" if u == here else ""}>{t}</a>' for u, t in (("index.html", "Home"), ("EU/index.html", "Forms"), ("guide.html", "Guide and video"), ("about.html", "About")))
    path.write_text(f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><style>{CSS}</style></head><body><div class="note"><div class="in">{note}</div></div>
<header><div class="in"><a class="name" href="index.html">{e(PROJECT)}<small>A Priya Life Science open project</small></a><nav aria-label="Main">{nav}</nav></div></header><main>{body}</main>
<footer><div class="in"><p><strong>{e(PROJECT)}</strong> (working name). A Priya Life Science open project, by {e(LEADS)}.</p><p>Forms and text: Creative Commons Attribution 4.0. Code: Apache 2.0. Contact: <a href="mailto:{CONTACT}">{CONTACT}</a>. Never send anything about a real resident, colleague or care home.</p></div></footer></body></html>""", encoding="utf8", newline="\n")


def make(built, reg, path):
    dist, n, released = path.parent, built[0][3], max(b[4] for b in built)
    if (dist / "guide").exists(): shutil.rmtree(dist / "guide")
    shutil.copytree(ROOT / "site/guide", dist / "guide")
    eds = "".join(f'''<div class="ed"><h3>{e(ed)}</h3><p>{"For any EU country. Each form has a box for your own national rule." if c == "EU" else f"With {e(name)}'s own rules, time limits and keeping periods in the forms."}</p>
<ul><li><a href="{c}/index.html">All {k} forms</a>: fill in, print, PDF, Word</li><li><a href="{c}/handbook/index.html">The handbook</a>, PDF and Word</li><li><a href="{c}/document-control.xlsx" download>Document control workbook</a>, Excel</li><li><a href="{c}/pdf/daily-sheets-healthcare-assistants.pdf">Daily sheets to print</a>, one PDF</li></ul><a class="btn go" href="{c}/index.html">Open the forms</a></div>''' for c, name, ed, k, _ in built)
    have = {b[0] for b in built}; rows = ""
    link = lambda u, t: f'<a href="{e(u)}" rel="noopener">{e(t)}</a>' if str(u or "").startswith("http") else e(t)
    for c in sorted(reg["countries"], key=lambda c: c["country"]):
        rows += f'<tr><td><strong>{e(c["country"])}</strong></td><td class="tag">{f"""<a href="{c["iso2"]}/index.html">Own edition</a>""" if c["iso2"] in have else "EU edition"}</td><td>{e(c.get("level"))}</td><td>{link(c.get("inspectorate_url"), c.get("inspectorate_en"))}<div class="small">{e(c.get("inspectorate_local"))}</div></td><td>{link(c.get("main_law_url"), c.get("main_law_en"))}</td></tr>'
    page(path, "index.html", f"{PROJECT}: free forms for care homes", f"{n} free, open care forms for care homes in the EU. Fill in, print or change them. No login, and nothing is sent.", f"""
<section><div class="in two"><div><h1>Free forms for every care home</h1><p class="lead">{n} clear, one-page forms for daily care, safety, staff and data protection. Add your logo, then type, print or change them.</p>
<p><a class="btn go" href="EU/index.html">Open the forms</a><a class="btn" href="EU/index.html#/demo">Try the demo</a><a class="btn" href="guide.html">Watch the video</a></p><p class="small">No login and no cost. It works in your browser, even without the internet, and nothing you type is sent anywhere.</p></div>
<a href="EU/index.html#/demo"><img class="shot" src="guide/fill.png" width="1280" height="800" alt="A care plan for an invented resident, being filled in on the website, with the logo and colour of an invented care home"></a></div></section>
<section class="soft"><div class="in"><h2>What you can do with it</h2><div class="grid">
<div><h3>Fill in and print</h3><p>Type on the page, tick the boxes, then print or save as PDF. Or print it blank and write with a pen.</p></div>
<div><h3>Make it yours</h3><p>Your name, logo and colour go on every form. Change any form in Word.</p></div>
<div><h3>Control your documents</h3><p>Every form gets a document number, issue and review date. The Excel workbook warns you when a review is due.</p></div>
<div><h3>Daily sheets for healthcare assistants</h3><p>Short sheets for a real shift: skin checks, meals, comfort rounds, notes and more.</p></div>
<div><h3>Protect personal data</h3><p>Forms for the duties of the GDPR. The website stores nothing about residents and sends nothing.</p></div>
<div><h3>Learn as you go</h3><p>Every form says why it exists, how to fill it in, and shows an invented example.</p></div></div></div></section>
<section><div class="in"><h2>Choose your edition</h2><div class="eds">{eds}</div></div></section>
<section class="soft"><div class="in"><h2>Your country</h2><p>Each EU country, and in some countries each region, has its own rules and inspectorate. A country gets its own edition when someone adds its rules and a registered nurse from that country reviews the forms.</p>
<details><summary>See all 27 EU countries: who inspects care homes, and the main law</summary><div class="scroll"><table><thead><tr><th>Country</th><th>Use</th><th>Who regulates</th><th>Inspectorate</th><th>Main law or rules</th></tr></thead><tbody>{rows}</tbody></table></div><p class="small" style="margin-top:12px">{e(reg.get("note"))}</p></details></div></section>""", released)

    S = [("Open the forms", "home", ["Open the home page and press <strong>Open the forms</strong>. Choose the edition for your country.", "To practise first, press <strong>Try the demo</strong>. It uses Oak House, an invented care home, and saves nothing."]),
         ("Add your name, logo and colour", "setup", ["Type the name of your care home and press <strong>Add logo</strong>. Use a PNG or JPG picture.", "Choose your colour, or press <strong>Take it from the logo</strong>.", "Open <strong>Document control</strong>, and type how your document numbers start, who approves, and the date of issue.", "Press <strong>Save these settings</strong> to give your other computers the same look."]),
         ("Find a form", "find", ["Type a word such as <em>skin</em>, <em>fall</em> or <em>complaint</em> in the search box.", "Or choose what you need from the list. The daily sheets for healthcare assistants are right under the first 12 forms."]),
         ("Fill it in on the page", "fill", ["Open a form and press <strong>Fill in this form</strong>. Type in the boxes and click the ticks.", "Press <strong>Save to a file</strong> to carry on later, and <strong>Open a saved form</strong> to bring it back.", "Keep that file where your centre keeps its records. It holds private details and is not encrypted."]),
         ("Print it, or save it as PDF", "print", ["Press <strong>Print, or save as PDF</strong>. To make a PDF, choose <em>Save as PDF</em> as the printer.", "Use A4 paper at 100% size. The wide left margin is for a ring folder.", "To write by hand, open the form and press <strong>Print blank form</strong>. Sign with a pen."]),
         ("Use a PDF or Word instead", "form", ["<strong>Download PDF</strong> gives a file with boxes to type in, for any computer.", "<strong>Download Word</strong> lets you add, remove or rename parts. Raise your issue number when you do."]),
         ("Manage all your documents", "register", ["Open <strong>Document register</strong> to see every form with its number, issue and review date.", "Press <strong>Excel workbook to manage everything</strong>. Choose which forms you use and type their issue dates.", "The workbook shows in green, yellow and red which reviews are current, due soon or overdue. It also has sheets for changes, paper copies, and staff who have read a document."])]
    steps = "".join(f'<div class="step" id="step{i}"><div><b class="n">{i}</b><h2>{t}</h2>' + "".join(f"<p>{x}</p>" for x in ps) + f'</div><img class="shot" src="guide/{pic}.png" width="1280" height="800" loading="lazy" alt="{e(t)}: how it looks on the screen, with an invented care home"></div>' for i, (t, pic, ps) in enumerate(S, 1))
    page(dist / "guide.html", "guide.html", f"How to use {PROJECT}", "A short video and seven steps: add your logo, fill in a form, print it, and manage your documents.", f"""
<section><div class="in"><h1>How to use it</h1><p class="lead">Watch the short video, or follow the seven steps below. Everything in them is invented.</p>
<video controls preload="metadata" poster="guide/poster.png" width="1600" height="900"><source src="guide/demo.mp4" type="video/mp4">Your browser cannot play this video. The seven steps below show the same things.</video><p class="small" style="margin-top:10px">The video is 81 seconds long. The words are also on the screen, and the steps below show the same. The voice is computer-made, and Airmid, Sprout and the campus are AI-made drawings by Priya Life Science.</p>
<p><a class="btn go" href="EU/index.html#/demo">Try the demo yourself</a><a class="btn" href="EU/handbook/index.html">Read the full handbook</a></p></div></section>
<section style="padding-top:0"><div class="in">{steps}</div></section>
<section class="soft"><div class="in"><h2>Common questions</h2>
<details><summary>Is it safe to type a resident's details?</summary><p>What you type stays in the open page and is not sent anywhere. But the forms are drafts, so please use invented residents until a nurse has reviewed them. Files you save are yours to protect.</p></details>
<details><summary>Can I use it on a computer without the internet?</summary><p>Yes. Copy the whole folder to the computer and open <em>index.html</em>.</p></details>
<details><summary>My logo and name are gone. Why?</summary><p>They are kept in one browser on one computer. If someone cleared the browser, press <strong>Open settings</strong> and choose your settings file.</p></details>
<details><summary>Some letters are missing in the PDF to type in.</summary><p>That kind of PDF cannot show Greek, Bulgarian and some other letters. Use <strong>Print, or save as PDF</strong>, or Word.</p></details>
<details><summary>Can we change a form?</summary><p>Yes, in Word. Name {e(PROJECT)} as the source, and raise your own issue number.</p></details>
<details><summary>Does using these forms mean we follow the rules?</summary><p>No. A form helps, but the care home decides if it fits its own rules and policies.</p></details></div></section>""", released)

    page(dist / "about.html", "about.html", f"About {PROJECT}", f"{PROJECT} is a Priya Life Science open project: free, open care forms for care homes in the EU.", f"""
<section><div class="in"><h1>About the project</h1><p class="lead">{e(PROJECT)} is a Priya Life Science open project. It gives care homes a full set of clear forms, free to use, change and share.</p>
<div class="grid"><div><h3>{n} forms</h3><p>For daily care, health, medicines, safety, staff, the building, complaints, data protection and audits.</p></div><div><h3>{len(built)} editions</h3><p>One for any EU country, and one with Ireland's own rules. More can be added.</p></div><div><h3>0 cost, 0 data</h3><p>No price, no login, no tracking. Nothing you type is sent to us.</p></div></div></div></section>
<section class="soft"><div class="in"><h2>Why we made it</h2><p>Good records protect residents and staff. Yet many homes still work with old copies, forms that ask too much, or no form at all. We want every home, small or large, to have clear forms that say why they exist and how to fill them in.</p>
<h2 style="margin-top:32px">Who is behind it</h2><p><strong>Sreepriya Prasannan</strong>, Founder & Editor of Priya Life Science, leads the project. <strong>Priya Life Science</strong> is an independent life-science publisher based in Ireland, and publishes the project as open source. AI tools helped to write, build and check it, and people decide what is released.</p></div></section>
<section><div class="in"><h2>How a form becomes safe to use</h2><p>Every form is a draft today. A form is released only when all of these are done:</p><div class="grid"><div><h3>1. Comments</h3><p>Nurses, healthcare assistants, managers and families read it and try it with an invented resident.</p></div><div><h3>2. Review</h3><p>A registered nurse signs off that exact version. Some forms also need a specialist, such as a pharmacist.</p></div><div><h3>3. Release</h3><p>The form gets version 1.0 and a next review date. The software refuses to release a form without a nurse.</p></div></div></div></section>
<section class="soft"><div class="in"><h2>What it is not</h2><p>It is not an official form of any inspectorate, government or EU body, and none of them has approved it. It gives no medical or legal advice, and it does not by itself make a home compliant.</p>
<h2 style="margin-top:32px">How you can help</h2><p><strong>Nurses:</strong> review a form. This is what the project needs most.<br><strong>Healthcare assistants:</strong> tell us what does not fit a real shift.<br><strong>Any country:</strong> add your national rules, or translate.<br><strong>Care software makers:</strong> every field is in a list you can import.</p>
<p><a class="btn go" href="EU/index.html#/review">Review a form</a><a class="btn" href="mailto:{CONTACT}">Write to us</a></p>
<h2 style="margin-top:32px">Open source</h2><p>The forms and text are free under Creative Commons Attribution 4.0, and the code under Apache 2.0. You may use, change and share them, also in a business, if you name the source.</p></div></section>""", released)
