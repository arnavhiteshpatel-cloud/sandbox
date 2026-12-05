#!/usr/bin/env python3
"""Build an editable driver-based financial model workbook (live Excel formulas) from a JSON spec.

Spec format (JSON):
{
 "id": "F01", "name": "...", "summary": "...", "model_notes": ["..."],
 "params": { "<key>": {"p": <pess>, "b": <base>, "o": <opt>, "unit": "...", "grade": "A-E", "source": "..."}, ...},
 "capital_ladder": [ {"amount": 10000, "buys": "...", "mechanism": "...", "incremental_annual_ebitda": 15000,
                      "classification": "accelerates|subsidises|not useful yet", "precondition": "..."} ...],
 "milestone_notes": {"1000": "...", ...}   (optional free text per monthly-profit target)
}
Every key in PARAMS below must be present (missing keys get the default shown and are flagged in the README sheet).

Also exposes simulate(spec, scen) — a pure-Python mirror of the spreadsheet formulas used to verify the workbook.
"""
import json, math, sys, os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

# key: (default, unit, description)
PARAMS = [
    ("launch_lag_months", 2, "months", "Months before the first customer/deal can close"),
    ("founder_eff_y1", 0.4, "FTE seller", "Founder selling capacity in year 1 (student, part-time) as fraction of a full-time seller"),
    ("founder_eff_y2p", 0.8, "FTE seller", "Founder selling capacity from year 2 (full-time minus management time)"),
    ("new_cust_per_seller_month", 2, "customers/deals per FTE-month", "New customers or deals one full-time seller closes per month at maturity"),
    ("max_new_cust_per_month", 50, "per month", "Demand ceiling: max new customers/deals the reachable market supplies per month"),
    ("rep_ramp_months", 6, "months", "Months before a hired seller produces"),
    ("rep_productivity", 0.7, "fraction of founder", "Productivity of a hired seller after ramp, relative to one full-time seller"),
] + [(f"reps_y{y}", 0, "headcount", f"Hired sellers on payroll during year {y}") for y in range(1, 11)] + [
    ("recurring_rev_per_cust_month", 0, "$/customer/month", "Recurring revenue per active customer per month"),
    ("one_time_rev_per_new_cust", 0, "$/new customer", "One-time revenue per new customer/deal (fee, commission, first order)"),
    ("monthly_churn", 0.03, "fraction/month", "Share of active recurring customers lost each month"),
    ("price_growth_per_year", 0.02, "fraction/yr", "Annual price/fee escalation"),
    ("variable_cost_pct", 0.3, "fraction of revenue", "Direct fulfilment costs (subcontractors, creators, COGS, platform fees, payment fees)"),
    ("cac_per_new_cust", 0, "$/new customer", "Non-salary acquisition cost per new customer (ads, data, travel, referral fees)"),
    ("rep_cost_month", 5000, "$/month", "Fully loaded base cost of one hired seller"),
    ("rep_commission_pct", 0.1, "fraction of revenue", "Seller commission on revenue attributable to hired sellers (approximation)"),
    ("founder_delivery_capacity", 10, "active customers", "Active customers the founder can fulfil himself before hiring delivery staff"),
    ("customers_per_delivery_staff", 0, "active customers/FTE", "Active customers one delivery employee can serve (0 = no delivery staff needed)"),
    ("fractional_staffing", 0, "0/1", "1 = delivery staff hired in fractional/part-time units as needed; 0 = whole full-time hires only"),
    ("founder_delivery_fte_at_capacity", 0, "FTE", "Founder time spent delivering when his own client load is at capacity; charged at market wage in EBITDA-after-wage"),
    ("delivery_staff_cost_month", 4500, "$/month", "Fully loaded cost of one delivery/ops employee"),
    ("fixed_opex_month_y1", 150, "$/month", "Fixed overhead in year 1 (software, phone, insurance, accounting)"),
    ("fixed_opex_growth_per_year", 0.5, "fraction/yr", "Annual growth of fixed overhead (office, managers, systems)"),
    ("admin_overhead_pct", 0.03, "fraction of revenue", "Variable G&A as share of revenue"),
    ("founder_market_wage_year", 60000, "$/yr", "Market wage to replace the founder's role (used to state honest EBITDA)"),
    ("owner_draw_month", 0, "$/month", "Cash the founder withdraws to live on (from draw start month)"),
    ("owner_draw_start_month", 13, "month", "Month owner draws start"),
    ("tax_rate", 0.28, "fraction", "Effective combined tax rate on owner earnings (pass-through)"),
    ("ar_days", 30, "days of revenue", "Receivable days (working capital)"),
    ("inventory_days", 0, "days of variable cost", "Inventory days (0 for services)"),
    ("ap_days", 0, "days of variable cost", "Payable days to suppliers/subcontractors"),
    ("startup_capex", 500, "$", "One-time startup spend in month 1"),
    ("capex_pct_revenue", 0.0, "fraction of revenue", "Ongoing capex as share of revenue"),
    ("initial_cash", 1000, "$", "Founder's starting cash"),
    ("ev_multiple", 3.0, "x EBITDA", "Enterprise value multiple applied to EBITDA after market wage"),
    ("founder_ownership", 1.0, "fraction", "Founder's equity share after any outside capital"),
]
PKEYS = [p[0] for p in PARAMS]
SCEN = [("Pessimistic", "p"), ("Base", "b"), ("Optimistic", "o")]
MONTHS = 120

HDR = Font(bold=True, color="FFFFFF")
HFILL = PatternFill("solid", fgColor="1F3864")
INFILL = PatternFill("solid", fgColor="FFF2CC")
THIN = Border(bottom=Side(style="thin", color="BBBBBB"))


def val(spec, key, s):
    p = spec["params"].get(key)
    if p is None:
        return dict((k, d) for k, d, *_ in PARAMS)[key]
    v = p.get(s, p.get("b"))
    return v if v is not None else dict((k, d) for k, d, *_ in PARAMS)[key]


def simulate(spec, s):
    """Pure-Python mirror of the Monthly sheet formulas."""
    g = lambda k: float(val(spec, k, s))
    rows = []
    H_prev = J_prev = K_prev = 0.0
    hc_hist = []
    cum = g("initial_cash")
    for m in range(1, MONTHS + 1):
        yr = math.ceil(m / 12)
        C = 0.0 if m <= g("launch_lag_months") else (g("founder_eff_y1") if yr == 1 else g("founder_eff_y2p"))
        D = g(f"reps_y{yr}")
        hc_hist.append(D)
        ramp = int(g("rep_ramp_months"))
        E = (hc_hist[m - ramp - 1] if m > ramp else 0.0) * g("rep_productivity")
        F = (C + E) * g("new_cust_per_seller_month")
        G = min(F, g("max_new_cust_per_month"))
        H = H_prev * (1 - g("monthly_churn")) + G
        I = (1 + g("price_growth_per_year")) ** (yr - 1)
        J = (H * g("recurring_rev_per_cust_month") + G * g("one_time_rev_per_new_cust")) * I
        K = J * g("variable_cost_pct")
        L = G * g("cac_per_new_cust")
        M = D * g("rep_cost_month") + J * g("rep_commission_pct") * (E / (C + E) if (C + E) > 0 else 0)
        cps = g("customers_per_delivery_staff")
        if cps > 0:
            raw = (H - g("founder_delivery_capacity")) / cps
            N = max(0, raw) if g("fractional_staffing") >= 1 else max(0, math.ceil(round(raw, 9)))
        else:
            N = 0
        O = N * g("delivery_staff_cost_month")
        P = g("fixed_opex_month_y1") * (1 + g("fixed_opex_growth_per_year")) ** (yr - 1)
        Q = J * g("admin_overhead_pct")
        R = J - K - L - M - O - P - Q
        fcap = g("founder_delivery_capacity")
        dfte = (min(H, fcap) / fcap * g("founder_delivery_fte_at_capacity")) if fcap > 0 else 0
        S = R - g("founder_market_wage_year") / 12 * min(1.0, C + dfte)
        T = max(0, R) * g("tax_rate")
        U = (J - J_prev) * g("ar_days") / 30 + (K - K_prev) * (g("inventory_days") - g("ap_days")) / 30
        V = (g("startup_capex") if m == 1 else 0) + J * g("capex_pct_revenue")
        W = R - T - U - V
        X = g("owner_draw_month") if m >= g("owner_draw_start_month") else 0
        Y = W - X
        cum += Y
        rows.append(dict(m=m, yr=yr, new=G, active=H, rev=J, sde=R, ebitda_mw=S, fcf=W, cum=cum, hc=D, dstaff=N))
        H_prev, J_prev, K_prev = H, J, K
    return rows


def build(spec, path):
    wb = Workbook()
    # ---------------- README
    ws = wb.active
    ws.title = "README"
    ws["A1"] = f"{spec['id']} — {spec['name']}"
    ws["A1"].font = Font(bold=True, size=14)
    ws["A2"] = spec.get("summary", "")
    ws["A2"].alignment = Alignment(wrap_text=True, vertical="top")
    ws.merge_cells("A2:H6")
    r = 8
    lines = [
        "HOW TO USE: edit only the yellow cells on the Inputs sheet (Pessimistic / Base / Optimistic columns).",
        "Every other sheet is formulas. Monthly_P / Monthly_B / Monthly_O run 120 months for each scenario.",
        "Owner earnings (SDE) = profit before paying the founder anything. 'EBITDA after market wage' charges the founder's",
        "time at a market wage, so it shows what the business earns beyond simply paying him a salary.",
        "Expected-value convention: fractional customers/deals are expected values, not literal counts.",
        "ILLUSTRATIVE SCENARIOS, NOT FORECASTS. Evidence grade of each input is shown (A primary ... E estimate).",
        "Simplifications: hired-seller ramp is a step after rep_ramp_months; commission is pro-rated by seller share of",
        "new-customer capacity; delivery staff are hired in whole units; taxes are a flat effective rate on positive SDE.",
    ] + [f"NOTE: {n}" for n in spec.get("model_notes", [])]
    missing = [k for k in PKEYS if k not in spec["params"]]
    if missing:
        lines.append("Inputs left at template defaults (not set by research): " + ", ".join(missing))
    for ln in lines:
        ws.cell(row=r, column=1, value=ln)
        r += 1
    ws.column_dimensions["A"].width = 120

    # ---------------- Inputs
    wi = wb.create_sheet("Inputs")
    heads = ["Key", "Description", "Unit", "Pessimistic", "Base", "Optimistic", "Grade", "Source / logic"]
    for c, h in enumerate(heads, 1):
        x = wi.cell(row=1, column=c, value=h); x.font = HDR; x.fill = HFILL
    addr = {}
    for i, (k, d, unit, desc) in enumerate(PARAMS, start=2):
        p = spec["params"].get(k, {})
        wi.cell(row=i, column=1, value=k)
        wi.cell(row=i, column=2, value=desc)
        wi.cell(row=i, column=3, value=p.get("unit", unit))
        for j, (_, s) in enumerate(SCEN):
            cell = wi.cell(row=i, column=4 + j, value=val(spec, k, s))
            cell.fill = INFILL
        wi.cell(row=i, column=7, value=p.get("grade", "template default" if not p else ""))
        wi.cell(row=i, column=8, value=p.get("source", ""))
        addr[k] = i
    for col, w in zip("ABCDEFGH", [30, 70, 22, 13, 13, 13, 8, 90]):
        wi.column_dimensions[col].width = w
    wi.freeze_panes = "D2"

    def ref(k, scol):
        return f"Inputs!${scol}${addr[k]}"

    # ---------------- Monthly sheets
    mcols = ["Month", "Year", "Founder selling FTE", "Hired sellers (payroll)", "Productive hired sellers",
             "Potential new customers", "New customers/deals", "Active recurring customers", "Price factor",
             "Revenue", "Variable costs", "Acquisition spend", "Seller cost", "Delivery staff (FTE)",
             "Delivery staff cost", "Fixed overhead", "Variable G&A", "Owner earnings (SDE)",
             "EBITDA after founder market wage", "Tax", "Change in working capital", "Capex",
             "Owner free cash flow", "Owner draw", "Cash retained", "Cumulative cash"]
    for (sname, s), scol in zip(SCEN, "DEF"):
        wm = wb.create_sheet(f"Monthly_{sname[0]}")
        for c, h in enumerate(mcols, 1):
            x = wm.cell(row=1, column=c, value=h); x.font = HDR; x.fill = HFILL
            x.alignment = Alignment(wrap_text=True)
        R = lambda k: ref(k, scol)
        reps_range = f"Inputs!${scol}${addr['reps_y1']}:${scol}${addr['reps_y10']}"
        for m in range(1, MONTHS + 1):
            r = m + 1
            pr = r - 1
            f = {}
            f["A"] = m
            f["B"] = f"=ROUNDUP(A{r}/12,0)"
            f["C"] = f"=IF(A{r}<={R('launch_lag_months')},0,IF(B{r}=1,{R('founder_eff_y1')},{R('founder_eff_y2p')}))"
            f["D"] = f"=INDEX({reps_range},B{r})"
            f["E"] = f"=IF(A{r}>{R('rep_ramp_months')},INDEX($D$2:$D${MONTHS+1},A{r}-{R('rep_ramp_months')}),0)*{R('rep_productivity')}"
            f["F"] = f"=(C{r}+E{r})*{R('new_cust_per_seller_month')}"
            f["G"] = f"=MIN(F{r},{R('max_new_cust_per_month')})"
            f["H"] = (f"=H{pr}*(1-{R('monthly_churn')})+G{r}" if m > 1 else f"=G{r}")
            f["I"] = f"=(1+{R('price_growth_per_year')})^(B{r}-1)"
            f["J"] = f"=(H{r}*{R('recurring_rev_per_cust_month')}+G{r}*{R('one_time_rev_per_new_cust')})*I{r}"
            f["K"] = f"=J{r}*{R('variable_cost_pct')}"
            f["L"] = f"=G{r}*{R('cac_per_new_cust')}"
            f["M"] = f"=D{r}*{R('rep_cost_month')}+J{r}*{R('rep_commission_pct')}*IF((C{r}+E{r})>0,E{r}/(C{r}+E{r}),0)"
            f["N"] = (f"=IF({R('customers_per_delivery_staff')}>0,IF({R('fractional_staffing')}>=1,"
                      f"MAX(0,(H{r}-{R('founder_delivery_capacity')})/{R('customers_per_delivery_staff')}),"
                      f"MAX(0,ROUNDUP(ROUND((H{r}-{R('founder_delivery_capacity')})/"
                      f"{R('customers_per_delivery_staff')},9),0))),0)")
            f["O"] = f"=N{r}*{R('delivery_staff_cost_month')}"
            f["P"] = f"={R('fixed_opex_month_y1')}*(1+{R('fixed_opex_growth_per_year')})^(B{r}-1)"
            f["Q"] = f"=J{r}*{R('admin_overhead_pct')}"
            f["R"] = f"=J{r}-K{r}-L{r}-M{r}-O{r}-P{r}-Q{r}"
            f["S"] = (f"=R{r}-{R('founder_market_wage_year')}/12*MIN(1,C{r}+IF({R('founder_delivery_capacity')}>0,"
                      f"MIN(H{r},{R('founder_delivery_capacity')})/{R('founder_delivery_capacity')}*{R('founder_delivery_fte_at_capacity')},0))")
            f["T"] = f"=MAX(0,R{r})*{R('tax_rate')}"
            if m > 1:
                f["U"] = (f"=(J{r}-J{pr})*{R('ar_days')}/30+(K{r}-K{pr})*({R('inventory_days')}-{R('ap_days')})/30")
            else:
                f["U"] = f"=J{r}*{R('ar_days')}/30+K{r}*({R('inventory_days')}-{R('ap_days')})/30"
            f["V"] = (f"={R('startup_capex')}+J{r}*{R('capex_pct_revenue')}" if m == 1 else f"=J{r}*{R('capex_pct_revenue')}")
            f["W"] = f"=R{r}-T{r}-U{r}-V{r}"
            f["X"] = f"=IF(A{r}>={R('owner_draw_start_month')},{R('owner_draw_month')},0)"
            f["Y"] = f"=W{r}-X{r}"
            f["Z"] = (f"=Z{pr}+Y{r}" if m > 1 else f"={R('initial_cash')}+Y{r}")
            for col, v in f.items():
                cell = wm[f"{col}{r}"]
                cell.value = v
                if col not in ("A", "B"):
                    cell.number_format = '#,##0.00' if col in "CDEFGHIN" else '#,##0'
        for c in range(1, len(mcols) + 1):
            wm.column_dimensions[get_column_letter(c)].width = 14
        wm.freeze_panes = "C2"

    # ---------------- Annual
    wa = wb.create_sheet("Annual")
    metrics = [("Revenue", "J", "sum"), ("New customers/deals", "G", "sum"), ("Active customers (year end)", "H", "end"),
               ("Owner earnings (SDE)", "R", "sum"), ("EBITDA after founder market wage", "S", "sum"),
               ("Owner free cash flow", "W", "sum"), ("Hired sellers (year end)", "D", "end"),
               ("Delivery staff (year end)", "N", "end"), ("Cumulative cash (year end)", "Z", "end")]
    wa.cell(row=1, column=1, value="Scenario / metric").font = Font(bold=True)
    for y in range(1, 11):
        x = wa.cell(row=1, column=1 + y, value=f"Year {y}"); x.font = HDR; x.fill = HFILL
    r = 2
    for sname, s in SCEN:
        sh = f"Monthly_{sname[0]}"
        wa.cell(row=r, column=1, value=sname).font = Font(bold=True)
        r += 1
        for label, col, how in metrics:
            wa.cell(row=r, column=1, value=label)
            for y in range(1, 11):
                if how == "sum":
                    fm = f"=SUMIF({sh}!$B$2:$B${MONTHS+1},{y},{sh}!${col}$2:${col}${MONTHS+1})"
                else:
                    fm = f"={sh}!{col}{y*12+1}"
                c = wa.cell(row=r, column=1 + y, value=fm); c.number_format = '#,##0'
            r += 1
        wa.cell(row=r, column=1, value="Peak funding need (lowest cumulative cash, if negative)")
        c = wa.cell(row=r, column=2, value=f"=MIN(0,MIN({sh}!Z2:Z{MONTHS+1}))"); c.number_format = '#,##0'
        r += 2
    wa.column_dimensions["A"].width = 48
    for y in range(2, 12):
        wa.column_dimensions[get_column_letter(y)].width = 13

    # ---------------- Milestones
    wmil = wb.create_sheet("Milestones")
    checkpoints = [3, 6, 12, 24, 36, 60, 120]
    labels = ["3 months", "6 months", "12 months", "24 months", "36 months", "5 years", "10 years"]
    wmil.cell(row=1, column=1, value="Snapshot at month").font = Font(bold=True)
    for j, lab in enumerate(labels):
        x = wmil.cell(row=1, column=2 + j, value=lab); x.font = HDR; x.fill = HFILL
    r = 2
    for sname, s in SCEN:
        sh = f"Monthly_{sname[0]}"
        wmil.cell(row=r, column=1, value=sname).font = Font(bold=True); r += 1
        for lab, col in [("Monthly revenue", "J"), ("Monthly owner earnings (SDE)", "R"),
                         ("Monthly EBITDA after market wage", "S"), ("Active customers", "H"),
                         ("Trailing-12-month SDE", None), ("Cumulative cash", "Z")]:
            wmil.cell(row=r, column=1, value=lab)
            for j, m in enumerate(checkpoints):
                rr = m + 1
                if col:
                    fm = f"={sh}!{col}{rr}"
                else:
                    fm = f"=SUM({sh}!R{max(2, rr-11)}:R{rr})"
                c = wmil.cell(row=r, column=2 + j, value=fm); c.number_format = '#,##0'
            r += 1
        r += 1
    wmil.column_dimensions["A"].width = 40

    # ---------------- What must be true (steady state, base-case unit economics, editable targets)
    ww = wb.create_sheet("WhatMustBeTrue")
    ww["A1"] = "What must be true to earn a target monthly owner profit (steady state, Base column inputs; change column to test others)"
    ww["A1"].font = Font(bold=True)
    B = lambda k: ref(k, "E")
    ww["A3"] = "Contribution per new customer/deal (one-time revenue x (1 - variable cost) - acquisition cost)"
    ww["B3"] = f"={B('one_time_rev_per_new_cust')}*(1-{B('variable_cost_pct')}-{B('admin_overhead_pct')})-{B('cac_per_new_cust')}"
    ww["A4"] = "Lifetime recurring contribution per customer (monthly recurring x (1-variable) / churn)"
    ww["B4"] = (f"=IF({B('monthly_churn')}>0,{B('recurring_rev_per_cust_month')}*(1-{B('variable_cost_pct')}-{B('admin_overhead_pct')})/{B('monthly_churn')},0)")
    ww["A5"] = "Delivery cost per customer lifetime (delivery FTE cost / customers per FTE / churn)"
    ww["B5"] = (f"=IF(AND({B('customers_per_delivery_staff')}>0,{B('monthly_churn')}>0),{B('delivery_staff_cost_month')}/"
                f"{B('customers_per_delivery_staff')}/{B('monthly_churn')},0)")
    ww["A6"] = "Steady-state monthly profit generated per 1 new customer/deal per month"
    ww["B6"] = "=B3+B4-B5"
    ww["A7"] = "Fixed overhead per month (year-1 level)"
    ww["B7"] = f"={B('fixed_opex_month_y1')}"
    ww["A8"] = "Hired-seller cost per month per FTE (excl. commission)"
    ww["B8"] = f"={B('rep_cost_month')}"
    ww["A9"] = "New customers/deals one full-time seller closes per month"
    ww["B9"] = f"={B('new_cust_per_seller_month')}"
    ww["A10"] = "Demand ceiling (new per month)"
    ww["B10"] = f"={B('max_new_cust_per_month')}"
    for rr in range(3, 11):
        ww[f"B{rr}"].number_format = '#,##0.00'
    heads = ["Target monthly owner profit", "Required new customers/deals per month", "Selling FTE required",
             "Hired sellers beyond founder (founder = 1 FTE)", "Required new/month incl. hired-seller salaries (first-order)",
             "Steady-state active customers", "Within demand ceiling?", "Notes"]
    for c, h in enumerate(heads, 1):
        x = ww.cell(row=12, column=c, value=h); x.font = HDR; x.fill = HFILL; x.alignment = Alignment(wrap_text=True)
    targets = [1000, 5000, 10000, 25000, 50000, 100000, 1000000 / 12, 3000000 / 12]
    tl = ["$1k/mo", "$5k/mo", "$10k/mo", "$25k/mo", "$50k/mo", "$100k/mo", "$1M/yr owner earnings", "$3M/yr EBITDA"]
    for i, (t, lab) in enumerate(zip(targets, tl)):
        r = 13 + i
        ww.cell(row=r, column=1, value=t).number_format = '#,##0'
        ww.cell(row=r, column=2, value=f"=IF($B$6>0,(A{r}+$B$7)/$B$6,\"never (unit economics negative)\")").number_format = '#,##0.0'
        ww.cell(row=r, column=3, value=f"=IF(ISNUMBER(B{r}),B{r}/$B$9,\"-\")").number_format = '#,##0.0'
        ww.cell(row=r, column=4, value=f"=IF(ISNUMBER(C{r}),MAX(0,C{r}-1)/{B('rep_productivity')},\"-\")").number_format = '#,##0.0'
        ww.cell(row=r, column=5, value=(f"=IF(AND(ISNUMBER(D{r}),$B$6>0),(A{r}+$B$7+D{r}*$B$8)/$B$6,\"-\")")).number_format = '#,##0.0'
        ww.cell(row=r, column=6, value=(f"=IF(AND(ISNUMBER(E{r}),{B('monthly_churn')}>0),E{r}/{B('monthly_churn')},\"n/a\")")).number_format = '#,##0'
        ww.cell(row=r, column=7, value=f"=IF(ISNUMBER(E{r}),IF(E{r}<=$B$10,\"yes\",\"NO - exceeds demand ceiling\"),\"-\")")
        ww.cell(row=r, column=8, value=(spec.get("milestone_notes", {}) or {}).get(str(int(t)), lab))
    ww.column_dimensions["A"].width = 70
    for c in "BCDEFG":
        ww.column_dimensions[c].width = 20
    ww.column_dimensions["H"].width = 80

    # ---------------- Capital ladder
    wc = wb.create_sheet("CapitalLadder")
    heads = ["Capital", "What it specifically buys", "Mechanism that generates return", "Incremental annual EBITDA (est.)",
             "Simple payback (years)", "Classification", "Precondition before deploying"]
    for c, h in enumerate(heads, 1):
        x = wc.cell(row=1, column=c, value=h); x.font = HDR; x.fill = HFILL; x.alignment = Alignment(wrap_text=True)
    for i, rung in enumerate(spec.get("capital_ladder", []), start=2):
        wc.cell(row=i, column=1, value=rung.get("amount")).number_format = '#,##0'
        wc.cell(row=i, column=2, value=rung.get("buys"))
        wc.cell(row=i, column=3, value=rung.get("mechanism"))
        wc.cell(row=i, column=4, value=rung.get("incremental_annual_ebitda")).number_format = '#,##0'
        wc.cell(row=i, column=5, value=f"=IF(AND(ISNUMBER(D{i}),D{i}>0),A{i}/D{i},\"no payback\")").number_format = '0.0'
        wc.cell(row=i, column=6, value=rung.get("classification"))
        wc.cell(row=i, column=7, value=rung.get("precondition"))
        for c in range(1, 8):
            wc.cell(row=i, column=c).alignment = Alignment(wrap_text=True, vertical="top")
    for col, w in zip("ABCDEFG", [12, 55, 55, 16, 12, 18, 55]):
        wc.column_dimensions[col].width = w

    # ---------------- Valuation
    wv = wb.create_sheet("Valuation")
    wv["A1"] = "Illustrative enterprise value and founder's personal value (EBITDA after market wage x multiple x ownership + retained cash)"
    wv["A1"].font = Font(bold=True)
    heads = ["Scenario", "Year-5 EBITDA (after market wage)", "Year-10 EBITDA (after market wage)", "EV multiple",
             "EV year 5", "EV year 10", "Founder ownership", "Founder equity value yr 10", "Cumulative retained cash yr 10",
             "Founder value from this business yr 10"]
    for c, h in enumerate(heads, 1):
        x = wv.cell(row=3, column=c, value=h); x.font = HDR; x.fill = HFILL; x.alignment = Alignment(wrap_text=True)
    for i, ((sname, s), scol) in enumerate(zip(SCEN, "DEF")):
        r = 4 + i
        sh = f"Monthly_{sname[0]}"
        wv.cell(row=r, column=1, value=sname)
        wv.cell(row=r, column=2, value=f"=SUMIF({sh}!$B$2:$B${MONTHS+1},5,{sh}!$S$2:$S${MONTHS+1})")
        wv.cell(row=r, column=3, value=f"=SUMIF({sh}!$B$2:$B${MONTHS+1},10,{sh}!$S$2:$S${MONTHS+1})")
        wv.cell(row=r, column=4, value=f"={ref('ev_multiple', scol)}")
        wv.cell(row=r, column=5, value=f"=MAX(0,B{r})*D{r}")
        wv.cell(row=r, column=6, value=f"=MAX(0,C{r})*D{r}")
        wv.cell(row=r, column=7, value=f"={ref('founder_ownership', scol)}")
        wv.cell(row=r, column=8, value=f"=F{r}*G{r}")
        wv.cell(row=r, column=9, value=f"=MAX(0,{sh}!Z{MONTHS+1})")
        wv.cell(row=r, column=10, value=f"=H{r}+I{r}")
        for c in range(2, 11):
            wv.cell(row=r, column=c).number_format = '#,##0' if c != 4 and c != 7 else '0.00'
    wv["A9"] = ("Owner draws taken over the period are personal income (not counted above). Retained cash is before any "
                "personal investment returns. Multiples are illustrative; see the source column on Inputs.")
    for c in range(1, 11):
        wv.column_dimensions[get_column_letter(c)].width = 18
    wb.save(path)


def verify(spec, xlsx_path, recalc_dir):
    """Recalculate with LibreOffice and compare key cells with simulate()."""
    import subprocess, openpyxl, shutil
    os.makedirs(recalc_dir, exist_ok=True)
    subprocess.run(["soffice", "--headless", "--convert-to", "xlsx", "--outdir", recalc_dir, xlsx_path],
                   check=True, capture_output=True, timeout=180)
    wb = openpyxl.load_workbook(os.path.join(recalc_dir, os.path.basename(xlsx_path)), data_only=True)
    mism, checked = 0, 0
    errors = []
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for c in row:
                if isinstance(c.value, str) and c.value.startswith("#"):
                    errors.append(f"{ws.title}!{c.coordinate}={c.value}")
    for sname, s in SCEN:
        sim = simulate(spec, s)
        ws = wb[f"Monthly_{sname[0]}"]
        for m in (1, 3, 6, 12, 24, 36, 60, 120):
            for col, key in (("J", "rev"), ("R", "sde"), ("Z", "cum"), ("H", "active")):
                xv = ws[f"{col}{m+1}"].value or 0
                pv = sim[m - 1][key]
                checked += 1
                if abs(xv - pv) > max(0.01, 1e-6 * abs(pv)):
                    mism += 1
    return {"checked": checked, "mismatches": mism, "formula_errors": errors[:10], "n_errors": len(errors)}


if __name__ == "__main__":
    spec = json.load(open(sys.argv[1]))
    out = sys.argv[2]
    build(spec, out)
    if len(sys.argv) > 3:
        print(json.dumps(verify(spec, out, sys.argv[3])))
