#!/usr/bin/env python3
"""Build tracking/cashflow_tracker.xlsx: pipeline, income, expenses, time log,
a live dashboard, and an editable scenario model (conservative/base/optimistic).

All dashboard and scenario cells are real Excel formulas that also carry cached
values, so the numbers show correctly in Excel, Google Sheets, LibreOffice and
file previewers. Edit the yellow assumption cells; everything else recalculates.

Usage: python3 build_tracker.py  (writes ../tracking/cashflow_tracker.xlsx)
"""
from __future__ import annotations

from pathlib import Path

import xlsxwriter

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "archive_v1" / "tracking" / "cashflow_tracker.xlsx"  # v1 tracker (v2: PROFITABILITY_TRACKER.xlsx)

# ---- scenario assumptions (ESTIMATES — replace with observed numbers as they come in)
# per mechanism: apps/month, win rate, avg gross per win ($), platform fee, cost per application ($),
#                hours per application, fulfilment hours per win, other monthly cost ($)
MECHS = [
    ("Upwork — new profile (month 1)", {
        "conservative": (25, .02, 75, .10, 1.2, .25, 1.5, 0),
        "base":         (30, .04, 110, .10, 1.2, .25, 1.5, 0),
        "optimistic":   (35, .07, 150, .10, 1.2, .25, 1.5, 0)}),
    ("Upwork — with reviews + repeat clients (month 3)", {
        "conservative": (20, .05, 110, .10, 1.2, .25, 1.5, 0),
        "base":         (20, .09, 150, .10, 1.2, .25, 1.5, 0),
        "optimistic":   (20, .14, 200, .10, 1.2, .25, 1.5, 0)}),
    ("Expensify $250 issues (optional; Algora bounties shut down)", {
        "conservative": (1, .05, 250, 0, 0, 3.0, 3.0, 0),
        "base":         (2, .12, 250, 0, 0, 3.0, 3.0, 0),
        "optimistic":   (3, .20, 250, 0, 0, 3.0, 3.0, 0)}),
    ("PeoplePerHour (15 free proposals/mo)", {
        "conservative": (8, .02, 120, .20, 0, .25, 2.0, 0),
        "base":         (12, .04, 150, .20, 0, .25, 2.0, 0),
        "optimistic":   (15, .07, 200, .20, 0, .25, 2.0, 0)}),
    ("Agency white-label (per month once won)", {
        "conservative": (15, .00, 0, 0, 0, .2, 0, 0),
        "base":         (15, .067, 400, 0, 0, .2, 5.0, 0),
        "optimistic":   (15, .133, 500, 0, 0, .2, 5.0, 0)}),
]

PIPELINE_SEED = [  # queued in applications/ — Stage "Drafted", Level 0 until you submit
    ("PeoplePerHour", "P1 Svelte document editor (prefunded, 4 proposals)", "https://www.peopleperhour.com/freelance-jobs/technology-programming/programming-coding/contribution-advice-for-a-svelte-html-document-editor-proj-4530703", 100, 0, "Review repo, edit draft, submit"),
    ("Upwork", "U1 B2B AI SaaS market research", "https://www.upwork.com/freelance-jobs/apply/Market-research-competitor-analysis-sales-pitch-for-B2B-SaaS_~022124638240273005578/", 600, 2, "Verify open via connector"),
    ("Upwork", "U2 Shopify theme 404 + cleanup", "https://www.upwork.com/freelance-jobs/apply/Shopify-Developer-Needed-Fix-Theme-Issues-Clean-Theme-Files_~022124035741591820958/", 40, 2, "Verify open via connector"),
    ("Upwork", "U3 ShipStation shipping-cost audit", "https://www.upwork.com/freelance-jobs/apply/ShipStation-UPS-USPS-Shipping-Cost-Audit-Specialist_~022118517106576419973/", 450, 2, "Verify open (likely filled)"),
    ("Upwork", "U4 Garden design competitor research (paid trial)", "https://www.upwork.com/freelance-jobs/apply/Competitor-research-consumer-garden-design-products-paid-trial-larger-project-follow_~022117386379123698294/", 200, 2, "Verify open (likely filled)"),
    ("Upwork", "U5 LeadCapture to Juiced webhook", "https://www.upwork.com/freelance-jobs/apply/Lead-Generation-Operations-Webhook-Automation-Specialist_~022121761498156855903/", 150, 2, "Verify open"),
    ("Upwork", "U6 800 leads into Pipedrive (review-earner)", "https://www.upwork.com/freelance-jobs/apply/Excel-CRM-Transfer-800-Leads-into-Pipedrive-with-Field-Mapping_~022120899193607460346/", 20, 2, "Verify open"),
    ("PeoplePerHour", "P2 AI-assisted ERP developer (UK hours)", "https://www.peopleperhour.com/freelance-jobs/technology-programming/erp-crm-development/ai-assisted-developer-coder-erp-system-long-term-4531839", 120, 0, "Only if UK hours fit"),
    ("Agency", "A1 Chek Creative — overflow tickets", "mailto:hello@chekcreative.com", 400, 0, "Approve and send email"),
    ("Agency", "A2 Lazy Dog Digital — WordPress fix block", "mailto:liam@lazydogdigital.com", 300, 0, "Approve and send email"),
    ("Agency", "A3 Ace Workflow — builder application", "https://ace-flow.aceworkflow.io/apply?role=builder", 400, 0, "Fill form (30-min assessment)"),
    ("Agency", "A4 Beyond Creator — ops automation pilot", "https://community.n8n.io/t/hiring-agency-operations-ai-systems-builder-remote-part-time/327583", 500, 0, "Fill Notion form"),
    ("Agency", "A5 Drochaid AI — white-label Make builds", "https://community.make.com/t/looking-for-white-label-make-com-automation-developers-agency-partner/116649", 300, 0, "Verify company, then DM"),
    ("Agency", "A6 Barrel — QA/data contractor (US only)", "https://www.barrelny.com/jobs", 500, 0, "Apply if US-based"),
    ("Agency", "A7 Commerce Theory — Shopify tickets", "https://www.getonbrd.com/jobs/programming/shopify-technical-specialist-commerce-theory-remote", 300, 0, "Optional (low rate)"),
]

PLANS = [("Claude Ultra", 200), ("Claude Max", 100), ("Claude Pro", 20)]


def calc(a):
    apps, win, avg, fee, cpa, hpa, hpw, other = a
    wins = apps * win
    gross = wins * avg
    net_before_claude = gross * (1 - fee) - apps * cpa - other
    hours = apps * hpa + wins * hpw
    return wins, gross, net_before_claude, hours


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    wb = xlsxwriter.Workbook(str(OUT))
    H = wb.add_format({"bold": True, "bg_color": "#1f4e79", "font_color": "white", "border": 1, "text_wrap": True, "valign": "top"})
    T = wb.add_format({"bold": True, "font_size": 14, "font_color": "#1f4e79"})
    S = wb.add_format({"italic": True, "font_color": "#57606a", "text_wrap": True})
    M = wb.add_format({"num_format": "$#,##0.00"})
    M0 = wb.add_format({"num_format": "$#,##0"})
    MB = wb.add_format({"num_format": "$#,##0", "bold": True})
    P = wb.add_format({"num_format": "0.0%"})
    N1 = wb.add_format({"num_format": "0.0"})
    D = wb.add_format({"num_format": "yyyy-mm-dd"})
    IN = wb.add_format({"bg_color": "#fff9db", "border": 1})
    INP = wb.add_format({"bg_color": "#fff9db", "border": 1, "num_format": "0.0%"})
    INM = wb.add_format({"bg_color": "#fff9db", "border": 1, "num_format": "$#,##0.00"})
    BOLD = wb.add_format({"bold": True})
    KPI = wb.add_format({"bold": True, "font_size": 16, "num_format": "$#,##0"})
    KPIH = wb.add_format({"bold": True, "font_size": 16, "num_format": "0.0"})
    LBL = wb.add_format({"font_color": "#57606a"})

    dash = wb.add_worksheet("Dashboard")
    pipe = wb.add_worksheet("Pipeline")
    inc = wb.add_worksheet("Income")
    exp = wb.add_worksheet("Expenses")
    tl = wb.add_worksheet("Time Log")
    sc = wb.add_worksheet("Scenarios")
    lv = wb.add_worksheet("Evidence Levels")

    # ---- Pipeline
    pcols = ["Date applied", "Channel", "Opportunity", "URL", "Value (USD est.)", "Application cost ($)", "Stage",
             "Evidence level (0-5)", "Last update", "Next action", "Notes"]
    pipe.write_row(0, 0, pcols, H)
    stages = ["Drafted", "Approved", "Submitted", "Viewed", "Replied", "Interview/Scoping", "Offer", "Contracted/Funded",
              "Delivered", "Paid", "Repeat", "Lost", "Withdrawn"]
    pipe.data_validation(1, 6, 500, 6, {"validate": "list", "source": stages})
    pipe.data_validation(1, 7, 500, 7, {"validate": "integer", "criteria": "between", "minimum": 0, "maximum": 5})
    for i, (ch, opp, url, val, cost, nxt) in enumerate(PIPELINE_SEED, 1):
        pipe.write_row(i, 1, [ch, opp, url, val, cost, "Drafted", 0])
        pipe.write(i, 9, nxt)
    pipe.set_column(0, 0, 12, D); pipe.set_column(1, 1, 14); pipe.set_column(2, 2, 44); pipe.set_column(3, 3, 30)
    pipe.set_column(4, 5, 12, M); pipe.set_column(6, 7, 14); pipe.set_column(8, 8, 12, D); pipe.set_column(9, 10, 40)
    pipe.freeze_panes(1, 0); pipe.autofilter(0, 0, 500, len(pcols) - 1)

    # ---- Income (only money actually received counts as realised)
    icols = ["Date received", "Client", "Channel", "Description", "Gross ($)", "Platform fee ($)", "Payment fees ($)",
             "Net received ($)", "Recurring? (Y/N)", "Invoice/Ref"]
    inc.write_row(0, 0, icols, H)
    for r in range(1, 301):
        inc.write_formula(r, 7, f'=IF(E{r+1}="","",E{r+1}-F{r+1}-G{r+1})', M, "")
    inc.set_column(0, 0, 12, D); inc.set_column(1, 3, 22); inc.set_column(4, 7, 13, M); inc.set_column(8, 9, 14)
    inc.freeze_panes(1, 0)

    # ---- Expenses
    ecols = ["Date", "Item", "Category", "Amount ($)", "Notes"]
    exp.write_row(0, 0, ecols, H)
    exp.data_validation(1, 2, 300, 2, {"validate": "list", "source": ["Claude subscription", "Connects/bids", "API usage", "Software", "Fees", "Other"]})
    exp.set_column(0, 0, 12, D); exp.set_column(1, 1, 34); exp.set_column(2, 2, 20); exp.set_column(3, 3, 12, M); exp.set_column(4, 4, 40)
    exp.freeze_panes(1, 0)

    # ---- Time log
    tcols = ["Date", "Hours", "Activity", "Opportunity/Client", "Notes"]
    tl.write_row(0, 0, tcols, H)
    tl.data_validation(1, 2, 500, 2, {"validate": "list", "source": ["Applications", "Client communication", "Fulfilment QA", "Admin/setup", "Outreach", "Learning"]})
    tl.set_column(0, 0, 12, D); tl.set_column(1, 1, 8, N1); tl.set_column(2, 2, 20); tl.set_column(3, 3, 34); tl.set_column(4, 4, 40)
    tl.freeze_panes(1, 0)

    # ---- Dashboard (live formulas, cached 0 = correct for an empty tracker)
    dash.set_column(0, 0, 44); dash.set_column(1, 3, 18)
    dash.write(0, 0, "Project Cashflow — live dashboard", T)
    dash.write(1, 0, "Fill in Pipeline, Income, Expenses and Time Log. Only money in the Income sheet counts as realised (Level 4).", S)
    rows = [
        ("Realised net income ($)", "=SUM(Income!H2:H301)", KPI, 0),
        ("Expenses incl. Claude ($)", "=SUM(Expenses!D2:D301)", KPI, 0),
        ("Profit after all expenses ($)", "=B4-B5", KPI, 0),
        ("Personal hours logged", "=SUM('Time Log'!B2:B501)", KPIH, 0),
        ("Effective $/hour (profit ÷ hours)", '=IF(B7=0,"n/a",B6/B7)', KPI, "n/a"),
        ("Applications submitted", '=COUNTA(Pipeline!C2:C501)-COUNTIF(Pipeline!G2:G501,"Drafted")-COUNTIF(Pipeline!G2:G501,"Approved")', KPIH, 0),
        ("Buyer responses (Level ≥1)", '=COUNTIF(Pipeline!H2:H501,">=1")', KPIH, 0),
        ("Commercial commitments (Level ≥3)", '=COUNTIF(Pipeline!H2:H501,">=3")', KPIH, 0),
        ("Paid (Level ≥4)", '=COUNTIF(Pipeline!H2:H501,">=4")', KPIH, 0),
        ("Committed but unpaid value ($)", '=SUMIFS(Pipeline!E2:E501,Pipeline!H2:H501,3)', KPI, 0),
        ("Response rate", '=IF(B9=0,"n/a",B10/B9)', wb.add_format({"bold": True, "font_size": 16, "num_format": "0%"}), "n/a"),
        ("Highest evidence level reached", '=MAX(Pipeline!H2:H501)', KPIH, 0),
    ]
    for i, (label, f, fmt, cached) in enumerate(rows, 3):
        dash.write(i, 0, label, LBL)
        dash.write_formula(i, 1, f, fmt, cached)
    dash.write(17, 0, "Renewal test (from the brief)", BOLD)
    dash.write(18, 0, "Monthly income evidence ≥ $500 before subscription?", LBL)
    dash.write_formula(18, 1, '=IF(B4+B13>=500,"YES","not yet")', BOLD, "not yet")
    dash.write(19, 0, "Personal hours ≤ 15 for that income?", LBL)
    dash.write_formula(19, 1, '=IF(B7<=15,"YES","NO")', BOLD, "YES")
    dash.write(20, 0, "Evidence level ≥ 3 (commitment) by Dec 5?", LBL)
    dash.write_formula(20, 1, '=IF(B15>=3,"YES","not yet")', BOLD, "not yet")

    # ---- Scenarios (editable assumptions → formulas)
    sc.set_column(0, 0, 46); sc.set_column(1, 12, 12)
    sc.write(0, 0, "Scenario model — monthly economics per mechanism", T)
    sc.write(1, 0, "Yellow cells are assumptions (estimates for a no-review profile). Replace them with observed rates from the Pipeline sheet.", S)
    hdr = ["Mechanism / scenario", "Applications /mo", "Win rate", "Avg gross per win", "Platform fee", "Cost per application",
           "Hours per application", "Fulfilment hours per win", "Other cost /mo", "Wins /mo", "Gross /mo", "Net before Claude", "Personal hours"]
    sc.write_row(3, 0, hdr, H)
    r = 4
    totals = {k: [0, 0, 0] for k in ("conservative", "base", "optimistic")}
    scen_rows = {k: [] for k in totals}
    for name, scen in MECHS:
        for k in ("conservative", "base", "optimistic"):
            a = scen[k]
            wins, gross, net, hours = calc(a)
            sc.write(r, 0, f"{name} — {k}")
            sc.write(r, 1, a[0], IN); sc.write(r, 2, a[1], INP); sc.write(r, 3, a[2], INM); sc.write(r, 4, a[3], INP)
            sc.write(r, 5, a[4], INM); sc.write(r, 6, a[5], IN); sc.write(r, 7, a[6], IN); sc.write(r, 8, a[7], INM)
            R = r + 1
            sc.write_formula(r, 9, f"=B{R}*C{R}", N1, round(wins, 2))
            sc.write_formula(r, 10, f"=J{R}*D{R}", M0, round(gross, 2))
            sc.write_formula(r, 11, f"=K{R}*(1-E{R})-B{R}*F{R}-I{R}", M0, round(net, 2))
            sc.write_formula(r, 12, f"=B{R}*G{R}+J{R}*H{R}", N1, round(hours, 2))
            scen_rows[k].append(R)
            r += 1
        r += 1

    # Portfolio plans: the recommended mix (rows chosen explicitly) per scenario
    r += 1
    sc.write(r, 0, "Recommended December mix = Upwork month 1 + PeoplePerHour (agency income excluded: unlikely before January; bounties excluded: Algora shut down)", BOLD)
    r += 1
    sc.write_row(r, 0, ["Scenario", "Gross /mo", "Net before Claude", "Personal hours"] + [f"Profit after {p} (${c})" for p, c in PLANS] +
                 [f"$/hour after {p}" for p, _ in PLANS], H)
    r += 1
    mix_idx = {"Upwork — new profile (month 1)": 0, "PeoplePerHour (15 free proposals/mo)": 3}
    later_idx = {"Upwork — with reviews + repeat clients (month 3)": 1,
                 "PeoplePerHour (15 free proposals/mo)": 3, "Agency white-label (per month once won)": 4}

    def mix_block(label, idxs, r):
        for k in ("conservative", "base", "optimistic"):
            rows_ = [scen_rows[k][i] for i in idxs.values()]
            g = sum(calc(MECHS[i][1][k])[1] for i in idxs.values())
            n = sum(calc(MECHS[i][1][k])[2] for i in idxs.values())
            h = sum(calc(MECHS[i][1][k])[3] for i in idxs.values())
            R = r + 1
            sc.write(r, 0, f"{label} — {k}")
            sc.write_formula(r, 1, "=" + "+".join(f"K{x}" for x in rows_), M0, round(g, 2))
            sc.write_formula(r, 2, "=" + "+".join(f"L{x}" for x in rows_), MB, round(n, 2))
            sc.write_formula(r, 3, "=" + "+".join(f"M{x}" for x in rows_), N1, round(h, 2))
            for j, (_, cost) in enumerate(PLANS):
                sc.write_formula(r, 4 + j, f"=C{R}-{cost}", MB, round(n - cost, 2))
                sc.write_formula(r, 7 + j, f'=IF(D{R}=0,"n/a",(C{R}-{cost})/D{R})', M, round((n - cost) / h, 2) if h else "n/a")
            r += 1
        return r

    r = mix_block("December (month 1)", mix_idx, r)
    r += 1
    sc.write(r, 0, "Month 3 mix = Upwork with reviews + PPH + one agency relationship", BOLD)
    r += 1
    sc.write_row(r, 0, ["Scenario", "Gross /mo", "Net before Claude", "Personal hours"] + [f"Profit after {p} (${c})" for p, c in PLANS] +
                 [f"$/hour after {p}" for p, _ in PLANS], H)
    r += 1
    r = mix_block("Month 3", later_idx, r)
    r += 1
    sc.write(r, 0, "Notes: win rates and values are estimates, not observations. Upwork fees are 0–15% per contract (10% assumed). "
                   "PPH charges 20% on the first £250 billed per buyer. Expensify pays ≥7 days after a fix reaches production. Claude Max and Ultra include $100 / $200 "
                   "of monthly API credit, which covers any API-based extraction at these volumes.", S)

    # ---- Evidence levels reference
    lv.set_column(0, 0, 10); lv.set_column(1, 1, 30); lv.set_column(2, 2, 90)
    lv.write_row(0, 0, ["Level", "Name", "Meaning (from the brief)"], H)
    for i, (n, nm, d) in enumerate([
        (0, "Hypothetical", "Opportunities exist; no meaningful buyer engagement."),
        (1, "Engagement", "Buyer responded or asked for more information."),
        (2, "Commercial qualification", "Buyer discussed scope, pricing, timing, or a paid trial."),
        (3, "Commercial commitment", "Contract, funded milestone, paid trial, or confirmed order exists."),
        (4, "Realised income", "Work completed and payment received."),
        (5, "Repeatable income", "Recurring contracts, repeat customers, or demonstrated repeatable acquisition economics."),
    ], 1):
        lv.write_row(i, 0, [n, nm, d])
    wb.close()
    print(f"wrote {OUT}")
    for label, idxs in (("December", mix_idx), ("Month 3", later_idx)):
        for k in ("conservative", "base", "optimistic"):
            g = sum(calc(MECHS[i][1][k])[1] for i in idxs.values())
            n = sum(calc(MECHS[i][1][k])[2] for i in idxs.values())
            h = sum(calc(MECHS[i][1][k])[3] for i in idxs.values())
            print(f"{label:9} {k:12} gross ${g:7.0f} net ${n:7.0f} hours {h:5.1f} | after Ultra ${n-200:7.0f} "
                  f"({(n-200)/h:6.1f}/h) | after Max ${n-100:7.0f} | after Pro ${n-20:7.0f} ({(n-20)/h:6.1f}/h)")


if __name__ == "__main__":
    main()
