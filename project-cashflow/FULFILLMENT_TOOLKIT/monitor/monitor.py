#!/usr/bin/env python3
"""Recurring competitor/page monitor: snapshot public pages, diff against the last run, log changes.

  python3 monitor.py run clients/example.json        # fetch all watched pages, store snapshot, write changes
  python3 monitor.py report clients/example.json     # print the change log since the previous run

Config (JSON): {"client": "...", "cadence": "monthly", "watch": [{"entity": "Jobber", "label": "pricing",
                "url": "https://...", "keywords": ["$", "per month", "user"]}], "notes": "..."}

Design rules: polite (one request per page per run, browser UA, 2 s spacing), public pages only, no
login/paywall bypass; if a page blocks automated access the run records BLOCKED and falls back to the
Wayback Machine's latest capture date as an availability signal (no content scraping of archives).
Snapshots live in monitor_data/<client>/<YYYY-MM-DD>/ ; diffs in changes_<date>.json.
What runs automatically: fetch + diff + change log. What needs a person: judging significance and the
client-facing "so what" (done in the monthly report stage).
"""
from __future__ import annotations

import difflib
import hashlib
import json
import re
import sys
import time
import urllib.request
from datetime import date
from html import unescape
from pathlib import Path

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"
DATA = Path(__file__).resolve().parent / "monitor_data"


def fetch(url: str) -> tuple[int | None, str]:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9"})
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.read(4_000_000).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception as e:  # noqa: BLE001
        return None, str(e)[:200]


def visible_text(html: str) -> str:
    html = re.sub(r"(?is)<(script|style|noscript|svg)[^>]*>.*?</\1>", " ", html)
    html = re.sub(r"(?i)<br\s*/?>|</(p|div|li|h[1-6]|tr|section)>", "\n", html)
    txt = unescape(re.sub(r"<[^>]+>", " ", html))
    lines = [re.sub(r"\s+", " ", ln).strip() for ln in txt.splitlines()]
    return "\n".join(ln for ln in lines if len(ln) > 1)


def prices(text: str) -> list[str]:
    return sorted(set(re.findall(r"[$£€]\s?\d[\d,]*(?:\.\d{2})?(?:\s?/\s?(?:mo|month|user|yr|year))?", text)))


def run(cfg_path: Path) -> Path:
    cfg = json.loads(cfg_path.read_text())
    client = re.sub(r"[^a-z0-9]+", "-", cfg["client"].lower()).strip("-")
    today = date.today().isoformat()
    base = DATA / client
    prev_dirs = sorted(p for p in base.glob("20*") if p.is_dir() and p.name != today) if base.exists() else []
    prev = prev_dirs[-1] if prev_dirs else None
    out = base / today
    out.mkdir(parents=True, exist_ok=True)
    changes = []
    for w in cfg["watch"]:
        key = re.sub(r"[^a-z0-9]+", "-", f"{w['entity']}-{w['label']}".lower())
        code, html = fetch(w["url"])
        rec = {"entity": w["entity"], "label": w["label"], "url": w["url"], "status": code, "date": today}
        if code and 200 <= code < 300 and html:
            text = visible_text(html)
            (out / f"{key}.txt").write_text(text)
            rec.update(hash=hashlib.sha256(text.encode()).hexdigest()[:16], prices=prices(text), chars=len(text))
            if prev and (prev / f"{key}.txt").exists():
                old = (prev / f"{key}.txt").read_text()
                if old != text:
                    diff = [d for d in difflib.unified_diff(old.splitlines(), text.splitlines(), lineterm="", n=0)
                            if d[:1] in "+-" and not d.startswith(("+++", "---"))]
                    old_p, new_p = prices(old), prices(text)
                    kw = [d for d in diff if any(k.lower() in d.lower() for k in w.get("keywords", []))]
                    changes.append({**rec, "changed": True, "price_tokens_added": sorted(set(new_p) - set(old_p)),
                                    "price_tokens_removed": sorted(set(old_p) - set(new_p)), "keyword_lines": kw[:40],
                                    "diff_lines": len(diff), "diff_sample": diff[:60], "since": prev.name})
                else:
                    changes.append({**rec, "changed": False, "since": prev.name})
            else:
                changes.append({**rec, "changed": None, "note": "baseline captured"})
        else:
            wb_code, wb = fetch(f"https://archive.org/wayback/available?url={w['url']}")
            last = None
            try:
                last = json.loads(wb)["archived_snapshots"]["closest"]["timestamp"]
            except Exception:  # noqa: BLE001
                pass
            changes.append({**rec, "changed": None, "note": "BLOCKED or unreachable: check manually",
                            "wayback_latest_capture": last})
        time.sleep(2)
    (out / "run.json").write_text(json.dumps(changes, indent=1))
    (base / f"changes_{today}.json").write_text(json.dumps(changes, indent=1))
    n = sum(1 for c in changes if c.get("changed"))
    print(f"{cfg['client']}: {len(changes)} pages, {n} changed, "
          f"{sum(1 for c in changes if 'BLOCKED' in c.get('note', ''))} blocked → {base / f'changes_{today}.json'}")
    return base / f"changes_{today}.json"


def report(cfg_path: Path) -> None:
    cfg = json.loads(cfg_path.read_text())
    client = re.sub(r"[^a-z0-9]+", "-", cfg["client"].lower()).strip("-")
    logs = sorted((DATA / client).glob("changes_*.json"))
    if not logs:
        sys.exit("no runs yet")
    for c in json.loads(logs[-1].read_text()):
        flag = "CHANGED" if c.get("changed") else ("same" if c.get("changed") is False else c.get("note", ""))
        print(f"- {c['entity']} / {c['label']}: {flag}"
              + (f" | prices +{c['price_tokens_added']} -{c['price_tokens_removed']} | {c['diff_lines']} lines" if c.get("changed") else ""))


if __name__ == "__main__":
    {"run": run, "report": report}[sys.argv[1]](Path(sys.argv[2]))
