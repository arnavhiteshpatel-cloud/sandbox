#!/usr/bin/env python3
"""Build a grant-level dataset from free IRS Form 990-PF e-file XML (the core of the funder-research offer).

  python3 fetch_990pf.py --states AZ --years 2026 --batches 05A 04A 08A --work /tmp/grants --out data/
  python3 fetch_990pf.py --states AZ --years 2026 --parse-only --work /tmp/grants --out data/

Pipeline:
 1. IRS Exempt Organizations Business Master File (eo_<st>.csv) → private non-operating foundations (FOUNDATION=04).
 2. IRS e-file index_<year>.csv → their 990-PF OBJECT_IDs and XML batch IDs.
 3. Download the needed batch zips one at a time (Deflate64 → uses `unzip`), extract only those filings, delete the zip.
 4. Parse each filing: foundation profile, total grants paid, every grant (recipient, city/state, status, purpose, amount),
    whether it only gives to pre-selected organisations, and its published application instructions.
Outputs: foundations.csv, grants.csv (one row per grant), filings.csv (object ids → reproducibility).
Sources are public IRS data; we keep only what the foundation published for grant seekers.
"""
from __future__ import annotations

import argparse
import csv
import re
import subprocess
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

import pandas as pd

IRS = "https://apps.irs.gov/pub/epostcard/990/xml"
BMF = "https://www.irs.gov/pub/irs-soi/eo_{st}.csv"


def dl(url: str, path: Path) -> None:
    if path.exists() and path.stat().st_size > 0:
        return
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=900) as r, open(path, "wb") as f:
        while chunk := r.read(1 << 20):
            f.write(chunk)


def strip_ns(root):
    for el in root.iter():
        if isinstance(el.tag, str) and "}" in el.tag:
            el.tag = el.tag.split("}", 1)[1]
    return root


def txt(el, path, default=None):
    x = el.find(path)
    return x.text.strip() if x is not None and x.text else default


def num(el, path):
    v = txt(el, path)
    try:
        return float(v) if v is not None else None
    except ValueError:
        return None


def parse_filing(path: Path) -> tuple[dict, list[dict]]:
    root = strip_ns(ET.parse(path).getroot())
    hdr = root.find("ReturnHeader")
    pf = root.find(".//IRS990PF")
    ein = txt(hdr, "Filer/EIN")
    name = " ".join(filter(None, [txt(hdr, "Filer/BusinessName/BusinessNameLine1Txt"), txt(hdr, "Filer/BusinessName/BusinessNameLine2Txt")]))
    sup = pf.find("SupplementaryInformationGrp") if pf is not None else None
    app = sup.find("ApplicationSubmissionInfoGrp") if sup is not None else None
    f = {
        "ein": ein, "name": name, "object_id": path.stem.split("_")[0],
        "tax_period_end": txt(hdr, "TaxPeriodEndDt"), "city": txt(hdr, "Filer/USAddress/CityNm"),
        "state": txt(hdr, "Filer/USAddress/StateAbbreviationCd"),
        "fmv_assets_eoy": num(pf, ".//FMVAssetsEOYAmt") if pf is not None else None,
        "grants_paid_total": num(pf, ".//AnalysisOfRevenueAndExpenses/ContriPaidRevAndExpnssAmt") if pf is not None else None,
        "only_preselected": (txt(sup, "OnlyContriToPreselectedInd") or "").upper() in ("X", "1", "TRUE") if sup is not None else None,
        "app_contact": txt(app, "RecipientPersonNm") or txt(app, "RecipientBusinessName/BusinessNameLine1Txt") if app is not None else None,
        "app_city": txt(app, "RecipientUSAddress/CityNm") if app is not None else None,
        "app_form_info": txt(app, "FormAndInfoAndMaterialsTxt") if app is not None else None,
        "app_deadlines": txt(app, "SubmissionDeadlinesTxt") if app is not None else None,
        "app_restrictions": txt(app, "RestrictionsOnAwardsTxt") if app is not None else None,
    }
    grants = []
    if sup is not None:
        for g in sup.findall("GrantOrContributionPdDurYrGrp"):
            person = txt(g, "RecipientPersonNm")
            org = " ".join(filter(None, [txt(g, "RecipientBusinessName/BusinessNameLine1Txt"), txt(g, "RecipientBusinessName/BusinessNameLine2Txt")]))
            grants.append({
                "ein": ein, "foundation": name, "tax_period_end": f["tax_period_end"],
                "recipient": org or None, "recipient_is_individual": bool(person and not org),
                "recipient_city": txt(g, "RecipientUSAddress/CityNm"), "recipient_state": txt(g, "RecipientUSAddress/StateAbbreviationCd"),
                "recipient_status": txt(g, "RecipientFoundationStatusTxt"), "purpose": txt(g, "GrantOrContributionPurposeTxt"),
                "amount": num(g, "Amt"),
            })
    return f, grants


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--states", nargs="+", required=True)
    ap.add_argument("--years", nargs="+", default=["2026"])
    ap.add_argument("--batches", nargs="*", default=None, help="limit to these batch suffixes (e.g. 05A); default all needed")
    ap.add_argument("--work", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--parse-only", action="store_true")
    a = ap.parse_args()
    a.work.mkdir(parents=True, exist_ok=True); (a.work / "xml").mkdir(exist_ok=True); a.out.mkdir(parents=True, exist_ok=True)

    pfs = set()
    for st in a.states:
        p = a.work / f"eo_{st.lower()}.csv"
        dl(BMF.format(st=st.lower()), p)
        bmf = pd.read_csv(p, dtype=str)
        pfs |= set(bmf[bmf["FOUNDATION"] == "04"]["EIN"])
    filings = []
    for y in a.years:
        ip = a.work / f"index_{y}.csv"
        dl(f"{IRS}/{y}/index_{y}.csv", ip)
        ix = pd.read_csv(ip, dtype=str)
        ix.columns = [c.strip().upper() for c in ix.columns]
        sub = ix[(ix["RETURN_TYPE"] == "990PF") & (ix["EIN"].isin(pfs))]
        filings.append(sub)
        if a.parse_only:
            continue
        for b in sorted(sub["XML_BATCH_ID"].unique()):
            if a.batches and b.split("_")[-1] not in a.batches:
                continue
            names = [f"*{o}_public.xml" for o in sub[sub["XML_BATCH_ID"] == b]["OBJECT_ID"]]  # wildcard: some zips nest folders
            z = a.work / "batch.zip"
            dl(f"{IRS}/{y}/{b}.zip", z)
            subprocess.run(["unzip", "-o", "-j", "-q", str(z), *names, "-d", str(a.work / "xml")], check=False,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            z.unlink(missing_ok=True)
            print(f"{b}: {len(list((a.work / 'xml').glob('*.xml')))} filings extracted so far")
    pd.concat(filings).to_csv(a.out / "filings_index.csv", index=False)

    found, grants = [], []
    for x in sorted((a.work / "xml").glob("*.xml")):
        try:
            f, g = parse_filing(x)
        except ET.ParseError:
            continue
        found.append(f); grants.extend(g)
    fdf = pd.DataFrame(found).sort_values("tax_period_end").drop_duplicates("ein", keep="last")
    keep = set(zip(fdf["ein"], fdf["tax_period_end"]))
    gall = pd.DataFrame(grants)  # never drop_duplicates: identical grant lines within a filing are legitimate
    gall.to_csv(a.out / "grants_history.csv", index=False, quoting=csv.QUOTE_MINIMAL)  # every parsed year (multi-year giving history)
    gdf = gall[[k in keep for k in zip(gall["ein"], gall["tax_period_end"])]]
    fdf.to_csv(a.out / "foundations.csv", index=False, quoting=csv.QUOTE_MINIMAL)
    gdf.to_csv(a.out / "grants.csv", index=False, quoting=csv.QUOTE_MINIMAL)
    print(f"{len(fdf)} foundations, {len(gdf)} grants (latest filing per foundation) → {a.out}")


if __name__ == "__main__":
    main()
