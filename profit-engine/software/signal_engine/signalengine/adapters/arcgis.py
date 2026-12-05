"""ArcGIS FeatureServer adapter (many city/county portals: Louisville, Lexington, ...). Config-driven like socrata.

Dates in ArcGIS are epoch milliseconds; they are converted to ISO strings before shared processing."""
from __future__ import annotations

from datetime import datetime, timezone

from ..http import request_json
from .socrata import process_rows

PAGE = 1000


def features(cfg, since, until, fetch):
    df = cfg["date_field"]
    where = (f"{df} >= timestamp '{since.isoformat()} 00:00:00' AND {df} <= timestamp '{until.isoformat()} 23:59:59'")
    if cfg.get("where"):
        where += f" AND ({cfg['where']})"
    offset = 0
    while offset < cfg.get("max_rows", 20000):
        resp = fetch(cfg["url"].rstrip("/") + "/query", params={
            "where": where, "outFields": "*", "orderByFields": f"{df} DESC", "resultOffset": offset,
            "resultRecordCount": PAGE, "returnGeometry": "false", "f": "json"}, min_interval=cfg.get("min_interval", 1.0))
        if "error" in resp:
            raise RuntimeError(f"ArcGIS error: {resp['error']}")
        feats = resp.get("features", [])
        for f in feats:
            row = dict(f.get("attributes", {}))
            for k in cfg.get("epoch_fields", [df]):
                if isinstance(row.get(k), (int, float)):
                    row[k] = datetime.fromtimestamp(row[k] / 1000, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
            yield row
        if not resp.get("exceededTransferLimit") and len(feats) < PAGE:
            break
        offset += PAGE


def run(con, cfg, since, until, fetch=None):
    fetch = fetch or request_json
    return process_rows(con, cfg, features(cfg, since, until, fetch))
