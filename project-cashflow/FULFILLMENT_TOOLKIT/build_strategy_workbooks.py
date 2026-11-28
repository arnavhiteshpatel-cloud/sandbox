#!/usr/bin/env python3
"""Build the strategy workbooks (formula-driven, recalculated):
  BUSINESS_MODEL_COMPARISON.xlsx   — weighted scoring of 12 models + horizon economics (3 scenarios × 5 horizons)
  PRICING_AND_UNIT_ECONOMICS.xlsx  — per-offer unit economics, break-even customers, pilot economics
  PERSONAL_TIME_REQUIREMENTS.xlsx  — responsibility matrix with minutes per activity and monthly totals
Scores and assumptions are blue inputs with the evidence they rest on in an adjacent column.
"""
from __future__ import annotations

import glob
import subprocess
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule, ColorScaleRule
from openpyxl.styles import Alignment, Font, PatternFill

ROOT = Path(__file__).resolve().parents[1]
F = "Arial"
HF = PatternFill("solid", fgColor="1F3A5F"); H = Font(name=F, bold=True, color="FFFFFF")
B = Font(name=F, bold=True); N = Font(name=F); BLUE = Font(name=F, color="0000FF"); GRN = Font(name=F, color="008000")
T = Font(name=F, size=14, bold=True, color="1F3A5F"); S = Font(name=F, size=9, italic=True, color="666666")
W = Alignment(wrap_text=True, vertical="top"); Y = PatternFill("solid", fgColor="FFF9DB"); G = PatternFill("solid", fgColor="D1E7DD")
USD = '$#,##0;($#,##0);"-"'; PCT = '0%'; ONE = '0.0'


def recalc(path: Path) -> str:
    r = subprocess.run([sys.executable, glob.glob("/root/.claude/skills/synced/*/xlsx/scripts/recalc.py")[0], str(path), "90"], capture_output=True, text=True)
    return r.stdout.strip().replace("\n", " ")[:300]


def hdr(ws, row, cols, widths):
    for j, (c, w) in enumerate(zip(cols, widths), 1):
        x = ws.cell(row, j, c); x.font = H; x.fill = HF; x.alignment = W
        ws.column_dimensions[x.column_letter].width = w


# ------------------------------------------------------------------ models + evidence-based scores (0–10)
CRIT = [("Demonstrated buyer demand", 25), ("Personal-hour efficiency", 25), ("Probability of covering Claude + time", 20),
        ("Speed to first payment", 10), ("Recurring revenue potential", 10), ("Fulfillment automation", 5), ("Startup expense & risk (10 = lowest)", 5)]
MODELS = [
    ("M1", "Grant funder research → 'Peer Funder Map' (nonprofits)", [5, 6, 5, 4, 4, 8, 9],
     "Paid research-only grant posts exist ($350–500, indexed) and catalog sellers charge $50–600, but only ~1–3 research-only posts/month are visible; Candid's free AI fundraising assistant (Aug 2026) and free Premium for sub-$1M orgs undercut the core value; ~80% of grant-paying foundations are invitation-only; realistic owner time 2–4 h/sale (RED_TEAM_REVIEW.md). Pipeline built and verified (782 AZ foundations, 7,570 grants)."),
    ("M2", "Verified business research desk (competitor packs, local market / industry / acquisition briefs) on Upwork", [7, 6, 5, 7, 3, 7, 9],
     "Upwork indexes ~1,516 market-research and ~117 competitive-analyst jobs (~9× grant-research volume; RED_TEAM_REVIEW.md); posts $200–1,000; PPH sellers with 100–600 reviews at $140–490. AI substitutes (€12–19 self-serve, ReportLoom $349) set a low floor, so win on verification, speed and decision-specific analysis. Closest to the owner's demonstrated acquisition-research skill (owner can verify)."),
    ("M3", "White-label research for marketing agencies (outreach)", [3, 6, 3, 3, 8, 7, 10],
     "68 agencies found: 0 open paid research jobs, 7 hire freelancers for research; Forrester: <10% of agencies monetise AI services; cold-email replies 0.5–3.4%."),
    ("M4", "Recurring competitive monitoring subscriptions", [3, 6, 3, 3, 10, 8, 8],
     "Proven $100–500/mo spend is for software (Visualping, Competely, Instrumentl); done-for-you monitors show no reviews; buyers build their own with Claude/n8n (Reddit); monthly human synthesis needed per client."),
    ("M5", "Business-broker sell-side documents (CIM / teaser / buyer lists)", [5, 4, 3, 3, 7, 6, 9],
     "CIM writing $1,500 flat (WebAcquisition), 10–40 h per CIM (BizBen); Deal Memo/PrivSource sell to brokers; no open posts → cold outreach; conflict of interest with owner's acquisition initiative."),
    ("M6", "Acquisition target lists for searchers (ETA)", [5, 6, 4, 5, 6, 7, 8],
     "SearchFunder buyers pay $199–500+ per target list (channels); deal-sourcing services $925–10,500/mo; but $39 VA trials and $49–299/mo AI tools undercut; many searcher posts unpaid/success-fee."),
    ("M7", "SBA / bank business plans with projections", [8, 3, 4, 5, 2, 6, 9],
     "High demand (Freelancer live $250–750 briefs; Upwork $1,600–3,950 tiers; 15+ Fiverr gigs) but extreme supply; ~3 h owner time per sale; lender-facing stakes."),
    ("M8", "Custom financial models (Upwork / eFinancialModels)", [6, 4, 4, 5, 3, 5, 9],
     "Upwork $1,000 carve-out model + bank deck (Nov 7, indexed); owner must defend the model's logic in calls; credential expectations."),
    ("M9", "Digital products (spreadsheet templates, toolkits)", [3, 7, 2, 2, 4, 8, 8],
     "44–83% of new Gumroad paid listings have zero ratings; est. 50–85% chance of no sale in 90 days without an audience (products_datasets_notes)."),
    ("M10", "Datasets / data products", [2, 6, 2, 2, 5, 8, 7],
     "No buyer evidence for new sellers; ToS/database-rights limits on scraped data; only custom per-buyer lists are viable (→ M6)."),
    ("M11", "Niche RFP / tender digest subscription", [4, 7, 3, 3, 9, 8, 8],
     "Bid-alert SaaS at $36–299/mo with public tiers; competes with software and free APEX Accelerator Bid Match; low value per subscriber; slow ramp; would need a new data pipeline (SAM.gov key, state portals)."),
    ("M12", "General data-services freelancing (v1: PDF→Excel, cleanup, small fixes)", [7, 4, 4, 7, 4, 7, 8],
     "Many small jobs but Freelancer median 116 bids; $15–50 typical budgets (v1 research); low per-job value."),
]

# Economics per model: (price per sale, platform/processing fee %, sales per month by scenario for horizons, hours per sale,
#                      acquisition hours per month, recurring revenue per month by scenario & horizon, other cost per month)
HORIZONS = ["First 7 days", "First 30 days", "Month 2", "Month 3", "Month 6 (stabilised)"]
SCEN = ["Conservative", "Base", "Optimistic"]
# sales per horizon (conservative, base, optimistic) ; recurring $ per horizon
ECON = {
    "M1": dict(price=249, fee=0.15, hps=2.5, acq=[1.5, 3, 3, 3, 2.5], cost=[15, 15, 0, 0, 0],
               sales={"Conservative": [0, 0, 0, 0.5, 1], "Base": [0, 0.5, 1, 1.5, 2], "Optimistic": [0, 1, 2, 3, 4]},
               rec={"Conservative": [0, 0, 0, 0, 0], "Base": [0, 0, 0, 0, 79], "Optimistic": [0, 0, 0, 79, 158]}, rec_hours=0.75),
    "M2": dict(price=249, fee=0.15, hps=2.5, acq=[1.5, 4, 3.5, 3.5, 3], cost=[15, 15, 0, 0, 0],
               sales={"Conservative": [0, 0, 0.5, 1, 1.5], "Base": [0, 1, 1.5, 2.5, 3.5], "Optimistic": [0, 2, 3, 4.5, 6]},
               rec={"Conservative": [0, 0, 0, 0, 0], "Base": [0, 0, 0, 0, 125], "Optimistic": [0, 0, 125, 250, 375]}, rec_hours=1.0),
    "M3": dict(price=199, fee=0.03, hps=1.5, acq=[2, 5, 3, 3, 2], cost=[0, 0, 0, 0, 0],
               sales={"Conservative": [0, 0, 0, 0, 1], "Base": [0, 0, 0.5, 1, 2], "Optimistic": [0, 0.5, 1.5, 3, 5]},
               rec={"Conservative": [0, 0, 0, 0, 0], "Base": [0, 0, 0, 0, 250], "Optimistic": [0, 0, 0, 250, 750]}, rec_hours=1.5),
    "M5": dict(price=900, fee=0.03, hps=4.0, acq=[2, 5, 3, 3, 2], cost=[0, 0, 0, 0, 0],
               sales={"Conservative": [0, 0, 0, 0, 0.5], "Base": [0, 0, 0.3, 0.5, 1], "Optimistic": [0, 0.5, 1, 1.5, 2.5]},
               rec={"Conservative": [0, 0, 0, 0, 0], "Base": [0, 0, 0, 0, 0], "Optimistic": [0, 0, 0, 0, 0]}, rec_hours=0),
    "M7": dict(price=500, fee=0.13, hps=3.0, acq=[1.5, 4, 3, 3, 2.5], cost=[15, 15, 0, 0, 0],
               sales={"Conservative": [0, 0, 0.3, 0.5, 1], "Base": [0, 0.5, 1, 1.5, 2], "Optimistic": [0, 1, 2, 3, 4]},
               rec={"Conservative": [0, 0, 0, 0, 0], "Base": [0, 0, 0, 0, 0], "Optimistic": [0, 0, 0, 0, 0]}, rec_hours=0),
    "M12": dict(price=60, fee=0.13, hps=1.0, acq=[2, 6, 5, 4, 4], cost=[15, 15, 0, 0, 0],
                sales={"Conservative": [0, 0.5, 1, 1.5, 2], "Base": [0, 1.5, 3, 4, 5], "Optimistic": [0.5, 3, 5, 7, 9]},
                rec={"Conservative": [0, 0, 0, 0, 0], "Base": [0, 0, 0, 0, 60], "Optimistic": [0, 0, 0, 60, 180]}, rec_hours=0.5),
}
ADMIN_H = [0.5, 1, 1, 1, 1]  # admin, payments, tracking per horizon
P_ZERO_30D = {"M1": 0.7, "M2": 0.55, "M3": 0.85, "M5": 0.85, "M7": 0.7, "M12": 0.45}


def build_comparison() -> str:
    wb = Workbook()
    sc = wb.active; sc.title = "Scores"
    sc["A1"] = "Business model comparison — weighted score (owner's weights)"; sc["A1"].font = T
    sc["A2"] = "Scores 0–10 are judgements anchored in the evidence column (research/v2). Edit blue cells; totals and rank recalculate."; sc["A2"].font = S
    cols = ["ID", "Model"] + [c for c, _ in CRIT] + ["Weighted score (0–10)", "Rank", "Evidence behind the scores"]
    hdr(sc, 4, cols, [6, 44] + [12] * len(CRIT) + [12, 7, 90])
    sc.cell(3, 2, "Weight →").font = B
    for j, (_, w) in enumerate(CRIT, 3):
        c = sc.cell(3, j, w / 100); c.number_format = PCT; c.font = BLUE
    n = len(MODELS)
    for i, (mid, name, scores, ev) in enumerate(MODELS, 5):
        sc.cell(i, 1, mid).font = B; sc.cell(i, 2, name).font = N
        for j, v in enumerate(scores, 3):
            x = sc.cell(i, j, v); x.font = BLUE
        last = 2 + len(CRIT)
        L = lambda k: sc.cell(3, k).column_letter
        f = "=" + "+".join(f"{L(k)}{i}*{L(k)}$3" for k in range(3, last + 1))
        sc.cell(i, last + 1, f).number_format = '0.00'
        sc.cell(i, last + 2, f"=RANK({sc.cell(i, last + 1).coordinate},${sc.cell(5, last + 1).column_letter}$5:${sc.cell(5, last + 1).column_letter}${4 + n})")
        e = sc.cell(i, last + 3, ev); e.alignment = W; e.font = Font(name=F, size=9)
    sc.conditional_formatting.add(f"{sc.cell(5, 3 + len(CRIT)).coordinate}:{sc.cell(4 + n, 3 + len(CRIT)).coordinate}",
                                  ColorScaleRule(start_type="min", start_color="F8D7DA", mid_type="percentile", mid_value=50, mid_color="FFF9DB", end_type="max", end_color="D1E7DD"))
    sc.freeze_panes = "C5"
    r = 5 + n + 1
    sc.cell(r, 1, "Decision").font = B
    sc.cell(r, 2, "PRIMARY = M2 (highest weighted score after red-team evidence). FALLBACK = M1 Peer Funder Map: not the 2nd-highest raw score, but the only runner-up that (a) reuses the same engine, samples and channel, (b) has priced deliverable-level posts, and (c) can be tested inside the same 14 days (M4/M11 score higher only via assumed recurring revenue with weak demand evidence). Switch criteria in FOURTEEN_DAY_VALIDATION_PLAN.md.").alignment = W

    ec = wb.create_sheet("Economics")
    ec["A1"] = "Horizon economics — economic profit = revenue − fees − other costs − $200 Claude − $15 × personal hours"; ec["A1"].font = T
    ec["A2"] = "Sales per period are ASSUMPTIONS (blue), not observations; 'First 7 days' and 'First 30 days' prorate the $200 subscription (7/30 and 30/30). Replace with tracker actuals after day 14."; ec["A2"].font = S
    ec["A3"] = "Claude $/month"; ec["B3"] = 200; ec["B3"].font = BLUE
    ec["C3"] = "$/hour of owner time"; ec["D3"] = 15; ec["D3"].font = BLUE
    cols = ["Model", "Scenario", "Horizon", "Sales (n)", "Price per sale", "Recurring $", "Gross revenue", "Fee %", "Fees", "Other costs",
            "Hours: fulfilment", "Hours: acquisition", "Hours: admin", "Total hours", "Net before Claude", "Claude (prorated)", "Economic profit", "$ / hour after Claude", "P(zero revenue in first 30 days)"]
    hdr(ec, 5, cols, [40, 13, 18, 9, 10, 11, 12, 7, 9, 10, 10, 11, 9, 10, 12, 11, 13, 12, 14])
    r = 6
    names = {m[0]: m[1] for m in MODELS}
    for mid, e in ECON.items():
        for s in SCEN:
            for h, hz in enumerate(HORIZONS):
                ec.cell(r, 1, f"{mid} {names[mid]}"); ec.cell(r, 2, s); ec.cell(r, 3, hz)
                ec.cell(r, 4, e["sales"][s][h]).font = BLUE
                ec.cell(r, 5, e["price"]).font = BLUE; ec.cell(r, 5).number_format = USD
                ec.cell(r, 6, e["rec"][s][h]).font = BLUE; ec.cell(r, 6).number_format = USD
                ec.cell(r, 7, f"=D{r}*E{r}+F{r}").number_format = USD
                ec.cell(r, 8, e["fee"]).font = BLUE; ec.cell(r, 8).number_format = PCT
                ec.cell(r, 9, f"=G{r}*H{r}").number_format = USD
                ec.cell(r, 10, e["cost"][h]).font = BLUE; ec.cell(r, 10).number_format = USD
                ec.cell(r, 11, f"=D{r}*{e['hps']}+IF(F{r}>0,F{r}/99*{e['rec_hours']},0)").number_format = ONE
                ec.cell(r, 12, e["acq"][h]).font = BLUE
                ec.cell(r, 13, ADMIN_H[h]).font = BLUE
                ec.cell(r, 14, f"=K{r}+L{r}+M{r}").number_format = ONE
                ec.cell(r, 15, f"=G{r}-I{r}-J{r}").number_format = USD
                pr = 7 / 30 if h == 0 else 1
                ec.cell(r, 16, f"=$B$3*{pr:.4f}").number_format = USD
                ec.cell(r, 17, f"=O{r}-P{r}-$D$3*N{r}").number_format = USD
                ec.cell(r, 18, f'=IF(N{r}=0,"n/a",(O{r}-P{r})/N{r})').number_format = '$0.00'
                if h == 1:
                    ec.cell(r, 19, P_ZERO_30D[mid] if s == "Base" else (min(0.95, P_ZERO_30D[mid] + 0.2) if s == "Conservative" else max(0.1, P_ZERO_30D[mid] - 0.25))).number_format = PCT
                    ec.cell(r, 19).font = BLUE
                r += 1
    ec.conditional_formatting.add(f"Q6:Q{r - 1}", CellIsRule(operator="greaterThan", formula=["0"], fill=G))
    ec.conditional_formatting.add(f"Q6:Q{r - 1}", CellIsRule(operator="lessThan", formula=["0"], fill=PatternFill("solid", fgColor="F8D7DA")))
    ec.freeze_panes = "D6"
    ec.auto_filter.ref = f"A5:S{r - 1}"

    nz = wb.create_sheet("No-customer case")
    nz["A1"] = "If no customers are acquired"; nz["A1"].font = T
    rows = [("14-day validation: owner hours (setup + approvals + applications)", 9, "PERSONAL_TIME_REQUIREMENTS.xlsx → Validation"),
            ("Cash spent (Upwork Connects cap)", 30, "≤ $50 budget"), ("Claude subscription", 0, "Already committed for other businesses — not incremental to this test"),
            ("Economic cost of the test", "=B3*15+B4", "Owner time at $15/h + cash"), ]
    for i, (a, b, c) in enumerate(rows, 3):
        nz.cell(i, 1, a); x = nz.cell(i, 2, b); x.number_format = USD if i != 3 else ONE; nz.cell(i, 3, c).font = S
        if not str(b).startswith("="):
            x.font = BLUE
    nz["A8"] = "Interpretation: the downside of running the 14-day test is ≈ $165 of time-and-cash; the infrastructure (engine, QC, samples, data pipeline) is retained for the fallback or a later restart."
    nz["A8"].alignment = W
    nz.column_dimensions["A"].width = 62; nz.column_dimensions["B"].width = 14; nz.column_dimensions["C"].width = 70
    out = ROOT / "BUSINESS_MODEL_COMPARISON.xlsx"
    wb.save(out)
    return recalc(out)


# ------------------------------------------------------------------ pricing & unit economics
OFFERS = [  # name, price, channel fee, processing, api_cost, revision_prob, revision_minutes, minutes by activity (scope, review/QA, comms, delivery, admin)
    ("PRIMARY: Competitor Intelligence Pack (5 competitors) — marketplace launch", 149, 0.15, 0.0, 2.0, 0.35, 30, [15, 60, 30, 5, 10]),
    ("PRIMARY: Competitor Intelligence Pack — after 5 reviews", 199, 0.15, 0.0, 2.0, 0.35, 30, [15, 60, 30, 5, 10]),
    ("PRIMARY: Custom local market / industry brief", 299, 0.15, 0.0, 3.0, 0.35, 40, [20, 75, 35, 5, 10]),
    ("PRIMARY: Custom research job via proposal (posted budget $200–1,000; median assumed)", 400, 0.15, 0.0, 3.0, 0.40, 45, [25, 90, 45, 5, 10]),
    ("FALLBACK: Peer Funder Map — Starter (15 funders, 3 peers)", 149, 0.15, 0.0, 1.0, 0.25, 25, [15, 60, 25, 5, 10]),
    ("FALLBACK: Peer Funder Map — Standard (30 funders, 5 peers, calendar)", 249, 0.15, 0.0, 2.0, 0.30, 30, [20, 90, 30, 5, 10]),
    ("FALLBACK: Peer Funder Map — Premium (50 funders, fit notes on top 10)", 399, 0.15, 0.0, 3.0, 0.30, 40, [25, 120, 35, 5, 10]),
    ("Repeat: quarterly refresh / 6-month funder refresh", 99, 0.15, 0.0, 1.0, 0.10, 15, [5, 30, 10, 5, 5]),
]


def build_pricing() -> str:
    wb = Workbook()
    ws = wb.active; ws.title = "Unit economics"
    ws["A1"] = "Pricing and unit economics per offer"; ws["A1"].font = T
    ws["A2"] = "Blue = assumption. Upwork's freelancer fee is 0–15% per contract (assume 10%); PPH 20% on the first £250 per buyer (enter 0.2 for PPH sales); direct sales ~3% card processing. API cost = Claude API usage for client-file processing (covered by Ultra's monthly API credit)."; ws["A2"].font = S; ws["A2"].alignment = W
    ws["A3"] = "Owner $/hour"; ws["B3"] = 15; ws["B3"].font = BLUE
    cols = ["Offer", "Price", "Platform fee %", "Processing %", "API cost $", "Revision probability", "Revision minutes", "Scoping min", "Review/QA min",
            "Client comms min", "Delivery min", "Admin min", "Expected minutes / sale", "Net $ / sale", "Effective $/hour", "Contribution after $15/h", "Sales to cover $200 + this offer's time"]
    hdr(ws, 5, cols, [46, 9, 9, 9, 9, 10, 10, 9, 9, 9, 9, 9, 11, 10, 11, 12, 14])
    for i, (name, price, fee, proc, api, rp, rm, mins) in enumerate(OFFERS, 6):
        ws.cell(i, 1, name).font = B if not name.startswith("FALLBACK") else N
        for j, v in enumerate([price, fee, proc, api, rp, rm] + mins, 2):
            c = ws.cell(i, j, v); c.font = BLUE
        ws.cell(i, 2).number_format = USD; ws.cell(i, 3).number_format = PCT; ws.cell(i, 4).number_format = PCT; ws.cell(i, 5).number_format = '$0.00'; ws.cell(i, 6).number_format = PCT
        ws.cell(i, 13, f"=SUM(H{i}:L{i})+F{i}*G{i}").number_format = '0'
        ws.cell(i, 14, f"=B{i}*(1-C{i}-D{i})-E{i}").number_format = '$0.00'
        ws.cell(i, 15, f"=N{i}/(M{i}/60)").number_format = '$0.00'
        ws.cell(i, 16, f"=N{i}-$B$3*M{i}/60").number_format = '$0.00'
        ws.cell(i, 17, f"=IF(P{i}<=0,\"never\",200/P{i})").number_format = '0.0'
    r = 6 + len(OFFERS) + 1
    ws.cell(r, 1, "Break-even calculator (edit the mix)").font = B
    ws.cell(r + 1, 1, "Competitor packs @ $199 per month"); ws.cell(r + 1, 2, 1).font = BLUE
    ws.cell(r + 2, 1, "Custom proposal jobs (~$400) per month"); ws.cell(r + 2, 2, 1).font = BLUE
    ws.cell(r + 3, 1, "Peer Funder Maps (Standard $249) per month"); ws.cell(r + 3, 2, 1).font = BLUE
    ws.cell(r + 4, 1, "Acquisition + admin hours per month (proposals ~6 min each + logging)"); ws.cell(r + 4, 2, 4).font = BLUE
    ws.cell(r + 5, 1, "Economic profit / month")
    ws.cell(r + 5, 2, f"=B{r+1}*P7+B{r+2}*P9+B{r+3}*P11-200-$B$3*B{r+4}").number_format = USD
    ws.cell(r + 5, 2).font = B
    ws.cell(r + 6, 1, "Total owner hours / month")
    ws.cell(r + 6, 2, f"=(B{r+1}*M7+B{r+2}*M9+B{r+3}*M11)/60+B{r+4}").number_format = ONE
    ws.cell(r + 7, 1, "Gross revenue / month")
    ws.cell(r + 7, 2, f"=B{r+1}*B7+B{r+2}*B9+B{r+3}*B11").number_format = USD

    pil = wb.create_sheet("Pilot offers")
    pil["A1"] = "Pilot (first-purchase) options — which reduces buyer risk at acceptable cost"; pil["A1"].font = T
    hdr(pil, 3, ["Pilot", "Price", "Owner minutes", "Net after fees", "Economic result of the pilot", "Converts to", "Verdict"], [44, 9, 12, 12, 16, 40, 40])
    pilots = [("2-competitor mini pack (marketplace entry)", 79, 75, 0.85, "5-competitor pack $149–199; custom brief $299", "RECOMMENDED: Upwork Catalog / Fiverr entry tier for first reviews"),
              ("Competitor pack at launch price $149 (first 5 buyers)", 149, 120, 0.85, "Quarterly refresh $99; custom brief", "RECOMMENDED: main offer during validation"),
              ("Paid trial on a posted job (client's stated trial budget, e.g. $100–200)", 150, 150, 0.85, "Follow-on project named in the post", "Accept only when the post states follow-on work"),
              ("Peer Funder Map Starter $149 (fallback)", 149, 115, 0.85, "Standard $249 / 6-month refresh $79", "Fallback track; passive listing + qualifying posts only"),
              ("Free 3-funder or 1-competitor teaser for a warm inbound lead", 0, 30, 0, "Paid pack", "Only for inbound prospects who asked; never unsolicited bulk work")]
    for i, (a, p, m, k, conv, v) in enumerate(pilots, 4):
        pil.cell(i, 1, a).alignment = W; pil.cell(i, 2, p).font = BLUE; pil.cell(i, 2).number_format = USD; pil.cell(i, 3, m).font = BLUE
        pil.cell(i, 4, f"=B{i}*{k}").number_format = USD
        pil.cell(i, 5, f"=D{i}-15*C{i}/60").number_format = USD
        pil.cell(i, 6, conv).alignment = W; pil.cell(i, 7, v).alignment = W
    out = ROOT / "PRICING_AND_UNIT_ECONOMICS.xlsx"
    wb.save(out)
    return recalc(out)


# ------------------------------------------------------------------ personal time / responsibility matrix
ACT = [  # activity, Claude does, owner role, owner minutes per occurrence, occurrences per month (base), notes
    ("Scan Upwork for qualifying research posts (both tracks)", "Searches via the Upwork connector in your daily chat; filters & ranks; drafts proposals", "Review shortlist", 5, 20, "Requires your Upwork login (connector); no unattended polling"),
    ("Submit proposals", "Tailored draft + attached sample", "Edit, approve, submit", 6, 20, "Upwork rules: a human submits"),
    ("Reply to buyer messages / interviews", "Drafts replies, scope confirmation, quotes", "Approve + send; occasional call", 10, 6, "You own the client relationship"),
    ("Scoping / intake", "Converts answers to brief.json, flags gaps", "Confirm scope", 10, 3, ""),
    ("Research, analysis, writing, charts, workbook", "Runs the pipeline end to end (subagents in parallel)", "None", 0, 3, "Claude Code session you start"),
    ("Automated QC + independent AI review", "qc.py, recalc, fresh-context reviewer", "None", 0, 3, ""),
    ("Human review gates (spot-check sources & numbers; grant line: access-status checks)", "Prepares a checklist with links", "Do the checks", 60, 3, "Cannot be automated: accountability. Grant maps: 2–4 min per funder site check (Claude pre-checks)"),
    ("Deliver + delivery note", "Drafts note, packages files", "Send", 5, 3, ""),
    ("Revisions", "Implements changes, re-runs QC", "Approve", 15, 1, ""),
    ("Repeat-client refreshes", "Re-runs the pack with 'what changed'", "Skim + send", 20, 0.5, ""),
    ("Payments, platform admin, logging", "Updates tracker from your notes", "Withdrawals", 15, 1, "Banking requires you"),
    ("Weekly metrics review", "Computes dashboard, recommends adjustments", "Decide", 10, 4, ""),
]
VALIDATION = [("One-time: Upwork profile + 2 Catalog listings + 2 Fiverr gigs (prepared text)", 120),
              ("One-time: connect Upwork to Claude; buy ≤$30 Connects only if gated", 15),
              ("One-time: read the samples + approve offers/pricing", 45),
              ("Days 1–14: approve/submit ~25 proposals (≈6 min each)", 150),
              ("Days 1–14: approve/send ≤5 targeted emails (≈4 min each)", 20),
              ("Days 1–14: buyer conversations (assume 5 × 12 min)", 60),
              ("Days 8–14: deliver 1 paid job (review gates ≈60–90 min)", 90),
              ("Days 1–14: logging + day-7/day-14 reviews", 40)]


def build_time() -> str:
    wb = Workbook()
    ws = wb.active; ws.title = "Responsibility matrix"
    ws["A1"] = "Who does what — and how many of your minutes it takes (primary strategy, base month)"; ws["A1"].font = T
    hdr(ws, 3, ["Activity", "Claude performs independently", "Your role", "Your minutes / occurrence", "Occurrences / month (base)", "Your minutes / month",
                "External access / limits"], [44, 52, 22, 12, 12, 12, 40])
    for i, (a, c, o, m, n, note) in enumerate(ACT, 4):
        ws.cell(i, 1, a).alignment = W; ws.cell(i, 2, c).alignment = W; ws.cell(i, 3, o)
        ws.cell(i, 4, m).font = BLUE; ws.cell(i, 5, n).font = BLUE
        ws.cell(i, 6, f"=D{i}*E{i}"); ws.cell(i, 7, note).alignment = W
    e = 4 + len(ACT)
    ws.cell(e, 1, "Total per month").font = B
    ws.cell(e, 6, f"=SUM(F4:F{e - 1})").font = B
    ws.cell(e + 1, 1, "Total hours per month").font = B
    ws.cell(e + 1, 6, f"=F{e}/60").number_format = ONE; ws.cell(e + 1, 6).font = B
    ws.cell(e + 3, 1, "Cannot be automated (legally or reliably): submitting proposals/messages (platform rules + your identity), accepting contracts and funding terms, the human review gates, payments/withdrawals, signing NDAs.").alignment = W
    v = wb.create_sheet("Validation (14 days)")
    v["A1"] = "Your time during the 14-day validation"; v["A1"].font = T
    hdr(v, 3, ["Activity", "Minutes"], [80, 12])
    for i, (a, m) in enumerate(VALIDATION, 4):
        v.cell(i, 1, a); v.cell(i, 2, m).font = BLUE
    t = 4 + len(VALIDATION)
    v.cell(t, 1, "Total minutes").font = B; v.cell(t, 2, f"=SUM(B4:B{t - 1})").font = B
    v.cell(t + 1, 1, "Total hours").font = B; v.cell(t + 1, 2, f"=B{t}/60").number_format = ONE
    out = ROOT / "PERSONAL_TIME_REQUIREMENTS.xlsx"
    wb.save(out)
    return recalc(out)


if __name__ == "__main__":
    for fn in (build_comparison, build_pricing, build_time):
        print(fn.__name__, fn())
