"""Self-contained HTML dashboard (no external assets, light and dark) and a CSV export."""
from __future__ import annotations

import csv
import html
import json

STYLE = """
.viz-root{color-scheme:light;--surface-1:#fff;--text-primary:#191919;--text-secondary:#666;--grid:#e7e7e7;--axis:#c2c2c2;
 --series-1:#257de0;--good:#0aac23;--warning:#fbb315;--critical:#dc3c3d;--row:#fafafa}
@media (prefers-color-scheme:dark){:root:where(:not([data-theme="light"])) .viz-root{color-scheme:dark;--surface-1:#191919;
 --text-primary:#efefef;--text-secondary:#9c9c9c;--grid:#303030;--axis:#474747;--series-1:#338ced;--row:#222}}
body{margin:0}.viz-root{background:var(--surface-1);color:var(--text-primary);font:14px/1.45 -apple-system,system-ui,sans-serif;
 padding:24px;max-width:1080px;min-height:100vh}
h1{font-size:22px;margin:0 0 4px}h2{font-size:16px;margin:28px 0 8px}.s{color:var(--text-secondary);font-size:12px}
.tiles{display:flex;flex-wrap:wrap;gap:12px 32px;margin:16px 0}.tile b{display:block;font-size:24px;font-variant-numeric:tabular-nums}
table{border-collapse:collapse;width:100%}td,th{padding:6px 8px;border-bottom:1px solid var(--grid);text-align:left;vertical-align:top}
th{font-weight:600}.n{text-align:right;font-variant-numeric:tabular-nums}
.st{font-weight:600}.st-STOP{color:var(--critical)}.st-pass{color:var(--good)}.st-pending{color:var(--text-secondary)}
svg text{fill:var(--text-secondary);font-size:11px}.bar{fill:var(--series-1)}.bar:hover{opacity:.8}
.grid{stroke:var(--grid);stroke-width:1}.base{stroke:var(--axis);stroke-width:1}.target{stroke:var(--text-primary);stroke-width:1.5;stroke-dasharray:4 3}
"""

ICON = {"STOP": "■ STOP", "pass": "✓ pass", "pending": "… pending"}


def _money(x):
    return "–" if x is None else (f"−${abs(x):,.0f}" if x < 0 else f"${x:,.0f}")


def _chart(months, target):
    """Bar chart of monthly net profit (one series) with the target as a dashed reference line."""
    if not months:
        return "<p class=s>No entries yet.</p>"
    vals = [months[m]["total"]["net"] for m in months]
    top = max(max(vals), target, 1) * 1.15
    bot = min(min(vals), 0) * 1.15
    W, H, L, B, T = 760, 240, 56, 28, 12
    ph = H - B - T
    y = lambda v: T + (top - v) / (top - bot) * ph
    n = len(vals)
    slot = (W - L - 8) / max(n, 1)
    bw = min(48, slot * 0.6)
    parts = []
    step = 10 ** max(0, len(str(int(top))) - 1)
    for k in range(-20, 21):
        g = k * step
        if bot <= g <= top:
            parts.append(f'<line class=grid x1={L} x2={W - 8} y1={y(g):.1f} y2={y(g):.1f} />'
                         f'<text x={L - 6} y={y(g) + 4:.1f} text-anchor=end>{_money(g)}</text>')
    for i, (m, v) in enumerate(zip(months, vals)):
        x = L + i * slot + (slot - bw) / 2
        y0, y1 = sorted((y(0), y(v)))
        h = max(y1 - y0, 1)
        r = min(4, bw / 2, h)
        # rounded data end, square at the baseline
        if v >= 0:
            d = f"M{x:.1f},{y0 + h:.1f}V{y0 + r:.1f}Q{x:.1f},{y0:.1f} {x + r:.1f},{y0:.1f}H{x + bw - r:.1f}Q{x + bw:.1f},{y0:.1f} {x + bw:.1f},{y0 + r:.1f}V{y0 + h:.1f}Z"
        else:
            d = f"M{x:.1f},{y0:.1f}V{y1 - r:.1f}Q{x:.1f},{y1:.1f} {x + r:.1f},{y1:.1f}H{x + bw - r:.1f}Q{x + bw:.1f},{y1:.1f} {x + bw:.1f},{y1 - r:.1f}V{y0:.1f}Z"
        parts.append(f'<path class=bar d="{d}"><title>{m}: net {_money(v)}</title></path>'
                     f'<text x={x + bw / 2:.1f} y={H - 10} text-anchor=middle>{m}</text>')
    parts.append(f'<line class=base x1={L} x2={W - 8} y1={y(0):.1f} y2={y(0):.1f} />')
    parts.append(f'<line class=target x1={L} x2={W - 8} y1={y(target):.1f} y2={y(target):.1f} />'
                 f'<text x={W - 10} y={y(target) - 5:.1f} text-anchor=end>target {_money(target)}</text>')
    return (f'<svg viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="Monthly net profit against the '
            f'{_money(target)} target; the table below has the same numbers">{"".join(parts)}</svg>')


def write_html(path, today, cfg, months, last30, rules, plasma_next):
    payload = json.dumps({"months": months, "rules": rules}).replace("<", "\\u003c")
    target = float(cfg["target_monthly_net"])
    t30 = last30["total"]
    srows = "".join(
        f"<tr><td>{html.escape(cfg['streams'].get(s, {}).get('name', s))}</td><td class=n>{_money(v['income'])}</td>"
        f"<td class=n>{_money(v['expense'])}</td><td class=n><b>{_money(v['net'])}</b></td><td class=n>{v['hours']:g}</td>"
        f"<td class=n>{'–' if v['per_hour'] is None else '$%.2f' % v['per_hour']}</td></tr>"
        for s, v in last30["streams"].items())
    mrows = "".join(
        f"<tr><td>{m}</td><td class=n>{_money(v['total']['income'])}</td><td class=n>{_money(v['total']['expense'])}</td>"
        f"<td class=n><b>{_money(v['total']['net'])}</b></td><td class=n>{_money(v['total']['tax_set_aside'])}</td>"
        f"<td class=n>{_money(v['total']['after_tax'])}</td><td class=n>{v['total']['hours']:g}</td>"
        f"<td>{'✓ met' if v['total']['net'] >= target else ('… in progress' if m == today[:7] else '✗ below')}</td></tr>"
        for m, v in months.items())
    rrows = "".join(
        f"<tr><td>{html.escape(r['stream'])}</td><td>{html.escape(r['metric'])} ≥ {r['min']:g} by {r['by']}</td>"
        f"<td class=n>{r['value']:g}</td><td class='st st-{r['status']}'>{ICON[r['status']]}</td>"
        f"<td class=s>{html.escape(r['why'])}</td></tr>" for r in rules)
    stops = sum(1 for r in rules if r["status"] == "STOP")
    pl = f"<p>Next plasma visit allowed: <b>{plasma_next}</b> (federal spacing rule; your centre's rules may be stricter).</p>" if plasma_next else ""
    doc = f"""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Cashflow ledger {today}</title><style>{STYLE}</style><body><div class=viz-root>
<h1>Cashflow ledger</h1><p class=s>As of {today}. Net = income − costs. Tax set-aside {cfg['tax_set_aside_rate']:.0%} of positive year-to-date net (a loss month releases earlier set-aside). Target {_money(target)} net a month.</p>
<div class=tiles>
<div class=tile><b>{_money(t30['net'])}</b>net, last 30 days</div>
<div class=tile><b>{_money(t30['after_tax'])}</b>after year-to-date tax set-aside, last 30 days</div>
<div class=tile><b>{t30['hours']:g} h</b>owner hours, last 30 days</div>
<div class=tile><b>{'–' if t30['per_hour'] is None else '$%.2f' % t30['per_hour']}</b>net per hour</div>
<div class=tile><b>{stops}</b>stop rules triggered</div></div>
{pl}
<h2>Monthly net profit</h2>{_chart(months, target)}
<h2>Months</h2><table><tr><th>Month</th><th class=n>Income</th><th class=n>Costs</th><th class=n>Net</th><th class=n>Tax set-aside</th><th class=n>After tax</th><th class=n>Hours</th><th>Target</th></tr>{mrows}</table>
<h2>Last 30 days by stream</h2><table><tr><th>Stream</th><th class=n>Income</th><th class=n>Costs</th><th class=n>Net</th><th class=n>Hours</th><th class=n>Net/hour</th></tr>{srows}</table>
<h2>Stop rules</h2><table><tr><th>Stream</th><th>Rule</th><th class=n>Now</th><th>Status</th><th>Why</th></tr>{rrows}</table>
<script type="application/json" id=data>{payload}</script>
</div></body></html>"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(doc)


def _cell(v):
    s = "" if v is None else str(v)
    return "'" + s if s[:1] in ("=", "+", "-", "@", "\t", "\r") else s


def write_csv(path, rows):
    cols = ["id", "day", "stream", "kind", "amount", "label", "note"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for r in rows:
            w.writerow([r[c] if c in ("id", "amount") else _cell(r[c]) for c in cols])
