"""Checks document-control.xlsx: the Register's self-filling columns, and that the formulas which reach into the
Changes and Copies sheets still point at the right columns. Run: python tests/excel_check.py
A column moved in one sheet would otherwise go unnoticed and make the counts wrong without any error showing."""
import pathlib, re, sys, tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "build"))
import openpyxl
from common import DIST, load, use
import make_excel

REGISTER = ["Form", "Document number", "Title", "Group", "In use?", "Issue", "Date of issue", "Last reviewed on", "Review after (months)", "Review by", "Approved by", "Status", "Issue written in Changes?", "Old copies still out", "Responsible", "Where it is kept", "How long records are kept", "Project version", "Nurse review", "Notes"]
FILLS_ITSELF = (2, 10, 12, 13, 14)                      # locked, white: the home must not type over these
OURS = (1, 3, 4, 18, 19)                                # the project's own data: locked on a form's line, open on the home's own lines
READS = ("$E$", "$L$", "$M$", "$N$")                    # the Register columns the summary is allowed to count
CHANGES, COPIES = {2: "Document number", 6: "New issue"}, {1: "Document number", 2: "Issue", 6: "Taken back or destroyed on"}
bad = []


def check(code):
    use(code); forms = [f for f in load() if f["status"] != "withdrawn"]
    with tempfile.TemporaryDirectory() as d:
        p = pathlib.Path(d) / "dc.xlsx"; make_excel.make(forms, p)
        wb = openpyxl.load_workbook(p)
    say = lambda t: bad.append(f"[{code}] {t}")
    w = wb["Register"]
    if [c.value for c in w[5]] != REGISTER: say("the Register's columns have changed, so the formulas below may point at the wrong ones")
    # the columns that fill themselves in must be locked, and every column the home fills in must be open
    for i in range(1, len(REGISTER) + 1):
        for row, shut_here in ((6, i in FILLS_ITSELF + OURS), (w.max_row, i in FILLS_ITSELF)):
            shut = w.cell(row, i).protection.locked
            if shut != shut_here: say(f"column {i} ({REGISTER[i - 1]}) is {'locked' if shut else 'open'} on {'a form' if row == 6 else 'an empty'} line, which is the wrong way round")
    if not w.protection.sheet: say("the Register is not protected, so a formula can be typed over by accident")
    if w.protection.autoFilter or w.protection.sort: say("protection also blocks the filter or the sort, which the home needs")
    # the cross-sheet formulas must name the columns they mean, in the sheet they mean
    text = " ".join(str(w.cell(6, i).value) for i in FILLS_ITSELF)
    for sheet, want in (("Changes", CHANGES), ("Copies", COPIES)):
        head = {i: c.value for i, c in enumerate(wb[sheet][5], 1)}
        rows = sum(1 for r in range(6, wb[sheet].max_row + 1) if wb[sheet].cell(r, 1).border.top.style)
        for i, name in want.items():
            if head.get(i) != name: say(f"{sheet} column {i} is '{head.get(i)}', but the Register's formulas read '{name}' there")
        for a in re.findall(rf"{sheet}!\$([A-Z])\$6:\$[A-Z]\$(\d+)", text):
            if a[0] not in {chr(64 + i) for i in want}: say(f"a formula reads {sheet} column {a[0]}, which is not one of the checked columns")
            if int(a[1]) != 5 + rows: say(f"a formula stops at {sheet} row {a[1]}, but that sheet has {rows} lines (to row {5 + rows})")
    # the summary must count the Register's own status column
    s = wb["Start here"]
    letter = chr(64 + REGISTER.index("Status") + 1)
    for r in range(6, 14):
        f = str(s.cell(r, 5).value)
        if "Register!" in f and not any(x in f for x in READS): say(f"the summary line '{s.cell(r, 4).value}' reads a Register column that has moved")
    if letter != "L": say("Status is no longer column L, so the summary counts the wrong column")
    return len(forms)


def shipped(code):
    """The workbook actually sitting in dist/ must match the builder. A half-finished or older build would otherwise
    go out looking fine: the columns and the protection are what tell them apart at a glance."""
    p = DIST / code / "document-control.xlsx"
    if not p.exists(): return
    w = openpyxl.load_workbook(p)["Register"]
    if [c.value for c in w[5]] != REGISTER: bad.append(f"[{code}] dist/{code}/document-control.xlsx is from an older build: rerun build/build.py")
    elif not w.protection.sheet: bad.append(f"[{code}] dist/{code}/document-control.xlsx is not protected: rerun build/build.py")


for code in ("EU", "IE"):
    n = check(code); shipped(code)
print(*bad, sep="\n") if bad else print(f"document-control.xlsx: {n} forms, columns, locks and cross-sheet formulas all check out.")
sys.exit(1 if bad else 0)
