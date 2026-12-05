"""FMCSA Company Census File (data.transportation.gov dataset az4n-8mr2, refreshed daily, U.S. DOT open data).

Two signals:
  new_motor_carrier   - USDOT number added in the window (a new trucking business: trucks, trailers, insurance,
                        factoring, ELDs). Start-ups: narrower funder pool, so scored lower for financing.
  fleet_growth        - an existing carrier filed an MCS-150 update reporting MORE power units than our previous
                        snapshot of it. Requires a baseline: run `signalengine fmcsa-bootstrap` once.
"""
from __future__ import annotations

import json

from ..db import insert_record, now_iso
from ..http import request_json
from ..resolve import add_signal, resolve

BASE = "https://data.transportation.gov/resource/az4n-8mr2.json"
COLS = ["dot_number", "legal_name", "dba_name", "add_date", "mcs150_date", "status_code", "phy_street", "phy_city",
        "phy_state", "phy_zip", "phone", "email_address", "power_units", "total_drivers", "carrier_operation",
        "classdef", "business_org_desc", "owntruck", "owntract", "owntrail", "trmtract", "trptract",
        "crgo_genfreight", "crgo_bldgmat", "crgo_machlrg", "crgo_construct", "crgo_coldfood", "crgo_drybulk",
        "crgo_produce", "crgo_grainfeed", "crgo_livestock", "hm_ind"]
PAGE = 1000


def _ymd(d) -> str:
    return d.strftime("%Y%m%d")


def _iso(ymd: str) -> str:
    return f"{ymd[:4]}-{ymd[4:6]}-{ymd[6:8]}" if ymd and len(ymd) >= 8 else ""


def _int(v) -> int:
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return 0


def _query(where, fetch, min_interval, max_rows=60000, order="dot_number"):
    offset = 0
    while offset < max_rows:
        rows = fetch(BASE, params={"$select": ",".join(COLS), "$where": where, "$order": order,
                                   "$limit": PAGE, "$offset": offset}, min_interval=min_interval)
        if not rows:
            return
        yield from rows
        if len(rows) < PAGE:
            return
        offset += PAGE


def _states(cfg):
    return ",".join(f"'{s}'" for s in cfg["states"])


def _cargo(r):
    return sorted(k[5:] for k in r if k.startswith("crgo_") and r[k] == "X")


def _entity(con, r):
    return resolve(con, r.get("legal_name") or r.get("dba_name") or "", state=r.get("phy_state", ""),
                   city=r.get("phy_city", ""), zip_code=r.get("phy_zip", ""), ids={"usdot": r.get("dot_number")},
                   email=r.get("email_address", ""), phone=r.get("phone", ""))


def _snapshot(con, cfg, r):
    con.execute("INSERT OR REPLACE INTO snapshots(source_id, key, snapshot_date, value_json) VALUES (?,?,?,?)",
                (cfg["id"], r["dot_number"], r.get("mcs150_date") or _ymd_today(),
                 json.dumps({"power_units": _int(r.get("power_units")), "drivers": _int(r.get("total_drivers")),
                             "seen": now_iso()})))


def _ymd_today():
    return now_iso()[:10].replace("-", "")


def run(con, cfg, since, until, fetch=request_json):
    stats = {"fetched": 0, "new_records": 0, "signals": 0, "fleet_growth": 0}
    mi = cfg.get("min_interval", 1.0)
    rng = f"'{_ymd(since)}' AND '{_ymd(until)}'"
    # 1) new carriers
    where = f"phy_state in ({_states(cfg)}) AND status_code='A' AND add_date between {rng}"
    for r in _query(where, fetch, mi):
        stats["fetched"] += 1
        url = f"https://safer.fmcsa.dot.gov/query.asp?searchtype=ANY&query_type=queryCarrierSnapshot&query_param=USDOT&query_string={r['dot_number']}"
        rec_id, is_new = insert_record(con, cfg["id"], f"new:{r['dot_number']}", _iso(r.get("add_date")), url, r)
        stats["new_records"] += int(is_new)
        eid = _entity(con, r)
        pu = _int(r.get("power_units"))
        if add_signal(con, entity_id=eid, record_id=rec_id, source_id=cfg["id"], signal_type="new_motor_carrier",
                      signal_date=_iso(r.get("add_date")), state=r.get("phy_state"), city=r.get("phy_city"),
                      zip_code=r.get("phy_zip"), amount=pu, category="trucking",
                      title=f"New USDOT {r['dot_number']}: {r.get('classdef', '')}, {pu} power unit(s)",
                      details={"usdot": r["dot_number"], "power_units": pu, "drivers": _int(r.get("total_drivers")),
                               "operation": r.get("carrier_operation"), "classdef": r.get("classdef"),
                               "cargo": _cargo(r), "has_email": bool(r.get("email_address")),
                               "org": r.get("business_org_desc")}, source_url=url):
            stats["signals"] += 1
        _snapshot(con, cfg, r)
    # 2) MCS-150 updates -> fleet growth vs. our last snapshot
    where = (f"phy_state in ({_states(cfg)}) AND status_code='A' AND mcs150_date between {rng} "
             f"AND power_units::number >= {int(cfg.get('min_power_units_for_growth', 2))}")
    for r in _query(where, fetch, mi):
        stats["fetched"] += 1
        prev = con.execute("SELECT value_json, snapshot_date FROM snapshots WHERE source_id=? AND key=? "
                           "AND snapshot_date < ? ORDER BY snapshot_date DESC LIMIT 1",
                           (cfg["id"], r["dot_number"], r.get("mcs150_date") or "99999999")).fetchone()
        pu = _int(r.get("power_units"))
        if prev:
            before = json.loads(prev["value_json"])["power_units"]
            delta = pu - before
            if delta >= cfg.get("min_growth_units", 1):
                url = f"https://safer.fmcsa.dot.gov/query.asp?searchtype=ANY&query_type=queryCarrierSnapshot&query_param=USDOT&query_string={r['dot_number']}"
                rec_id, is_new = insert_record(con, cfg["id"], f"upd:{r['dot_number']}:{r.get('mcs150_date')}",
                                               _iso(r.get("mcs150_date")), url, r)
                stats["new_records"] += int(is_new)
                eid = _entity(con, r)
                if add_signal(con, entity_id=eid, record_id=rec_id, source_id=cfg["id"], signal_type="fleet_growth",
                              signal_date=_iso(r.get("mcs150_date")), state=r.get("phy_state"),
                              city=r.get("phy_city"), zip_code=r.get("phy_zip"), amount=delta, category="trucking",
                              title=f"Fleet grew {before} -> {pu} power units (MCS-150 {_iso(r.get('mcs150_date'))})",
                              details={"usdot": r["dot_number"], "before": before, "after": pu,
                                       "baseline_date": _iso(prev["snapshot_date"]), "drivers": _int(r.get("total_drivers")),
                                       "cargo": _cargo(r), "has_email": bool(r.get("email_address"))},
                              source_url=url):
                    stats["signals"] += 1
                    stats["fleet_growth"] += 1
        _snapshot(con, cfg, r)
    return stats


def bootstrap(con, cfg, fetch=request_json, max_rows=400000):
    """Snapshot every active carrier with >= min_power_units in the configured states (baseline for growth)."""
    n = 0
    where = (f"phy_state in ({_states(cfg)}) AND status_code='A' "
             f"AND power_units::number >= {int(cfg.get('min_power_units_for_growth', 2))}")
    for r in _query(where, fetch, cfg.get("min_interval", 1.0), max_rows=max_rows):
        if r.get("dot_number"):
            # baseline is dated at its own MCS-150 date so later filings compare against it
            con.execute("INSERT OR IGNORE INTO snapshots(source_id, key, snapshot_date, value_json) VALUES (?,?,?,?)",
                        (cfg["id"], r["dot_number"], r.get("mcs150_date") or "00000000",
                         json.dumps({"power_units": _int(r.get("power_units")),
                                     "drivers": _int(r.get("total_drivers")), "seen": now_iso()})))
            n += 1
            if n % 5000 == 0:
                con.commit()
    con.commit()
    return n
