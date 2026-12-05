# 11: Running and maintaining everything without Claude

Nothing recommended in this mission needs an AI subscription to operate.
- The software is deterministic Python using only the standard library.
- Every income stream is run by you, with the ledger keeping score.

## Weekly routine (about 10 minutes plus the streams themselves)

| When | What | Time |
|---|---|---|
| After each plasma visit | `python3 -m ledger visit --pay <amount> --hours <door to door>` | 30 s |
| When paid for a study | `python3 -m ledger add income user_research <amount>` and `add hours ...` | 30 s |
| Sunday | `python3 -m ledger status`: read any **STOP** line and act on it | 2 min |
| Monthly | Move the tax set-aside shown on the dashboard into savings. Copy `data/` to a second place | 5 min |
| Card test only | Glance at the scanner report. From about day 21, read the Stage A verdict | 1 min |

## When something breaks

| Symptom | Cause | Fix |
|---|---|---|
| Scanner log says `exit 3` / `SourceChanged` | Card Kingdom or Mana Pool changed its file format | Stop the scanner (`launchctl unload ...`). The card test is optional, so leaving it off loses nothing. A Python-literate friend can update the field names in `buylist/fetch.py` and `core.py` |
| Scanner log says `exit 4` | Download failed three times | Nothing to do; tomorrow's run retries |
| Scanner uses a lot of memory | The Mana Pool file is about 300 MB | Normal: up to about 450 MB for about a minute. It parses from disk in small chunks |
| Ledger refuses a plasma visit | It would break the 2-in-7-days / 2-days-apart rule | Check the date. Use `--force` only if the visit really happened |
| Ledger shows a mistaken entry | Typo | `python3 -m ledger list`, then `delete ID`, then re-enter |
| Dashboard didn't update | Mac was asleep or the job was unloaded | Run `python3 -m ledger report` by hand; check `launchctl list` |
| `python3` not found | Command-line tools missing | `xcode-select --install` |
| kalshi-itf stopped | Python 3.11+ missing or upgraded | Re-run `bash deploy/install_mac.sh` in `kalshi-itf` |
| A log or the terminal says `[error] config file ...` (exit 6 for the ledger and scanner, 78 for kalshi-itf) | A typo in a config file | Fix the named setting; the next run picks it up |

## Things that will change, and what to watch

- **Plasma pay.** New-donor bonuses end after about a month, then pay drops to roughly $45–65 a visit.
  - The ledger's `net_last_30` stop rule catches a fall below the level that makes plasma worthwhile.
  - Centres change promotions often; compare nearby centres every few months.
- **Plasma rules.** The federal spacing rule (21 CFR 640.65) is built into the ledger, in `config.json` → `plasma`. If the FDA changes it, edit those two numbers. A centre's stricter rule always wins.
- **User research.** Study volume is seasonal. If 25+ applications bring nothing, the stop rule fires, so stop.
- **Card Kingdom and Mana Pool.**
  - Shipping, fees and payout rates are in the scanner's `config.json`. Update them from your first real receipts.
  - If Mana Pool asks you to stop using its price export, stop.
- **Taxes.** All of this is taxable income. Keep the ledger export (`python3 -m ledger export ledger.csv`) for your tax return. Ask a tax professional about your rate and any self-employment tax.

## Updating the code

```bash
cd ~/sandbox && git pull
```

Each tool's tests run with `python3 -m pytest -q tests`. They need `pip3 install --user pytest` once; they're optional.

## What not to do

- Don't enable live trading in kalshi-itf. It has no order code by design, and the research found no edge.
- Don't automate anything against Mana Pool beyond its published price export. Its Terms forbid scraping pages or automating the cart.
- Don't answer research-study screeners untruthfully. Panels verify ID and LinkedIn, and misrepresentation is excluded from this plan.
