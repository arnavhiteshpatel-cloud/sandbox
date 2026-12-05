# 08: Software

Everything is plain Python and runs locally on an Apple Silicon Mac. There are no paid APIs, no LLM calls, no accounts and no cloud servers. None of it buys, sells, lists, trades or sends messages. Install steps are in 09; upkeep is in 11.

| Tool | Folder | Purpose | Python | Tests | Schedule |
|---|---|---|---|---|---|
| Cashflow ledger | `cashflow/software/cashflow_ledger/` | Records income, costs, hours and counts per stream. Computes net profit, the year-to-date tax set-aside, and progress to $250 a month. Enforces the plasma spacing rule. Applies each stream's red-team stop rules. Writes an HTML dashboard, CSV export and nightly backups | 3.9+ (macOS system `python3`), stdlib only | 8 passed on 3.9 and 3.11 | nightly 20:07 (launchd) |
| Buylist scanner | `cashflow/software/buylist_scanner/` | The free Stage A test for C-03. Joins Card Kingdom's buylist with Mana Pool's published near-mint asks by printing, finish and language. Prices each gap after every cost, tracks how many new gaps appear and how long they last, and gives a PASS / BORDERLINE / KILL verdict | 3.9+, stdlib only | 34 passed on 3.9 and 3.11 | daily 09:17, retry 15:17 (launchd) |
| Portfolio model | `cashflow/software/models/portfolio_sim.py` | Monte Carlo of stream combinations at 30–365 days, with correlated-risk groups, one-time failure losses and a tax option. Re-run it with your own numbers | 3.9+, stdlib only | 9 passed on 3.9 | by hand |
| Opportunity database builder | `cashflow/software/opportunity_db/` | Rebuilds deliverable 02 (SQLite / CSV / XLSX) and 12 from the research files and red-team verdicts. `make_redteam_md.py` regenerates 05 | 3.9+; `openpyxl` only for XLSX | checked by rebuild | by hand |
| kalshi-itf (preserved) | `newrev` repo, `kalshi-itf/` | Read-only prediction-market monitor and paper-trade record. No order code. Never trade live | 3.11+ (own venv) | 24 passed on 3.11 | at login (launchd) |
| Atlas (preserved) | `sandbox/profit-engine/software/atlas_workbench/` | Equipment-finance brokerage workbench from the earlier mission. Unchanged | — | — | not deployed |
| eCPR converter (preserved) | `sandbox/profit-engine/software/ecpr_converter/` | Free California DIR certified-payroll converter. Kept as it is; G-01 would add a disclosed referral panel only with your approval | — | — | not deployed |

## Design choices

- **Standard library only** for the three tools you run daily. The macOS system Python works, and nothing breaks when a package updates.
- **Read-only data access.** The scanner downloads two published price files once a day: Card Kingdom's pricelist and Mana Pool's variant export. Both sites' robots.txt allow those paths. It never fetches card pages; Mana Pool's Terms forbid scraping.
- **Fail closed.**
  - The scanner stops with exit code 3 if a file's format changes, rather than guessing.
  - It skips any printing it can't match unambiguously.
  - It gives no Stage A verdict until it has 14 days of history to judge "new" against.
  - It records nothing on days the source files haven't changed.
- **Honest money figures.**
  - The scanner budgets at checkout cost: ask plus tax, buyer fee and shipping, assuming one card per $1.35 seller package until your own orders show otherwise.
  - It allows for cards graded below near-mint.
  - The ledger counts net, not revenue, and sets tax aside year to date.
- **Safe for background jobs on a Mac.**
  - The installers refuse folders that macOS privacy protection blocks for background jobs.
  - They write launchd files with `plistlib`.
  - Each tool runs its own tests before installing.

## Audits

- **First audit:** `cashflow/audit/AUDIT_1_report.txt` found 28 issues, two of them critical: Python 3.9 syntax errors in two reports. All were fixed; see `audit/AUDIT_1_fixes.txt`.
- **Second audit:** an independent second auditor re-checked those fixes and looked for new defects; see `audit/AUDIT_2_report.txt` and `audit/AUDIT_2_fixes.txt`.
