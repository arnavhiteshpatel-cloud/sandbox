#!/usr/bin/env python3
"""Scaffold a folder for a won job so every contract runs the same way.

  python3 new_job.py "Acme invoice backlog" --client "Acme (Upwork)" --value 120 --due 2026-12-03 \
      --type data-extraction --listing listing.txt

Creates ../jobs/<date>-<slug>/ with:
  REQUIREMENTS.md   numbered requirements pulled from the listing + open questions
  QA.md             the service-specific checklist from QA_CHECKLIST.md, ready to tick
  DELIVERY.md       delivery note template (what, how verified, assumptions, AI disclosure)
  input/  work/  output/   (input/ is git-ignored: client files never get committed)
"""
from __future__ import annotations

import argparse
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
QA_SRC = ROOT / "FULFILLMENT_TOOLKIT" / "QA_CHECKLIST.md"


def section(md: str, name: str) -> str:
    """Return the '## Universal' block plus the block for this service type."""
    blocks = re.split(r"(?m)^## ", md)
    keep = [b for b in blocks if b.lower().startswith("universal") or b.lower().startswith(name.lower())]
    return "\n".join("## " + b.strip() for b in keep)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("title")
    ap.add_argument("--client", default="")
    ap.add_argument("--value", type=float, default=0)
    ap.add_argument("--due", default="")
    ap.add_argument("--type", default="data-extraction",
                    choices=["data-extraction", "data-cleaning", "spreadsheet-automation", "reporting", "scraping", "python-script", "web-fix", "integration", "oss-bounty"])
    ap.add_argument("--listing", type=Path, help="text file with the job post / brief")
    a = ap.parse_args()

    slug = re.sub(r"[^a-z0-9]+", "-", a.title.lower()).strip("-")[:40]
    d = ROOT / "jobs" / f"{date.today():%Y-%m-%d}-{slug}"
    for sub in ("input", "work", "output"):
        (d / sub).mkdir(parents=True, exist_ok=True)
    (d / ".gitignore").write_text("input/\nwork/\n*.pdf\n*.xlsx\n*.csv\n")

    listing = a.listing.read_text() if a.listing and a.listing.exists() else "(paste the job post here)"
    bullet_re = r"^\s*([•\-*]|\d+[.)])\s+"
    bullets = [re.sub(bullet_re, "", ln).strip() for ln in listing.splitlines() if re.match(bullet_re, ln)]
    reqs = "\n".join(f"- [ ] R{i}: {b}" for i, b in enumerate(bullets, 1)) or "- [ ] R1: (extract each concrete requirement as its own line)"
    (d / "REQUIREMENTS.md").write_text(f"""# {a.title}

Client: {a.client} · Value: ${a.value:,.0f} · Due: {a.due} · Type: {a.type}

## Requirements (each must be verified before delivery)
{reqs}

## Acceptance criteria (agree these with the client BEFORE starting)
- [ ] Output format / file type:
- [ ] Fields / columns / behaviour that must match exactly:
- [ ] Volume (files, rows, pages, pages types):
- [ ] What counts as "done":

## Open questions to send the client
1. Sample files: can you share 2–3 representative inputs (incl. the messiest one) before we fix the price?
2. Confidentiality: may these files be processed with AI tools under a no-training API agreement? (Required — see QA.md)
3.

## Original listing
```
{listing.strip()}
```
""")
    qa = QA_SRC.read_text() if QA_SRC.exists() else ""
    (d / "QA.md").write_text(f"# QA — {a.title}\n\nTick every box before delivering. Record evidence (command run, counts, spot-checks).\n\n{section(qa, a.type)}\n\n## Evidence log\n- \n")
    (d / "DELIVERY.md").write_text(f"""# Delivery note — {a.title}

Hi {a.client.split(' ')[0] if a.client else ''},

Attached: (files)

What's included
-

How it was checked
- (e.g. totals reconciled for N of N invoices; 25 rows spot-checked against source; script tested on your sample + 3 edge cases)

Items that need your eyes
- (anything flagged REVIEW / ambiguous, with the reason)

Assumptions I made
-

How it was produced: I use AI-assisted tooling (Claude) for drafting and processing, and I personally check the output against your requirements before sending.

Revisions: one round of changes is included — just reply with anything you'd like adjusted.
""")
    print(f"created {d}")


if __name__ == "__main__":
    main()
