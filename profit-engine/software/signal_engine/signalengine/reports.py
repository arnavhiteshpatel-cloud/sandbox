"""Lead queries, CSV/JSON export, Markdown/HTML digest, static dashboard, optional SMTP delivery."""
from __future__ import annotations

import csv
import html
import json
import os
import smtplib
from email.message import EmailMessage
from pathlib import Path

LEAD_SQL = """
SELECT e.id AS entity_id, e.display_name, e.state, e.city, e.zip, e.email, e.phone, e.ids_json,
       s.need, s.score, s.tier, s.explanation_json, s.computed_at,
       (SELECT MAX(signal_date) FROM signals g WHERE g.entity_id=e.id) AS last_signal,
       (SELECT GROUP_CONCAT(DISTINCT g.signal_type) FROM signals g WHERE g.entity_id=e.id) AS signal_types,
       (SELECT GROUP_CONCAT(DISTINCT g.category) FROM signals g WHERE g.entity_id=e.id) AS categories,
       IFNULL(ls.status, 'new') AS status
FROM scores s JOIN entities e ON e.id = s.entity_id
LEFT JOIN lead_status ls ON ls.entity_id = e.id AND ls.need = s.need
WHERE s.need = :need AND s.score >= :min_score
"""


def query_leads(con, need="equipment_finance", state=None, tier=None, min_score=0, signal_type=None,
                category=None, since=None, include_closed=False, limit=500):
    sql, p = LEAD_SQL, {"need": need, "min_score": min_score}
    if state:
        sql += " AND e.state IN (%s)" % ",".join(f":st{i}" for i, _ in enumerate(state.split(",")))
        p.update({f"st{i}": s.strip().upper() for i, s in enumerate(state.split(","))})
    if tier:
        sql += " AND s.tier IN (%s)" % ",".join(f":t{i}" for i, _ in enumerate(tier))
        p.update({f"t{i}": t for i, t in enumerate(tier.upper())})
    if signal_type:
        sql += " AND EXISTS (SELECT 1 FROM signals g WHERE g.entity_id=e.id AND g.signal_type LIKE :stype)"
        p["stype"] = signal_type + "%"
    if category:
        sql += " AND EXISTS (SELECT 1 FROM signals g WHERE g.entity_id=e.id AND g.category = :cat)"
        p["cat"] = category
    if since:
        sql += " AND (SELECT MAX(signal_date) FROM signals g WHERE g.entity_id=e.id) >= :since"
        p["since"] = since
    if not include_closed:
        sql += " AND IFNULL(ls.status,'new') NOT IN ('won','lost','ignore','do_not_contact')"
    sql += " ORDER BY s.score DESC, last_signal DESC LIMIT :limit"
    p["limit"] = limit
    rows = [dict(r) for r in con.execute(sql, p).fetchall()]
    for r in rows:
        exp = json.loads(r.pop("explanation_json"))
        r["flags"] = ",".join(exp.get("flags", []))
        r["reasons"] = " | ".join(f"{x['points']:+.0f} {x['why']}" for x in exp["parts"])
        # audit SE-05/06: only http(s) URLs without whitespace survive into reports and dashboards
        r["evidence_urls"] = " ".join(sorted({x["url"] for x in exp["parts"] if _safe_url(x.get("url"))}))
        r["top_signal"] = next((x.get("title") for x in exp["parts"] if x.get("title")), "")
    return rows


def _safe_url(u) -> bool:
    return isinstance(u, str) and u.lower().startswith(("https://", "http://")) and not any(c.isspace() for c in u)


def _cell(v):
    """Audit SE-04: neutralise spreadsheet formulas (=, +, -, @, tab, CR) in exported text cells."""
    if isinstance(v, str) and v[:1] in ("=", "+", "-", "@", "\t", "\r"):
        return "'" + v
    return v


EXPORT_COLS = ["entity_id", "display_name", "state", "city", "zip", "email", "phone", "need", "score", "tier",
               "flags", "status", "last_signal", "signal_types", "categories", "top_signal", "reasons",
               "evidence_urls", "ids_json", "computed_at"]


def export(rows, path: str, fmt: str = "csv"):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    if fmt == "json":
        Path(path).write_text(json.dumps(rows, indent=1))
    else:
        with open(path, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=EXPORT_COLS, extrasaction="ignore")
            w.writeheader()
            w.writerows([{k: _cell(v) for k, v in r.items()} for r in rows])
    return path


def digest_markdown(rows, need, days, max_items=25) -> str:
    out = [f"# Signal digest — {need} — last {days} days", "",
           f"{len(rows)} open leads matched; top {min(len(rows), max_items)} shown. Scores are rule-based "
           "hypotheses, not credit decisions. Verify each source link before outreach.", ""]
    for r in rows[:max_items]:
        out += [f"## [{r['tier']}] {r['score']:.0f} — {r['display_name']} ({r['city'].title()}, {r['state']})",
                f"- Latest signal {r['last_signal']}: {r['top_signal']}",
                f"- Why: {r['reasons']}",
                f"- Flags: {r['flags'] or 'none'}; contact on record: {'email ' if r['email'] else ''}{'phone' if r['phone'] else ''}".rstrip(),
                f"- Evidence: {r['evidence_urls']}", ""]
    return "\n".join(out)


def send_email(subject: str, body: str, to: str):
    """SMTP settings from environment: SE_SMTP_HOST, SE_SMTP_PORT, SE_SMTP_USER, SE_SMTP_PASS, SE_SMTP_FROM,
    SE_SMTP_SSL=1 for implicit TLS (port 465); otherwise STARTTLS (port 587)."""
    host = os.environ.get("SE_SMTP_HOST")
    if not host:
        raise RuntimeError("SE_SMTP_HOST not set; digest written to file only")
    msg = EmailMessage()
    msg["Subject"], msg["From"], msg["To"] = subject, os.environ.get("SE_SMTP_FROM", os.environ.get("SE_SMTP_USER")), to
    msg.set_content(body)
    ssl_mode = os.environ.get("SE_SMTP_SSL") == "1"
    port = int(os.environ.get("SE_SMTP_PORT", "465" if ssl_mode else "587"))
    with (smtplib.SMTP_SSL(host, port, timeout=60) if ssl_mode else smtplib.SMTP(host, port, timeout=60)) as s:
        if not ssl_mode:
            s.starttls()
        if os.environ.get("SE_SMTP_USER"):
            s.login(os.environ["SE_SMTP_USER"], os.environ["SE_SMTP_PASS"])
        s.send_message(msg)


DASH = """<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Signal Engine — leads</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
:root{--fg:#1d2430;--muted:#5b6575;--line:#e3e6ea;--bg:#fff;--a:#0b6e4f;--b:#2c6db5;--c:#8a6d1f;--d:#777}
@media (prefers-color-scheme:dark){:root{--fg:#e6e9ee;--muted:#9aa3b2;--line:#2b313b;--bg:#14171c}}
body{font:14px/1.45 system-ui,-apple-system,Segoe UI,sans-serif;color:var(--fg);background:var(--bg);margin:0;padding:20px 24px}
h1{font-size:20px;margin:0 0 4px} .sub{color:var(--muted);margin-bottom:14px}
.bar{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px;align-items:center}
input,select{font:inherit;padding:6px 8px;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--fg)}
table{border-collapse:collapse;width:100%} th,td{text-align:left;padding:7px 8px;border-bottom:1px solid var(--line);vertical-align:top}
th{position:sticky;top:0;background:var(--bg);cursor:pointer;font-weight:600;white-space:nowrap}
td.n{text-align:right;font-variant-numeric:tabular-nums}
.t{display:inline-block;min-width:18px;text-align:center;border-radius:4px;color:#fff;font-weight:600;padding:0 4px}
.tA{background:var(--a)}.tB{background:var(--b)}.tC{background:var(--c)}.tD{background:var(--d)}
details summary{cursor:pointer;color:var(--muted)} .why{font-size:12px;color:var(--muted);white-space:pre-wrap}
a{color:var(--b)}
</style></head><body>
<h1>Signal Engine — __NEED__</h1>
<div class="sub">Generated __TS__ · __N__ leads · rule-based scores (hypotheses, not credit decisions) · every row links to its public source</div>
<div class="bar"><input id="q" placeholder="Search name, city, signal…" size="30">
<select id="st"><option value="">All states</option></select>
<select id="tier"><option value="">All tiers</option><option>A</option><option>B</option><option>C</option><option>D</option></select>
<select id="typ"><option value="">All signal types</option></select>
<span id="cnt" class="sub"></span></div>
<table><thead><tr><th data-k="score">Score</th><th data-k="display_name">Business</th><th data-k="city">Location</th>
<th data-k="signal_types">Signals</th><th data-k="last_signal">Latest</th><th>Why</th></tr></thead><tbody id="tb"></tbody></table>
<script>
const D=__DATA__;const tb=document.getElementById('tb');let key='score',dir=-1;
const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const uniq=a=>[...new Set(a)].filter(Boolean).sort();
uniq(D.map(r=>r.state)).forEach(s=>st.add(new Option(s,s)));
uniq(D.flatMap(r=>(r.signal_types||'').split(','))).forEach(s=>typ.add(new Option(s,s)));
function draw(){const q=document.getElementById('q').value.toLowerCase();
const rows=D.filter(r=>(!st.value||r.state==st.value)&&(!tier.value||r.tier==tier.value)&&(!typ.value||(r.signal_types||'').split(',').includes(typ.value))
&&(!q||(r.display_name+' '+r.city+' '+r.top_signal+' '+r.categories).toLowerCase().includes(q)))
.sort((a,b)=>(a[key]>b[key]?1:a[key]<b[key]?-1:0)*dir);
cnt.textContent=(rows.length>1500?'1500 of '+rows.length:rows.length)+' shown';
tb.innerHTML=rows.slice(0,1500).map(r=>`<tr><td class="n"><span class="t t${r.tier}">${r.tier}</span> ${Math.round(r.score)}</td>
<td><b>${esc(r.display_name)}</b>${r.flags?` <small>(${esc(r.flags)})</small>`:''}<br><small>${esc(r.email||'')} ${esc(r.phone||'')}</small></td>
<td>${esc(r.city)}, ${esc(r.state)} ${esc(r.zip)}</td><td>${esc((r.signal_types||'').replaceAll(',',', '))}</td><td>${esc(r.last_signal)}</td>
<td>${esc(r.top_signal)}<details><summary>score breakdown & sources</summary><div class="why">${esc(r.reasons.replaceAll(' | ','\\n'))}</div>
${r.evidence_urls.split(' ').filter(u=>/^https?:[/][/]/i.test(u)).map(u=>`<a href="${esc(u)}" target="_blank" rel="noopener">source</a>`).join(' ')}</details></td></tr>`).join('');}
['q','st','tier','typ'].forEach(i=>document.getElementById(i).addEventListener('input',draw));
document.querySelectorAll('th[data-k]').forEach(th=>th.onclick=()=>{dir=key==th.dataset.k?-dir:-1;key=th.dataset.k;draw()});draw();
</script></body></html>"""


def dashboard(rows, need, path, ts):
    # audit SE-09: escape every '<' so no field can close the script or open an HTML comment
    data = json.dumps(rows).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    page = (DASH.replace("__NEED__", html.escape(need)).replace("__TS__", html.escape(ts))
            .replace("__N__", str(len(rows))).replace("__DATA__", data))
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(page)
    return path
