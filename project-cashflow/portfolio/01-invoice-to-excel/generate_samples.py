#!/usr/bin/env python3
"""Generate SYNTHETIC demo invoices (three vendor layouts) for the portfolio.

Every company, person, and number here is fictional. Three invoices contain
deliberate problems so the demo can show exception handling:
  - an arithmetic mismatch (stated total ≠ subtotal + tax)
  - a duplicate invoice number from the same vendor
  - a missing due date (layout C uses payment terms instead)
"""
from __future__ import annotations

import random
from datetime import date, timedelta
from pathlib import Path

from reportlab import rl_config
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, LETTER
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

OUT = Path(__file__).parent / "samples"
OUT.mkdir(exist_ok=True)
random.seed(42)
ss = getSampleStyleSheet()
rl_config.invariant = 1  # byte-identical PDFs on every run (no timestamps)

CATALOG = {
    "Northwind Office Supply (DEMO)": [("Copy paper, A4, 5-ream box", 32.50), ("Toner cartridge TN-660", 74.99),
                                       ("Desk organizer", 18.25), ("Whiteboard markers (12)", 11.40),
                                       ("Ergonomic mouse", 29.95)],
    "Harbor & Pine Facilities Ltd (DEMO)": [("Monthly cleaning service", 420.00), ("Window cleaning (external)", 185.00),
                                            ("Consumables restock", 64.80), ("Carpet spot treatment", 95.00)],
    "Blue Kettle Catering Co. (DEMO)": [("Lunch platter (serves 10)", 145.00), ("Coffee service, half day", 60.00),
                                        ("Pastry tray", 38.50), ("Delivery & setup", 25.00)],
}


def money(x: float, sym: str = "$") -> str:
    return f"{sym}{x:,.2f}"


def lines_for(vendor: str, n: int) -> list[tuple[str, int, float]]:
    items = random.sample(CATALOG[vendor], k=min(n, len(CATALOG[vendor])))
    return [(d, random.randint(1, 6), p) for d, p in items]


def table(rows, widths, header_bg):
    t = Table(rows, colWidths=widths)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), header_bg),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("ALIGN", (1, 1), (-1, -1), "RIGHT"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
    ]))
    return t


def layout_a(path, inv_no, inv_date, due, lines, tax_rate, total_override=None):
    """US office-supply style: 'Invoice #', Subtotal / Tax / Total, USD."""
    doc = SimpleDocTemplate(str(path), pagesize=LETTER, topMargin=18 * mm)
    sub = round(sum(q * p for _, q, p in lines), 2)
    tax = round(sub * tax_rate, 2)
    total = total_override if total_override is not None else round(sub + tax, 2)
    rows = [["Description", "Qty", "Unit Price", "Amount"]] + [
        [d, str(q), money(p), money(q * p)] for d, q, p in lines]
    story = [
        Paragraph("<b>Northwind Office Supply (DEMO)</b><br/>400 Example Ave, Springfield, IL 62701", ss["Normal"]),
        Spacer(1, 6 * mm), Paragraph("<b>INVOICE</b>", ss["Title"]),
        Paragraph(f"Invoice #: {inv_no}<br/>Date: {inv_date:%m/%d/%Y}<br/>Due Date: {due:%m/%d/%Y}", ss["Normal"]),
        Paragraph("Bill To: Demo Client LLC, Accounts Payable", ss["Normal"]), Spacer(1, 6 * mm),
        table(rows, [90 * mm, 18 * mm, 30 * mm, 30 * mm], colors.HexColor("#1f4e79")), Spacer(1, 4 * mm),
        Paragraph(f"Subtotal: {money(sub)}<br/>Tax ({tax_rate*100:.2f}%): {money(tax)}<br/><b>Total: {money(total)}</b>",
                  ss["Normal"]),
        Spacer(1, 4 * mm), Paragraph("Currency: USD. Thank you for your business.", ss["Italic"]),
    ]
    doc.build(story)


def layout_b(path, inv_no, inv_date, due, lines, vat_rate):
    """UK facilities style: 'Tax Invoice', 'Invoice No.', Net / VAT / Amount Due, GBP, DD/MM/YYYY."""
    doc = SimpleDocTemplate(str(path), pagesize=A4, topMargin=18 * mm)
    net = round(sum(q * p for _, q, p in lines), 2)
    vat = round(net * vat_rate, 2)
    rows = [["Item", "Quantity", "Rate", "Line Total"]] + [
        [d, str(q), money(p, "£"), money(q * p, "£")] for d, q, p in lines]
    story = [
        Paragraph("<b>Harbor &amp; Pine Facilities Ltd (DEMO)</b><br/>Unit 9, Example Park, Leeds LS1 1AA", ss["Normal"]),
        Spacer(1, 6 * mm), Paragraph("<b>Tax Invoice</b>", ss["Title"]),
        Paragraph(f"Invoice No. {inv_no}<br/>Invoice Date {inv_date:%d/%m/%Y}<br/>Payment Due {due:%d/%m/%Y}", ss["Normal"]),
        Spacer(1, 6 * mm), table(rows, [88 * mm, 22 * mm, 28 * mm, 30 * mm], colors.HexColor("#2e5e4e")),
        Spacer(1, 4 * mm),
        Paragraph(f"Net: {money(net, '£')}<br/>VAT {vat_rate*100:.0f}%: {money(vat, '£')}<br/><b>Amount Due: {money(net + vat, '£')}</b>",
                  ss["Normal"]),
        Paragraph("All amounts in GBP. VAT Reg No. GB000000000 (fictional)", ss["Italic"]),
    ]
    doc.build(story)


def layout_c(path, inv_no, inv_date, lines, tax_rate, terms_days=30):
    """Caterer style: 'BILL', 'Inv Number', 'Issued', payment terms but NO explicit due date."""
    doc = SimpleDocTemplate(str(path), pagesize=LETTER, topMargin=18 * mm)
    sub = round(sum(q * p for _, q, p in lines), 2)
    tax = round(sub * tax_rate, 2)
    rows = [["Qty", "Description", "Price", "Total"]] + [
        [str(q), d, money(p), money(q * p)] for d, q, p in lines]
    story = [
        Paragraph("<b>Blue Kettle Catering Co. (DEMO)</b> · 12 Sample St, Austin, TX 78701", ss["Normal"]),
        Spacer(1, 6 * mm), Paragraph("<b>BILL</b>", ss["Title"]),
        Paragraph(f"Inv Number: {inv_no}<br/>Issued: {inv_date:%b %d, %Y}<br/>Terms: Net {terms_days}", ss["Normal"]),
        Spacer(1, 6 * mm), table(rows, [16 * mm, 92 * mm, 28 * mm, 30 * mm], colors.HexColor("#7a3b2e")),
        Spacer(1, 4 * mm),
        Paragraph(f"Sub-total: {money(sub)}<br/>Sales Tax: {money(tax)}<br/><b>Balance Due: {money(sub + tax)}</b>",
                  ss["Normal"]),
    ]
    doc.build(story)


def main() -> None:
    start = date(2026, 10, 1)
    made = []
    # Layout A — 5 invoices, one with a wrong stated total.
    for i in range(5):
        d = start + timedelta(days=6 * i)
        ln = lines_for("Northwind Office Supply (DEMO)", random.randint(2, 5))
        override = None
        if i == 3:  # deliberate arithmetic error
            sub = sum(q * p for _, q, p in ln)
            override = round(sub * 1.0825 + 10.00, 2)
        p = OUT / f"northwind_{i+1:02d}.pdf"
        layout_a(p, f"NW-{2026100 + i}", d, d + timedelta(days=30), ln, 0.0825, override)
        made.append(p.name)
    # Layout B — 4 invoices, the 4th reuses the 2nd's number (duplicate).
    for i in range(4):
        d = start + timedelta(days=7 * i + 2)
        ln = lines_for("Harbor & Pine Facilities Ltd (DEMO)", random.randint(2, 4))
        num = f"HP/26/{311 + (1 if i == 3 else i)}"
        p = OUT / f"harborpine_{i+1:02d}.pdf"
        layout_b(p, num, d, d + timedelta(days=14), ln, 0.20)
        made.append(p.name)
    # Layout C — 3 invoices, no explicit due date (terms only).
    for i in range(3):
        d = start + timedelta(days=9 * i + 4)
        ln = lines_for("Blue Kettle Catering Co. (DEMO)", random.randint(2, 4))
        p = OUT / f"bluekettle_{i+1:02d}.pdf"
        layout_c(p, f"BK{5501 + i}", d, ln, 0.0625)
        made.append(p.name)
    print(f"generated {len(made)} synthetic invoices in {OUT}")


if __name__ == "__main__":
    main()
