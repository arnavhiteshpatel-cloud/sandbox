#!/usr/bin/env python3
"""Sample 3 — Acquisition screening model (formula-driven workbook).

Fictional target, real-world financing context. Every hardcoded input is blue and documented on the
Inputs sheet; every calculation is a live Excel formula. After writing, the workbook is recalculated
with LibreOffice (xlsx skill recalc.py) so cached values exist for any viewer.
"""
from __future__ import annotations

import glob
import json
import subprocess
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = Path(__file__).resolve().parent
OUT = HERE / "output" / "Acquisition_Screening_Model_SAMPLE.xlsx"

F = "Arial"
BLUE = Font(name=F, size=10, color="0000FF")
BLACK = Font(name=F, size=10, color="000000")
GREEN = Font(name=F, size=10, color="008000")
BOLD = Font(name=F, size=10, bold=True)
TITLE = Font(name=F, size=14, bold=True, color="1F3A5F")
SUB = Font(name=F, size=9, italic=True, color="666666")
HDR = Font(name=F, size=10, bold=True, color="FFFFFF")
HFILL = PatternFill("solid", fgColor="1F3A5F")
YFILL = PatternFill("solid", fgColor="FFFF00")
LFILL = PatternFill("solid", fgColor="F4F7FB")
thin = Side(style="thin", color="C2C2C2")
LINE = Border(top=thin)
USD = '$#,##0;($#,##0);"-"'
PCT = '0.0%;(0.0%);"-"'
MULT = '0.00"x"'
WRAP = Alignment(wrap_text=True, vertical="top")

# (key, label, value, fmt, note/source)  — value str starting "=" is a formula (black), else input (blue)
INPUTS = [
    ("company", "Target (fictional)", "Sunbelt Comfort Plumbing & Air", None, "Fictional company for demonstration. All operating figures are illustrative."),
    ("state", "State", "Arizona", None, "Arizona ranks #2 on the Sample 2 state scorecard (employment +36.9% 2017→22, Census CBP)."),
    ("rev", "Trailing-12-month revenue ($)", 2_400_000, USD, "Illustrative input."),
    ("margin", "SDE margin (% of revenue)", 0.20, PCT, "Illustrative. SDE = seller's discretionary earnings (pre-owner-compensation cash flow)."),
    ("sde", "SDE ($)", "=rev*margin", USD, "Calculated."),
    ("mult", "Purchase multiple (x SDE)", 3.0, MULT, "Illustrative. BizBuySell reported an average cash-flow multiple of 2.7x across all small businesses sold in Q2 2026 (Insight Report); trades with recurring maintenance revenue often price higher."),
    ("price", "Purchase price ($)", "=sde*mult", USD, "Calculated."),
    ("eq_pct", "Buyer equity (% of price)", 0.10, PCT, "Illustrative capital structure; confirm with lender."),
    ("sn_pct", "Seller note (% of price)", 0.10, PCT, "Illustrative; terms are negotiated."),
    ("sba_pct", "SBA 7(a) loan (% of price)", "=1-eq_pct-sn_pct", PCT, "Calculated as the remainder."),
    ("loan", "SBA loan amount ($)", "=price*sba_pct", USD, "Calculated."),
    ("prime", "Prime rate", 0.07, PCT, "7.00% used by NerdWallet (Sept 2026); Federal Reserve H.15 showed 6.75% in Jan 2026. Update to the current prime."),
    ("spread", "SBA spread over prime", 0.0275, PCT, "Assumption. SBA caps variable-rate 7(a) loans above $350,000 at base rate + 3.0% (Bankrate summary of SBA maximums)."),
    ("rate", "SBA interest rate", "=prime+spread", PCT, "Calculated."),
    ("term", "SBA term (years)", 10, "0", "Assumption: typical term for business-acquisition 7(a) loans without real estate; confirm with lender."),
    ("fees", "SBA guarantee + closing costs (% of loan)", 0.03, PCT, "Assumption. Not sourced: obtain a lender quote. Paid in cash at close in this model."),
    ("sn_rate", "Seller note interest rate", 0.06, PCT, "Illustrative."),
    ("sn_term", "Seller note term (years)", 5, "0", "Illustrative; some lenders require part of a seller note on standby."),
    ("salary", "Owner-replacement general manager cost ($/yr)", 110_000, USD, "Assumption. For context, Arizona NAICS 238220 payroll per employee was $67,984 in 2022 (Census CBP, Sample 2); a GM costs more."),
    ("sal_g", "GM cost growth (% p.a.)", 0.03, PCT, "Illustrative."),
    ("capex", "Maintenance capex (% of revenue)", 0.015, PCT, "Illustrative (vehicles, tools)."),
    ("growth", "Revenue growth (% p.a.)", 0.05, PCT, "Illustrative; compare with state employment growth in Sample 2."),
    ("exit_mult", "Exit multiple at year 5 (x SDE)", "=mult", MULT, "Defaults to the entry multiple (no multiple expansion assumed)."),
    ("wc", "Working-capital injection at close ($)", 75_000, USD, "Illustrative."),
    ("other_costs", "Other transaction costs ($)", 40_000, USD, "Illustrative (legal, QoE, diligence)."),
    ("dscr_min", "Lender DSCR threshold", 1.25, MULT, "Assumption: a commonly used minimum; lenders vary."),
]


def main() -> None:
    wb = Workbook()
    dash = wb.active
    dash.title = "Dashboard"
    inp = wb.create_sheet("Inputs")
    mdl = wb.create_sheet("Model")
    sen = wb.create_sheet("Sensitivity")
    notes = wb.create_sheet("Notes & Sources")

    # ---------------- Inputs
    inp["A1"] = "Inputs and assumptions"; inp["A1"].font = TITLE
    inp["A2"] = "Blue = hardcoded input (edit these) · black = formula · yellow = key assumption to confirm. All figures in USD."
    inp["A2"].font = SUB
    for c, h in zip("ABCD", ["Item", "Value", "Name", "Source / note"]):
        inp[f"{c}4"] = h; inp[f"{c}4"].font = HDR; inp[f"{c}4"].fill = HFILL
    ref = {}
    for i, (k, label, v, fmt, note) in enumerate(INPUTS, start=5):
        ref[k] = f"Inputs!$B${i}"
    for i, (k, label, v, fmt, note) in enumerate(INPUTS, start=5):
        inp[f"A{i}"] = label; inp[f"A{i}"].font = BLACK
        cell = inp[f"B{i}"]
        if isinstance(v, str) and v.startswith("="):
            f = v
            for kk in sorted(ref, key=len, reverse=True):
                f = f.replace(kk, ref[kk].replace("Inputs!", "")) if kk in f else f
            cell.value = f; cell.font = BLACK
        else:
            cell.value = v; cell.font = BLUE
        if fmt:
            cell.number_format = fmt
        if k in ("mult", "spread", "fees", "salary", "margin", "growth"):
            cell.fill = YFILL
        inp[f"C{i}"] = k; inp[f"C{i}"].font = SUB
        inp[f"D{i}"] = note; inp[f"D{i}"].font = Font(name=F, size=9, color="444444"); inp[f"D{i}"].alignment = WRAP
    inp.column_dimensions["A"].width = 44; inp.column_dimensions["B"].width = 18; inp.column_dimensions["C"].width = 11; inp.column_dimensions["D"].width = 95
    inp.freeze_panes = "A5"
    R = {k: ref[k] for k in ref}

    # ---------------- Model (years 0..5 in columns C..H)
    mdl["A1"] = "Five-year projection and returns"; mdl["A1"].font = TITLE
    mdl["A2"] = "Annual amortisation approximates monthly payments. Cash flows are pre-tax to the buyer."; mdl["A2"].font = SUB
    cols = ["C", "D", "E", "F", "G", "H"]
    mdl["A4"] = "($)"; mdl["A4"].font = HDR; mdl["A4"].fill = HFILL; mdl["B4"].fill = HFILL
    for j, c in enumerate(cols):
        mdl[f"{c}4"] = f"Year {j}"; mdl[f"{c}4"].font = HDR; mdl[f"{c}4"].fill = HFILL; mdl[f"{c}4"].alignment = Alignment(horizontal="right")
    rows = {}
    labels = [("rev", "Revenue"), ("sde", "SDE"), ("gm", "Less: GM cost"), ("capex", "Less: maintenance capex"),
              ("cfads", "Cash flow available for debt service"), ("sba_pay", "SBA loan payment"), ("sn_pay", "Seller note payment"),
              ("ds", "Total debt service"), ("dscr", "DSCR (x)"), ("cash", "Cash flow to buyer after debt service"),
              ("cum", "Cumulative cash to buyer"), ("sba_bal", "SBA balance (end of year)"), ("sn_bal", "Seller note balance (end of year)"),
              ("ev", "Exit value (SDE × exit multiple)"), ("eq_exit", "Equity value at exit (after repaying debt)"),
              ("eq_cf", "Equity cash flows (for IRR)")]
    for i, (k, lab) in enumerate(labels, start=5):
        rows[k] = i
        mdl[f"A{i}"] = lab; mdl[f"A{i}"].font = BOLD if k in ("cfads", "dscr", "cash", "eq_cf") else BLACK
    r = rows
    for j, c in enumerate(cols):
        y = j
        prev = cols[j - 1] if j else None
        if y == 0:
            mdl[f"{c}{r['sba_bal']}"] = f"={R['loan']}"
            mdl[f"{c}{r['sn_bal']}"] = f"={R['price']}*{R['sn_pct']}"
            mdl[f"{c}{r['eq_cf']}"] = f"=-({R['price']}*{R['eq_pct']}+{R['loan']}*{R['fees']}+{R['wc']}+{R['other_costs']})"
            mdl[f"{c}{r['cum']}"] = f"={c}{r['eq_cf']}"
            for k in ("sba_bal", "sn_bal", "eq_cf", "cum"):
                mdl[f"{c}{r[k]}"].font = GREEN if k in ("sba_bal", "sn_bal") else BLACK
            continue
        mdl[f"{c}{r['rev']}"] = f"={R['rev']}*(1+{R['growth']})^{y}"
        mdl[f"{c}{r['sde']}"] = f"={c}{r['rev']}*{R['margin']}"
        mdl[f"{c}{r['gm']}"] = f"=-{R['salary']}*(1+{R['sal_g']})^({y}-1)"
        mdl[f"{c}{r['capex']}"] = f"=-{c}{r['rev']}*{R['capex']}"
        mdl[f"{c}{r['cfads']}"] = f"={c}{r['sde']}+{c}{r['gm']}+{c}{r['capex']}"
        mdl[f"{c}{r['sba_pay']}"] = f"=PMT({R['rate']},{R['term']},-{R['loan']})"
        mdl[f"{c}{r['sn_pay']}"] = f"=IF({y}<={R['sn_term']},PMT({R['sn_rate']},{R['sn_term']},-{R['price']}*{R['sn_pct']}),0)"
        mdl[f"{c}{r['ds']}"] = f"={c}{r['sba_pay']}+{c}{r['sn_pay']}"
        mdl[f"{c}{r['dscr']}"] = f"=IF({c}{r['ds']}=0,0,{c}{r['cfads']}/{c}{r['ds']})"
        mdl[f"{c}{r['cash']}"] = f"={c}{r['cfads']}-{c}{r['ds']}"
        mdl[f"{c}{r['cum']}"] = f"={prev}{r['cum']}+{c}{r['cash']}"
        mdl[f"{c}{r['sba_bal']}"] = f"=MAX(0,{prev}{r['sba_bal']}*(1+{R['rate']})-{c}{r['sba_pay']})"
        mdl[f"{c}{r['sn_bal']}"] = f"=MAX(0,{prev}{r['sn_bal']}*(1+{R['sn_rate']})-{c}{r['sn_pay']})"
        if y == 5:
            mdl[f"{c}{r['ev']}"] = f"={c}{r['sde']}*{R['exit_mult']}"
            mdl[f"{c}{r['eq_exit']}"] = f"={c}{r['ev']}-{c}{r['sba_bal']}-{c}{r['sn_bal']}"
            mdl[f"{c}{r['eq_cf']}"] = f"={c}{r['cash']}+{c}{r['eq_exit']}"
        else:
            mdl[f"{c}{r['eq_cf']}"] = f"={c}{r['cash']}"
    for k, i in rows.items():
        for c in cols:
            cell = mdl[f"{c}{i}"]
            if cell.value is None:
                continue
            cell.number_format = MULT if k == "dscr" else USD
            if cell.font != GREEN:
                cell.font = BOLD if k in ("cfads", "cash", "eq_cf") else BLACK
        if k in ("cfads", "cash", "eq_cf"):
            for c in ["A"] + cols:
                mdl[f"{c}{i}"].border = LINE
    out_r = rows["eq_cf"] + 2
    results = [("irr", "Equity IRR (5-year)", f"=IRR(C{rows['eq_cf']}:H{rows['eq_cf']})", PCT),
               ("moic", "Equity multiple (MOIC)", f"=SUM(D{rows['eq_cf']}:H{rows['eq_cf']})/-C{rows['eq_cf']}", MULT),
               ("dscr1", "Year-1 DSCR", f"=D{rows['dscr']}", MULT),
               ("cash1", "Year-1 cash to buyer after debt service", f"=D{rows['cash']}", USD),
               ("equity_in", "Total cash invested at close", f"=-C{rows['eq_cf']}", USD),
               ("coc1", "Year-1 cash-on-cash return", f"=D{rows['cash']}/-C{rows['eq_cf']}", PCT),
               ("payback", "Years until cumulative cash ≥ 0 (within 5)", f'=IF(D{rows["cum"]}>=0,1,IF(E{rows["cum"]}>=0,2,IF(F{rows["cum"]}>=0,3,IF(G{rows["cum"]}>=0,4,IF(H{rows["cum"]}>=0,5,">5")))))', "0")]
    mdl[f"A{out_r}"] = "Returns summary"; mdl[f"A{out_r}"].font = BOLD
    resref = {}
    for i, (k, lab, f, fmt) in enumerate(results, start=out_r + 1):
        mdl[f"A{i}"] = lab; mdl[f"A{i}"].font = BLACK
        mdl[f"C{i}"] = f; mdl[f"C{i}"].number_format = fmt; mdl[f"C{i}"].font = BOLD
        resref[k] = f"Model!$C${i}"
    mdl.column_dimensions["A"].width = 46; mdl.column_dimensions["B"].width = 2
    for c in cols:
        mdl.column_dimensions[c].width = 14
    mdl.freeze_panes = "C5"

    # ---------------- Sensitivity
    sen["A1"] = "Sensitivity: year-1 debt service coverage and cash"; sen["A1"].font = TITLE
    sen["A2"] = "Each cell recomputes price, SBA loan, seller note and debt service from the Inputs sheet. Red = below the lender DSCR threshold; green = ≥ threshold + 0.25x."
    sen["A2"].font = SUB
    mults = [2.5, 2.75, 3.0, 3.25, 3.5, 3.75, 4.0]
    margins = [0.16, 0.18, 0.20, 0.22, 0.24]
    sen["A4"] = "Year-1 DSCR (x): purchase multiple ↓ × SDE margin →"; sen["A4"].font = BOLD
    sen["A5"] = "Multiple \\ Margin"; sen["A5"].font = HDR; sen["A5"].fill = HFILL
    for j, m in enumerate(margins):
        c = get_column_letter(2 + j)
        sen[f"{c}5"] = m; sen[f"{c}5"].number_format = "0%"; sen[f"{c}5"].font = Font(name=F, size=10, bold=True, color="0000FF")
    for i, mu in enumerate(mults):
        rr = 6 + i
        sen[f"A{rr}"] = mu; sen[f"A{rr}"].number_format = MULT; sen[f"A{rr}"].font = Font(name=F, size=10, bold=True, color="0000FF")
        for j, _ in enumerate(margins):
            c = get_column_letter(2 + j)
            sde = f"({R['rev']}*(1+{R['growth']})*{c}$5)"
            sde0 = f"({R['rev']}*{c}$5)"
            price = f"($A{rr}*{sde0})"
            cf = f"({sde}-{R['salary']}-{R['rev']}*(1+{R['growth']})*{R['capex']})"
            ds = f"(PMT({R['rate']},{R['term']},-{price}*{R['sba_pct']})+PMT({R['sn_rate']},{R['sn_term']},-{price}*{R['sn_pct']}))"
            sen[f"{c}{rr}"] = f"={cf}/{ds}"
            sen[f"{c}{rr}"].number_format = MULT; sen[f"{c}{rr}"].font = BLACK
    sen.conditional_formatting.add("B6:F12", CellIsRule(operator="lessThan", formula=[R["dscr_min"]], fill=PatternFill("solid", fgColor="F8D7DA")))
    sen.conditional_formatting.add("B6:F12", CellIsRule(operator="greaterThanOrEqual", formula=[f"{R['dscr_min']}+0.25"], fill=PatternFill("solid", fgColor="D1E7DD")))

    rates = [0.085, 0.09, 0.095, 0.10, 0.105, 0.11]
    sen["A15"] = "Year-1 cash to buyer after debt service ($): purchase multiple ↓ × SBA interest rate →"; sen["A15"].font = BOLD
    sen["A16"] = "Multiple \\ Rate"; sen["A16"].font = HDR; sen["A16"].fill = HFILL
    for j, rt in enumerate(rates):
        c = get_column_letter(2 + j)
        sen[f"{c}16"] = rt; sen[f"{c}16"].number_format = "0.0%"; sen[f"{c}16"].font = Font(name=F, size=10, bold=True, color="0000FF")
    for i, mu in enumerate(mults):
        rr = 17 + i
        sen[f"A{rr}"] = mu; sen[f"A{rr}"].number_format = MULT; sen[f"A{rr}"].font = Font(name=F, size=10, bold=True, color="0000FF")
        for j, _ in enumerate(rates):
            c = get_column_letter(2 + j)
            price = f"($A{rr}*{R['sde']})"
            cf = f"({R['rev']}*(1+{R['growth']})*{R['margin']}-{R['salary']}-{R['rev']}*(1+{R['growth']})*{R['capex']})"
            ds = f"(PMT({c}$16,{R['term']},-{price}*{R['sba_pct']})+PMT({R['sn_rate']},{R['sn_term']},-{price}*{R['sn_pct']}))"
            sen[f"{c}{rr}"] = f"={cf}-{ds}"
            sen[f"{c}{rr}"].number_format = USD; sen[f"{c}{rr}"].font = BLACK
    sen.conditional_formatting.add("B17:G23", CellIsRule(operator="lessThan", formula=["0"], fill=PatternFill("solid", fgColor="F8D7DA")))
    sen.column_dimensions["A"].width = 22
    for j in range(2, 9):
        sen.column_dimensions[get_column_letter(j)].width = 13

    # ---------------- Dashboard
    dash["A1"] = "Acquisition screening: Sunbelt Comfort Plumbing & Air (fictional)"; dash["A1"].font = TITLE
    dash["A2"] = "SAMPLE: illustrative inputs for a fictional company; financing context from public sources (see Notes & Sources). Not investment, lending or valuation advice."
    dash["A2"].font = SUB
    kpis = [("Purchase price", f"={R['price']}", USD), ("SDE (trailing)", f"={R['sde']}", USD), ("Purchase multiple", f"={R['mult']}", MULT),
            ("SBA loan", f"={R['loan']}", USD), ("Total cash invested at close", f"={resref['equity_in']}", USD),
            ("Year-1 DSCR", f"={resref['dscr1']}", MULT), ("Year-1 cash after debt service", f"={resref['cash1']}", USD),
            ("Year-1 cash-on-cash", f"={resref['coc1']}", PCT), ("5-year equity IRR", f"={resref['irr']}", PCT),
            ("Equity multiple (MOIC)", f"={resref['moic']}", MULT)]
    dash["A4"] = "Metric"; dash["B4"] = "Value"
    for c in "AB":
        dash[f"{c}4"].font = HDR; dash[f"{c}4"].fill = HFILL
    for i, (lab, f, fmt) in enumerate(kpis, start=5):
        dash[f"A{i}"] = lab; dash[f"A{i}"].font = BLACK
        dash[f"B{i}"] = f; dash[f"B{i}"].number_format = fmt; dash[f"B{i}"].font = GREEN
    v = 5 + len(kpis) + 1
    dash[f"A{v}"] = "Screening verdict"; dash[f"A{v}"].font = BOLD
    dash[f"B{v}"] = (f'=IF({resref["dscr1"]}>={R["dscr_min"]}+0.25,"Comfortable coverage at these inputs",'
                     f'IF({resref["dscr1"]}>={R["dscr_min"]},"Meets the threshold with a thin cushion: test downside cases",'
                     f'"Below the lender threshold: renegotiate price or structure"))')
    dash[f"B{v}"].font = BOLD
    dash[f"A{v + 2}"] = "How to use: change blue cells on Inputs (yellow = most decision-relevant). The Model and Sensitivity sheets update automatically."
    dash[f"A{v + 2}"].font = SUB
    dash.column_dimensions["A"].width = 40; dash.column_dimensions["B"].width = 58

    # ---------------- Notes & Sources
    notes["A1"] = "Notes and sources"; notes["A1"].font = TITLE
    src = [
        ("Small-business sale multiples", "BizBuySell Insight Report, Q2 2026 (average cash-flow multiple 2.7; median cash flow $155,921), as reported via BizBuySell/press coverage", "https://www.bizbuysell.com/insight-report/"),
        ("SBA 7(a) maximum rates", "Bankrate: maximum variable 7(a) rate for loans above $350,000 = base rate + 3.0%", "https://www.bankrate.com/loans/small-business/sba-loan-rates/"),
        ("SBA alternative base rates", "Federal Register, Feb 10, 2026 (2026-02660): alternative base rates; max rate may not exceed Prime + allowed spread", "https://www.govinfo.gov/content/pkg/FR-2026-02-10/html/2026-02660.htm"),
        ("Prime rate", "NerdWallet SBA loan rates (uses 7.00% prime, Sept 2026); Federal Reserve H.15 reported 6.75% (Jan 2026)", "https://nerdwallet.com/business/loans/learn/sba-loan-rates"),
        ("Arizona industry wages", "U.S. Census Bureau, County Business Patterns 2022, NAICS 238220, Arizona payroll per employee (see Sample 2)", "https://www2.census.gov/programs-surveys/cbp/datasets/2022/cbp22st.zip"),
        ("Not sourced (assumptions)", "SBA guarantee + closing costs (3%), 10-year term, 1.25x DSCR threshold, all operating figures. Confirm with a lender/advisor.", ""),
    ]
    for c, h in zip("ABC", ["Topic", "What was used", "URL"]):
        notes[f"{c}3"] = h; notes[f"{c}3"].font = HDR; notes[f"{c}3"].fill = HFILL
    for i, (a, b, u) in enumerate(src, start=4):
        notes[f"A{i}"] = a; notes[f"B{i}"] = b; notes[f"C{i}"] = u
        for c in "ABC":
            notes[f"{c}{i}"].font = BLACK; notes[f"{c}{i}"].alignment = WRAP
    notes.column_dimensions["A"].width = 28; notes.column_dimensions["B"].width = 90; notes.column_dimensions["C"].width = 60

    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for cell in row:
                if cell.font and cell.font.name != F:
                    cell.font = Font(name=F, size=cell.font.size or 10, bold=cell.font.bold, color=cell.font.color)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    wb.save(OUT)
    recalc = glob.glob("/root/.claude/skills/synced/*/xlsx/scripts/recalc.py")[0]
    res = subprocess.run([sys.executable, recalc, str(OUT), "60"], capture_output=True, text=True)
    print(res.stdout.strip()[:800])
    (HERE / "output" / "refs.json").write_text(json.dumps({"rows": rows, "results": resref}, indent=1))


if __name__ == "__main__":
    main()
