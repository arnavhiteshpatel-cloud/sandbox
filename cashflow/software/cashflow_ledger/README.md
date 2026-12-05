# Cashflow ledger

A small local record of what each income stream really earns. It tracks:
- income;
- costs;
- your hours;
- a tax set-aside;
- the red teams' stop rules for each stream;
- the spacing of plasma visits.

It has no network access, uses no accounts and needs no AI. It needs only Python 3.9 or newer; the macOS system `python3` is fine.

Everything lives in `data/ledger.sqlite`. Each evening a dashboard is written to `data/reports/dashboard.html`, along with a backup named with the real date and time in `data/backups/`. The last backup of each of the newest 30 days is kept, plus the 5 most recent, so running `report` many times in one day can't push out last week's copies.

Keep the folder in your home folder. macOS blocks scheduled jobs from reading Documents, Desktop, Downloads and iCloud Drive, so the installer refuses those.

## Install on a Mac

```bash
cd ~/cashflow_ledger          # keep it in your home folder
bash deploy/install_mac.sh
```

Then edit `config.json`:
- Set each stream's `start` to the day you begin it.
- Streams with no start date are ignored by the stop rules.
- Adjust `tax_set_aside_rate`. 25% is a placeholder; ask a tax adviser for your own rate.

## Daily use (about 1 minute)

| You did | Type |
|---|---|
| Donated plasma, paid $100, 1 h 45 min door to door | `python3 -m ledger visit --pay 100 --hours 1.75` |
| When can I donate next? | `python3 -m ledger next-visit` |
| Got paid for a user interview | `python3 -m ledger add income user_research 100` and `add hours user_research 1` |
| Bought cards | `python3 -m ledger add expense mtg_buylist 148.37 --note "Mana Pool cart"` |
| Card Kingdom paid out | `python3 -m ledger add income mtg_buylist 212.50` |
| Converter visits since you last logged them (log the increase, e.g. weekly) | `python3 -m ledger count payroll_referrals sessions 12` |
| Got a qualified referral lead | `python3 -m ledger count payroll_referrals qualified_leads 1` |
| Where do I stand? | `python3 -m ledger status` (exit code 1 if any stop rule fired) |
| Fix a mistake | `python3 -m ledger list`, then `python3 -m ledger delete ID` |
| Spreadsheet copy | `python3 -m ledger export ledger.csv` |

Add `--date YYYY-MM-DD` to any entry to back-date it.

**Counts are increments.** Each `count` entry adds to the total; never log a running total.
- `count:` rules add up everything since the stream started.
- `count_last_30:` rules add up the last 30 days.
- Log counts at least weekly, so a 30-day window never falls between two entries.

## What the numbers mean

- **Net** = income − costs. A refund is recorded as an expense.
- **Tax set-aside** is your rate × positive net for the year to date. Each month shows the change.
  - If you buy cards in January and are paid in February, only the profit is taxed.
  - A loss month releases part of the earlier set-aside, shown as a negative amount.
  - The status line and the dashboard's "last 30 days" figure use the same year-to-date rule.
  - Move the money to savings. Plasma, research pay and resale profit are all taxable income.
- **Target** is judged on net after the tax set-aside. From day 90 it uses the average of the last 90 days, so a month that only looks good because an earlier month paid its costs doesn't count as "met".
- **Dates** must be written 2027-01-04. Other forms are refused, because they would break the month totals.
- **Net per hour** = net ÷ hours you logged. Log travel and waiting time too, or the figure flatters the stream.
- **Stop rules** come from each stream's red-team report and are in `config.json`.
  - A rule with a deadline (`net`, `count:`) is judged on what had happened by that date.
  - A `net_last_30` or `count_last_30:` rule is an ongoing test from its deadline onwards.
  - **STOP** means the evidence says to quit that stream; the ledger never stops anything itself.
- **The plasma spacing check** looks only at visits near the new one, so an old mistaken entry can't block later visits. It refuses a visit that would break the federal limit: at least 2 days apart and no more than 2 in any 7 days (21 CFR 640.65). Your centre's own rules may be stricter and always win. `--force` records a visit that really happened anyway.

## Maintenance

- **Back up:** copy `data/` anywhere. To restore, copy a file from `data/backups/` over `data/ledger.sqlite`.
- **Remove the schedule:** `launchctl unload ~/Library/LaunchAgents/com.cashflow.ledger.plist`.
- **Tests:** `python3 -m pytest -q tests`.
- **`[error] config file ...` and exit code 6:** `config.json` has a typo, broken JSON or a badly written date. The message names the problem.
- **The nightly job never runs:** the folder is probably inside Documents, Desktop, Downloads or iCloud Drive, or reached through a link into one. Move it to your home folder and re-run the installer.
