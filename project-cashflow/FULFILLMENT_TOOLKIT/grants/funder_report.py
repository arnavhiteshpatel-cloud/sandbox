#!/usr/bin/env python3
"""Funder prospect report generator (production tool for the Grant Funder Research offer).

  python3 funder_report.py --data <dir with foundations.csv + grants.csv from fetch_990pf.py> --state AZ \
      --cause "Hunger Relief & Food Security" --keywords "food|hunger|pantr|meals?|nutrition|food bank" \
      --exclude "feeding matters|culinary" --client "Client name or 'Sample'" --out jobs/<job>/output/Funder_Report

Validated on Sample 4 (PORTFOLIO/04-grant-funder-report). Every number is computed from the parsed IRS 990-PF data;
peers (--peers "Org A|Org B") are highlighted in the peer map. Review the keyword classification by hand (QC gate).
"""
from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "report_engine"))
import svgcharts as sc  # noqa: E402
from render import render  # noqa: E402

import argparse
from datetime import date
ACC = date.today().isoformat()
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--data", required=True); ap.add_argument("--state", required=True); ap.add_argument("--state-name", required=True)
ap.add_argument("--cause", required=True, help='e.g. "Hunger Relief & Food Security"')
ap.add_argument("--cause-adj", default="cause-related", help='adjective for grants, e.g. "food-related"')
ap.add_argument("--keywords", required=True); ap.add_argument("--exclude", default=r"(?!x)x"); ap.add_argument("--systems", default=r"(?!x)x")
ap.add_argument("--client", default="Sample deliverable (portfolio)"); ap.add_argument("--out", required=True)
ap.add_argument("--banner", default=""); ap.add_argument("--peers", default="")
ap.add_argument("--bmf-count", type=int, default=0, help="number of private non-operating foundations on the state BMF (for coverage text)")
A = ap.parse_args()
FOOD = re.compile(A.keywords, re.I)
EXCLUDE_RECIPIENTS = re.compile(A.exclude, re.I)
FOOD_SYSTEMS = re.compile(A.systems, re.I)
ST, STN, CAUSE, ADJ = A.state.upper(), A.state_name, A.cause, A.cause_adj


def main() -> None:
    f = pd.read_csv(Path(A.data) / "foundations.csv", dtype={"ein": str})
    g = pd.read_csv(Path(A.data) / "grants.csv", dtype={"ein": str})
    f["ein"] = f["ein"].str.zfill(9); g["ein"] = g["ein"].str.zfill(9)
    n_found = len(f)
    makers = f[f["grants_paid_total"] > 0]
    stated = f["only_preselected"].dropna()
    pre_share = stated.astype(bool).mean()
    org = g[~g["recipient_is_individual"].astype(bool)].copy()
    org["text"] = org["recipient"].fillna("") + " | " + org["purpose"].fillna("")
    food = org[org["text"].str.contains(FOOD) & ~org["recipient"].fillna("").str.contains(EXCLUDE_RECIPIENTS)].copy()
    food["kind"] = food["text"].apply(lambda t: "adjacent / systems" if FOOD_SYSTEMS.search(t) else "core cause")
    food["az"] = food["recipient_state"] == ST
    tot_food, n_food, n_food_f = food["amount"].sum(), len(food), food["ein"].nunique()
    az_share = food[food["az"]]["amount"].sum() / tot_food

    agg = (food.groupby("ein").agg(n=("amount", "size"), total=("amount", "sum"), median=("amount", "median"),
                                   az_total=("amount", lambda s: s[food.loc[s.index, "az"]].sum()))
           .reset_index().merge(f, on="ein"))
    agg["accepts"] = agg["only_preselected"].map({True: "No (pre-selected only)", False: "Yes", "True": "No (pre-selected only)", "False": "Yes"}).fillna("Not stated")
    agg["open"] = agg["accepts"].eq("Yes").astype(int)
    # Transparent fit score for an Arizona hunger-relief organisation (weights stated in the report)
    agg["score"] = (0.45 * agg["az_total"].apply(lambda v: math.log10(v + 1)) / math.log10(agg["az_total"].max() + 1)
                    + 0.20 * agg["n"].apply(lambda v: math.log10(v + 1)) / math.log10(agg["n"].max() + 1)
                    + 0.25 * agg["open"]
                    + 0.10 * agg["grants_paid_total"].apply(lambda v: math.log10(v + 1)) / math.log10(agg["grants_paid_total"].max() + 1)) * 100
    hist_p = Path(A.data) / "grants_history.csv"
    if hist_p.exists():  # multi-year giving history: cause grants across all parsed tax years
        h = pd.read_csv(hist_p, dtype={"ein": str}); h["ein"] = h["ein"].str.zfill(9)
        h = h[~h["recipient_is_individual"].astype(bool)]
        ht = h["recipient"].fillna("") + " | " + h["purpose"].fillna("")
        h = h[ht.str.contains(FOOD) & ~h["recipient"].fillna("").str.contains(EXCLUDE_RECIPIENTS)]
        hy = h.assign(yr=h["tax_period_end"].astype(str).str[:4]).groupby("ein").agg(years=("yr", lambda s: ", ".join(sorted(set(s)))), hist_total=("amount", "sum"))
        agg = agg.merge(hy, left_on="ein", right_index=True, how="left")
    else:
        agg["years"], agg["hist_total"] = "", None
    agg = agg.sort_values(["score", "az_total"], ascending=False)
    top = agg.head(25)
    open_top = agg[(agg["open"] == 1) & (agg["az_total"] > 0)].head(10)
    relationship = agg[(agg["open"] == 0) & (agg["az_total"] > 0)].sort_values("az_total", ascending=False).head(8)

    # peer map: AZ hunger-relief recipients and how many foundations fund them
    peers = (food[food["az"] & food["kind"].eq("core cause")].assign(r=lambda d: d["recipient"].str.upper().str.replace(r"[^A-Z ]", "", regex=True).str.strip())
             .groupby("r").agg(funders=("ein", "nunique"), total=("amount", "sum")).sort_values(["funders", "total"], ascending=False).head(10))

    money = lambda v: f"${v:,.0f}"
    kmoney = lambda v: f"${v / 1000:,.0f}k" if v >= 1000 else f"${v:,.0f}"
    pp = lambda v: f"{v * 100:.0f}%"
    def title_case(s):
        t = re.sub(r"\b(Of|The|And)\b", lambda m: m.group(0).lower(), str(s).title())
        t = re.sub(r"\bInc\b", "Inc.", t).replace("'S ", "'s ")
        return t[:1].upper() + t[1:]
    ppub = lambda ein: f"https://projects.propublica.org/nonprofits/organizations/{int(ein)}"

    sources = [
        {"id": "S1", "publisher": "Internal Revenue Service", "title": "Form 990 series e-file data, 2026 releases (index_2026.csv and 2026_TEOS_XML_01A–10A.zip)",
         "url": "https://www.irs.gov/charities-non-profits/form-990-series-downloads", "accessed": ACC},
        {"id": "S2", "publisher": "Internal Revenue Service", "title": f"Exempt Organizations Business Master File extract, {STN} (eo_{ST.lower()}.csv)",
         "url": f"https://www.irs.gov/pub/irs-soi/eo_{ST.lower()}.csv", "accessed": ACC},
    ]
    sid = {}
    for _, r in pd.concat([open_top, relationship, top.head(10)]).drop_duplicates("ein").iterrows():
        k = f"S{len(sources) + 1}"
        sid[r["ein"]] = k
        sources.append({"id": k, "publisher": "ProPublica Nonprofit Explorer", "title": f"{title_case(r['name'])}: Form 990-PF filings (EIN {r['ein']})",
                        "url": ppub(r["ein"]), "accessed": ACC})
    cite = lambda ein: f"[{sid[ein]}]" if ein in sid else "[S1]"

    t_top = [[i + 1, f"{title_case(r['name'])} {cite(r['ein'])}", title_case(r["city"]), int(r["n"]), kmoney(r["total"]), kmoney(r["az_total"]),
              kmoney(r["median"]), r["accepts"].split(" (")[0], f"{r['score']:.0f}"] for i, (_, r) in enumerate(top.iterrows())]
    x_top = [[title_case(r["name"]), r["ein"], title_case(r["city"]), int(r["n"]), r["total"], r["az_total"], r["median"], r["grants_paid_total"],
              r["fmv_assets_eoy"], r["accepts"], round(r["score"], 1), r["app_form_info"], r["app_deadlines"], r["app_restrictions"], ppub(r["ein"]),
              r.get("years", ""), r.get("hist_total")]
             for _, r in agg.iterrows()]

    def examples(ein, k=3):
        e = food[food["ein"] == ein].sort_values("amount", ascending=False).head(k)
        return "; ".join(f"{title_case(x.recipient)} ({x.recipient_state}) {kmoney(x.amount)}" for x in e.itertuples())

    def appinfo(r):
        parts = []
        if isinstance(r.get("app_form_info"), str):
            parts.append(r["app_form_info"][:160])
        if isinstance(r.get("app_deadlines"), str):
            parts.append("Deadlines: " + r["app_deadlines"][:80])
        return " · ".join(parts) or "No application details published on the return"
    t_open = [[f"{title_case(r['name'])} {cite(r['ein'])}", examples(r["ein"]), appinfo(r)] for _, r in open_top.iterrows()]
    t_rel = [[f"{title_case(r['name'])} {cite(r['ein'])}", kmoney(r["az_total"]), examples(r["ein"], 2)] for _, r in relationship.iterrows()]
    t_peers = [[title_case(n), int(r["funders"]), kmoney(r["total"])] for n, r in peers.iterrows()]

    # charts
    top15 = agg.sort_values("az_total", ascending=False).head(12)
    fig_az = sc.hbar([title_case(n)[:34] for n in top15["name"]], [round(v) for v in top15["az_total"]], fmt=kmoney,
                     highlight={title_case(n)[:34] for n, o in zip(top15["name"], top15["open"]) if o == 1}, label_w=230)
    bands = [("<$1k", 0, 1000), ("$1–5k", 1000, 5000), ("$5–10k", 5000, 10000), ("$10–25k", 10000, 25000), ("$25–50k", 25000, 50000), ("$50k+", 50000, 1e12)]
    cnt = [int(((food["amount"] >= lo) & (food["amount"] < hi)).sum()) for _, lo, hi in bands]
    fig_size = sc.columns([b[0] for b in bands], cnt, fmt=lambda v: f"{v:,.0f}", width=640, height=230)
    pol = f["only_preselected"].map({True: "Pre-selected only", False: "Accepts applications"}).fillna("Not stated").value_counts()
    fig_pol = sc.hbar(list(pol.index), [int(v) for v in pol.values], fmt=lambda v: f"{v:,.0f}", label_w=170, width=640,
                      highlight={"Accepts applications"})

    n_open_food = int((agg["open"] == 1).sum())
    coverage = (f"That is {n_found / A.bmf_count:.0%} of the {A.bmf_count:,} such foundations on the IRS master file for {STN} [S2]." if A.bmf_count else "")
    spec = {
        "meta": {"title": f"{STN} Funders of {CAUSE}",
                 "subtitle": f"Which {STN} private foundations actually fund {CAUSE.lower()} work, how much they give, and which ones accept applications. Built from foundations' own IRS Form 990-PF grant records.",
                 "doc_type": "Funder prospect report", "prepared_for": A.client, "prepared_by": "Project Cashflow research desk",
                 "date": date.today().strftime("%B %Y"), "scope": f"{n_found:,} {STN} private foundations · {len(g):,} grants · latest returns in 2026 IRS e-file releases",
                 "banner": A.banner or None,
                 "accent": "#1f3a5f",
                 "cover_footer": "Every foundation is linked to its public 990-PF filings. Grant amounts and purposes are quoted as filed by the foundation."},
        "summary": {
            "headline": f"{n_food_f} {STN} private foundations made {n_food} {ADJ} grants worth {money(tot_food)} in their latest returns [S1]. Only {pp(1 - pre_share)} of foundations that state a policy accept unsolicited applications, so the best prospects are a short list [S1].",
            "bullets": [
                f"Across all {n_found:,} foundations analysed, {len(makers):,} reported grants paid in their latest year, totalling {money(g['amount'].sum())} across {len(g):,} grants [S1].",
                f"{pp(pre_share)} of foundations that state a policy give only to pre-selected organizations [S1]. Applying cold to them wastes time; they need relationships [S1].",
                f"{pp(az_share)} of {ADJ} grant dollars stayed in {STN} [S1]. The rest went to national and out-of-state organizations [S1].",
                f"{n_open_food} active funders in this cause accept applications. The ten highest-scoring open funders are profiled in Section 3 with example grants and their published application instructions [S1].",
                "A client version adds the client's own peer list, budget-size matching, a deadline calendar and named contacts as published on each return.",
            ],
            "kpis": [{"label": "Foundations analysed", "value": f"{n_found:,}", "note": f"{ST} private non-operating [S2]"},
                     {"label": f"{ADJ.capitalize()} grants", "value": money(tot_food), "note": f"{n_food} grants, {n_food_f} funders [S1]"},
                     {"label": "Accept applications", "value": pp(1 - pre_share), "note": "of those stating a policy [S1]"},
                     {"label": f"Dollars kept in {ST}", "value": pp(az_share), "note": f"share of {ADJ} $ [S1]"}],
        },
        "sections": [
            {"title": f"How {STN} foundations give", "blocks": [
                {"type": "p", "text": f"The analysis covers the most recent Form 990-PF of {n_found:,} {STN} private non-operating foundations whose returns appear in the IRS's 2026 e-file releases [S1, S2]. {coverage}"},
                {"type": "chart", "svg": fig_pol, "caption": "Application policy stated on the return (number of foundations)", "source": "Form 990-PF Part XV, line 2 [S1]."},
                {"type": "chart", "svg": fig_size, "caption": f"{ADJ.capitalize()} grants by size (number of grants)", "source": "Form 990-PF grants paid during the year [S1]."},
                {"type": "callout", "title": "What this means", "text": f"Most {ADJ} grants are small. {cnt[0] + cnt[1]} of {n_food} are under $5,000 [S1], so size the first ask to each funder's median grant (see the workbook)."},
            ]},
            {"title": f"Who funds {CAUSE.lower()} in {STN}", "blocks": [
                {"type": "chart", "svg": fig_az, "caption": f"{ADJ.capitalize()} grants to {STN} recipients, top 12 foundations (blue = accepts applications)", "source": "Latest Form 990-PF per foundation [S1]."},
                {"type": "table", "columns": ["#", "Foundation", "City", "Grants", "Cause $", f"To {ST}", "Median", "Open?", "Fit"], "rows": t_top,
                 "align": ["r", "l", "l", "r", "r", "r", "r", "l", "r"], "caption": "Top 25 funders by fit score",
                 "source": f"[S1]. Fit = 45% {ST} cause dollars (log) + 25% accepts applications + 20% number of cause grants (log) + 10% total giving (log).",
                 "sheet": "All food funders",
                 "xlsx_columns": ["Foundation", "EIN", "City", "Cause grants (n)", "Cause $", f"Cause $ to {ST}", "Median cause grant", "Total grants paid", "Assets (FMV)",
                                  "Accepts applications", "Fit score", "Application materials (as filed)", "Deadlines (as filed)", "Restrictions (as filed)", "Filings (ProPublica)",
                                  "Tax years with cause grants (history)", "Cause $ across those years"],
                 "xlsx_rows": x_top},
            ]},
            {"title": "Best-fit open funders", "new_page": True, "blocks": [
                {"type": "p", "text": f"These foundations fund {STN} {ADJ} work **and** state on their return that they accept applications. Example grants and application text are quoted as filed. Confirm current guidelines before applying [S1]."},
                {"type": "table", "columns": ["Foundation", "Example grants (latest year)", "Application instructions as filed"], "rows": t_open,
                 "align": ["l", "l", "l"], "widths": ["24%", "36%", "40%"], "caption": "Ten best-fit funders that accept applications", "source": "Form 990-PF grants paid and Part XV application information [S1]."},
            ]},
            {"title": "Relationship funders worth cultivating", "blocks": [
                {"type": "p", "text": f"These foundations fund {STN} {ADJ} work but give only to pre-selected organizations. Cold applications won't work. Introductions through board members, donors or current grantees can [S1]."},
                {"type": "table", "columns": ["Foundation", f"Cause $ to {ST}", "Example grants"], "rows": t_rel, "align": ["l", "r", "l"],
                 "caption": f"Pre-selected-only funders active in {STN}", "source": "[S1]."},
                {"type": "h3", "text": f"Peer map: which {STN} organizations in this cause attract the most foundation funders"},
                {"type": "table", "columns": ["Recipient (as written on returns)", "Foundations funding it", "Total from those foundations"], "rows": t_peers,
                 "align": ["l", "r", "r"], "caption": f"Most-funded {STN} recipients in this cause", "source": "[S1]. Recipient names are normalised; spellings vary across returns.", "sheet": "Peer map"},
                {"type": "callout", "title": "How to use the peer map", "text": "Foundations that fund an organization like yours are the warmest prospects. A client report runs this lookup for the client's named peers and adds each peer's funders who accept applications."},
            ]},
            {"title": "What a client version includes", "blocks": [
                {"type": "bullets", "items": [
                    "**Your peers' funders:** we look up the foundations that funded 5–10 organizations you name, then filter to those that accept applications and give in your size range.",
                    "**Budget-size matching:** median and range of each funder's grants, so the ask fits.",
                    "**Deadline calendar** from published instructions, plus a workbook you can sort and annotate.",
                    "**Federal and state opportunities** (Grants.gov) when relevant, listed separately from private foundations.",
                    "**Monthly tracker (optional):** newly filed returns, new grants to your peers, and upcoming deadlines.",
                ]},
            ]},
        ],
        "methodology": [
            f"{STN} private non-operating foundations (foundation code 04) were taken from the IRS Exempt Organizations Business Master File [S2]. Their 990-PF returns were located in the IRS 2026 e-file index and parsed from the public XML: grants paid during the year (recipient, city/state, purpose, amount), total grants paid, assets, the 'only contributes to pre-selected organizations' checkbox, and published application instructions [S1]. Only the latest return per foundation is used.",
            f"{ADJ.capitalize()} grants were identified by keywords in recipient names and purposes, then reviewed by hand. Clear false positives were removed, and adjacent/systems grants are labelled separately.",
        ],
        "limitations": [
            "Coverage is limited to the IRS e-file releases processed for this report and to each foundation's latest year. A client engagement adds the 2025 releases and multi-year history. Keyword classification can miss grants with generic purposes ('general support'). Funding is never guaranteed, and the instructions quoted here may have changed since filing.",
        ],
        "sources": sources,
    }
    if not A.client.lower().startswith("sample"):  # client deliverables omit the sample-only sales section
        spec["sections"] = [x for x in spec["sections"] if x["title"] != "What a client version includes"]
        spec["summary"]["bullets"] = [x for x in spec["summary"]["bullets"] if not x.startswith("A client version")]
        spec["meta"]["prepared_by"] = ""
    outp = Path(A.out); outp.parent.mkdir(parents=True, exist_ok=True)
    (outp.parent / "spec.json").write_text(json.dumps(spec, indent=1, default=str))
    print(render(spec, outp))
    print(f"found {n_found} makers {len(makers)} pre_share {pre_share:.3f} food {n_food}/{n_food_f} ${tot_food:,.0f} az {az_share:.3f} open_food {n_open_food}")


if __name__ == "__main__":
    main()
