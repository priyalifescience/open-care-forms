"""Makes document-control.xlsx for one edition: a workbook a care home uses to manage every form and its own documents.
All results are ordinary Excel formulas, with no macros, so it also opens in LibreOffice and Google Sheets."""
import datetime
from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Protection, Side
from openpyxl.utils import get_column_letter as col
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.worksheet.datavalidation import DataValidation
from common import CONTACT, ED, LEADS, PROJECT, STATUS

GREEN, DARK, PALE, INPUT = "86BC24", "111111", "F3F4F0", "FFFBE6"
line = Side(style="thin", color="D0D0D0"); BOX = Border(left=line, right=line, top=line, bottom=line)
WRAP = Alignment(wrap_text=True, vertical="top"); OWN = 60          # empty lines for the home's own documents


def fill(c): return PatternFill("solid", start_color=c, end_color=c)


OPEN, SHUT = Protection(locked=False), Protection(locked=True)


def guard(ws):
    """Stops the self-filling cells being typed over by accident. No password: Review, Unprotect sheet lifts it."""
    ws.protection.sheet = True
    for a in ("autoFilter", "sort", "formatCells", "formatColumns", "formatRows", "insertRows", "deleteRows", "selectLockedCells", "selectUnlockedCells"): setattr(ws.protection, a, False)


def title(ws, text, sub, width):
    ws.sheet_view.showGridLines = False
    ws["A1"] = text; ws["A1"].font = Font(name="Arial", size=18, bold=True, color=DARK); ws["A2"] = sub; ws["A2"].font = Font(name="Arial", size=10, color="555555")
    for i in range(1, width + 1): ws.cell(3, i).fill = fill(GREEN)
    ws.row_dimensions[1].height = 28; ws.row_dimensions[3].height = 4


def head(ws, row, names, widths):
    for i, (n, w) in enumerate(zip(names, widths), 1):
        c = ws.cell(row, i, n); c.font = Font(name="Arial", size=10, bold=True, color="FFFFFF"); c.fill = fill(DARK); c.alignment = Alignment(wrap_text=True, vertical="center"); c.border = BOX
        ws.column_dimensions[col(i)].width = w
    ws.row_dimensions[row].height = 44


def paper(ws, rows, landscape=True):
    ws.page_setup.orientation = "landscape" if landscape else "portrait"; ws.page_setup.paperSize = 9; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True; ws.print_title_rows = f"{rows}:{rows}"; ws.oddFooter.center.text = f"{PROJECT}, {ED['edition']}. Page &P of &N"


def pick(ws, ref, options):
    v = DataValidation(type="list", formula1='"' + ",".join(options) + '"', allow_blank=True); v.error = "Please choose from the list."; ws.add_data_validation(v); v.add(ref)


def dates(ws, ref):
    v = DataValidation(type="date", operator="greaterThan", formula1="36526", allow_blank=True); v.error = "Please type a date, for example 31/01/2027."; ws.add_data_validation(v); v.add(ref)


def log(wb, name, text, sub, names, widths, rows, lists=(), datecols=(), first=()):
    ws = wb.create_sheet(name); title(ws, text, sub, len(names)); head(ws, 5, names, widths); ws.freeze_panes = "A6"
    for r in range(6, 6 + rows):
        for i in range(1, len(names) + 1):
            c = ws.cell(r, i); c.border = BOX; c.alignment = WRAP; c.font = Font(name="Arial", size=10); c.fill = fill(INPUT); c.protection = OPEN
            if i in datecols: c.number_format = "dd/mm/yyyy"
    for i, o in lists: pick(ws, f"{col(i)}6:{col(i)}{5 + rows}", o)
    for i in datecols: dates(ws, f"{col(i)}6:{col(i)}{5 + rows}")
    for r, vals in enumerate(first, 6):
        for i, v in enumerate(vals, 1): ws.cell(r, i, v).font = Font(name="Arial", size=10, italic=True, color="777777")
    ws.auto_filter.ref = f"A5:{col(len(names))}{5 + rows}"; paper(ws, 5); guard(ws); return ws


def make(forms, path):
    wb = Workbook(); n = len(forms); last = 5 + n + OWN
    # 1. Start here: the settings, and a summary that fills itself in
    s = wb.active; s.title = "Start here"; title(s, "Document control", f"{PROJECT}, {ED['edition']}. For managing every form and document in your care home.", 6)
    for c, w in zip("ABCDEF", (34, 34, 4, 30, 14, 14)): s.column_dimensions[c].width = w
    s["A5"] = "1. Your settings (yellow boxes)"; s["D5"] = "Summary (fills itself in)"
    for c in ("A5", "D5"): s[c].font = Font(name="Arial", size=12, bold=True)
    for r, (l, v, name) in enumerate([("Name of the care home", "", "home"), ("Document numbers start with", "", "prefix"), ("Approved by (name or role)", "", "approver"), ("Review again after (months)", 12, "months"), ("Warn me this many days before", 30, "warn")], 6):
        s.cell(r, 1, l).font = Font(name="Arial", size=10); c = s.cell(r, 2, v or None); c.fill = fill(INPUT); c.border = BOX; c.font = Font(name="Arial", size=10, bold=True); c.alignment = Alignment(horizontal="left"); c.protection = OPEN
        wb.defined_names[name] = DefinedName(name, attr_text=f"'Start here'!$B${r}")
    v = DataValidation(type="whole", operator="between", formula1="1", formula2="60"); s.add_data_validation(v); v.add("B9")
    v = DataValidation(type="whole", operator="between", formula1="0", formula2="365"); s.add_data_validation(v); v.add("B10")
    st = f"Register!$L$6:$L${last}"
    for r, (l, f) in enumerate([("Documents in use", f'=COUNTIF(Register!$E$6:$E${last},"Yes")'), ("Current", f'=COUNTIF({st},"Current")'), ("Review due soon", f'=COUNTIF({st},"Due soon")'), ("Review overdue", f'=COUNTIF({st},"Overdue")'), ("In use, but no issue date", f'=COUNTIF({st},"Set issue date")'),
                                ("Withdrawn", f'=COUNTIF({st},"Withdrawn")'), ("Issue not written in Changes", f'=COUNTIF(Register!$M$6:$M${last},"Check")+COUNTIF(Register!$M$6:$M${last},"No change line")'),
                                ("Old paper copies still out", f'=SUM(Register!$N$6:$N${last})+COUNTIFS(Copies!$A$6:$A$205,"<>",Copies!$B$6:$B$205,"",Copies!$F$6:$F$205,"")')], 6):
        s.cell(r, 4, l).font = Font(name="Arial", size=10); c = s.cell(r, 5, f); c.font = Font(name="Arial", size=14, bold=True); c.border = BOX; c.alignment = Alignment(horizontal="center")
    for r, color in ((8, "FFE699"), (9, "F4B6B6"), (10, "FFE699"), (12, "FFE699"), (13, "F4B6B6")): s.conditional_formatting.add(f"E{r}", FormulaRule(formula=[f"E{r}>0"], fill=fill(color)))
    s["A15"] = "2. How to use this workbook"; s["A15"].font = Font(name="Arial", size=12, bold=True)
    steps = ["Fill in the yellow boxes above. Every document number changes at once.",
             "Open the Register sheet. Choose Yes in the \"In use?\" column for each form your home uses, and type its issue date.",
             "The review date and the status fill themselves in. Red is overdue, yellow is due soon, green is current.",
             "Add your own policies and forms on the empty yellow lines at the end of the Register.",
             "Each time you change a document, raise its issue number and write one line in the Changes sheet. The Register checks that the two agree.",
             "When you review a document, write the line in the Reviews sheet and put that date in \"Last reviewed on\". The next review date is then counted from the review, even when nothing had to change.",
             "When a document stops being used, choose Withdrawn in \"In use?\". It stays on the register, marked, so that nobody picks it up again.",
             "Write down who has a paper copy in the Copies sheet. The Register counts copies of an older issue that are still out.",
             "Use the Read and signed sheet when staff must read a new policy or form.",
             "Only the yellow cells can be typed in. To change the rest, use Review, Unprotect sheet. There is no password.",
             "Save the file where only the people who manage documents can change it, and keep a backup."]
    for r, x in enumerate(steps, 16): s.merge_cells(f"A{r}:F{r}"); s[f"A{r}"] = f"{r - 15}.  {x}"; s[f"A{r}"].font = Font(name="Arial", size=10); s[f"A{r}"].alignment = WRAP; s.row_dimensions[r].height = 18
    s.merge_cells("A29:F31"); s["A29"] = ("Do not write anything about residents in this workbook. " + ("Every form is a draft: no nurse has reviewed them yet, so they are not for use with residents. " if not any(f["status"] == "released" for f in forms) else "") + ED["not_approved"])
    s["A29"].font = Font(name="Arial", size=10, bold=True); s["A29"].alignment = WRAP; s["A29"].fill = fill(PALE)
    s["A33"] = f"By {LEADS}. Free to use and change (CC BY 4.0). Contact: {CONTACT}"; s["A33"].font = Font(name="Arial", size=9, color="555555"); paper(s, 5, False); guard(s)

    # 2. Register: one line for each form, then empty lines for the home's own documents
    w = wb.create_sheet("Register"); names = ["Form", "Document number", "Title", "Group", "In use?", "Issue", "Date of issue", "Last reviewed on", "Review after (months)", "Review by", "Approved by", "Status", "Issue written in Changes?", "Old copies still out", "Responsible", "Where it is kept", "How long records are kept", "Project version", "Nurse review", "Notes"]
    title(w, "Document register", "Yellow: you fill in. White: fills itself in. Leave \"Review after\" and \"Approved by\" empty to use your settings.", len(names)); head(w, 5, names, [7, 16, 44, 26, 11, 7, 13, 13, 10, 13, 20, 14, 13, 11, 22, 20, 28, 9, 11, 30]); w.freeze_panes = "D6"
    FORMULA, TYPE_IN = (2, 10, 12, 13, 14), (5, 6, 7, 8, 9, 11, 15, 16, 17, 20)
    for r in range(6, last + 1):
        f = forms[r - 6] if r - 6 < n else None
        vals = [f["id"], f'=IF(prefix="","",prefix&"-")&A{r}', f["title"], f["group"], "No", 1, None, None, None] if f else [None, f'=IF(A{r}="","",IF(prefix="","",prefix&"-")&A{r})'] + [None] * 7
        vals += [f'=IF(AND(G{r}="",H{r}=""),"",EDATE(MAX(G{r},H{r}),IF(I{r}="",months,I{r})))', None,
                 f'=IF(E{r}="Withdrawn","Withdrawn",IF(E{r}<>"Yes",IF(A{r}="","","Not in use"),IF(G{r}="","Set issue date",IF(J{r}<TODAY(),"Overdue",IF(J{r}<=TODAY()+warn,"Due soon","Current")))))',
                 f'=IF(OR(B{r}="",E{r}<>"Yes",F{r}="",F{r}<=1),"",IF(COUNTIF(Changes!$B$6:$B$205,B{r})=0,"No change line",IF(SUMPRODUCT(MAX((Changes!$B$6:$B$205=B{r})*Changes!$F$6:$F$205))=F{r},"Yes","Check")))',
                 f'=IF(OR(B{r}="",F{r}=""),"",COUNTIFS(Copies!$A$6:$A$205,B{r},Copies!$B$6:$B$205,"<"&F{r},Copies!$F$6:$F$205,""))']
        vals += [f["completed_by"], None, None if ED.get("local_rule_boxes") else f["keep"], f["version"], STATUS[f["status"]], None] if f else [None] * 6
        for i, v in enumerate(vals, 1):
            c = w.cell(r, i, v); c.border = BOX; c.alignment = WRAP; c.font = Font(name="Arial", size=10, bold=i == 2)
            if i in TYPE_IN or (not f and i not in FORMULA): c.fill = fill(INPUT); c.protection = OPEN
            if i in (7, 8, 10): c.number_format = "dd/mm/yyyy"
            if i == 14: c.alignment = Alignment(horizontal="center", vertical="top")
    pick(w, f"E6:E{last}", ["Yes", "No", "Withdrawn"]); dates(w, f"G6:G{last}"); dates(w, f"H6:H{last}"); w.auto_filter.ref = f"A5:{col(len(names))}{last}"; k = f"L6:L{last}"
    for t, color in (("Overdue", "F4B6B6"), ("Due soon", "FFE699"), ("Set issue date", "FFE699"), ("Current", "D5EBAF"), ("Withdrawn", "D9D9D9")): w.conditional_formatting.add(k, FormulaRule(formula=[f'$L6="{t}"'], fill=fill(color)))
    for t in ("Check", "No change line"): w.conditional_formatting.add(f"M6:M{last}", FormulaRule(formula=[f'$M6="{t}"'], fill=fill("FFE699")))
    w.conditional_formatting.add(f"N6:N{last}", FormulaRule(formula=[f"AND($N6<>\"\",$N6>0)"], fill=fill("F4B6B6")))
    paper(w, 5); guard(w)

    # 3 to 6. The logs
    kinds = ["New", "Changed", "Withdrawn"]
    log(wb, "Changes", "Changes", "One line each time a document is made, changed or withdrawn.", ["Date", "Document number", "Title", "Kind of change", "Old issue", "New issue", "What changed, and why", "Changed by", "Approved by", "Staff told on"], [12, 16, 36, 13, 9, 9, 48, 18, 18, 13], 200, [(4, kinds)], (1, 10),
        [[datetime.date(2027, 1, 15), "Example", "Individual care plan", "Changed", 1, 2, "Example line, please delete. Added a box for the keyworker.", "C. Example", "P. Example", datetime.date(2027, 1, 16)]])
    log(wb, "Copies", "Paper copies", "Where each paper copy is, so that an old copy is never used by mistake.", ["Document number", "Issue", "Where, or who has it", "How many", "Given out on", "Taken back or destroyed on", "By"], [16, 8, 36, 10, 14, 22, 18], 200, (), (5, 6))
    log(wb, "Read and signed", "Read and signed", "Who has read a new or changed document. They sign on paper or with their initials here.", ["Document number", "Issue", "Title", "Name", "Role", "Read on", "Initials", "Questions, or training needed"], [16, 8, 36, 24, 20, 13, 10, 36], 300, (), (6,))
    log(wb, "Reviews", "Reviews done", "One line for each review, also when nothing needs to change.", ["Date of review", "Document number", "Issue", "Reviewed by", "Result", "What to do, by whom, by when", "Next review"], [14, 16, 8, 22, 18, 50, 14], 200, [(5, ["Keep as it is", "Change it", "Withdraw it"])], (1, 7))
    p = wb.properties; p.title = f"Document control, {PROJECT}, {ED['edition']}"; p.creator = LEADS; p.created = p.modified = datetime.datetime.fromisoformat(max(f["date"] for f in forms))
    wb.calculation.fullCalcOnLoad = True; wb.save(path); return n
