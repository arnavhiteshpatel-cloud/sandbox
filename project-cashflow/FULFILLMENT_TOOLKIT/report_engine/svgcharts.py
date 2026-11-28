"""Small, dependency-free SVG charts for print reports.

Follows the dataviz method: thin marks (bars <= 24px, 4px rounded data-end, square at
baseline), hairline recessive grid, one axis only, categorical hues in fixed order,
text in text inks (never series colour), legend for >= 2 series plus selective
direct labels. Light theme only (print). The companion XLSX is the table view.
"""
from __future__ import annotations

from html import escape

# Reference palette (validated light-mode categorical order) + tokens
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
TEXT = "#191919"
TEXT2 = "#666666"
GRID = "#e7e7e7"
AXIS = "#c2c2c2"
SURFACE = "#ffffff"
SEQ = {100: "#cce3fd", 200: "#9dc8f7", 300: "#6aabf1", 400: "#338ced", 450: "#257de0", 500: "#2370cd", 600: "#1757ac", 700: "#0e3d7e"}
NEUTRAL = "#b9b9b9"
FONT = "Inter, 'Segoe UI', Arial, sans-serif"


def _t(x, y, s, size=11, color=TEXT2, anchor="start", weight=400, baseline="middle"):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" font-size="{size}" fill="{color}" '
            f'text-anchor="{anchor}" font-weight="{weight}" dominant-baseline="{baseline}">{escape(str(s))}</text>')


def _hbar_path(x0, y, w, h, r=4):
    """Horizontal bar: square at the baseline (left), 4px rounded data-end (right)."""
    if w <= 0:
        return ""
    r = min(r, w, h / 2)
    return (f'M{x0:.1f},{y:.1f} H{x0 + w - r:.1f} Q{x0 + w:.1f},{y:.1f} {x0 + w:.1f},{y + r:.1f} '
            f'V{y + h - r:.1f} Q{x0 + w:.1f},{y + h:.1f} {x0 + w - r:.1f},{y + h:.1f} H{x0:.1f} Z')


def _vbar_path(x, y0, w, h, r=4):
    """Column: square at the baseline (bottom), rounded data-end (top)."""
    if h <= 0:
        return ""
    r = min(r, h, w / 2)
    top = y0 - h
    return (f'M{x:.1f},{y0:.1f} V{top + r:.1f} Q{x:.1f},{top:.1f} {x + r:.1f},{top:.1f} '
            f'H{x + w - r:.1f} Q{x + w:.1f},{top:.1f} {x + w:.1f},{top + r:.1f} V{y0:.1f} Z')


def _nice_step(span, target=4):
    import math
    raw = span / target if span > 0 else 1
    mag = 10 ** math.floor(math.log10(raw))
    for m in (1, 2, 2.5, 5, 10):
        if m * mag >= raw:
            return m * mag
    return 10 * mag


def _nice_max(v, target=4):
    """Round axis maximum that is a whole number of nice steps."""
    import math
    if v <= 0:
        return 1
    step = _nice_step(v, target)
    return math.ceil(v / step - 1e-9) * step


def _ticks(vmax, n=4):
    """Evenly spaced round ticks that end exactly at vmax (works for caller-fixed maxima like 5)."""
    import math
    mag = 10 ** math.floor(math.log10(vmax)) if vmax > 0 else 1
    for m in (0.1, 0.2, 0.25, 0.5, 1, 2, 2.5, 5, 10):
        step = m * mag
        k = vmax / step
        if abs(k - round(k)) < 1e-9 and 3 <= round(k) <= 6:
            return [round(step * i, 10) for i in range(int(round(k)) + 1)]
    step = _nice_step(vmax, n)
    return [round(step * i, 10) for i in range(int(vmax // step) + 1)]


def _legend(names, x, y, colors=None):
    out, cx = [], x
    for i, n in enumerate(names):
        c = (colors or SERIES)[i]
        out.append(f'<rect x="{cx:.1f}" y="{y - 5:.1f}" width="10" height="10" rx="2" fill="{c}"/>')
        out.append(_t(cx + 15, y, n, 10.5, TEXT))
        cx += 15 + 6.4 * len(n) + 18
    return "".join(out)


def hbar(labels, values, *, width=640, fmt=lambda v: f"{v:,.0f}", highlight=None, color=None,
         bar_h=16, gap=12, label_w=190, title=None, unit_note=None, vmax=None):
    """Single-series horizontal bars (magnitude). highlight: set of labels drawn in slot 1, others neutral."""
    n = len(labels)
    top = 28 if title else 8
    h = top + n * (bar_h + gap) + 26
    plot_w = width - label_w - 70
    vmax = vmax or _nice_max(max(values) if values else 1)
    x0 = label_w
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {h}" width="{width}" height="{h}" role="img">']
    if title:
        parts.append(_t(0, 12, title, 12, TEXT, weight=600))
    for tv in _ticks(vmax):
        gx = x0 + plot_w * tv / vmax
        parts.append(f'<line x1="{gx:.1f}" y1="{top - 4}" x2="{gx:.1f}" y2="{h - 22}" stroke="{GRID}" stroke-width="1"/>')
        parts.append(_t(gx, h - 10, fmt(tv), 9.5, TEXT2, "middle"))
    for i, (lab, v) in enumerate(zip(labels, values)):
        y = top + i * (bar_h + gap)
        c = color or (SERIES[0] if (highlight is None or lab in highlight) else NEUTRAL)
        w = plot_w * (v or 0) / vmax
        parts.append(_t(x0 - 10, y + bar_h / 2, lab, 11, TEXT, "end"))
        parts.append(f'<path d="{_hbar_path(x0, y, w, bar_h)}" fill="{c}"/>' if w > 0 else "")
        parts.append(_t(x0 + w + 6, y + bar_h / 2, fmt(v) if v is not None else "n/a", 10.5, TEXT, weight=500))
    parts.append(f'<line x1="{x0}" y1="{top - 4}" x2="{x0}" y2="{h - 22}" stroke="{AXIS}" stroke-width="1"/>')
    if unit_note:
        parts.append(_t(width, h - 10, unit_note, 9, TEXT2, "end"))
    parts.append("</svg>")
    return "".join(parts)


def grouped_hbar(categories, series: dict, *, width=640, fmt=lambda v: f"{v:,.0f}", bar_h=10, inner=2,
                 gap=14, label_w=190, vmax=None, title=None):
    """Several series per category (identity by colour, fixed slot order; legend always present)."""
    names = list(series)
    k = len(names)
    top = (28 if title else 8) + 18
    group_h = k * bar_h + (k - 1) * inner
    h = top + len(categories) * (group_h + gap) + 24
    plot_w = width - label_w - 60
    allv = [v for vs in series.values() for v in vs if v is not None]
    vmax = vmax or _nice_max(max(allv) if allv else 1)
    x0 = label_w
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {h}" width="{width}" height="{h}" role="img">']
    if title:
        p.append(_t(0, 12, title, 12, TEXT, weight=600))
    p.append(_legend(names, x0, top - 12))
    for tv in _ticks(vmax):
        gx = x0 + plot_w * tv / vmax
        p.append(f'<line x1="{gx:.1f}" y1="{top - 2}" x2="{gx:.1f}" y2="{h - 20}" stroke="{GRID}" stroke-width="1"/>')
        p.append(_t(gx, h - 8, fmt(tv), 9.5, TEXT2, "middle"))
    for ci, cat in enumerate(categories):
        gy = top + ci * (group_h + gap)
        p.append(_t(x0 - 10, gy + group_h / 2, cat, 11, TEXT, "end"))
        for si, nm in enumerate(names):
            v = series[nm][ci]
            y = gy + si * (bar_h + inner)
            w = plot_w * (v or 0) / vmax
            if w > 0:
                p.append(f'<path d="{_hbar_path(x0, y, w, bar_h, 3)}" fill="{SERIES[si]}"/>')
            p.append(_t(x0 + w + 5, y + bar_h / 2, fmt(v) if v is not None else "n/a", 9.5, TEXT))
    p.append(f'<line x1="{x0}" y1="{top - 2}" x2="{x0}" y2="{h - 20}" stroke="{AXIS}" stroke-width="1"/></svg>')
    return "".join(p)


def columns(labels, values, *, width=640, height=260, fmt=lambda v: f"{v:,.0f}", color=None, title=None,
            highlight=None, bar_w=22, label_every=1):
    """Vertical columns (e.g. counts by year/size band). Single axis; values labelled selectively (max/last)."""
    top = 30 if title else 12
    bottom = 34
    left = 46
    plot_h = height - top - bottom
    plot_w = width - left - 10
    vmax = _nice_max(max(values) if values else 1)
    step = plot_w / max(len(labels), 1)
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img">']
    if title:
        p.append(_t(0, 12, title, 12, TEXT, weight=600))
    for tv in _ticks(vmax):
        gy = top + plot_h - plot_h * tv / vmax
        p.append(f'<line x1="{left}" y1="{gy:.1f}" x2="{width - 10}" y2="{gy:.1f}" stroke="{GRID}" stroke-width="1"/>')
        p.append(_t(left - 6, gy, fmt(tv), 9.5, TEXT2, "end"))
    base = top + plot_h
    imax = values.index(max(values)) if values else -1
    for i, (lab, v) in enumerate(zip(labels, values)):
        cx = left + step * i + step / 2
        bw = min(bar_w, step * 0.6)
        hh = plot_h * v / vmax
        c = color or (SERIES[0] if (highlight is None or lab in highlight) else NEUTRAL)
        if hh > 0:
            p.append(f'<path d="{_vbar_path(cx - bw / 2, base, bw, hh)}" fill="{c}"/>')
        if i == imax or i == len(values) - 1 or (highlight and lab in highlight):
            p.append(_t(cx, base - hh - 8, fmt(v), 9.5, TEXT, "middle", 500))
        if i % label_every == 0:
            p.append(_t(cx, base + 14, lab, 9.5, TEXT2, "middle"))
    p.append(f'<line x1="{left}" y1="{base}" x2="{width - 10}" y2="{base}" stroke="{AXIS}" stroke-width="1"/></svg>')
    return "".join(p)


def lines(x_labels, series: dict, *, width=640, height=260, fmt=lambda v: f"{v:,.0f}", title=None, vmin=None):
    """Change over time; 2px lines, >=8px end markers with surface ring, direct end labels (<=4 series)."""
    names = list(series)
    top = (30 if title else 12) + 16
    bottom, left, right = 30, 50, 120
    plot_h, plot_w = height - top - bottom, width - left - right
    allv = [v for vs in series.values() for v in vs if v is not None]
    lo = vmin if vmin is not None else 0
    hi = _nice_max(max(allv))
    n = len(x_labels)
    X = lambda i: left + plot_w * (i / max(n - 1, 1))
    Y = lambda v: top + plot_h - plot_h * (v - lo) / (hi - lo)
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img">']
    if title:
        p.append(_t(0, 12, title, 12, TEXT, weight=600))
    if len(names) > 1:
        p.append(_legend(names, left, top - 18))
    for tv in _ticks(hi - lo):
        gy = Y(lo + tv)
        p.append(f'<line x1="{left}" y1="{gy:.1f}" x2="{left + plot_w}" y2="{gy:.1f}" stroke="{GRID}" stroke-width="1"/>')
        p.append(_t(left - 6, gy, fmt(lo + tv), 9.5, TEXT2, "end"))
    for i, xl in enumerate(x_labels):
        p.append(_t(X(i), top + plot_h + 14, xl, 9.5, TEXT2, "middle"))
    for si, nm in enumerate(names):
        pts = [(X(i), Y(v)) for i, v in enumerate(series[nm]) if v is not None]
        d = " ".join(f"{'M' if j == 0 else 'L'}{x:.1f},{y:.1f}" for j, (x, y) in enumerate(pts))
        p.append(f'<path d="{d}" fill="none" stroke="{SERIES[si]}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>')
        ex, ey = pts[-1]
        p.append(f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="4.5" fill="{SERIES[si]}" stroke="{SURFACE}" stroke-width="2"/>')
        if len(names) <= 4:
            p.append(_t(ex + 9, ey, f"{nm} {fmt(series[nm][-1])}", 10, TEXT))
    p.append("</svg>")
    return "".join(p)


def range_dots(rows, *, width=640, fmt=lambda v: f"${v:,.0f}", label_w=150, title=None, vmax=None, row_h=30):
    """Price ladders: one row per entity, a hairline from min to max with a dot per tier (labelled).
    rows: [(entity, [(tier_name, value), ...]), ...]"""
    top = (28 if title else 8) + 6
    h = top + len(rows) * row_h + 26
    plot_w = width - label_w - 40
    allv = [v for _, tiers in rows for _, v in tiers if v is not None]
    vmax = vmax or _nice_max(max(allv))
    X = lambda v: label_w + plot_w * v / vmax
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {h}" width="{width}" height="{h}" role="img">']
    if title:
        p.append(_t(0, 12, title, 12, TEXT, weight=600))
    for tv in _ticks(vmax, 5):
        gx = X(tv)
        p.append(f'<line x1="{gx:.1f}" y1="{top - 6}" x2="{gx:.1f}" y2="{h - 22}" stroke="{GRID}" stroke-width="1"/>')
        p.append(_t(gx, h - 10, fmt(tv), 9.5, TEXT2, "middle"))
    for ri, (ent, tiers) in enumerate(rows):
        y = top + ri * row_h + row_h / 2
        p.append(_t(label_w - 10, y, ent, 11, TEXT, "end", 500))
        vals = [v for _, v in tiers if v is not None]
        if not vals:
            p.append(_t(label_w + 4, y, "no public list price", 10, TEXT2))
            continue
        p.append(f'<line x1="{X(min(vals)):.1f}" y1="{y:.1f}" x2="{X(max(vals)):.1f}" y2="{y:.1f}" stroke="{SERIES[0]}" stroke-width="2" stroke-opacity="0.35"/>')
        for ti, (tn, v) in enumerate(tiers):
            if v is None:
                continue
            p.append(f'<circle cx="{X(v):.1f}" cy="{y:.1f}" r="4.5" fill="{SERIES[0]}" stroke="{SURFACE}" stroke-width="2"/>')
            above = ti % 2 == 0
            p.append(_t(X(v), y + (-11 if above else 12), f"{tn} {fmt(v)}", 8.5, TEXT2, "middle"))
    p.append("</svg>")
    return "".join(p)
