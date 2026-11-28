#!/usr/bin/env python3
"""Sample 2 — Market opportunity & acquisition landscape: Plumbing, Heating & AC contractors (NAICS 238220).

Every number is computed here from public U.S. Census Bureau files in data_raw/ (downloaded 2026-11-28),
plus a small number of cited industry facts. Run:  python3 build.py
"""
from __future__ import annotations

import json
import math
import sys
import zipfile
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "FULFILLMENT_TOOLKIT" / "report_engine"))
import svgcharts as sc  # noqa: E402
from render import render  # noqa: E402

RAW = HERE / "data_raw"
ACCESSED = "2026-11-28"
FIPS = {"01": "Alabama", "02": "Alaska", "04": "Arizona", "05": "Arkansas", "06": "California", "08": "Colorado", "09": "Connecticut",
        "10": "Delaware", "11": "District of Columbia", "12": "Florida", "13": "Georgia", "15": "Hawaii", "16": "Idaho", "17": "Illinois",
        "18": "Indiana", "19": "Iowa", "20": "Kansas", "21": "Kentucky", "22": "Louisiana", "23": "Maine", "24": "Maryland",
        "25": "Massachusetts", "26": "Michigan", "27": "Minnesota", "28": "Mississippi", "29": "Missouri", "30": "Montana", "31": "Nebraska",
        "32": "Nevada", "33": "New Hampshire", "34": "New Jersey", "35": "New Mexico", "36": "New York", "37": "North Carolina",
        "38": "North Dakota", "39": "Ohio", "40": "Oklahoma", "41": "Oregon", "42": "Pennsylvania", "44": "Rhode Island",
        "45": "South Carolina", "46": "South Dakota", "47": "Tennessee", "48": "Texas", "49": "Utah", "50": "Vermont", "51": "Virginia",
        "53": "Washington", "54": "West Virginia", "55": "Wisconsin", "56": "Wyoming"}


def cbp(year2: str) -> pd.DataFrame:
    df = pd.read_csv(RAW / f"cbp{year2}_238220.csv", dtype=str)
    df = df[df["lfo"] == "-"].copy()
    for c in ["est", "emp", "ap", "n<5", "n5_9", "n10_19", "n20_49", "n50_99", "n100_249", "n250_499", "n500_999", "n1000"]:
        df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0)
    df["state"] = df["fipstate"].map(FIPS)
    return df.set_index("state")


def ensure_extracts():
    for y in ("17", "22"):
        out = RAW / f"cbp{y}_238220.csv"
        if out.exists():
            continue
        with zipfile.ZipFile(RAW / f"cbp{y}st.zip") as z:
            df = pd.read_csv(z.open(z.namelist()[0]), dtype=str)
        df.columns = [c.strip().lower() for c in df.columns]
        df[df["naics"].str.strip() == "238220"].to_csv(out, index=False)


def permits(year: int) -> pd.Series:
    rows = []
    for line in (RAW / f"bps_st{year}a.txt").read_text().splitlines()[3:]:
        p = line.split(",")
        if len(p) > 7 and p[4].strip() in FIPS.values():
            rows.append((p[4].strip(), int(p[6]), int(p[6]) + int(p[9]) + int(p[12]) + int(p[15])))
    d = pd.DataFrame(rows, columns=["state", "units_1", "units_total"]).set_index("state")
    return d


def main() -> None:
    ensure_extracts()
    a, b = cbp("17"), cbp("22")
    pop = pd.read_csv(RAW / "popest.csv", dtype={"STATE": str})
    pop = pop[pop["SUMLEV"] == 40].set_index("NAME")
    p19, p24 = permits(2019), permits(2024)

    st = pd.DataFrame(index=[s for s in FIPS.values() if s in b.index])
    st["est_2017"], st["est_2022"] = a["est"], b["est"]
    st["emp_2017"], st["emp_2022"] = a["emp"], b["emp"]
    st["payroll_2017_k"], st["payroll_2022_k"] = a["ap"], b["ap"]
    st["est_growth"] = st["est_2022"] / st["est_2017"] - 1
    st["emp_growth"] = st["emp_2022"] / st["emp_2017"] - 1
    st["pay_per_emp_2022"] = st["payroll_2022_k"] * 1000 / st["emp_2022"]
    st["pay_per_emp_2017"] = st["payroll_2017_k"] * 1000 / st["emp_2017"]
    st["pay_per_emp_growth"] = st["pay_per_emp_2022"] / st["pay_per_emp_2017"] - 1
    st["pop_2022"] = pop["POPESTIMATE2022"]
    st["pop_growth_20_24"] = pop["POPESTIMATE2024"] / pop["POPESTIMATE2020"] - 1
    st["est_per_100k"] = st["est_2022"] / st["pop_2022"] * 1e5
    st["est_10_49_2022"] = b["n10_19"] + b["n20_49"]
    st["est_under10_share"] = (b["n<5"] + b["n5_9"]) / b["est"]
    st["permits1_2019"], st["permits1_2024"] = p19["units_1"], p24["units_1"]
    st["permits1_growth"] = st["permits1_2024"] / st["permits1_2019"] - 1
    st["permits_per_1k_pop_2024"] = p24["units_total"] / pop["POPESTIMATE2024"] * 1000

    # Composite opportunity score (transparent weights; z-scores capped at ±2.5, rescaled 0–100)
    W = {"emp_growth": .30, "est_growth": .15, "permits1_growth": .20, "pop_growth_20_24": .15, "log_scale": .20}
    st["log_scale"] = st["est_10_49_2022"].apply(lambda v: math.log10(v + 1))
    z = sum(w * ((st[k] - st[k].mean()) / st[k].std()).clip(-2.5, 2.5) for k, w in W.items())
    st["score"] = ((z - z.min()) / (z.max() - z.min()) * 100).round(0)
    st = st.sort_values("score", ascending=False)
    st["rank"] = range(1, len(st) + 1)

    us = b[b.index.isna()] if b.index.isna().any() else None
    US = {k: st[k].sum() for k in ["est_2017", "est_2022", "emp_2017", "emp_2022", "payroll_2017_k", "payroll_2022_k"]}
    US["est_growth"] = US["est_2022"] / US["est_2017"] - 1
    US["emp_growth"] = US["emp_2022"] / US["emp_2017"] - 1
    US["pay_per_emp_2022"] = US["payroll_2022_k"] * 1000 / US["emp_2022"]
    US["pay_per_emp_2017"] = US["payroll_2017_k"] * 1000 / US["emp_2017"]
    US["est_10_49"] = st["est_10_49_2022"].sum()

    # SUSB 2021 national enterprise-size distribution
    s = pd.read_excel(RAW / "susb21.xlsx", header=2, dtype=str)
    s = s[s["NAICS"].astype(str).str.strip() == "238220"].copy()
    s["Firms"] = pd.to_numeric(s["Firms"]); s["Employment"] = pd.to_numeric(s["Employment"])
    s["Payroll_k"] = pd.to_numeric(s["Annual Payroll\n($1,000)"])
    size = s.set_index("Enterprise Size")
    tot_f, tot_e = size.loc["01: Total", "Firms"], size.loc["01: Total", "Employment"]
    bands = {"<5": ["02: <5 employees"], "5–9": ["03: 5-9 employees"], "10–19": ["04:10-14 employees", "05: 15-19 employees"],
             "20–49": ["07: 20-24 employees", "08: 25-29 employees", "09: 30-34 employees", "10: 35-39 employees", "11: 40-49 employees"],
             "50–99": ["12: 50-74 employees", "13: 75-99 employees"],
             "100–499": ["14: 100-149 employees", "15: 150-199 employees", "16: 200-299 employees", "17: 300-399 employees", "18: 400-499 employees"],
             "500+": ["20: 500-749 employees", "21: 750-999 employees", "22: 1,000-1,499 employees", "23: 1,500-1,999 employees",
                      "24: 2,000-2,499 employees", "25: 2,500-4,999 employees", "26: 5,000+ employees"]}
    bandtab = pd.DataFrame({k: [size.loc[v, "Firms"].sum(), size.loc[v, "Employment"].sum(), size.loc[v, "Payroll_k"].sum()] for k, v in bands.items()},
                           index=["firms", "employment", "payroll_k"]).T
    bandtab["firm_share"] = bandtab["firms"] / tot_f
    bandtab["emp_share"] = bandtab["employment"] / tot_e
    under20 = size.loc["06: <20 employees", "Firms"] / tot_f
    f20_99 = bandtab.loc["20–49", "firms"] + bandtab.loc["50–99", "firms"]
    big = size.loc["26: 5,000+ employees"]

    pct = lambda v, d=1: f"{v * 100:+.{d}f}%"
    pc = lambda v, d=1: f"{v * 100:.{d}f}%"
    money = lambda v: f"${v:,.0f}"
    top12 = st.head(12)
    top15_emp = st.sort_values("emp_growth", ascending=False).head(15)
    top15_perm = st.sort_values("permits1_growth", ascending=False).head(15)
    focus = set(top12.index[:5])

    figs = {}
    figs["emp_growth"] = sc.hbar(list(top15_emp.index), [round(v * 100, 1) for v in top15_emp["emp_growth"]],
                                 fmt=lambda v: f"{v:+.0f}%" if v else "0%", highlight=focus, label_w=150)
    figs["size"] = sc.grouped_hbar(list(bandtab.index), {"Share of firms": [round(v * 100, 1) for v in bandtab["firm_share"]],
                                                          "Share of employment": [round(v * 100, 1) for v in bandtab["emp_share"]]},
                                   fmt=lambda v: f"{v:.0f}%" if v >= 1 else f"{v:.1f}%", label_w=120, vmax=60)
    figs["permits"] = sc.hbar(list(top15_perm.index), [round(v * 100, 1) for v in top15_perm["permits1_growth"]],
                              fmt=lambda v: f"{v:+.0f}%", highlight=focus, label_w=150)
    figs["score"] = sc.hbar(list(top12.index), list(top12["score"]), fmt=lambda v: f"{v:.0f}", highlight=focus, label_w=150, vmax=100)

    S = [
        {"id": "S1", "publisher": "U.S. Census Bureau", "title": "County Business Patterns 2022, state file (cbp22st.zip), NAICS 238220",
         "url": "https://www2.census.gov/programs-surveys/cbp/datasets/2022/cbp22st.zip", "accessed": ACCESSED},
        {"id": "S2", "publisher": "U.S. Census Bureau", "title": "County Business Patterns 2017, state file (cbp17st.zip), NAICS 238220",
         "url": "https://www2.census.gov/programs-surveys/cbp/datasets/2017/cbp17st.zip", "accessed": ACCESSED},
        {"id": "S3", "publisher": "U.S. Census Bureau", "title": "Statistics of U.S. Businesses 2021: firms, establishments, employment and payroll by enterprise size (us_state_naics_detailedsizes_2021.xlsx)",
         "url": "https://www2.census.gov/programs-surveys/susb/tables/2021/us_state_naics_detailedsizes_2021.xlsx", "accessed": ACCESSED},
        {"id": "S4", "publisher": "U.S. Census Bureau", "title": "Annual state population estimates, Vintage 2024 (NST-EST2024-ALLDATA)",
         "url": "https://www2.census.gov/programs-surveys/popest/datasets/2020-2024/state/totals/NST-EST2024-ALLDATA.csv", "accessed": ACCESSED},
        {"id": "S5", "publisher": "U.S. Census Bureau", "title": "Building Permits Survey, annual state totals 2024 (st2024a.txt)",
         "url": "https://www2.census.gov/econ/bps/State/st2024a.txt", "accessed": ACCESSED},
        {"id": "S6", "publisher": "U.S. Census Bureau", "title": "Building Permits Survey, annual state totals 2019 (st2019a.txt)",
         "url": "https://www2.census.gov/econ/bps/State/st2019a.txt", "accessed": ACCESSED},
        {"id": "S7", "publisher": "Capstone Partners", "title": "Residential Services M&A Update (October 2026)",
         "url": "https://capstonepartners.com/insights/report-residential-services-ma-update", "accessed": ACCESSED,
         "note": "Reports the HVAC, Plumbing & Electrical segment at 19.3% of sector M&A"},
        {"id": "S8", "publisher": "PKF O'Donnell & Co.", "title": "U.S. HVAC M&A Industry Update — Summer 2026",
         "url": "https://www.pkfod.com/insights/u-s-hvac-ma-industry-update-summer-2026/", "accessed": ACCESSED,
         "note": "PE-backed consolidators as primary acquirers; average 6x–8x EBITDA for scaled businesses"},
        {"id": "S9", "publisher": "Kroll", "title": "M&A in the Residential HVAC Services Industry and What's Driving Growth",
         "url": "https://kroll.com/en/publications/ma-residential-hvac-services-industry", "accessed": ACCESSED},
        {"id": "S10", "publisher": "Finimize", "title": "Permira is buying into the booming US home services roll-up (Flint Group)",
         "url": "https://finimize.com/content/permira-is-buying-into-the-booming-us-home-services-roll-up", "accessed": ACCESSED},
    ]

    t_us = [["Establishments", f"{US['est_2017']:,.0f}", f"{US['est_2022']:,.0f}", pct(US["est_growth"])],
            ["Paid employees (mid-March)", f"{US['emp_2017']:,.0f}", f"{US['emp_2022']:,.0f}", pct(US["emp_growth"])],
            ["Annual payroll", f"${US['payroll_2017_k'] / 1e6:,.1f}bn", f"${US['payroll_2022_k'] / 1e6:,.1f}bn", pct(US["payroll_2022_k"] / US["payroll_2017_k"] - 1)],
            ["Payroll per employee", money(US["pay_per_emp_2017"]), money(US["pay_per_emp_2022"]), pct(US["pay_per_emp_2022"] / US["pay_per_emp_2017"] - 1)]]
    t_score = [[int(r["rank"]), st_name, f"{r['score']:.0f}", pct(r["emp_growth"]), pct(r["est_growth"]), pct(r["permits1_growth"], 0),
                pct(r["pop_growth_20_24"]), f"{r['est_10_49_2022']:,.0f}", money(r["pay_per_emp_2022"])] for st_name, r in top12.iterrows()]
    t_size = [[k, f"{v.firms:,.0f}", pc(v.firm_share), f"{v.employment:,.0f}", pc(v.emp_share)] for k, v in bandtab.iterrows()]
    leader = top12.index[0]
    bigs = st[st["est_10_49_2022"] >= 800].head(2)
    big_states = " and ".join(f"{n} ({r['est_10_49_2022']:,.0f} such establishments; employment {pct(r['emp_growth'])})" for n, r in bigs.iterrows())
    lr = top12.iloc[0]

    full_rows = [[n, int(r["rank"]), r["score"], int(r["est_2017"]), int(r["est_2022"]), round(r["est_growth"], 4), int(r["emp_2017"]),
                  int(r["emp_2022"]), round(r["emp_growth"], 4), round(r["payroll_2022_k"]), round(r["pay_per_emp_2022"]), int(r["est_10_49_2022"]),
                  round(r["est_under10_share"], 4), int(r["pop_2022"]), round(r["pop_growth_20_24"], 4), int(r["permits1_2019"]), int(r["permits1_2024"]),
                  round(r["permits1_growth"], 4), round(r["est_per_100k"], 1)] for n, r in st.iterrows()]
    full_cols = ["State", "Rank", "Opportunity score", "Establishments 2017", "Establishments 2022", "Est. growth", "Employees 2017",
                 "Employees 2022", "Employee growth", "Payroll 2022 ($000)", "Payroll per employee 2022 ($)", "Establishments 10–49 staff 2022",
                 "Share of establishments <10 staff", "Population 2022", "Population growth 2020–24", "1-unit permits 2019", "1-unit permits 2024",
                 "1-unit permit growth", "Establishments per 100k pop"]

    spec = {
        "meta": {"title": "Plumbing & HVAC Contractors: Market Structure, Growth and Acquisition Landscape",
                 "subtitle": "Where the U.S. plumbing, heating and air-conditioning contracting market (NAICS 238220) is growing, how fragmented it is, and what that means for buyers, brokers and the agencies that market these businesses.",
                 "doc_type": "Market opportunity report", "prepared_for": "Sample deliverable (portfolio)", "prepared_by": "Project Cashflow research desk",
                 "date": "November 2026", "scope": "50 states + DC · Census data 2017–2024 · industry sources 2025–2026",
                 "banner": "SAMPLE DELIVERABLE: built entirely from public sources listed at the end. Not a client engagement and not investment advice.",
                 "accent": "#1f3a5f"},
        "summary": {
            "headline": f"A ${US['payroll_2022_k'] / 1e6:,.0f}bn-payroll industry that added {US['emp_2022'] - US['emp_2017']:,.0f} jobs between 2017 and 2022 while remaining highly fragmented: {pc(under20, 0)} of firms have fewer than 20 employees [S1, S3].",
            "bullets": [
                f"U.S. employment in plumbing and HVAC contracting grew {pct(US['emp_growth'])} from 2017 to 2022, with establishments up {pct(US['est_growth'])} and payroll per employee up {pct(US['pay_per_emp_2022'] / US['pay_per_emp_2017'] - 1)} [S1, S2].",
                f"Fragmentation is extreme. {size.loc['01: Total', 'Firms']:,.0f} firms, of which {f20_99:,.0f} employ 20–99 people, the size band most small-business buyers and search funds target [S3]. At the other end, {int(big['Firms'])} enterprises with 5,000+ employees operate {int(size.loc['26: 5,000+ employees', 'Establishments']):,} locations [S3].",
                f"{leader} ranks first on our composite opportunity score (employment growth {pct(lr['emp_growth'])}, single-family permits {pct(lr['permits1_growth'], 0)} 2019→2024, {lr['est_10_49_2022']:,.0f} establishments with 10–49 staff) [S1, S2, S4, S5, S6].",
                "Private-equity-backed consolidators remain the main acquirers. HVAC, plumbing and electrical reached 19.3% of residential-services M&A in Capstone's October 2026 data, and PKF reports average multiples of 6x–8x EBITDA for scaled businesses [S7, S8].",
                f"Among large markets (≥800 establishments with 10–49 staff), {big_states} combine above-average growth with the deepest pools of acquirable-size firms [S1, S2, S5, S6].",
                "For independent buyers, the opportunity sits below the roll-ups' radar: owner-operated firms with 10–49 staff in high-growth states, where succession is the usual reason to sell [S9].",
            ],
            "kpis": [{"label": "Establishments, 2022", "value": f"{US['est_2022']:,.0f}", "note": f"{pct(US['est_growth'])} vs 2017 [S1, S2]"},
                     {"label": "Paid employees, 2022", "value": f"{US['emp_2022'] / 1e6:.2f}M", "note": f"{pct(US['emp_growth'])} vs 2017 [S1, S2]"},
                     {"label": "Firms with <20 employees", "value": pc(under20, 0), "note": "of all firms, 2021 [S3]"},
                     {"label": "Firms with 20–99 employees", "value": f"{f20_99:,.0f}", "note": "typical search-fund band [S3]"}],
        },
        "sections": [
            {"title": "Market size and growth", "blocks": [
                {"type": "p", "text": f"NAICS 238220 covers contractors installing and servicing plumbing, heating, ventilation and air-conditioning equipment. On the Census Bureau's County Business Patterns count, the industry had {US['est_2022']:,.0f} establishments and {US['emp_2022']:,.0f} paid employees in 2022, with annual payroll of ${US['payroll_2022_k'] / 1e6:,.1f}bn [S1]."},
                {"type": "table", "columns": ["Measure", "2017", "2022", "Change"], "rows": t_us, "align": ["l", "r", "r", "r"],
                 "caption": "U.S. plumbing, heating and air-conditioning contractors (NAICS 238220)", "source": "County Business Patterns 2017 and 2022 [S1, S2]. Payroll in nominal dollars."},
                {"type": "callout", "title": "What this means", "text": f"Payroll per employee rose {pct(US['pay_per_emp_2022'] / US['pay_per_emp_2017'] - 1)}, faster than headcount ({pct(US['emp_growth'])}) [S1, S2]. That fits a labour-constrained trade. For buyers, technician retention is a diligence priority. For agencies, recruiting content is a sellable service alongside lead generation."},
            ]},
            {"title": "Where the growth is", "blocks": [
                {"type": "p", "text": f"Employment growth was uneven across states. The 15 states with the highest growth are shown below [S1, S2]; the five highest-scoring states on the composite index in Section 5 are highlighted [S1, S2]."},
                {"type": "chart", "svg": figs["emp_growth"], "caption": "Employment growth 2017→2022, top 15 states (NAICS 238220)",
                 "source": "County Business Patterns 2017 and 2022 [S1, S2]. Highlighted: top five states on the composite score."},
                {"type": "chart", "svg": figs["permits"], "caption": "Single-family housing units permitted, change 2019→2024, top 15 states",
                 "source": "Census Building Permits Survey, annual state totals [S5, S6]. New homes add future installation and service demand."},
            ]},
            {"title": "Fragmentation and firm size", "new_page": True, "blocks": [
                {"type": "p", "text": f"Most firms are very small, but employment is spread across all size bands. Firms with fewer than 20 employees are {pc(under20, 0)} of all firms [S3]. Enterprises with 500 or more employees account for {pc(bandtab.loc['500+', 'emp_share'])} of employment, a sign of how far consolidation has progressed [S3]."},
                {"type": "chart", "svg": figs["size"], "caption": "Share of firms and of employment by enterprise size (employees), 2021",
                 "source": "Statistics of U.S. Businesses 2021, NAICS 238220 [S3]."},
                {"type": "table", "columns": ["Employees", "Firms", "Share of firms", "Employment", "Share of employment"], "rows": t_size,
                 "align": ["l", "r", "r", "r", "r"], "caption": "Enterprise size distribution, 2021", "source": "Statistics of U.S. Businesses 2021 [S3].", "sheet": "Firm size 2021"},
            ]},
            {"title": "State opportunity scorecard", "new_page": True, "blocks": [
                {"type": "p", "text": "The composite score ranks states on five public indicators [S1, S2, S4, S5, S6]: employment growth 2017→22 (30%), single-family permit growth 2019→24 (20%), the number of establishments with 10–49 staff (20%, log scale, a proxy for the acquirable universe), establishment growth (15%) and population growth 2020→24 (15%). Each indicator is standardised across states, capped at ±2.5 standard deviations and rescaled to 0–100. The weights are a stated judgement, and the workbook lets you change them."},
                {"type": "chart", "svg": figs["score"], "caption": "Composite opportunity score, top 12 states (0–100)", "source": "Calculated from [S1, S2, S4, S5, S6]."},
                {"type": "table", "columns": ["#", "State", "Score", "Emp. growth", "Est. growth", "1-unit permits", "Pop. growth", "Est. 10–49 staff", "Payroll / employee"],
                 "rows": t_score, "align": ["r", "l", "r", "r", "r", "r", "r", "r", "r"],
                 "caption": "Top 12 states: indicators behind the score", "source": "[S1, S2, S4, S5, S6]. Growth periods: employment and establishments 2017→22; permits 2019→24; population 2020→24.",
                 "sheet": "State scorecard", "xlsx_columns": full_cols, "xlsx_rows": full_rows},
            ]},
            {"title": "Consolidation context", "blocks": [
                {"type": "bullets", "items": [
                    "**Deal volume:** HVAC, plumbing and electrical services were 19.3% of residential-services M&A in Capstone Partners' October 2026 coverage, the second most active segment after landscaping and lawn care [S7].",
                    "**Who buys:** PKF O'Donnell's summer 2026 update identifies private-equity-backed consolidators as the primary acquirers and reports average valuations of 6x–8x EBITDA for businesses with scale and value-added capabilities [S8].",
                    "**Scale at the top end:** Permira agreed to acquire a majority stake in Flint Group, a roll-up of U.S. HVAC, plumbing and electrical contractors, at a reported valuation above $1.5bn [S10].",
                    "**Why owners sell:** Kroll links buyer interest to recurring maintenance-plan revenue, low capital intensity and multi-trade bundling [S9]. Succession is the most common seller motive cited across these sources.",
                ]},
                {"type": "callout", "title": "Implication for independent buyers", "text": "Platforms pay premiums for scale. Smaller owner-operated firms (roughly 10–49 staff) are often below a platform's minimum size and are sold through business brokers, so competition there is mostly other individual buyers and search funds, not PE platforms. That's an inference from the sources above, not a measured fact."},
            ]},
            {"title": "What this means by reader", "blocks": [
                {"type": "table", "columns": ["Reader", "Use this report to…", "Next step"], "align": ["l", "l", "l"], "rows": [
                    ["Search fund / individual acquirer", f"Prioritise {', '.join(list(top12.index[:3]))} and similar states, and target firms with 10–49 staff", "Build a named target list from public sources: licensing boards, maintenance-plan offers, review counts"],
                    ["Business broker", "Benchmark a listing's growth and wages against its state; show buyers where it sits in the market", "Attach the state page to the CIM / teaser"],
                    ["Home-services marketing agency", "Pick expansion states, and size how many HVAC/plumbing firms of a given size exist there", "Prospect list of firms with 10–49 staff in the top states"],
                    ["HVAC/plumbing owner", "See how your state compares on growth and wages; understand who is buying and at what multiples", "Benchmark your own payroll per employee against your state's"],
                ]},
            ]},
        ],
        "methodology": [
            "County Business Patterns (CBP) counts employer establishments (with paid employees) and their mid-March employment and annual payroll. We used the all-legal-forms rows for NAICS 238220 in the 2017 and 2022 state files [S1, S2]. Statistics of U.S. Businesses (SUSB) 2021 provides firm-level counts by enterprise size [S3].",
            "Population (Vintage 2024) [S4] and Building Permits Survey annual state totals for 2019 and 2024 [S5, S6] are used as demand indicators. The composite score's weights and method are stated in Section 5, and the state workbook contains every input.",
        ],
        "limitations": [
            "CBP excludes non-employer businesses (sole proprietors without staff) and counts establishments, not firms. 2022 is the latest year in this dataset. Payroll is nominal (not inflation-adjusted). NAICS 238220 combines plumbing and HVAC; the split between them is not published at this level.",
            "Industry M&A facts are as reported by the cited advisors and publications. They are not independently verified, and multiples vary widely by size, profitability and region. This report is informational and is not investment, legal or valuation advice.",
        ],
        "sources": S,
    }
    out = HERE / "output"
    out.mkdir(exist_ok=True)
    (HERE / "spec.json").write_text(json.dumps(spec, indent=1))
    st.to_csv(out / "state_metrics.csv")
    print(render(spec, out / "HVAC_Plumbing_Market_Opportunity_SAMPLE"))
    print(f"US est {US['est_2022']:,.0f} emp {US['emp_2022']:,.0f}; leader {leader}; under20 {under20:.3f}; f20_99 {f20_99:,.0f}")


if __name__ == "__main__":
    main()
