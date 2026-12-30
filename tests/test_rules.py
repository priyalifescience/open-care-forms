"""Checks the safety rules in build/common.py.   python tests/test_rules.py"""
import copy, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "build"))
import json, re
from common import editions, load, problems, stamp, use

use("IE"); forms = load(); base = forms[0]; fails = 0


def ok(name, value):
    global fails
    print("pass" if value else "FAIL", name); fails += not value


def change(**k):
    f = copy.deepcopy(base); f.update(k)
    if "version" in k: f["history"].insert(0, {"version": k["version"], "date": "2026-12-24", "change": "Test."})
    return f


ok("all forms are clean", not [p for f in forms for p in problems(f)])
ok("every draft says it is not for use", all("Not for use with residents" in stamp(f) for f in forms if f["status"] != "released"))
nurse = {"name": "A. Example", "publish_name": True, "registered_nurse": True, "register_checked": True, "version": "1.0", "date": "2027-02-01", "next_review": "2099-02-01", "sheet": "kept by the project lead"}
ok("release without a review is refused", problems(change(status="released", version="1.0")))
ok("release with a full nurse review is allowed", not problems(change(status="released", version="1.0", review=nurse)))
for k, v in [("registered_nurse", False), ("register_checked", False), ("version", "0.9"), ("next_review", "2020-01-01"), ("name", ""), ("sheet", "")]:
    ok(f"release refused when review.{k} is wrong", problems(change(status="released", version="1.0", review={**nurse, k: v})))
med = next(f for f in forms if "pharmacist" in f["also_reviewed_by"])
m = copy.deepcopy(med); m.update(status="released", version="1.0", review=dict(nurse)); m["history"].insert(0, {"version": "1.0", "date": "2027-02-01", "change": "Test."})
ok("a medicine form is refused without its specialists", problems(m))
m["review"]["specialists"] = {w: "G. Example" for w in m["also_reviewed_by"]}
ok("a medicine form is allowed with nurse and specialists", not problems(m))
ok("there are 144 forms, 12 of them first", len(forms) == 144 and sum(f["set"] == "first" for f in forms) == 12)
ok("a draft cannot call itself 1.0", problems(change(version="1.0")))
ok("a released form can hide the nurse's name", "A. Example" not in stamp(change(status="released", version="1.0", review={**nurse, "publish_name": False})))
ok("a real looking PPS number is refused", problems(change(purpose="1234567T")))
ok("a real looking mobile number is refused", problems(change(purpose="087 123 4567")))
ok("a claim of HIQA approval is refused", problems(change(purpose="Approved by HIQA")))
ok("an example that does not fit the form is refused", problems(change(example=base["example"][1:])))

ok("each of the first 12 forms has its own daily sheet", sorted(f["goes_with"] for f in forms if f.get("goes_with")) == sorted(f["id"] for f in forms if f["set"] == "first"))

# The EU core edition
use("EU"); core = load()
ok("EU: all forms are clean", not [p for f in core for p in problems(f)])
ok("EU: no Irish rule, body or deadline is left in the core", not [f["id"] for f in core if re.search(r"HIQA|\bHSE\b|Garda|S\.I\.|NMBI|Regulation \d|working days|48 hours|4 months|NF\d\d", json.dumps({k: v for k, v in f.items() if k != "history"}))])
ok("EU: the core is never released by itself", problems({**change(status="released", version="1.0", review=nurse)}))
ok("EU: drafts say they are not official", all("Not an official form of any authority" in stamp(f) for f in core))
ok("EU: a claim of EU approval is refused", problems(change(purpose="Approved by the European Commission")))
ok("EU: same forms, same order and same field keys as Ireland", [f["id"] for f in core] == [f["id"] for f in forms] and
   [[k for k, *_ in __import__("common").field_list(f)] for f in core] == [[k for k, *_ in __import__("common").field_list(f)] for f in forms])
ok("every edition has a profile with the needed keys", all(set(use(c)) >= {"code", "name", "edition", "law_line", "not_official", "not_approved", "nurse_register", "required_basis", "site", "cover_notes"} for c in editions()))
print("ALL PASS" if not fails else f"{fails} FAILED"); sys.exit(bool(fails))
