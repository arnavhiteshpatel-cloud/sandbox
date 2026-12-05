"""USAspending.gov: NEW federal contract awards to businesses located in the target states.

Signal meaning: a business just won funded federal work (often with a start date in the next weeks) and may need
equipment, working capital, bonding/insurance, staff or subcontractors. Public domain data (U.S. Government work)."""
from __future__ import annotations

from ..db import insert_record
from ..http import request_json
from ..resolve import add_signal, resolve

API = "https://api.usaspending.gov/api/v2/search/spending_by_award/"
FIELDS = ["Award ID", "Recipient Name", "Award Amount", "Start Date", "End Date", "Awarding Agency",
          "Awarding Sub Agency", "NAICS", "PSC", "Description", "recipient_id", "Recipient UEI",
          "Recipient Location", "Place of Performance State Code", "Place of Performance Zip5",
          "Contract Award Type", "Base Obligation Date", "Last Modified Date"]

NAICS_SECTOR = {"11": "agriculture", "21": "mining", "22": "utilities", "23": "construction", "31": "manufacturing",
                "32": "manufacturing", "33": "manufacturing", "42": "wholesale", "44": "retail", "45": "retail",
                "48": "transportation", "49": "transportation", "51": "information", "54": "professional_services",
                "56": "facilities_services", "62": "healthcare", "72": "food_service", "81": "repair_maintenance"}


def run(con, cfg, since, until, fetch=None):
    fetch = fetch or request_json
    stats = {"fetched": 0, "new_records": 0, "signals": 0}
    for state in cfg["states"]:
        filters = {
            "award_type_codes": cfg.get("award_type_codes", ["A", "B", "C", "D"]),
            "time_period": [{"start_date": since.isoformat(), "end_date": until.isoformat(),
                             "date_type": "new_awards_only"}],
            "recipient_locations": [{"country": "USA", "state": state}],
            "award_amounts": [{"lower_bound": cfg.get("min_amount", 25000)}],
        }
        if cfg.get("small_business_only", True):
            filters["recipient_type_names"] = ["small_business"]
        if cfg.get("naics_prefixes"):
            filters["naics_codes"] = {"require": cfg["naics_prefixes"]}
        for page in range(1, cfg.get("max_pages", 10) + 1):
            body = {"filters": filters, "fields": FIELDS, "limit": 100, "page": page,
                    "sort": "Award Amount", "order": "desc"}
            resp = fetch(API, body=body, min_interval=cfg.get("min_interval", 1.0))
            if not isinstance(resp, dict) or not isinstance(resp.get("results"), list):
                raise RuntimeError(f"USAspending response shape changed (keys: {sorted(resp)[:8] if isinstance(resp, dict) else type(resp).__name__})")
            rows = resp["results"]
            for r in rows:
                stats["fetched"] += 1
                gid = r.get("generated_internal_id") or r.get("Award ID")
                loc = r.get("Recipient Location") or {}
                url = f"https://www.usaspending.gov/award/{gid}"
                date = (r.get("Base Obligation Date") or r.get("Start Date") or "")[:10]
                record_id, is_new = insert_record(con, cfg["id"], gid, date, url, r)
                stats["new_records"] += int(is_new)
                naics = (r.get("NAICS") or {}).get("code") or ""
                psc = r.get("PSC") or {}
                eid = resolve(con, r.get("Recipient Name", ""), state=loc.get("state_code", state),
                              city=loc.get("city_name", ""), zip_code=loc.get("zip5", ""),
                              ids={"uei": r.get("Recipient UEI")})
                if add_signal(con, entity_id=eid, record_id=record_id, source_id=cfg["id"],
                              signal_type="federal_contract_award", signal_date=date,
                              state=loc.get("state_code", state), city=loc.get("city_name", ""),
                              zip_code=loc.get("zip5", ""), amount=r.get("Award Amount"),
                              category=NAICS_SECTOR.get(naics[:2], "other"),
                              title=f"{r.get('Awarding Agency', '')}: {r.get('Description', '')}",
                              details={"naics": naics, "naics_desc": (r.get("NAICS") or {}).get("description"),
                                       "psc": psc.get("code"), "psc_desc": psc.get("description"),
                                       "start": r.get("Start Date"), "end": r.get("End Date"),
                                       "pop_state": r.get("Place of Performance State Code"),
                                       "award_type": r.get("Contract Award Type"), "award_id": r.get("Award ID")},
                              source_url=url):
                    stats["signals"] += 1
            if not resp.get("page_metadata", {}).get("hasNext"):
                break
    return stats
