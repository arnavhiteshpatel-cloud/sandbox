"""Daily CSV and a self-contained HTML report (no external assets)."""
from __future__ import annotations

import csv
import html
import json

FIELDS = ["name", "edition", "variation", "finish", "ck_buy", "ck_qty", "ask_nm", "ask_qty", "net", "margin",
          "status", "ck_url", "mp_url"]


def _cell(v):
    s = "" if v is None else str(v)
    return "'" + s if s[:1] in ("=", "+", "-", "@") else s   # spreadsheet formula guard


def write_csv(path, opps, status):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(FIELDS)
        for o in opps:
            d = o.as_dict()
            d["status"] = status.get(o.key, "")
            w.writerow([_cell(d[k]) for k in FIELDS])


def _link(url, text):
    if not url.startswith("https://"):
        return html.escape(text)
    return f'<a href="{html.escape(url, quote=True)}" rel="noopener noreferrer" target="_blank">{html.escape(text)}</a>'


def write_html(path, scan_date, meta, stats, opps, status, basket, totals, persist, costs, copies=1):
    payload = json.dumps({"stats": stats, "totals": totals}).replace("<", "\\u003c")
    sa = persist.get("stage_a") or {}
    rows = []
    for o in opps[:400]:
        rows.append("<tr>" + "".join([
            f"<td>{html.escape(o.name)}<div class=s>{html.escape(o.edition)} {html.escape(o.variation)}</div></td>",
            f"<td>{o.finish}</td>", f"<td class=n>${o.ck_buy:.2f}<div class=s>wants {o.ck_qty}</div></td>",
            f"<td class=n>${o.ask_nm:.2f}<div class=s>{o.ask_qty} listed</div></td>",
            f"<td class=n><b>${o.net:.2f}</b><div class=s>{o.margin:.0%}</div></td>",
            f"<td>{html.escape(status.get(o.key, ''))}</td>",
            f"<td>{_link(o.mp_url, 'Mana Pool')} · {_link(o.ck_url, 'Card Kingdom')}</td>"]) + "</tr>")
    brows = "".join(f"<tr><td>{l['qty']}× {html.escape(l['name'])}<div class=s>{html.escape(l['edition'])}</div></td>"
                    f"<td class=n>${l['ask_nm']:.2f}</td><td class=n>${l['ck_buy']:.2f}</td><td class=n>${l['net_each']:.2f}</td>"
                    f"<td>{_link(l['mp_url'], 'buy')}</td></tr>" for l in basket)
    pd = persist.get("per_day", [])[-14:]
    prow = "".join(f"<tr><td>{d['date']}</td><td class=n>{d['qualifying']}</td><td class=n>{'' if d['new'] is None else d['new']}</td>"
                   f"<td class=n>{'' if d['persisting'] is None else d['persisting']}</td></tr>" for d in pd)
    doc = f"""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Buylist spreads {scan_date}</title>
<style>body{{font:14px/1.45 -apple-system,system-ui,sans-serif;margin:24px;color:#1d1d1f;max-width:1100px}}
table{{border-collapse:collapse;width:100%;margin:8px 0 24px}}td,th{{border-bottom:1px solid #e5e5e5;padding:6px 8px;text-align:left;vertical-align:top}}
th{{font-weight:600;background:#fafafa}}.n{{text-align:right;font-variant-numeric:tabular-nums}}.s{{color:#6e6e73;font-size:12px}}
.k{{display:inline-block;margin:0 24px 12px 0}}.k b{{display:block;font-size:22px}}.warn{{background:#fff8e1;padding:10px;border-radius:6px}}</style>
<h1>Card Kingdom buylist vs Mana Pool NM asks: {scan_date}</h1>
<p class=s>Card Kingdom list created {html.escape(str(meta.get('ck_created')))} · Mana Pool prices as of {html.escape(str(meta.get('mp_as_of')))}.
Every figure is an estimate from public prices; check the live price, condition and seller shipping before buying anything.</p>
<div class=k><b>{stats['qualifying']}</b>qualifying printings</div>
<div class=k><b>${totals['expected_net']:.0f}</b>expected net, suggested basket</div>
<div class=k><b>{totals['cards']}</b>cards · ${totals.get('cash_out', totals['spend_at_ask']):.0f} at checkout (${totals['spend_at_ask']:.0f} at ask)</div>
<div class=k><b>{persist.get('median_run_scans') or '–'}</b>median scans a gap lasts</div>
<div class=k><b>{sa.get('new_last_7_days', '–')}</b>new ≥ ${sa.get('min_net', 1.6):.2f} in 7 days · Stage A: {html.escape(str(sa.get('status', '')))}</div>
<p class=warn>Cost model: tax {costs['sales_tax_rate']:.0%}, inbound shipping ${costs['buy_ship_per_card']:.2f}/card, outbound ${costs['sell_ship_per_card']:.2f}/card,
buyer fee {costs['buy_fee_rate']:.1%}, {costs['downgrade_share']:.0%} of cards paid at {costs['downgrade_factor']:.0%} ({costs['downgrade_factor_foil']:.0%} foils). Edit <code>config.json</code> if your real costs differ.</p>
<h2>Suggested basket (best net per dollar spent, at most {copies} cop{'y' if copies == 1 else 'ies'} each)</h2>
<table><tr><th>Card</th><th class=n>NM ask</th><th class=n>CK pays</th><th class=n>Net each</th><th></th></tr>{brows}</table>
<h2>Last 14 scans</h2><table><tr><th>Date</th><th class=n>Qualifying</th><th class=n>New</th><th class=n>Still open</th></tr>{prow}</table>
<h2>All qualifying printings (top 400)</h2>
<table><tr><th>Card</th><th>Finish</th><th class=n>CK buys</th><th class=n>Lowest NM</th><th class=n>Net/card</th><th>Status</th><th>Links</th></tr>{''.join(rows)}</table>
<script type="application/json" id=data>{payload}</script>
</html>"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(doc)
