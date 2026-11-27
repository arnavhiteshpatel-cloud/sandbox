"""Per-session PDF research report (reportlab)."""
from __future__ import annotations

import io
import time
from typing import Dict, List

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from .. import RESEARCH_USE_NOTICE, __version__


def _fig_to_img(fig, width_mm=170):
    buf = io.BytesIO(); fig.savefig(buf, format="png", dpi=150, bbox_inches="tight"); plt.close(fig); buf.seek(0)
    im = Image(buf); r = im.imageHeight / im.imageWidth
    im.drawWidth = width_mm * mm; im.drawHeight = width_mm * mm * r
    return im


def session_pdf(summary: Dict, results: List[Dict], images: List[np.ndarray], path: str) -> str:
    st = getSampleStyleSheet()
    doc = SimpleDocTemplate(path, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm)
    E = [Paragraph("SonoGuide — acquisition analysis session report", st["Title"]),
         Paragraph(f"<font color='#a00000'><b>{RESEARCH_USE_NOTICE}</b></font>", st["Normal"]), Spacer(1, 6),
         Paragraph(f"Source: {summary['source']} · frames: {summary['n_frames']} · mode: {summary['mode']} · "
                   f"software v{__version__} · generated {time.strftime('%Y-%m-%d %H:%M')}", st["Normal"])]
    mv = next((r["view"]["model_version"] for r in results if r.get("view")), "n/a")
    E.append(Paragraph(f"View model: {mv}", st["Normal"]))
    md = summary.get("metadata", {})
    rows = [["Field", "Value", "Provenance", "Source"]] + [[k, str(v["value"])[:40], v["provenance"], v["source"][:50]] for k, v in md.items() if k != "extra"]
    t = Table(rows, colWidths=[35 * mm, 45 * mm, 25 * mm, 70 * mm])
    t.setStyle(TableStyle([("FONTSIZE", (0, 0), (-1, -1), 7.5), ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dde6ef")),
                           ("GRID", (0, 0), (-1, -1), 0.25, colors.grey)]))
    E += [Spacer(1, 6), Paragraph("Acquisition metadata", st["Heading3"]), t]
    tp = [r["temporal"]["target_prob"] for r in results]; sm = [r["temporal"]["smoothed_target_prob"] for r in results]
    acq = [r["temporal"]["acquired"] for r in results]; ab = [r["reliability"]["abstain"] for r in results]
    fig, ax = plt.subplots(2, 1, figsize=(8, 4), sharex=True)
    ax[0].plot(tp, lw=0.8, label="P(TT) raw"); ax[0].plot(sm, lw=1.6, label="smoothed")
    ax[0].fill_between(range(len(acq)), 0, 1, where=acq, alpha=0.15, color="green", label="acquired")
    ax[0].scatter([i for i, a in enumerate(ab) if a], [0.02] * sum(ab), s=4, c="grey", label="abstain")
    ax[0].set_ylim(0, 1); ax[0].legend(fontsize=7, ncol=4); ax[0].set_ylabel("target prob")
    for k in ("contrast", "echo_fill"):
        ax[1].plot([r["technical"][k] for r in results], lw=0.9, label=k)
    ax[1].legend(fontsize=7); ax[1].set_xlabel("frame")
    E += [Paragraph("Temporal acquisition timeline", st["Heading3"]), _fig_to_img(fig)]
    n = len(results)
    E.append(Paragraph(
        f"Frames analysed: {n}. Fraction with target acquired (hysteresis): {np.mean(acq):.1%}. Abstention rate: {np.mean(ab):.1%}. "
        f"Longest adequate run: {max([r['temporal']['longest_run_s'] or 0 for r in results]):.2f} s (if timing known).", st["Normal"]))
    # representative frames: best target frame, a typical abstained frame
    picks = [int(np.argmax(sm))] + ([ab.index(True)] if any(ab) else [])
    for i in picks:
        r = results[i]
        fig, a = plt.subplots(figsize=(4, 3)); a.imshow(images[i], cmap="gray"); a.axis("off")
        a.set_title(f"frame {i} · {(r.get('view') or {}).get('top_plane', '-')} · abstain={r['reliability']['abstain']}", fontsize=8)
        E.append(_fig_to_img(fig, 90))
        crit = (r.get("adequacy") or {}).get("criteria", [])
        if crit:
            ct = Table([["Criterion", "Status", "Evidence"]] + [[c["description"][:55], c["status"], c["evidence"][:70]] for c in crit],
                       colWidths=[70 * mm, 22 * mm, 83 * mm])
            ct.setStyle(TableStyle([("FONTSIZE", (0, 0), (-1, -1), 7), ("GRID", (0, 0), (-1, -1), 0.25, colors.grey)]))
            E.append(ct)
        msgs = r["guidance"]["messages"]
        E.append(Paragraph("<br/>".join(f"L{m['level']}{' (abstained)' if m['abstained'] else ''}: {m['text']} {('— ' + m['reason']) if m['reason'] else ''}" for m in msgs), st["Normal"]))
    E += [Spacer(1, 8), Paragraph("Limitations: technical-quality thresholds are uncalibrated engineering defaults; structure-level criteria "
                                  "are not assessed; directional guidance is unavailable outside simulation; biometric values are research "
                                  "estimates. Not for clinical use.", st["Italic"])]
    doc.build(E)
    return path
