"""Rule-based, explainable lead scoring. Every point is attributable to a signal and a rule in config/scoring.json.

score = sum over signals of  rule_points * recency_decay * repeat_factor
        + corroboration bonus (>= 2 distinct signal types) + contactability bonus - flags
capped to [0, 100]. Tiers: A >= 70, B >= 50, C >= 30, otherwise D.
No machine learning on purpose: weights are hypotheses to be tuned against real outcomes (see lead_status table)."""
from __future__ import annotations

import json
import math
import re
from datetime import date

from .adapters.common import looks_like_person
from .db import now_iso

TIERS = [(70, "A"), (50, "B"), (30, "C")]


def tier_of(score: float) -> str:
    for cut, t in TIERS:
        if score >= cut:
            return t
    return "D"


def _matches(rule: dict, s) -> bool:
    st = s["signal_type"]
    want = rule["signal_type"]
    if not (st == want or (want.endswith("*") and st.startswith(want[:-1]))):
        return False
    details = json.loads(s["details_json"] or "{}")
    if rule.get("categories") and s["category"] not in rule["categories"]:
        return False
    if rule.get("exclude_categories") and s["category"] in rule["exclude_categories"]:
        return False
    if rule.get("naics_prefixes") and not any(str(details.get("naics", "")).startswith(p) for p in rule["naics_prefixes"]):
        return False
    if rule.get("role_regex") and not re.search(rule["role_regex"], str(details.get("role", "")), re.I):
        return False
    if rule.get("title_regex") and not re.search(rule["title_regex"], s["title"] or "", re.I):
        return False
    if rule.get("psc_regex") and not re.search(rule["psc_regex"], str(details.get("psc") or ""), re.I):
        return False
    if rule.get("min_amount") is not None and (s["amount"] is None or s["amount"] < rule["min_amount"]):
        return False
    if rule.get("max_amount") is not None and (s["amount"] is None or s["amount"] > rule["max_amount"]):
        return False
    return True


def _rule_points(rule: dict, amount) -> tuple[float, str]:
    pts = float(rule.get("base", 0))
    why = [f"base {rule.get('base', 0)}"]
    a = rule.get("amount")
    if a and amount:
        if a["mode"] == "log10":
            extra = min(a["cap"], a["per_decade"] * max(0.0, math.log10(max(amount, 1) / a["threshold"])))
        else:  # linear per unit
            extra = min(a["cap"], a["per_unit"] * amount)
        pts += extra
        why.append(f"+{extra:.1f} for amount {amount:,.0f}")
    return pts, ", ".join(why)


_ORG_FORMS = ("CORPORATION", "LIMITED LIABILITY", "PARTNERSHIP", "LLC", "INC")


def flags_entity(entity, sigs=()) -> list:
    """Audit SE-07: sole proprietors registered under a person's name are not turned into leads by default
    (personal phone/email: TCPA, CAN-SPAM and privacy exposure). A need can opt in with "exclude_flags": [].
    A registry-declared organisation form (FMCSA business_org_desc) overrides the name heuristic."""
    if not looks_like_person(entity["display_name"], strict=True):
        return []
    for s in sigs:
        org = str(json.loads(s["details_json"] or "{}").get("org") or "").upper()
        if any(f in org for f in _ORG_FORMS):
            return []
    return ["individual"]


def score_entity(con, entity, need_name: str, need: dict, today: date | None = None) -> tuple[float, list, list]:
    today = today or date.today()
    lookback = need.get("lookback_days", 180)
    sigs = con.execute("SELECT * FROM signals WHERE entity_id=? ORDER BY signal_date DESC", (entity["id"],)).fetchall()
    parts, seen_types, flags = [], {}, []
    for s in sigs:
        try:
            age = (today - date.fromisoformat(s["signal_date"])).days
        except ValueError:
            continue
        if age > lookback or age < -366:
            continue
        rule = next((r for r in need["rules"] if _matches(r, s)), None)
        if not rule or rule.get("ignore"):
            continue
        pts, why = _rule_points(rule, s["amount"])
        decay = 0.5 ** (max(age, 0) / need.get("half_life_days", 45))
        n = seen_types.get(rule["id"], 0)
        repeat = need.get("repeat_factor", 0.5) ** n
        seen_types[rule["id"]] = n + 1
        val = pts * decay * repeat
        pflags = ([rule["flag"]] if rule.get("flag") else []) + \
            list(json.loads(s["details_json"] or "{}").get("flags", []))   # data-derived flags (e.g. same_address_carrier)
        parts.append({"_flags": pflags, "signal_id": s["id"], "type": s["signal_type"], "source": s["source_id"], "group": rule.get("group"), "date": s["signal_date"], "rule": rule["id"],
                      "points": round(val, 1), "why": f"{rule.get('label', rule['id'])}: {why}; "
                      f"recency x{decay:.2f}" + (f"; repeat x{repeat:.2f}" if n else ""),
                      "title": s["title"], "url": s["source_url"]})
    if not parts:
        return 0.0, [], []
    # rules sharing a `group` describe ONE real-world event (e.g. a carrier's USDOT record and its authority
    # filings): only the strongest counts, the rest are shown with 0 points
    best = {}
    for p in parts:
        g = p.get("group")
        if g and (g not in best or p["points"] > best[g]["points"]):
            best[g] = p
    for p in parts:
        g = p.get("group")
        if g and best[g] is not p:
            p["why"] += " [same event as a stronger signal: not added]"
            p["points"] = 0.0
    # audit SE-10: flags (and their penalties) come only from signals that actually score
    for p in parts:
        for f in p.pop("_flags", []):
            if p["points"] > 0 and f not in flags:
                flags.append(f)
    if "individual" in flags_entity(entity, sigs) and "individual" in need.get("exclude_flags", ["individual"]):
        return 0.0, [], ["individual"]
    total = sum(p["points"] for p in parts)
    # corroboration only counts INDEPENDENT sources (two FMCSA records about one filing are one event)
    distinct = {p["source"] for p in parts}
    if len(distinct) >= 2:
        b = need.get("corroboration_bonus", 10)
        total += b
        parts.append({"type": "bonus", "points": b, "why": f"corroborated by {len(distinct)} independent sources ({', '.join(sorted(distinct))})"})
    if entity["email"] or entity["phone"]:
        b = need.get("contactable_bonus", 0)
        if b:
            total += b
            parts.append({"type": "bonus", "points": b, "why": "public business contact on record"})
    for f in flags:
        pen = need.get("flag_penalties", {}).get(f, 0)
        if pen:
            total -= pen
            parts.append({"type": "penalty", "points": -pen, "why": f"flag: {f}"})
    return max(0.0, min(100.0, round(total, 1))), parts, flags


def score_all(con, config: dict, needs: list[str] | None = None) -> dict:
    out = {}
    ts = now_iso()
    ents = con.execute("SELECT * FROM entities").fetchall()
    for need_name, need in config["needs"].items():
        if needs and need_name not in needs:
            continue
        con.execute("DELETE FROM scores WHERE need=?", (need_name,))
        n = 0
        for e in ents:
            sc, parts, flags = score_entity(con, e, need_name, need)
            if sc <= 0:
                continue
            con.execute("INSERT INTO scores(entity_id, need, score, tier, explanation_json, computed_at) VALUES (?,?,?,?,?,?)",
                        (e["id"], need_name, sc, tier_of(sc), json.dumps({"parts": parts, "flags": flags}), ts))
            n += 1
        out[need_name] = n
    con.commit()
    return out
