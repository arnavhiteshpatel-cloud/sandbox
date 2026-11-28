"""Regression test: synthetic invoices must extract exactly and planted errors must be caught."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEMO = ROOT / "PORTFOLIO" / "data-services-v1" / "01-invoice-to-excel"
TOOL = ROOT / "FULFILLMENT_TOOLKIT" / "invoice_extract.py"


def run(tmp_path):
    subprocess.run([sys.executable, str(DEMO / "generate_samples.py")], check=True, capture_output=True)
    out_json = tmp_path / "out.json"
    subprocess.run([sys.executable, str(TOOL), str(DEMO / "samples"), "--out", str(tmp_path / "out.xlsx"),
                    "--json", str(out_json)], check=True, capture_output=True)
    return {r["file"]: r for r in json.loads(out_json.read_text())}


def test_all_fields_and_exceptions(tmp_path):
    R = run(tmp_path)
    assert len(R) == 12
    for r in R.values():  # every required field extracted on every layout
        for f in ("vendor", "invoice_number", "invoice_date", "due_date", "currency", "subtotal", "tax", "total"):
            assert r[f] not in (None, ""), (r["file"], f)
        assert r["lines"], r["file"]
    review = {f for f, r in R.items() if r["status"] == "REVIEW"}
    assert review == {"northwind_04.pdf", "harborpine_04.pdf"}  # exactly the two planted errors
    assert R["harborpine_01.pdf"]["invoice_date"] == "2026-10-03"  # day-first for GBP
    assert R["northwind_01.pdf"]["invoice_date"] == "2026-10-01"
    assert R["bluekettle_01.pdf"]["due_date"] == "2026-11-04" and R["bluekettle_01.pdf"]["due_date_derived"]
    assert R["harborpine_02.pdf"]["currency"] == "GBP"
    for r in R.values():  # subtotal equals sum of lines on every clean invoice
        if r["status"] == "OK":
            assert abs(sum(l["amount"] for l in r["lines"]) - r["subtotal"]) < 0.02
