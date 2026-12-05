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
AUTH = "https://datahub.transportation.gov/resource/yu5v-wbh6.json"   # Motus authority history, daily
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


def _check(rows):
    if rows and not (isinstance(rows, list) and isinstance(rows[0], dict) and "dot_number" in rows[0]):
        raise RuntimeError("FMCSA census response shape changed (no dot_number) - check dataset az4n-8mr2")
    return rows


def _query(where, fetch, min_interval, max_rows=60000, order="dot_number"):
    offset = 0
    while offset < max_rows:
        rows = _check(fetch(BASE, params={"$select": ",".join(COLS), "$where": where, "$order": order,
                                          "$limit": PAGE, "$offset": offset}, min_interval=min_interval))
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


def run(con, cfg, since, until, fetch=None):
    fetch = fetch or request_json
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
                                       "baseline_date": _iso(prev["snapshot_date"]), "org": r.get("business_org_desc"), "drivers": _int(r.get("total_drivers")),
                                       "cargo": _cargo(r), "has_email": bool(r.get("email_address"))},
                              source_url=url):
                    stats["signals"] += 1
                    stats["fleet_growth"] += 1
        _snapshot(con, cfg, r)
    if cfg.get("authority_feed", True):
        _authority(con, cfg, since, until, fetch, stats)
    if cfg.get("check_same_address", True):
        annotate_same_address(con, cfg, fetch, stats)
    return stats


def _soql_str(v) -> str:
    return "'" + str(v).replace("'", "''") + "'"


def annotate_same_address(con, cfg, fetch=None, stats=None, min_units=None):
    """Red-team fix (RT3): a 'new' fleet registered at the address of another active carrier is often a
    restructuring (sister LLC, re-registration) rather than new equipment demand. For every new-carrier signal
    with >= min_units power units not yet checked, look up other active USDOT numbers at the same street + ZIP
    and record them; the scorer turns details.flags into penalties. Idempotent: checked signals are skipped,
    so the first run after an upgrade also annotates the existing backlog."""
    fetch = fetch or request_json
    min_units = min_units if min_units is not None else int(cfg.get("same_address_min_units", 3))
    mi = cfg.get("min_interval", 1.0)
    todo = con.execute("SELECT s.id, s.details_json, s.title, r.raw_json FROM signals s JOIN records r ON r.id=s.record_id "
                       "WHERE s.source_id=? AND s.signal_type='new_motor_carrier' AND s.amount >= ? "
                       "AND s.details_json NOT LIKE '%same_address_checked%'", (cfg["id"], min_units)).fetchall()
    n = 0
    for sig in todo:
        raw = json.loads(sig["raw_json"])
        street, zp, dot = (raw.get("phy_street") or "").strip(), (raw.get("phy_zip") or "")[:5], raw.get("dot_number")
        d = json.loads(sig["details_json"] or "{}")
        others = []
        if street and zp:
            try:
                rows = fetch(BASE, params={"$select": "dot_number,legal_name,add_date,power_units,status_code",
                                           "$where": f"phy_zip like {_soql_str(zp + '%')} AND upper(phy_street)={_soql_str(street.upper())} "
                                                     f"AND dot_number != {_soql_str(dot)} AND status_code='A'",
                                           "$limit": 20}, min_interval=mi) or []
            except Exception as e:  # noqa: BLE001 - one failed lookup must not stop ingestion
                if stats is not None:
                    stats.setdefault("warnings", []).append(f"same-address lookup failed for USDOT {dot}: {e}")
                continue
            others = [{"usdot": o.get("dot_number"), "name": o.get("legal_name"), "added": _iso(o.get("add_date") or ""),
                       "power_units": _int(o.get("power_units"))} for o in rows]
        d["same_address_checked"] = True
        d["same_address_carriers"] = others
        if others:
            d["flags"] = sorted(set(d.get("flags", [])) | {"same_address_carrier"})
        con.execute("UPDATE signals SET details_json=?, title=? WHERE id=?",
                    (json.dumps(d, sort_keys=True),
                     (sig["title"] + (f" [shares address with {len(others)} other active carrier(s)]" if others and "shares address" not in sig["title"] else ""))[:300],
                     sig["id"]))
        n += 1
    if stats is not None:
        stats["same_address_checked"] = n
    return n


def _keyset(where, fetch, min_interval, after=""):
    """Keyset pagination on dot_number (text order): fast at any depth and resumable."""
    last = after
    while True:
        w = where + (f" AND dot_number > '{last}'" if last else "")
        rows = fetch(BASE, params={"$select": ",".join(COLS), "$where": w, "$order": "dot_number",
                                   "$limit": PAGE}, min_interval=min_interval)
        if not rows:
            return
        yield from rows
        last = rows[-1]["dot_number"]
        if len(rows) < PAGE:
            return


def _authority(con, cfg, since, until, fetch, stats):
    """Operating-authority applications (Pending) and grants, joined to the census for location/contact.
    Pending = the carrier must file liability (BIPD) insurance before FMCSA grants authority: the earliest
    public moment a new trucking business is visible with a concrete insurance and equipment need."""
    mi = cfg.get("min_interval", 1.0)
    want = {"Pending": "authority_pending", "Active": "authority_granted"}
    auth_rows, offset = [], 0
    where = (f"status_change_date between '{_ymd(since)}' AND '{_ymd(until)}' AND op_auth_status in ('Pending','Active') "
             f"AND op_auth_type like 'Motor Carrier of Property%'")
    while True:
        rows = fetch(AUTH, params={"$where": where, "$order": "usdot_number", "$limit": 5000, "$offset": offset},
                     min_interval=mi)
        auth_rows += rows or []
        if not rows or len(rows) < 5000 or offset > 200000:
            break
        offset += 5000
    by_dot = {}
    for a in auth_rows:
        if a.get("usdot_number"):
            by_dot.setdefault(a["usdot_number"], []).append(a)
    dots = sorted(by_dot)
    census = {}
    for i in range(0, len(dots), 150):
        batch = ",".join(f"'{d}'" for d in dots[i:i + 150])
        rows = fetch(BASE, params={"$select": ",".join(COLS), "$where": f"dot_number in ({batch}) AND phy_state in ({_states(cfg)})",
                                   "$limit": 1000}, min_interval=mi)
        for r in rows or []:
            census[r["dot_number"]] = r
    for dot, items in by_dot.items():
        r = census.get(dot)
        if not r:
            continue                      # outside target states (or not yet in census)
        for a in items:
            stype = want.get(a.get("op_auth_status"))
            if not stype or (stype == "authority_granted" and a.get("reason") != "Granted"):
                continue
            stats["fetched"] += 1
            url = f"https://safer.fmcsa.dot.gov/query.asp?searchtype=ANY&query_type=queryCarrierSnapshot&query_param=USDOT&query_string={dot}"
            rec_id, is_new = insert_record(con, cfg["id"], f"auth:{a['docket_number']}:{a['op_auth_status']}:{a['status_change_date']}",
                                           _iso(a["status_change_date"]), url, {"authority": a, "census": r})
            stats["new_records"] += int(is_new)
            eid = _entity(con, r)
            pu = _int(r.get("power_units"))
            if add_signal(con, entity_id=eid, record_id=rec_id, source_id=cfg["id"], signal_type=stype,
                          signal_date=_iso(a["status_change_date"]), state=r.get("phy_state"), city=r.get("phy_city"),
                          zip_code=r.get("phy_zip"), amount=pu, category="trucking",
                          title=f"{a['docket_number']} authority {a['op_auth_status'].lower()} ({a.get('reason')}), "
                                f"{pu} power unit(s), USDOT {dot}",
                          details={"usdot": dot, "docket": a["docket_number"], "status": a["op_auth_status"],
                                   "reason": a.get("reason"), "power_units": pu, "cargo": _cargo(r),
                                   "carrier_added": _iso(r.get("add_date")), "has_email": bool(r.get("email_address")),
                                   "org": r.get("business_org_desc")},
                          source_url=url):
                stats["signals"] += 1
                stats[stype] = stats.get(stype, 0) + 1


def bootstrap(con, cfg, fetch=None, max_rows=400000):
    """Snapshot every active carrier with >= min_power_units in the configured states (baseline for growth)."""
    fetch = fetch or request_json
    n = 0
    where = (f"phy_state in ({_states(cfg)}) AND status_code='A' "
             f"AND power_units::number >= {int(cfg.get('min_power_units_for_growth', 2))}")
    # resume after the highest DOT number already snapshotted by a previous (interrupted) bootstrap
    mk = f"bootstrap_progress:{cfg['id']}"
    row = con.execute("SELECT v FROM meta WHERE k=?", (mk,)).fetchone()
    after = row[0] if row and row[0] != "done" else ""
    for r in _keyset(where, fetch, cfg.get("min_interval", 0.5), after=after):
        if n >= max_rows:
            break
        if r.get("dot_number"):
            # baseline is dated at its own MCS-150 date so later filings compare against it
            con.execute("INSERT OR IGNORE INTO snapshots(source_id, key, snapshot_date, value_json) VALUES (?,?,?,?)",
                        (cfg["id"], r["dot_number"], r.get("mcs150_date") or "00000000",
                         json.dumps({"power_units": _int(r.get("power_units")),
                                     "drivers": _int(r.get("total_drivers")), "seen": now_iso()})))
            n += 1
            if n % 5000 == 0:
                con.execute("INSERT OR REPLACE INTO meta(k, v) VALUES (?, ?)", (mk, r["dot_number"]))
                con.commit()
    else:
        con.execute("INSERT OR REPLACE INTO meta(k, v) VALUES (?, 'done')", (mk,))
    con.commit()
    return n
