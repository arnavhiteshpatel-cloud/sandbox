# Signal Engine

Signal Engine finds Midwest businesses (IL, WI, IN, IA, MO, KY) that public records suggest may soon need equipment financing, commercial insurance or working capital. Each lead comes with a score that shows its reasons and links to the source records. It runs on your own computer with no paid services, and it is built as **internal prospecting for Atlas, not a product to resell**. Red team RT2 found the trucking-lead and permit-alert markets already saturated (see `research/RT_redteam/`).

- Python 3.9 or newer, standard library only. One SQLite file. No API keys.
- Five sources, fetched daily or on demand:

  | Source | What it gives |
  |---|---|
  | FMCSA Company Census + operating-authority history | New and growing truck fleets |
  | USAspending | New federal contract awards to small businesses |
  | Chicago building permits and business licenses | Build-outs and new businesses |
  | Louisville construction permits | Permitted projects |

- Every point of every score traces to a rule in `config/scoring.json` and to a record URL.

## Install (macOS or Linux)

```bash
cd profit-engine/software/signal_engine
python3 -m venv .venv && source .venv/bin/activate
pip install -e .            # installs the `signalengine` command; no third-party packages
```

Without installing, you can run `python3 -m signalengine ...` from this folder.

**macOS certificate note.** If the first `ingest` fails with `CERTIFICATE_VERIFY_FAILED`, run `/Applications/Python\ 3.x/Install\ Certificates.command` once. That script comes with the python.org installer. Homebrew Python already has certificates.

## First run (about 15–30 minutes, mostly waiting on public APIs)

```bash
signalengine ingest --days 30        # last 30 days from every enabled source
signalengine fmcsa-bootstrap         # one-time snapshot of ~114k active carriers (resumable; enables fleet_growth)
signalengine score
signalengine leads --limit 25        # top equipment-finance leads in the terminal
signalengine dashboard --out data/dashboard.html && open data/dashboard.html
```

`fleet_growth` (an existing carrier adds trucks) needs two snapshots of each carrier. The bootstrap records each carrier's current size, so growth signals only start once a carrier files a new MCS-150 after the bootstrap. Expect zero growth signals on day 1, and a steady trickle from the following weeks.

## Daily use

```bash
signalengine daily                   # ingest the last 7 days (overlap is safe), rescore, write dashboards + digests next to the DB
signalengine leads --need commercial_insurance --state WI --tier B
signalengine export --need equipment_finance --out data/leads.csv
signalengine mark 693 contacted --note "emailed owner 12/8"     # record outcomes; closed leads drop out of lists
signalengine status                  # row counts, signals by type, last run + error per source
```

Lead statuses: `new`, `contacted`, `replied`, `qualified`, `won`, `lost`, `ignore`, `do_not_contact`. The statuses are your outcome data. After about 90 days, compare won/lost against scores and retune the weights in `config/scoring.json`.

### Schedule it (macOS launchd)

Save the following as `~/Library/LaunchAgents/com.atlas.signalengine.plist`. Fix the two paths, then run `launchctl load ~/Library/LaunchAgents/com.atlas.signalengine.plist`.

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>com.atlas.signalengine</string>
  <key>ProgramArguments</key><array>
    <string>/Users/YOU/profit-engine/software/signal_engine/.venv/bin/signalengine</string><string>daily</string>
  </array>
  <key>WorkingDirectory</key><string>/Users/YOU/profit-engine/software/signal_engine</string>
  <key>StartCalendarInterval</key><dict><key>Hour</key><integer>6</integer><key>Minute</key><integer>40</integer></dict>
  <key>StandardOutPath</key><string>/tmp/signalengine.log</string>
  <key>StandardErrorPath</key><string>/tmp/signalengine.err</string>
</dict></plist>
```

On Linux, use cron: `40 6 * * * cd /path/signal_engine && .venv/bin/signalengine daily >> data/daily.log 2>&1`

A missed day does no harm, because `daily` always re-reads the last 7 days.

### Optional email digest

Set these environment variables in the plist or shell:

- `SE_SMTP_HOST` and `SE_SMTP_PORT` (default 587, STARTTLS)
- `SE_SMTP_SSL=1` for port 465
- `SE_SMTP_USER`, `SE_SMTP_PASS` and `SE_SMTP_FROM`

Then run `signalengine daily --email-to you@example.com`. If the email fails, the run still finishes and writes its files.

## How scoring works

`config/scoring.json` defines three needs: `equipment_finance`, `commercial_insurance` and `working_capital`. Each signal is matched by the first rule that fits it, then scored as:

- **Points:** rule base, plus amount-scaled points (log or linear), × recency decay (half-life 45 days), × repeat factor.
- **Same-event groups:** rules in the same `group` describe one real event, so only the strongest counts.
- **Corroboration:** +10 when two or more independent sources agree.
- **Contact:** +3 when a public business contact is on record.
- **Flags:** penalties subtract points. Examples: `startup`, and `same_address_carrier` (a "new" fleet sharing an address with another active carrier, often a re-registration).

- **Individuals score 0** (audit SE-07). A name with no business word ("LLC", "SERVICES", "TRUCKING", …) is treated as a person if it is written "LAST, FIRST", has a one-letter middle initial, or starts with a common given name (`adapters/given_names.py`). Permit owner fields are stricter: any two- or three-word name without a business word is treated as a person. The check is a heuristic: a few sole proprietors will slip through and a few oddly named businesses will be dropped, so look at each lead before contacting it. The FMCSA census has no business-form field today, so that source relies on the name check too.

Tiers are A ≥ 70, B ≥ 50 and C ≥ 30. The dashboard's "score breakdown & sources" lists every part of a score.

Red-team changes (RT3, 2026-12-05) for `equipment_finance`:

- Pending and granted trucking authorities, single-truck carriers and new business licenses are ignored. They are start-up paper and a saturated lead market.
- Federal awards above $2M score low. Their recipients are established firms with bank lines.

The strongest equipment leads are established businesses registering a 3+ truck private fleet, contractors on permits of $250k or more, and heavy-industry federal awards under $2M.

After editing the config:

- Scoring changes: run `signalengine score`.
- Permit or license source changes: run `signalengine reprocess`, then `score`. Add `--rebuild --source <id>` to drop that source's old signals first (needed when the person filter or a URL template changes). Entities left without signals are removed unless they have a `lead_status`.
- Name-normalisation code changes: run `signalengine renormalize`, then `score`.

## Outreach rules (read before contacting anyone)

- **Sole proprietors are not scored by default.** Names that look like a person, unless a registry says it is a corporation or LLC, carry personal phones and emails. To opt a need in, set `"exclude_flags": []`, and only after a compliance review.
- **Email** must follow CAN-SPAM: honest From and subject, your physical address, a working opt-out honoured within 10 business days. Penalties run up to $53,088 per email.
- **Phone:** never use auto-dialers or pre-recorded messages to mobile numbers (TCPA). Scrub numbers against the National Do Not Call Registry before calling sole proprietors, and hand-dial.
- **Check every lead before you contact it.** Open the source link and confirm the business is real and operating.
- **Chicago data:** the City of Chicago portal terms require their disclaimer when you republish its data, and include an indemnity clause. Don't redistribute exports outside Atlas.
- **Louisville data:** the license text was not retrieved, so don't redistribute it.
- This tool contacts no one. All outreach is your decision.

## Files

| Path | What |
|---|---|
| `config/sources.json` | Sources, fields, filters and the license note for each source. Add a Socrata or ArcGIS dataset here with no code change. |
| `config/scoring.json` | Needs, rules, weights, penalties and the change log (`_changes`) |
| `signalengine/adapters/` | `socrata`, `arcgis`, `usaspending`, `fmcsa` (census, authority feed, same-address check, bootstrap) |
| `signalengine/resolve.py` | Entity resolution: IDs, then name + state, then fuzzy name + ZIP, then phone. It never merges records with conflicting IDs. |
| `signalengine/scoring.py` | Explainable rule scoring |
| `signalengine/reports.py` | Lead queries, CSV/JSON export (formula-safe), digest, static dashboard |
| `data/signals.db` | The database (git-ignored). Tables: records (raw source rows), entities, entity_ids, signals, snapshots, scores, lead_status, runs, meta. |
| `tests/` | `pip install pytest`, then `python3 -m pytest -q tests` (26 tests; fixtures are real recorded samples with contacts redacted) |

The data dictionary and provenance are in `profit-engine/deliverables/06_intelligence_databases/`.

## When a source breaks

`signalengine status` shows the last error for each source. One failing source never stops the others. If an API renames its fields, ingest now fails loudly with "source fields missing" instead of quietly returning nothing. To fix it, update the field names in `config/sources.json`, run `signalengine ingest --source <id> --days 7 -v`, and if needed `reprocess`.

Known limits:

- Kansas City and Milwaukee permit feeds are stale.
- Iowa's API moved.
- SAM.gov, OSHA and USPTO need free keys you would have to create.
- Entity lookups are indexed, but fuzzy matching is per state and ZIP, so it is fine up to a few hundred thousand entities.
