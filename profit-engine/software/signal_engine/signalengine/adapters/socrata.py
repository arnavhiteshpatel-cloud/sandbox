"""Generic Socrata (SODA 2.1) adapter, driven entirely by config/sources.json.

Works for any city/state portal on Socrata (Chicago, Kansas City, Iowa, DOT, ...). Adding a portal = adding config."""
from __future__ import annotations

import re
from urllib.parse import quote

from ..db import insert_record
from ..http import request_json
from ..resolve import add_signal, resolve
from .common import categorize, looks_like_person, to_float

PAGE = 1000


def soql_fetch(cfg, since, until, fetch=None):
    fetch = fetch or request_json
    base = f"https://{cfg['domain']}/resource/{cfg['dataset']}.json"
    df = cfg["date_field"]
    where = f"{df} >= '{since.isoformat()}' AND {df} < '{until.isoformat()}T23:59:59'"
    if cfg.get("where"):
        where += f" AND ({cfg['where']})"
    offset = 0
    max_rows = cfg.get("max_rows", 20000)
    while offset < max_rows:
        params = {"$where": where, "$order": f"{df} DESC, :id", "$limit": PAGE, "$offset": offset}
        rows = fetch(base, params=params, min_interval=cfg.get("min_interval", 1.0))
        if not rows:
            break
        yield from rows
        if len(rows) < PAGE:
            break
        offset += PAGE


def _entity_slots(cfg, row):
    """Yield (name, role, city, state, zip) for each entity configured in cfg['entities']."""
    for spec in cfg["entities"]:
        idxs = spec.get("index_range") or [None]
        if isinstance(idxs, list) and len(idxs) == 2 and all(isinstance(i, int) for i in idxs):
            idxs = range(idxs[0], idxs[1] + 1)
        for i in idxs:
            f = (lambda k: spec[k].format(i=i)) if i is not None else (lambda k: spec[k])
            name = str(row.get(f("name_field")) or "").strip() if spec.get("name_field") else ""
            if not name or name.upper() in {"N/A", "NA", "NONE", "UNKNOWN", "OWNER", "SELF", "HOMEOWNER"}:
                continue
            role = spec.get("role", "")
            if spec.get("type_field"):
                typ = (row.get(f("type_field")) or "").upper()
                if spec.get("type_regex") and not re.search(spec["type_regex"], typ):
                    continue
                role = typ.lower()
            if spec.get("skip_person_names", True) and looks_like_person(name, strict=spec.get("strict_person_filter", False),
                                                                      aggressive=spec.get("strict_person_filter", False)):
                continue
            g = lambda k: row.get(f(k)) if spec.get(k) else None
            yield (name, role, g("city_field") or cfg.get("city", ""), g("state_field") or cfg.get("state", ""),
                   g("zip_field") or "")


def run(con, cfg, since, until, fetch=None):
    fetch = fetch or request_json
    return process_rows(con, cfg, soql_fetch(cfg, since, until, fetch))


def process_rows(con, cfg, rows):
    """Shared by every tabular adapter (Socrata, ArcGIS): one record per row, one signal per configured entity."""
    stats = {"fetched": 0, "new_records": 0, "signals": 0}
    seen_keys = set()
    for row in rows:
        stats["fetched"] += 1
        seen_keys.update(row)
        rid = str(row.get(cfg["id_field"]) or "")
        if not rid:
            continue
        date = (row.get(cfg["date_field"]) or "")[:10]
        url = cfg.get("url_template", "").format(**{k: quote(str(v), safe="") for k, v in row.items()
                                                    if isinstance(v, (str, int, float))}) \
            if cfg.get("url_template") else cfg.get("source_page", "")
        record_id, is_new = insert_record(con, cfg["id"], rid, date, url, row)
        stats["new_records"] += int(is_new)
        title = " | ".join(str(row.get(f, "")) for f in cfg.get("title_fields", []) if row.get(f))
        category = categorize(title, cfg.get("category_rules", []))
        amount = to_float(row.get(cfg["amount_field"])) if cfg.get("amount_field") else None
        details = {k: row.get(k) for k in cfg.get("detail_fields", []) if row.get(k) is not None}
        for name, role, city, state, zp in _entity_slots(cfg, row):
            ids = {}
            for idk, field in (cfg.get("entity_id_fields") or {}).items():
                if row.get(field):
                    ids[idk] = row[field]
            eid = resolve(con, name, state=state, city=city, zip_code=zp, ids=ids)
            d = dict(details, role=role)
            if add_signal(con, entity_id=eid, record_id=record_id, source_id=cfg["id"],
                          signal_type=cfg["signal_type"] + (f":{role}" if cfg.get("role_in_type") and role else ""),
                          signal_date=date, state=state, city=city, zip_code=zp, amount=amount,
                          category=category, title=title, details=d, source_url=url):
                stats["signals"] += 1
    # audit SE-08: a renamed column must fail loudly instead of silently producing nothing
    if stats["fetched"]:
        need = {cfg["id_field"], cfg["date_field"]}
        names = set()
        for spec in cfg.get("entities", []):
            if spec.get("name_field"):
                ir = spec.get("index_range")
                idxs = range(ir[0], ir[1] + 1) if isinstance(ir, list) and len(ir) == 2 else [None]
                names |= {spec["name_field"].format(i=i) if i is not None else spec["name_field"] for i in idxs}
        missing = sorted(k for k in need if k not in seen_keys)
        # Socrata omits null keys, so a small window may legitimately lack every name field: only judge names
        # when there are enough rows for their total absence to mean a renamed column (audit N-2)
        if missing or (names and stats["fetched"] >= 25 and not names & seen_keys):
            raise RuntimeError(f"{cfg['id']}: source fields missing from every row ({missing or sorted(names)}); "
                               "the dataset schema probably changed - update config/sources.json")
    return stats
