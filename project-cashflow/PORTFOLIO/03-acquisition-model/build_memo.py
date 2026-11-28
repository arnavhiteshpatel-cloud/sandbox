#!/usr/bin/env python3
"""Sample 3 memo — reads every number from the recalculated workbook so memo and model cannot disagree."""
from __future__ import annotations

import sys
from pathlib import Path

from openpyxl import load_workbook

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "FULFILLMENT_TOOLKIT" / "report_engine"))
import svgcharts as sc  # noqa: E402
from render import render  # noqa: E402

wb = load_workbook(HERE / "output" / "Acquisition_Screening_Model_SAMPLE.xlsx", data_only=True)
inp, mdl, sen, dash = wb["Inputs"], wb["Model"], wb["Sensitivity"], wb["Dashboard"]
I = {inp[f"C{r}"].value: inp[f"B{r}"].value for r in range(5, 40) if inp[f"C{r}"].value}
D = {dash[f"A{r}"].value: dash[f"B{r}"].value for r in range(5, 20) if dash[f"A{r}"].value}
rowmap = {mdl[f"A{r}"].value: r for r in range(5, 40) if mdl[f"A{r}"].value}
yr = lambda label: [mdl[f"{c}{rowmap[label]}"].value for c in "DEFGH"]
usd = lambda v: f"${v:,.0f}"
k = lambda v: f"${v / 1000:,.0f}k"
x = lambda v: f"{v:.2f}x"
pc = lambda v: f"{v * 100:.1f}%"

price, sde, loan, cash_in = D["Purchase price"], D["SDE (trailing)"], D["SBA loan"], D["Total cash invested at close"]
dscr1, cash1, coc1, irr, moic = D["Year-1 DSCR"], D["Year-1 cash after debt service"], D["Year-1 cash-on-cash"], D["5-year equity IRR"], D["Equity multiple (MOIC)"]
cfads, ds, cash = yr("Cash flow available for debt service"), yr("Total debt service"), yr("Cash flow to buyer after debt service")
cum = [mdl[f"{c}{rowmap['Cumulative cash to buyer']}"].value for c in "CDEFGH"]
payback = next((i for i, v in enumerate(cum) if v >= 0), None)

margins = [sen.cell(5, c).value for c in range(2, 7)]
grid = [[sen.cell(r, 1).value] + [sen.cell(r, c).value for c in range(2, 7)] for r in range(6, 13)]
thr = I["dscr_min"]
fails = [(row[0], margins[j]) for row in grid for j, v in enumerate(row[1:]) if v < thr]
worst = grid[-1][1]
mark = lambda v: f"**{v:.2f}x**" if v < thr else f"{v:.2f}x"
t_sens = [[f"{row[0]:.2f}x"] + [mark(v) for v in row[1:]] for row in grid]

by_mult = {}
for mu, mg in fails:
    by_mult.setdefault(mu, []).append(mg)
fail_text = "; ".join(f"{mu:.2f}x with margins of {max(v) * 100:.0f}% or less" for mu, v in sorted(by_mult.items()))
base_row = next(r for r in grid if abs(r[0] - I["mult"]) < 1e-9)
j20 = margins.index(I["margin"])
d_margin = base_row[j20] - base_row[j20 - 1]
d_mult = base_row[j20] - next(r for r in grid if abs(r[0] - I["mult"] - 0.25) < 1e-9)[j20]
# overstated SDE: price set on reported margin, but true margin is 4 points lower
true_m = I["margin"] - 0.04
cf_true = I["rev"] * (1 + I["growth"]) * true_m - I["salary"] - I["rev"] * (1 + I["growth"]) * I["capex"]
dscr_overstated = cf_true / ds[0]
eq = price * I["eq_pct"]
fees = loan * I["fees"]
uses = [["Purchase price", usd(price)], ["SBA guarantee + closing costs (assumed)", usd(fees)], ["Working-capital injection", usd(I["wc"])],
        ["Other transaction costs (legal, QoE)", usd(I["other_costs"])], ["**Total uses**", f"**{usd(price + fees + I['wc'] + I['other_costs'])}**"]]
sources_t = [["SBA 7(a) loan", usd(loan), pc(I["sba_pct"]) + " of price"], ["Seller note", usd(price * I["sn_pct"]), pc(I["sn_pct"]) + " of price"],
             ["Buyer cash (equity + costs)", usd(cash_in), "equity " + usd(eq) + " + costs"],
             ["**Total sources**", f"**{usd(loan + price * I['sn_pct'] + cash_in)}**", ""]]

chart = sc.grouped_hbar([f"Year {i}" for i in range(1, 6)], {"Cash flow available for debt service": [round(v) for v in cfads],
                                                            "Total debt service": [round(v) for v in ds]},
                        fmt=lambda v: f"${v / 1000:,.0f}k", label_w=70, width=640)

spec = {
    "meta": {"title": "Acquisition Screening Memo: Sunbelt Comfort Plumbing & Air (fictional)",
             "subtitle": "Can an SBA-financed purchase of a $2.4M-revenue plumbing and HVAC contractor in Arizona service its debt, and what would break it?",
             "doc_type": "Financial model + screening memo", "prepared_for": "Sample deliverable (portfolio)", "prepared_by": "Project Cashflow research desk",
             "date": "November 2026", "scope": "Companion workbook: Acquisition_Screening_Model_SAMPLE.xlsx (177 live formulas)",
             "banner": "SAMPLE DELIVERABLE: fictional company and illustrative operating figures; financing context from public sources. Not investment, lending or valuation advice.",
             "accent": "#1f3a5f", "model_outputs": True,
             "cover_footer": "All numbers in this memo are read directly from the recalculated companion workbook. Change any blue input there and the model updates."},
    "summary": {
        "headline": f"At {x(I['mult'])} SDE ({usd(price)}), the illustrative deal covers year-1 debt service {x(dscr1)}, comfortably above a {x(thr)} lender threshold. Coverage falls to {x(worst)} at 4.0x with a 16% margin.",
        "bullets": [
            f"Structure: {pc(I['sba_pct'])} SBA 7(a) loan ({usd(loan)} at {pc(I['rate'])} over {I['term']} years), {pc(I['sn_pct'])} seller note, {pc(I['eq_pct'])} buyer equity. The buyer puts in {usd(cash_in)} including costs and working capital.",
            f"Year 1: cash flow available for debt service {usd(cfads[0])} against debt service of {usd(ds[0])}, leaving {usd(cash1)} to the buyer ({pc(coc1)} cash-on-cash).",
            f"Cumulative cash to the buyer turns positive in year {payback}. The pre-tax 5-year equity IRR of {pc(irr)} ({x(moic)} MOIC) reflects high leverage and an exit at the entry multiple. Treat it as an upper bound, not a forecast.",
            f"Coverage falls below the {x(thr)} threshold in {len(fails)} of 35 sensitivity cases ({fail_text}). If the seller's SDE is overstated by 4 points and the price was set on it, year-1 DSCR drops from {x(dscr1)} to {x(dscr_overstated)}. Verifying SDE is the most important diligence task.",
        ],
        "kpis": [{"label": "Purchase price", "value": k(price), "note": f"{x(I['mult'])} trailing SDE of {k(sde)}"},
                 {"label": "Year-1 DSCR", "value": x(dscr1), "note": f"threshold {x(thr)} (assumed)"},
                 {"label": "Year-1 cash to buyer", "value": k(cash1), "note": "after all debt service"},
                 {"label": "Buyer cash at close", "value": k(cash_in), "note": "equity + costs + working capital"}],
    },
    "sections": [
        {"title": "Deal and financing structure", "blocks": [
            {"type": "p", "text": f"The target is a fictional Arizona plumbing and HVAC contractor with {usd(I['rev'])} of trailing revenue and a {pc(I['margin'])} SDE margin. Arizona was chosen because it ranks second on the state scorecard in our market sample, with employment in the industry up 36.9% from 2017 to 2022 [S5]. The purchase multiple of {x(I['mult'])} sits slightly above the 2.7x average cash-flow multiple BizBuySell reported for all small businesses sold in Q2 2026 [S1]. Trades with recurring maintenance revenue often command more."},
            {"type": "two_col", "left": [{"type": "table", "columns": ["Uses", "$"], "rows": uses, "align": ["l", "r"], "caption": "Uses of funds", "sheet": "Uses"}],
             "right": [{"type": "table", "columns": ["Sources", "$", "Note"], "rows": sources_t, "align": ["l", "r", "l"], "caption": "Sources of funds", "sheet": "Sources of funds"}]},
            {"type": "note", "text": f"The SBA rate is assumed at prime ({pc(I['prime'])}) plus {pc(I['spread'])}. SBA caps variable-rate 7(a) loans above $350,000 at base rate + 3.0% [S2, S3, S4]. Guarantee fees, closing costs and the 10-year term are assumptions to confirm with a lender."},
        ]},
        {"title": "Debt service coverage over five years", "blocks": [
            {"type": "chart", "svg": chart, "caption": "Cash flow available for debt service vs total debt service, years 1–5",
             "source": "Companion workbook, Model sheet. Revenue +5% a year, GM cost +3% a year, capex 1.5% of revenue (illustrative inputs)."},
            {"type": "table", "columns": ["", "Year 1", "Year 2", "Year 3", "Year 4", "Year 5"],
             "rows": [["Cash flow available for debt service"] + [k(v) for v in cfads], ["Total debt service"] + [k(v) for v in ds],
                      ["DSCR"] + [x(v) for v in yr("DSCR (x)")], ["Cash to buyer after debt service"] + [k(v) for v in cash]],
             "align": ["l", "r", "r", "r", "r", "r"], "caption": "Five-year coverage summary", "source": "Companion workbook, Model sheet.", "sheet": "Coverage"},
        ]},
        {"title": "What breaks the deal", "blocks": [
            {"type": "p", "text": f"The grid below recomputes price, loan and year-1 debt service for every combination of purchase multiple and SDE margin. Bold cells fall below the {x(thr)} threshold."},
            {"type": "table", "columns": ["Multiple \\ SDE margin"] + [f"{m * 100:.0f}%" for m in margins], "rows": t_sens,
             "align": ["l", "r", "r", "r", "r", "r"], "caption": "Year-1 DSCR sensitivity", "source": "Companion workbook, Sensitivity sheet.", "sheet": "DSCR sensitivity"},
            {"type": "callout", "title": "So what", "text": f"At {x(I['mult'])}, each 2-point drop in SDE margin removes about {d_margin:.2f}x of coverage, and each extra 0.25x of price removes about {d_mult:.2f}x. The dangerous case is both at once: a price set on an overstated SDE. If true SDE is 4 points below the reported figure, year-1 DSCR falls to {x(dscr_overstated)} even at the agreed price. Rebuild SDE from bank statements and tax returns before negotiating price."},
        ]},
        {"title": "Diligence questions this model raises", "blocks": [
            {"type": "bullets", "items": [
                "**Earnings quality:** Do tax returns and bank deposits support the SDE? Which add-backs are owner perks versus real operating costs?",
                "**Recurring revenue:** How many active maintenance agreements are there, at what renewal rate and price? This drives both risk and the defensible multiple.",
                "**People:** Who holds the contractor license, and how does it transfer on a change of ownership? What are technician tenure and pay relative to the state's payroll per employee (Arizona: $67,984 in 2022) [S5]?",
                "**Customer concentration:** What share of revenue comes from builders or property managers rather than homeowners?",
                "**Seller transition:** What length of seller transition and what seller-note terms (standby, subordination) will the lender accept?",
            ]},
        ]},
    ],
    "methodology": ["A five-year annual projection: revenue × SDE margin, less a general-manager cost (the buyer is not assumed to work in the business) and maintenance capex, gives cash flow available for debt service. SBA and seller-note payments use level annual amortisation. Equity cash flows include exit proceeds at the entry multiple, net of remaining debt. Taxes are excluded."],
    "limitations": ["The company and all operating figures are fictional. Financing terms are simplified (annual rather than monthly amortisation; fees paid in cash). IRR is pre-tax and very sensitive to the exit multiple and leverage. This sample illustrates a screening workflow and is not investment, lending or valuation advice."],
    "sources": [
        {"id": "S1", "publisher": "BizBuySell", "title": "Insight Report (Q2 2026 average cash-flow multiple 2.7; median cash flow $155,921)", "url": "https://www.bizbuysell.com/insight-report/", "accessed": "2026-11-28"},
        {"id": "S2", "publisher": "Bankrate", "title": "SBA loan rates: maximum 7(a) spreads by loan size", "url": "https://www.bankrate.com/loans/small-business/sba-loan-rates/", "accessed": "2026-11-28"},
        {"id": "S3", "publisher": "Federal Register", "title": "SBA 7(a) alternative base rates (Feb 10, 2026; doc. 2026-02660)", "url": "https://www.govinfo.gov/content/pkg/FR-2026-02-10/html/2026-02660.htm", "accessed": "2026-11-28"},
        {"id": "S4", "publisher": "NerdWallet", "title": "SBA loan rates (prime rate used: 7.00%)", "url": "https://nerdwallet.com/business/loans/learn/sba-loan-rates", "accessed": "2026-11-28"},
        {"id": "S5", "publisher": "U.S. Census Bureau", "title": "County Business Patterns 2017 and 2022, NAICS 238220, Arizona (see Sample 2)", "url": "https://www2.census.gov/programs-surveys/cbp/datasets/2022/cbp22st.zip", "accessed": "2026-11-28"},
    ],
}

if __name__ == "__main__":
    import json
    (HERE / "spec.json").write_text(json.dumps(spec, indent=1))
    print(render(spec, HERE / "output" / "Acquisition_Screening_Memo_SAMPLE"))
    print("fails", fails)
