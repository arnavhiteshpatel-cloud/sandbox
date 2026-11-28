#!/usr/bin/env python3
"""Build PROFITABILITY_TRACKER.xlsx — the single operating ledger for the 14-day validation and beyond.

Sheets: Dashboard (live economic profit), Pipeline (evidence levels 0–5), Revenue, Expenses, Time Log,
Monthly (economic profit by month), Lists. All summary cells are formulas; the file is recalculated with
LibreOffice so values show in any viewer. Rebuilding overwrites entered data — only rebuild an empty tracker.

Economic profit (owner's formula) = revenue − platform fees − processing fees − other expenses
                                     − $200 Claude − $15 × personal hours.
"""
from __future__ import annotations

import glob
import subprocess
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "PROFITABILITY_TRACKER.xlsx"
F = "Arial"
H = Font(name=F, bold=True, color="FFFFFF"); HF = PatternFill("solid", fgColor="1F3A5F")
B = Font(name=F, bold=True); N = Font(name=F); BLUE = Font(name=F, color="0000FF"); T = Font(name=F, size=14, bold=True, color="1F3A5F")
S = Font(name=F, size=9, italic=True, color="666666"); Y = PatternFill("solid", fgColor="FFF9DB")
USD = '$#,##0.00;($#,##0.00);"-"'; USD0 = '$#,##0;($#,##0);"-"'; HRS = '0.0'; PCT = '0.0%;(0.0%);"-"'

CHANNELS = ["PPH Offer", "PPH proposal", "Upwork proposal", "Upwork Project Catalog", "Fiverr gig", "Agency outreach",
            "Advisor/broker outreach", "Referral", "Direct inbound", "Other"]
STAGES = ["Identified", "Drafted", "Approved", "Sent/Submitted", "Replied (L1)", "Qualified (L2)", "Paid order/funded (L3)",
          "Delivered", "Paid (L4)", "Repeat/recurring (L5)", "Lost", "Withdrawn"]
ACTIVITIES = ["Prospecting/review", "Approving outreach", "Proposal/application", "Client communication", "Scoping",
              "Deliverable review/QA", "Delivery", "Revisions", "Admin/payments", "Setup (one-off)"]


def hdr(ws, row, cols, widths=None):
    for j, c in enumerate(cols, 1):
        cell = ws.cell(row, j, c); cell.font = H; cell.fill = HF; cell.alignment = Alignment(wrap_text=True, vertical="top")
    if widths:
        for j, w in enumerate(widths, 1):
            ws.column_dimensions[ws.cell(row, j).column_letter].width = w


def main() -> None:
    wb = Workbook()
    dash = wb.active; dash.title = "Dashboard"
    pipe = wb.create_sheet("Pipeline"); rev = wb.create_sheet("Revenue"); exp = wb.create_sheet("Expenses")
    tl = wb.create_sheet("Time Log"); mon = wb.create_sheet("Monthly"); lists = wb.create_sheet("Lists")

    for i, v in enumerate(CHANNELS, 1): lists.cell(i, 1, v)
    for i, v in enumerate(STAGES, 1): lists.cell(i, 2, v)
    for i, v in enumerate(ACTIVITIES, 1): lists.cell(i, 3, v)
    lists.sheet_state = "hidden"

    hdr(pipe, 1, ["Date", "Channel", "Prospect / opportunity", "Link", "Offer", "Quoted value ($)", "Stage", "Evidence level (0–5)",
                  "Next action", "Next action date", "Notes"], [11, 22, 36, 30, 24, 13, 22, 11, 32, 13, 40])
    dv = DataValidation(type="list", formula1="=Lists!$A$1:$A$10"); pipe.add_data_validation(dv); dv.add("B2:B1000")
    dv2 = DataValidation(type="list", formula1="=Lists!$B$1:$B$12"); pipe.add_data_validation(dv2); dv2.add("G2:G1000")
    dv3 = DataValidation(type="whole", operator="between", formula1="0", formula2="5"); pipe.add_data_validation(dv3); dv3.add("H2:H1000")
    pipe.cell(2, 1, "2026-11-28"); pipe.cell(2, 2, "PPH Offer"); pipe.cell(2, 3, "EXAMPLE ROW — delete me"); pipe.cell(2, 5, "Competitor Pack")
    pipe.cell(2, 6, 149); pipe.cell(2, 7, "Identified"); pipe.cell(2, 8, 0); pipe.cell(2, 9, "Publish offer")
    for c in range(1, 12): pipe.cell(2, c).font = S
    pipe.freeze_panes = "A2"

    hdr(rev, 1, ["Date received", "Client", "Channel", "Offer", "Gross ($)", "Platform fee ($)", "Processing fee ($)", "Net ($)",
                 "Recurring? (Y/N)", "Month", "Ref"], [12, 24, 20, 24, 11, 12, 13, 11, 10, 9, 18])
    for r in range(2, 501):
        rev.cell(r, 8, f'=IF(E{r}="","",E{r}-F{r}-G{r})').number_format = USD
        rev.cell(r, 10, f'=IF(A{r}="","",TEXT(A{r},"yyyy-mm"))')
        for c in (5, 6, 7): rev.cell(r, c).number_format = USD
    rev.freeze_panes = "A2"

    hdr(exp, 1, ["Date", "Item", "Category", "Amount ($)", "Month", "Notes"], [12, 34, 20, 12, 9, 40])
    dv4 = DataValidation(type="list", formula1='"Connects/credits,API usage,Software,Platform fees (other),Other"'); exp.add_data_validation(dv4); dv4.add("C2:C500")
    for r in range(2, 501):
        exp.cell(r, 4).number_format = USD
        exp.cell(r, 5, f'=IF(A{r}="","",TEXT(A{r},"yyyy-mm"))')
    exp.cell(2, 6, "The $200 Claude subscription is NOT entered here; the dashboard deducts it per month automatically.").font = S
    exp.freeze_panes = "A2"

    hdr(tl, 1, ["Date", "Minutes", "Activity", "Client / opportunity", "Month", "Notes"], [12, 9, 24, 34, 9, 40])
    dv5 = DataValidation(type="list", formula1="=Lists!$C$1:$C$10"); tl.add_data_validation(dv5); dv5.add("C2:C1000")
    for r in range(2, 1001):
        tl.cell(r, 5, f'=IF(A{r}="","",TEXT(A{r},"yyyy-mm"))')
    tl.freeze_panes = "A2"

    # Monthly economic profit
    hdr(mon, 1, ["Month (yyyy-mm)", "Revenue (gross)", "Platform + processing fees", "Other expenses", "Claude subscription",
                 "Personal hours", "Time cost @ $15/h", "Net before Claude", "Economic profit", "Effective $/hour (after Claude)", "Status"],
        [14, 14, 16, 14, 14, 12, 14, 15, 15, 16, 26])
    months = ["2026-11", "2026-12", "2027-01", "2027-02", "2027-03", "2027-04", "2027-05", "2027-06"]
    for i, m in enumerate(months, 2):
        mon.cell(i, 1, m).font = BLUE
        mon.cell(i, 2, f'=SUMIFS(Revenue!$E:$E,Revenue!$J:$J,A{i})').number_format = USD0
        mon.cell(i, 3, f'=SUMIFS(Revenue!$F:$F,Revenue!$J:$J,A{i})+SUMIFS(Revenue!$G:$G,Revenue!$J:$J,A{i})').number_format = USD0
        mon.cell(i, 4, f'=SUMIFS(Expenses!$D:$D,Expenses!$E:$E,A{i})').number_format = USD0
        mon.cell(i, 5, 200).font = BLUE; mon.cell(i, 5).number_format = USD0
        mon.cell(i, 6, f'=SUMIFS(\'Time Log\'!$B:$B,\'Time Log\'!$E:$E,A{i})/60').number_format = HRS
        mon.cell(i, 7, f'=F{i}*Dashboard!$B$4').number_format = USD0
        mon.cell(i, 8, f'=B{i}-C{i}-D{i}').number_format = USD0
        mon.cell(i, 9, f'=H{i}-E{i}-G{i}').number_format = USD0
        mon.cell(i, 10, f'=IF(F{i}=0,"n/a",(H{i}-E{i})/F{i})').number_format = USD
        mon.cell(i, 11, f'=IF(AND(B{i}=0,F{i}=0),"no activity",IF(I{i}>0,"SUCCESS: economic profit > 0","not yet"))')
    mon.conditional_formatting.add("I2:I9", CellIsRule(operator="greaterThan", formula=["0"], fill=PatternFill("solid", fgColor="D1E7DD")))
    mon.conditional_formatting.add("I2:I9", CellIsRule(operator="lessThan", formula=["0"], fill=PatternFill("solid", fgColor="F8D7DA")))

    # Dashboard
    dash.column_dimensions["A"].width = 50; dash.column_dimensions["B"].width = 20; dash.column_dimensions["C"].width = 60
    dash["A1"] = "Project Cashflow — profitability dashboard"; dash["A1"].font = T
    dash["A2"] = "Success = revenue − fees − expenses − $200 − $15 × personal hours > 0. Only money received (Revenue sheet) counts."; dash["A2"].font = S
    dash["A4"] = "Value of personal time ($/hour)"; dash["B4"] = 15; dash["B4"].font = BLUE; dash["B4"].fill = Y
    dash["A5"] = "Claude subscription ($/month)"; dash["B5"] = 200; dash["B5"].font = BLUE
    rows = [
        ("Revenue received to date ($)", "=SUM(Revenue!E2:E500)", USD0),
        ("Fees to date ($)", "=SUM(Revenue!F2:G500)", USD0),
        ("Other expenses to date ($)", "=SUM(Expenses!D2:D500)", USD0),
        ("Personal hours to date", "=SUM('Time Log'!B2:B1000)/60", HRS),
        ("Months with activity", '=MAX(1,COUNTIF(Monthly!K2:K9,"<>no activity"))', "0"),
        ("Economic profit to date ($)", "=B7-B8-B9-B5*B11-B4*B10", USD0),
        ("Effective $/hour after Claude", '=IF(B10=0,"n/a",(B7-B8-B9-B5*B11)/B10)', USD),
        ("Opportunities identified", '=COUNTA(Pipeline!C2:C1000)-COUNTIF(Pipeline!C2:C1000,"EXAMPLE*")', "0"),
        ("Outreach/applications sent", '=COUNTIFS(Pipeline!H2:H1000,">=0",Pipeline!G2:G1000,"<>Identified",Pipeline!G2:G1000,"<>Drafted",Pipeline!G2:G1000,"<>Approved")-COUNTIF(Pipeline!C2:C1000,"EXAMPLE*")*0', "0"),
        ("Genuine buyer responses (Level ≥ 1)", '=COUNTIF(Pipeline!H2:H1000,">=1")', "0"),
        ("Qualified discussions (Level ≥ 2)", '=COUNTIF(Pipeline!H2:H1000,">=2")', "0"),
        ("Paid orders / funded milestones (Level ≥ 3)", '=COUNTIF(Pipeline!H2:H1000,">=3")', "0"),
        ("Completed payments (Level ≥ 4)", '=COUNTIF(Pipeline!H2:H1000,">=4")', "0"),
        ("Repeat / recurring customers (Level 5)", '=COUNTIF(Pipeline!H2:H1000,5)', "0"),
        ("Recurring monthly revenue committed ($)", '=SUMIFS(Pipeline!F2:F1000,Pipeline!H2:H1000,5)', USD0),
        ("Highest evidence level reached", "=MAX(Pipeline!H3:H1000)", "0"),
        ("Response rate (responses ÷ sent)", '=IF(B15=0,"n/a",B16/B15)', PCT),
        ("Customer acquisition cost ($ per paying customer)", '=IF(B19=0,"n/a",(B9+B4*SUMIFS(\'Time Log\'!B2:B1000,\'Time Log\'!C2:C1000,"Prospecting/review")/60+B4*SUMIFS(\'Time Log\'!B2:B1000,\'Time Log\'!C2:C1000,"Proposal/application")/60+B4*SUMIFS(\'Time Log\'!B2:B1000,\'Time Log\'!C2:C1000,"Approving outreach")/60)/B19)', USD0),
    ]
    for i, (lab, f, fmt) in enumerate(rows, 7):
        dash.cell(i, 1, lab).font = N
        c = dash.cell(i, 2, f); c.number_format = fmt; c.font = B
    dash["A27"] = "Verdict"; dash["A27"].font = B
    dash["B27"] = '=IF(B12>0,"SUCCESS: economic profit is positive",IF(B19>0,"Paying customers exist; not yet covering $200 + time","No completed payments yet"))'
    dash["B27"].font = B
    dash["C12"] = "← the number that decides success"; dash["C12"].font = S
    dash["A29"] = "How to use: log every buyer interaction in Pipeline, every payment in Revenue (net of platform fee), costs in Expenses, and every working session in Time Log (minutes). The Monthly sheet computes economic profit per month."
    dash["A29"].font = S
    wb.save(OUT)
    recalc = glob.glob("/root/.claude/skills/synced/*/xlsx/scripts/recalc.py")[0]
    r = subprocess.run([sys.executable, recalc, str(OUT), "60"], capture_output=True, text=True)
    print(r.stdout.strip()[:400])


if __name__ == "__main__":
    main()
