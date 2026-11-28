# Quality control: research deliverables

Three layers. A deliverable ships only when all three pass. Internal AI checks are **not** a professional audit and don't guarantee accuracy. The delivery note says so.

## Layer 1: automated (Claude runs it; ~2 min)
```bash
python3 QUALITY_CONTROL/qc.py all <job>/output/<stem> --spec <job>/spec.json --forbid "<other clients' names>"
python3 /root/.claude/skills/synced/*/xlsx/scripts/recalc.py <job>/output/<model>.xlsx   # any workbook with formulas
```

| Check | What it catches |
|-------|-----------------|
| Missing/uncited source IDs | Citations pointing at nothing (a fabrication signal); sources padding the list |
| URL check + quote check | 404s, malformed URLs, quotes not on the cited page. 403/JS pages are flagged for a manual look |
| Number-without-citation | Figures in prose with no source (except labelled synthetic/illustrative ones) |
| Generic-language lint | "delve", "robust", "seamless", "in today's fast-paced…", "unlock the potential", and similar |
| Superlatives without citation | "leading", "largest", "best" with no source nearby |
| PDF leftovers | TODO, TBD, None, nan, {{ }}, [NAME], lorem ipsum |
| Confidentiality | Other clients' names or confidential terms in the PDF (`--forbid`) |
| Workbook | Formula errors, missing cached values, hidden sheets, external links |

Blockers must be 0. Warnings must each be fixed or consciously accepted.

## Layer 2: independent AI review (Claude, fresh context; ~5 min)
Run `INDEPENDENT_REVIEW_PROMPT.md` in a **new** session or subagent that didn't write the report, with the PDF, spec and sources. It returns:
- every claim it can't trace to a cited source
- calculations it recomputed that differ
- outdated information (pricing older than 90 days, superseded news)
- conclusions that don't follow from the evidence
- scope violations against the client brief
- charts whose axis, baseline or ordering could mislead

Fix, re-render, and re-run Layer 1.

## Layer 3: human gates (you; 20–45 min per report)
- [ ] **Brief match:** every question in the client's intake form is answered, and nothing out of scope was added.
- [ ] **Spot-check 5 facts** chosen at random from the PDF: open each source and confirm the number or quote. Spot-check 10 for $500+ jobs.
- [ ] **Recompute 2 headline numbers** (e.g. a median price, a market total) from the companion XLSX.
- [ ] **Read the executive summary aloud.** Each sentence must be specific, sourced, and useful to *this* client.
- [ ] **Dates:** pricing and "recent moves" carry access dates. Nothing stale is presented as current.
- [ ] **High-stakes topics** (legal, tax, regulatory, investment, valuation): wording is informational only, the disclaimer is present, and no advice is given.
- [ ] **White-label jobs:** no provider branding, file metadata clean, the agency's name and colours correct.
- [ ] **Confidentiality:** client inputs were used only via the API path (no training) and are deleted or archived per the data policy.

Log your minutes in PROFITABILITY_TRACKER.xlsx → Time Log.

## Standing rules
1. Never invent a source, quote, number, company or person. If it can't be found, say "not publicly available".
2. Record values **as published**, with an access date. Label every estimate as an estimate and show its method.
3. Separate evidence from interpretation: findings first, then "What this means for you".
4. Charts: one axis, zero baseline for bars, fixed colour per entity, and a source line under every figure.
5. When two sources disagree, show both and say which one is used and why.
