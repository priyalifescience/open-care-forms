"""Loads and checks the forms. Sources: forms/*.json (the country-neutral core) and countries/<CODE>/ (a profile, and
overlays that replace whole top-level keys of a form for that country). Change those, then run build.py."""
import datetime, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
PROJECT = "Open Care Forms"          # working name
REPO = "https://github.com/priyalifescience/open-care-forms"
LEADS = "Sreepriya Prasannan and Priya Life Science"
ED = {}                               # the edition being built: its profile, set by use()
CONTACT = "sreepriya@priyalifescience.com"
STATUS = {"draft": "Draft", "comment": "Open for comment", "reviewed": "Nurse reviewed", "released": "Released", "withdrawn": "Withdrawn"}
BLOCKS = {"fields", "text", "ticks", "table", "note", "heading", "sign"}
COUNTRIES = ROOT / "countries"


def editions():
    """Every country folder with a profile. EU (the core) first, then the others A to Z."""
    codes = sorted(p.parent.name for p in COUNTRIES.glob("*/profile.json") if not p.parent.name.startswith("_"))   # _template is not an edition
    return ["EU"] + [c for c in codes if c != "EU"]


def use(code):
    ED.clear(); ED.update(json.loads((COUNTRIES / code / "profile.json").read_text(encoding="utf8")))
    return ED


def law(f): return f"Based on: {f['reference']}." if f["basis"] == "OTHER" else ED["law_line"]


def nice(d):
    x = datetime.date.fromisoformat(d)
    return f"{x.day} {x:%B %Y}"


def load(code=None):
    """The forms of one edition: the core, with the country's overlay on top (whole top-level keys replaced)."""
    code = code or ED.get("code", "EU")
    forms = []
    for p in (ROOT / "forms").glob("*.json"):
        f = json.loads(p.read_text(encoding="utf8"))
        o = COUNTRIES / code / "forms" / p.name
        if code != "EU" and o.exists(): f.update(json.loads(o.read_text(encoding="utf8")))
        forms.append(f)
    return sorted(forms, key=lambda f: f["order"])


def stamp(f):
    """The line at the bottom of every page. It can never say more than the form's status allows."""
    if f["status"] == "released":
        r = f["review"]
        who = r["name"] if r.get("publish_name") else "a registered nurse"
        return f"Version {f['version']}, {nice(f['date'])}. Reviewed by {who}, {nice(r['date'])}. Next review by {nice(r['next_review'])}. {ED["not_official"]} {law(f)}"
    if f["status"] == "withdrawn":
        return f"WITHDRAWN. Version {f['version']}. Do not use this form."
    return f"DRAFT {f['version']}, {nice(f['date'])}. Not reviewed by a nurse. Not for use with residents. {ED["not_official"]} {law(f)}" if f["status"] != "reviewed" else \
        f"DRAFT {f['version']}, {nice(f['date'])}. Nurse reviewed, not released yet. Not for use with residents. {ED["not_official"]} {law(f)}"


def blocks_with_values(f):
    """Pairs each block with its invented example value (None for notes and headings)."""
    ex = iter(f["example"])
    return [(b, None if b["type"] in ("note", "heading") else next(ex)) for b in f["layout"]]


def field_list(f):
    """Every piece of information the form holds, one row each, so software can import it."""
    out = []
    for b in f["layout"]:
        t = b["type"]
        if t == "fields": out += [(x["key"], x["label"], "text", x["required"], "") for x in b["fields"]]
        elif t == "text": out.append((b["key"], b["label"], "long text", b["required"], ""))
        elif t == "ticks": out.append((b["key"], b["label"], "choices", b["required"], " | ".join(b["options"])))
        elif t == "table":
            if "rows" in b: out.append((b["key"] + ".row", b["columns"][0]["label"], "fixed list", b["columns"][0]["required"] or any(b["rows_required"]), " | ".join(r[0] for r in b["rows"])))
            out += [(f"{b['key']}.{c['key']}", c["label"], "repeating text", c["required"], "") for c in b["columns"][1 if "rows" in b else 0:]]
        elif t == "sign":
            out += [(f"{b['key']}.{re.sub(r'[^a-z]+', '_', w.lower()).strip('_')}", w + ": name, signature, date", "signature", False, "") for w in b["who"]]
    return out


def problems(f):
    """Everything that must be true before a form may be built. An empty list means it is fine."""
    P, i = [], f.get("id", "?")
    say = lambda t: P.append(f"{i}: {t}")
    need = ["order", "id", "title", "version", "date", "status", "review", "set", "also_reviewed_by", "group", "purpose", "basis", "reference", "completed_by", "when", "keep", "search", "rulebook", "how_to_use", "layout", "example", "history"]
    for k in need:
        if k not in f: say(f"missing '{k}'")
    if P: return P
    if not re.fullmatch(r"[A-Z]\d\d", i): say("bad form number")
    if not re.fullmatch(r"\d+\.\d+", f["version"]): say("version must look like 1.0")
    if f["status"] not in STATUS: say("unknown status")
    if f["basis"] not in ("LAW", "INSP", "SHOW", "OTHER"): say("unknown basis")
    if f["set"] not in ("first", "daily", "more"): say("unknown set")
    if f["history"][0]["version"] != f["version"]: say("the newest history line must match the version")
    # The release gate: no nurse, no release.
    if f["status"] in ("reviewed", "released"):
        r = f["review"] or {}
        if ED.get("code") == "EU" and f["status"] == "released": say("the EU core is never released by itself: a nurse reviews a country edition")
        for k in ("name", "date", "next_review", "sheet"):
            if not r.get(k): say(f"status '{f['status']}' needs review.{k}")
        if r.get("registered_nurse") is not True: say("the reviewer must be a registered nurse")
        if r.get("register_checked") is not True: say(f"check the nurse's name on {ED['nurse_register']} first")
        if r.get("version") != f["version"]: say("the nurse reviewed a different version")
        for who in f["also_reviewed_by"]:
            if not (r.get("specialists") or {}).get(who): say(f"this form also needs a review by a {who}")
        if r.get("next_review") and r["next_review"] <= datetime.date.today().isoformat(): say("the review date has passed")
    if f["status"] == "released" and int(f["version"].split(".")[0]) < 1: say("a released form starts at version 1.0")
    if f["status"] in ("draft", "comment") and int(f["version"].split(".")[0]) > 0: say("version 1.0 or higher is only for reviewed forms")
    keys, n = [], 0
    for b in f["layout"]:
        t = b.get("type")
        if t not in BLOCKS: say(f"unknown block '{t}'"); continue
        if t not in ("note", "heading"): n += 1
        if t == "fields": keys += [x["key"] for x in b["fields"]]
        elif t == "table":
            keys += [b["key"]] + [c["key"] for c in b["columns"]]
            if ("rows" in b) == ("blank_rows" in b): say("a table has either rows or blank_rows")
        elif t in ("text", "ticks", "sign"): keys.append(b["key"])
    if len(set(keys)) != len(keys): say("two fields have the same key")
    if n != len(f["example"]): say(f"the example has {len(f['example'])} parts, the layout has {n}")
    else:
        for b, v in blocks_with_values(f):
            t = b["type"]
            if t == "fields" and len(v) != len(b["fields"]): say("example: wrong number of fields")
            if t == "ticks" and not set(v) <= set(b["options"]): say(f"example: unknown choice in '{b['label']}'")
            if t == "sign" and len(v) != len(b["who"]): say("example: wrong number of signatures")
            if t == "table":
                w = len(b["columns"]) - (1 if "rows" in b else 0)
                if any(len(r) != w for r in v): say("example: a table row has the wrong number of cells")
                if len(v) > (len(b["rows"]) if "rows" in b else b["blank_rows"]): say("example: too many table rows")
    text = json.dumps(f, ensure_ascii=False)
    if "\u2014" in text or "\u2013" in text: say("use plain punctuation, not long dashes")
    bodies = "|".join(re.escape(b) for b in ED.get("never_approved_by", []) + ["HIQA", "the HSE"])
    if re.search(rf"(approved|endorsed|certified) by ({bodies})", text, re.I): say("never say an authority approved a form")
    if re.search(r"\b\d{7}[A-W][A-IW]?\b", text): say("looks like a real PPS number")
    if re.search(r"\b08[3-9][ -]?\d{3}[ -]?\d{4}\b", text): say("looks like a real phone number")
    if i.startswith("R") and "Example" not in json.dumps(f["example"]): say("the example must use an invented name that contains 'Example'")
    return P
