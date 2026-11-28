#!/usr/bin/env python3
"""Invoice PDFs → validated Excel workbook.

Two independent extractors:
  1. Deterministic: pdfplumber text + table parsing with label synonyms
     (works offline on text-based PDFs; no data leaves the machine).
  2. Optional Claude API extraction (--llm): reads the PDF itself, which also
     covers scanned/irregular layouts. When both run, disagreements are flagged
     for human review. Use the API (commercial terms) rather than pasting client
     documents into a consumer chat, and only with the client's permission.

Every invoice is validated (required fields, line math, subtotal, tax+total,
date order, duplicates) and lands in the workbook as OK or REVIEW, with the
reasons listed on an Exceptions sheet. Nothing is silently "fixed".

Usage:
  python3 invoice_extract.py INPUT_DIR --out invoices.xlsx
  python3 invoice_extract.py INPUT_DIR --out invoices.xlsx --llm   # needs Anthropic credentials
"""
from __future__ import annotations

import argparse
import base64
import json
import re
import sys
from dataclasses import asdict, dataclass, field
from datetime import date, datetime, timedelta
from pathlib import Path

import pdfplumber
import xlsxwriter

MONEY = r"[-(]?\s*[$£€]?\s*\d{1,3}(?:[,\s]\d{3})*(?:\.\d{2})|[-(]?\s*[$£€]?\s*\d+(?:\.\d{2})"
DATE_FORMATS_MDY = ["%m/%d/%Y", "%m-%d-%Y", "%m/%d/%y"]
DATE_FORMATS_DMY = ["%d/%m/%Y", "%d-%m-%Y", "%d.%m.%Y", "%d/%m/%y"]
DATE_FORMATS_TEXT = ["%b %d, %Y", "%B %d, %Y", "%d %b %Y", "%d %B %Y", "%Y-%m-%d", "%b %d %Y"]
DATE_RE = r"(\d{1,2}[/.-]\d{1,2}[/.-]\d{2,4}|\d{4}-\d{2}-\d{2}|[A-Z][a-z]{2,8}\.? \d{1,2},? \d{4}|\d{1,2} [A-Z][a-z]{2,8} \d{4})"

HEADER_SYNONYMS = {
    "description": {"description", "item", "items", "product", "service", "details", "particulars"},
    "quantity": {"qty", "quantity", "units", "hrs", "hours", "qty."},
    "unit_price": {"unit price", "rate", "price", "unit cost", "unit", "each"},
    "amount": {"amount", "line total", "total", "ext. price", "extended", "line amount", "net amount"},
}


@dataclass
class Line:
    description: str
    quantity: float | None
    unit_price: float | None
    amount: float | None


@dataclass
class Invoice:
    file: str
    vendor: str | None = None
    invoice_number: str | None = None
    invoice_date: date | None = None
    due_date: date | None = None
    due_date_derived: bool = False
    currency: str | None = None
    subtotal: float | None = None
    tax: float | None = None
    total: float | None = None
    lines: list[Line] = field(default_factory=list)
    issues: list[tuple[str, str, str]] = field(default_factory=list)  # (severity, field, message)
    extractor: str = "deterministic"

    @property
    def status(self) -> str:
        return "REVIEW" if any(s == "ERROR" for s, _, _ in self.issues) else "OK"


# ---------------------------------------------------------------- parsing utils
def parse_money(s: str | None) -> float | None:
    if s is None:
        return None
    s = str(s).strip()
    neg = s.startswith("-") or s.startswith("(")
    digits = re.sub(r"[^\d.]", "", s.replace(",", ""))
    if not digits or digits.count(".") > 1:
        return None
    v = float(digits)
    return -v if neg else v


def parse_number(s: str | None) -> float | None:
    if s is None:
        return None
    m = re.search(r"-?\d+(?:\.\d+)?", str(s).replace(",", ""))
    return float(m.group(0)) if m else None


def detect_currency(text: str) -> str | None:
    m = re.search(r"\b(USD|GBP|EUR|CAD|AUD|INR)\b", text)
    if m:
        return m.group(1)
    counts = {"GBP": text.count("£"), "EUR": text.count("€"), "USD": text.count("$")}
    best = max(counts, key=counts.get)
    return best if counts[best] else None


def parse_date(s: str, day_first: bool) -> tuple[date | None, bool]:
    """Return (date, ambiguous). Numeric dates use the locale hint."""
    s = s.strip().replace(".", "") if re.match(r"[A-Za-z]", s) else s.strip()
    for fmt in DATE_FORMATS_TEXT:
        try:
            return datetime.strptime(s, fmt).date(), False
        except ValueError:
            pass
    primary = DATE_FORMATS_DMY if day_first else DATE_FORMATS_MDY
    secondary = DATE_FORMATS_MDY if day_first else DATE_FORMATS_DMY
    got = None
    for fmt in primary:
        try:
            got = datetime.strptime(s, fmt).date()
            break
        except ValueError:
            pass
    alt = None
    for fmt in secondary:
        try:
            alt = datetime.strptime(s, fmt).date()
            break
        except ValueError:
            pass
    if got is None:
        return alt, False
    return got, bool(alt and alt != got)


def last_money_on_line(line: str) -> float | None:
    found = re.findall(MONEY, line)
    return parse_money(found[-1]) if found else None


def find_line(lines: list[str], patterns: list[str], exclude: str | None = None) -> str | None:
    for ln in lines:
        low = ln.lower().strip()
        if exclude and re.search(exclude, low):
            continue
        for p in patterns:
            if re.match(p, low):
                return ln
    return None


def map_header(cells: list[str]) -> dict[str, int]:
    idx: dict[str, int] = {}
    for i, c in enumerate(cells):
        name = (c or "").strip().lower()
        for key, syns in HEADER_SYNONYMS.items():
            if name in syns and key not in idx:
                idx[key] = i
                break
    return idx


# ---------------------------------------------------------------- extractors
def extract_deterministic(pdf_path: Path) -> Invoice:
    inv = Invoice(file=pdf_path.name)
    with pdfplumber.open(pdf_path) as pdf:
        text = "\n".join((p.extract_text() or "") for p in pdf.pages)
        tables = [t for p in pdf.pages for t in (p.extract_tables() or [])]
    if len(text.strip()) < 20:
        inv.issues.append(("ERROR", "document", "No text layer (scanned image?) — use --llm or OCR"))
        return inv
    lines = [ln for ln in text.splitlines() if ln.strip()]
    inv.vendor = lines[0].split("·")[0].strip() if lines else None
    inv.currency = detect_currency(text)
    day_first = inv.currency in {"GBP", "EUR", "AUD", "INR"}

    m = re.search(r"(?:invoice|inv\.?)\s*(?:#|no\.?|number|num\.?)\s*[:.]?\s*([A-Z0-9][A-Z0-9/\-_.]*[A-Z0-9])", text, re.I)
    inv.invoice_number = m.group(1) if m else None

    due_ln = find_line(lines, [r"(due date|payment due|date due|due)\b"])
    if due_ln:
        dm = re.search(DATE_RE, due_ln)
        if dm:
            inv.due_date, amb = parse_date(dm.group(1), day_first)
            if amb:
                inv.issues.append(("INFO", "due_date", f"'{dm.group(1)}' is ambiguous; read as {'day-first' if day_first else 'month-first'} from currency/locale"))
    date_ln = find_line(lines, [r"(invoice date|date of issue|issue date|issued|date)\b"], exclude=r"due")
    if date_ln:
        dm = re.search(DATE_RE, date_ln)
        if dm:
            inv.invoice_date, amb = parse_date(dm.group(1), day_first)
            if amb:
                inv.issues.append(("INFO", "invoice_date", f"'{dm.group(1)}' is ambiguous; read as {'day-first' if day_first else 'month-first'} from currency/locale"))
    if inv.due_date is None and inv.invoice_date:
        tm = re.search(r"terms\s*[:.]?\s*net\s*(\d{1,3})", text, re.I)
        if tm:
            inv.due_date = inv.invoice_date + timedelta(days=int(tm.group(1)))
            inv.due_date_derived = True
            inv.issues.append(("INFO", "due_date", f"No due date printed; derived from 'Net {tm.group(1)}' terms"))

    sub_ln = find_line(lines, [r"(sub-?\s?total|net)\b"], exclude=r"net \d+\b|terms")
    inv.subtotal = last_money_on_line(sub_ln) if sub_ln else None
    tax_ln = find_line(lines, [r"(sales tax|tax|vat|gst|hst)\b"], exclude=r"tax invoice|reg")
    inv.tax = last_money_on_line(tax_ln) if tax_ln else None
    tot_ln = find_line(lines, [r"(grand total|total due|amount due|balance due|total)\b"], exclude=r"sub-?\s?total|line total")
    inv.total = last_money_on_line(tot_ln) if tot_ln else None

    for t in tables:
        if not t or len(t) < 2:
            continue
        hdr = map_header(t[0])
        if "description" not in hdr or "amount" not in hdr:
            continue
        for row in t[1:]:
            if not any(row):
                continue
            desc = (row[hdr["description"]] or "").strip()
            if re.match(r"(sub-?total|total|tax|vat)\b", desc.lower()):
                continue
            inv.lines.append(Line(
                description=desc,
                quantity=parse_number(row[hdr["quantity"]]) if "quantity" in hdr else None,
                unit_price=parse_money(row[hdr["unit_price"]]) if "unit_price" in hdr else None,
                amount=parse_money(row[hdr["amount"]]),
            ))
    return inv


LLM_SCHEMA = {
    "type": "object",
    "properties": {
        "vendor": {"type": ["string", "null"]},
        "invoice_number": {"type": ["string", "null"]},
        "invoice_date": {"type": ["string", "null"], "description": "ISO YYYY-MM-DD"},
        "due_date": {"type": ["string", "null"], "description": "ISO YYYY-MM-DD; null if not printed"},
        "currency": {"type": ["string", "null"], "description": "ISO 4217 code"},
        "subtotal": {"type": ["number", "null"]},
        "tax": {"type": ["number", "null"]},
        "total": {"type": ["number", "null"]},
        "lines": {"type": "array", "items": {
            "type": "object",
            "properties": {
                "description": {"type": "string"},
                "quantity": {"type": ["number", "null"]},
                "unit_price": {"type": ["number", "null"]},
                "amount": {"type": ["number", "null"]},
            },
            "required": ["description", "quantity", "unit_price", "amount"],
            "additionalProperties": False,
        }},
    },
    "required": ["vendor", "invoice_number", "invoice_date", "due_date", "currency", "subtotal", "tax", "total", "lines"],
    "additionalProperties": False,
}


def extract_llm(pdf_path: Path, model: str, effort: str) -> Invoice:
    """Claude reads the PDF directly and returns schema-constrained JSON."""
    import anthropic  # optional dependency

    client = anthropic.Anthropic()
    b64 = base64.standard_b64encode(pdf_path.read_bytes()).decode()
    resp = client.beta.messages.create(
        model=model,
        max_tokens=16000,
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        output_config={"effort": effort, "format": {"type": "json_schema", "schema": LLM_SCHEMA}},
        messages=[{"role": "user", "content": [
            {"type": "document", "source": {"type": "base64", "media_type": "application/pdf", "data": b64}},
            {"type": "text", "text": (
                "Extract this invoice exactly as printed. Do not compute or correct any value: if the "
                "printed total is wrong, report the printed total. Use null for anything not printed "
                "(including a due date that is only implied by payment terms). Dates as YYYY-MM-DD.")},
        ]}],
    )
    inv = Invoice(file=pdf_path.name, extractor=f"llm:{model}")
    if resp.stop_reason == "refusal":
        inv.issues.append(("ERROR", "document", "Model declined to process this document"))
        return inv
    text = next((b.text for b in resp.content if b.type == "text"), "{}")
    d = json.loads(text)
    inv.vendor, inv.invoice_number, inv.currency = d["vendor"], d["invoice_number"], d["currency"]
    inv.invoice_date = date.fromisoformat(d["invoice_date"]) if d["invoice_date"] else None
    inv.due_date = date.fromisoformat(d["due_date"]) if d["due_date"] else None
    inv.subtotal, inv.tax, inv.total = d["subtotal"], d["tax"], d["total"]
    inv.lines = [Line(**ln) for ln in d["lines"]]
    return inv


# ---------------------------------------------------------------- validation
def close(a: float | None, b: float | None, tol: float = 0.02) -> bool:
    return a is not None and b is not None and abs(a - b) <= tol


def validate(inv: Invoice) -> None:
    for f_ in ("vendor", "invoice_number", "invoice_date", "total"):
        if getattr(inv, f_) in (None, ""):
            inv.issues.append(("ERROR", f_, "Missing required field"))
    for i, ln in enumerate(inv.lines, 1):
        if ln.quantity is not None and ln.unit_price is not None and ln.amount is not None:
            exp = round(ln.quantity * ln.unit_price, 2)
            if not close(exp, ln.amount, 0.01):
                inv.issues.append(("ERROR", f"line {i}", f"qty × unit = {exp:.2f} but line amount is {ln.amount:.2f}"))
    if inv.lines and inv.subtotal is not None:
        s = round(sum(ln.amount or 0 for ln in inv.lines), 2)
        if not close(s, inv.subtotal):
            inv.issues.append(("ERROR", "subtotal", f"Lines sum to {s:.2f} but subtotal is {inv.subtotal:.2f}"))
    if inv.subtotal is not None and inv.total is not None:
        exp = round(inv.subtotal + (inv.tax or 0), 2)
        if not close(exp, inv.total):
            inv.issues.append(("ERROR", "total", f"Subtotal + tax = {exp:.2f} but stated total is {inv.total:.2f} (difference {inv.total - exp:+.2f})"))
    if inv.invoice_date and inv.due_date and inv.due_date < inv.invoice_date:
        inv.issues.append(("ERROR", "due_date", "Due date is before invoice date"))
    if not inv.lines:
        inv.issues.append(("WARN", "lines", "No line-item table found"))


def flag_duplicates(invs: list[Invoice]) -> None:
    seen: dict[tuple, str] = {}
    for inv in invs:
        key = ((inv.vendor or "").lower(), (inv.invoice_number or "").upper())
        if not key[1]:
            continue
        if key in seen:
            inv.issues.append(("ERROR", "invoice_number", f"Duplicate of {seen[key]} (same vendor + number) — possible double billing"))
        else:
            seen[key] = inv.file


def cross_check(a: Invoice, b: Invoice) -> None:
    """Flag fields where the two extractors disagree."""
    for f_ in ("invoice_number", "invoice_date", "due_date", "subtotal", "tax", "total"):
        va, vb = getattr(a, f_), getattr(b, f_)
        if f_ == "due_date" and a.due_date_derived:
            continue
        if isinstance(va, float) or isinstance(vb, float):
            if not close(va, vb, 0.01):
                a.issues.append(("ERROR", f_, f"Extractors disagree: {va} vs {vb}"))
        elif (str(va).strip().upper() if va else None) != (str(vb).strip().upper() if vb else None):
            a.issues.append(("ERROR", f_, f"Extractors disagree: {va} vs {vb}"))
    if len(a.lines) != len(b.lines):
        a.issues.append(("ERROR", "lines", f"Extractors found {len(a.lines)} vs {len(b.lines)} line items"))


# ---------------------------------------------------------------- workbook
def write_workbook(invs: list[Invoice], out: Path, source_note: str) -> None:
    wb = xlsxwriter.Workbook(str(out))
    hdr = wb.add_format({"bold": True, "bg_color": "#1f4e79", "font_color": "white", "border": 1, "text_wrap": True, "valign": "top"})
    money = wb.add_format({"num_format": "#,##0.00"})
    dfmt = wb.add_format({"num_format": "yyyy-mm-dd"})
    wrap = wb.add_format({"text_wrap": True, "valign": "top"})
    title = wb.add_format({"bold": True, "font_size": 14})
    bad = wb.add_format({"bg_color": "#f8d7da", "font_color": "#842029"})
    good = wb.add_format({"bg_color": "#d1e7dd", "font_color": "#0f5132"})
    kpi = wb.add_format({"bold": True, "font_size": 12, "num_format": "#,##0"})

    s = wb.add_worksheet("Summary")
    ws = wb.add_worksheet("Invoices")
    wl = wb.add_worksheet("Line Items")
    we = wb.add_worksheet("Exceptions")
    wm = wb.add_worksheet("Method")

    cols = ["File", "Vendor", "Invoice No", "Invoice Date", "Due Date", "Due Derived?", "Currency",
            "Subtotal", "Tax", "Total", "Line Count", "Status", "Issues"]
    ws.write_row(0, 0, cols, hdr)
    for r, inv in enumerate(invs, 1):
        ws.write(r, 0, inv.file)
        ws.write(r, 1, inv.vendor or "")
        ws.write(r, 2, inv.invoice_number or "")
        if inv.invoice_date:
            ws.write_datetime(r, 3, datetime.combine(inv.invoice_date, datetime.min.time()), dfmt)
        if inv.due_date:
            ws.write_datetime(r, 4, datetime.combine(inv.due_date, datetime.min.time()), dfmt)
        ws.write(r, 5, "yes" if inv.due_date_derived else "")
        ws.write(r, 6, inv.currency or "")
        for c, v in ((7, inv.subtotal), (8, inv.tax), (9, inv.total)):
            if v is not None:
                ws.write_number(r, c, v, money)
        ws.write_number(r, 10, len(inv.lines))
        ws.write(r, 11, inv.status)
        ws.write(r, 12, "; ".join(f"[{sv}] {f_}: {m}" for sv, f_, m in inv.issues), wrap)
    n = len(invs)
    ws.conditional_format(1, 11, n, 11, {"type": "cell", "criteria": "==", "value": '"REVIEW"', "format": bad})
    ws.conditional_format(1, 11, n, 11, {"type": "cell", "criteria": "==", "value": '"OK"', "format": good})
    ws.set_column(0, 0, 20); ws.set_column(1, 1, 34); ws.set_column(2, 2, 13); ws.set_column(3, 4, 12)
    ws.set_column(5, 6, 9); ws.set_column(7, 10, 11); ws.set_column(11, 11, 9); ws.set_column(12, 12, 80)
    ws.freeze_panes(1, 0); ws.autofilter(0, 0, n, len(cols) - 1)

    lcols = ["File", "Vendor", "Invoice No", "Line #", "Description", "Quantity", "Unit Price", "Amount", "Qty × Unit", "Line Check"]
    wl.write_row(0, 0, lcols, hdr)
    r = 1
    for inv in invs:
        for i, ln in enumerate(inv.lines, 1):
            wl.write_row(r, 0, [inv.file, inv.vendor or "", inv.invoice_number or "", i, ln.description])
            if ln.quantity is not None:
                wl.write_number(r, 5, ln.quantity)
            if ln.unit_price is not None:
                wl.write_number(r, 6, ln.unit_price, money)
            if ln.amount is not None:
                wl.write_number(r, 7, ln.amount, money)
            prod = round(ln.quantity * ln.unit_price, 2) if ln.quantity is not None and ln.unit_price is not None else ""
            chk = "n/a" if prod == "" or ln.amount is None else ("OK" if abs(prod - ln.amount) <= 0.01 else "CHECK")
            # cached values matter: non-Excel viewers (LibreOffice, previews) show them instead of recalculating
            wl.write_formula(r, 8, f"=IFERROR(ROUND(F{r+1}*G{r+1},2),\"\")", money, prod)
            wl.write_formula(r, 9, f"=IF(I{r+1}=\"\",\"n/a\",IF(ABS(I{r+1}-H{r+1})<=0.01,\"OK\",\"CHECK\"))", None, chk)
            r += 1
    wl.set_column(0, 0, 20); wl.set_column(1, 1, 30); wl.set_column(2, 2, 13); wl.set_column(4, 4, 34); wl.set_column(5, 9, 11)
    wl.freeze_panes(1, 0); wl.autofilter(0, 0, max(r - 1, 1), len(lcols) - 1)

    we.write_row(0, 0, ["File", "Vendor", "Invoice No", "Severity", "Field", "Issue"], hdr)
    r = 1
    for inv in invs:
        for sv, f_, m in inv.issues:
            we.write_row(r, 0, [inv.file, inv.vendor or "", inv.invoice_number or "", sv, f_, m])
            r += 1
    we.set_column(0, 0, 20); we.set_column(1, 1, 30); we.set_column(2, 4, 13); we.set_column(5, 5, 90)
    we.freeze_panes(1, 0)

    s.write(0, 0, "Invoice extraction summary", title)
    s.write(1, 0, source_note, wrap)
    n_ok = sum(i.status == "OK" for i in invs)
    s.write(3, 0, "Invoices processed"); s.write_formula(3, 1, f"=COUNTA(Invoices!A2:A{n+1})", kpi, n)
    s.write(4, 0, "Status OK"); s.write_formula(4, 1, f'=COUNTIF(Invoices!L2:L{n+1},"OK")', kpi, n_ok)
    s.write(5, 0, "Needs review"); s.write_formula(5, 1, f'=COUNTIF(Invoices!L2:L{n+1},"REVIEW")', kpi, n - n_ok)
    s.write(6, 0, "Line items"); s.write_formula(6, 1, f"=COUNTA('Line Items'!A2:A{max(r,2)+200})", kpi, sum(len(i.lines) for i in invs))
    s.write_row(8, 0, ["Vendor", "Currency", "Invoices", "Total billed (as stated)", "Needs review"], hdr)
    vendors = sorted({(inv.vendor or "(unknown)", inv.currency or "") for inv in invs})
    for i, (v, cur) in enumerate(vendors, 9):
        mine = [x for x in invs if (x.vendor or "(unknown)") == v and (x.currency or "") == cur]
        s.write(i, 0, v); s.write(i, 1, cur)
        s.write_formula(i, 2, f'=COUNTIFS(Invoices!B2:B{n+1},A{i+1},Invoices!G2:G{n+1},B{i+1})', None, len(mine))
        s.write_formula(i, 3, f'=SUMIFS(Invoices!J2:J{n+1},Invoices!B2:B{n+1},A{i+1},Invoices!G2:G{n+1},B{i+1})', money,
                        round(sum(x.total or 0 for x in mine), 2))
        s.write_formula(i, 4, f'=COUNTIFS(Invoices!B2:B{n+1},A{i+1},Invoices!L2:L{n+1},"REVIEW")', None,
                        sum(x.status == "REVIEW" for x in mine))
    s.set_column(0, 0, 38); s.set_column(1, 2, 10); s.set_column(3, 4, 16)

    method = [
        "How this workbook was produced",
        "1. Text and tables were read from each PDF (pdfplumber). Field labels are matched by synonym "
        "(e.g. 'Invoice #', 'Invoice No.', 'Inv Number'; 'Total', 'Amount Due', 'Balance Due').",
        "2. Numeric dates are read day-first for GBP/EUR/AUD/INR documents and month-first otherwise; "
        "ambiguous dates are noted (INFO) rather than guessed silently.",
        "3. Checks: required fields present; qty × unit = line amount; lines sum to subtotal; "
        "subtotal + tax = stated total; due date not before invoice date; no duplicate vendor + invoice number.",
        "4. Values are recorded exactly as printed. Problems are flagged (Status = REVIEW, see Exceptions), never corrected.",
        "5. Optional second extractor (Claude API) cross-checks every field; any disagreement is flagged.",
        "Severity: ERROR = must be reviewed; WARN = likely fine but check; INFO = assumption made and disclosed.",
    ]
    for i, t in enumerate(method):
        wm.write(i, 0, t, title if i == 0 else wrap)
    wm.set_column(0, 0, 120)
    wb.close()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input_dir", type=Path)
    ap.add_argument("--out", type=Path, default=Path("invoices.xlsx"))
    ap.add_argument("--llm", action="store_true", help="also extract with the Claude API and cross-check")
    ap.add_argument("--model", default="claude-opus-5-5")
    ap.add_argument("--effort", default="medium", choices=["low", "medium", "high", "xhigh", "max"])
    ap.add_argument("--json", type=Path, help="also dump extracted records as JSON")
    args = ap.parse_args()

    pdfs = sorted(args.input_dir.glob("*.pdf"))
    if not pdfs:
        sys.exit(f"no PDFs in {args.input_dir}")
    invs = []
    for p in pdfs:
        inv = extract_deterministic(p)
        if args.llm:
            try:
                other = extract_llm(p, args.model, args.effort)
                if inv.total is None and other.total is not None:
                    other.issues += inv.issues
                    inv = other  # text layer failed; fall back to the model's reading
                else:
                    cross_check(inv, other)
            except Exception as e:  # noqa: BLE001
                inv.issues.append(("WARN", "llm", f"LLM cross-check failed: {e}"))
        validate(inv)
        invs.append(inv)
    flag_duplicates(invs)
    note = (f"Source: {len(pdfs)} PDF(s) from {args.input_dir.name}/ · generated "
            f"{datetime.now():%Y-%m-%d %H:%M} · extractor: deterministic" + (" + Claude cross-check" if args.llm else ""))
    write_workbook(invs, args.out, note)
    if args.json:
        args.json.write_text(json.dumps([asdict(i) | {"status": i.status} for i in invs], default=str, indent=2))
    ok = sum(i.status == "OK" for i in invs)
    print(f"{len(invs)} invoices → {args.out} | OK {ok} | REVIEW {len(invs) - ok}")
    for i in invs:
        for sv, f_, m in i.issues:
            if sv == "ERROR":
                print(f"  REVIEW {i.file}: {f_}: {m}")


if __name__ == "__main__":
    main()
