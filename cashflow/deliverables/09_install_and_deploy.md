# 09: Install and deploy guide (Apple Silicon Mac)

Everything here runs on your Mac, read-only or local-only.
- No paid AI subscription, no cloud server, no accounts and no API keys.
- Nothing here buys, sells, trades, posts or sends messages.

| Tool | What it is for | Needs | Runs |
|---|---|---|---|
| `cashflow/software/cashflow_ledger` | Track every stream's real net profit, hours, tax set-aside and stop rules; plasma visit spacing; nightly dashboard and backup | macOS system `python3` (3.9+) | nightly at 20:07 via launchd |
| `cashflow/software/buylist_scanner` | The free Stage A test (about 21 days) for the card-buylist idea (C-03): daily price join and pass/kill verdict | macOS system `python3`, about 450 MB RAM for about a minute a day | daily at 09:17 (retry 15:17) via launchd |
| `cashflow/software/models/portfolio_sim.py` | Re-run the portfolio odds when your real numbers replace the estimates | `python3` | by hand |
| `cashflow/software/opportunity_db` | Rebuild the master opportunity database (SQLite/CSV/XLSX) after edits | `python3`; `openpyxl` only for the XLSX | by hand |
| `newrev/kalshi-itf` (preserved) | The read-only prediction-market monitor and paper-trading record. **It never trades.** | Python 3.11+ (python.org or Homebrew) | at login via launchd |

## 1. Get the code onto the Mac (once)

```bash
cd ~
git clone https://github.com/arnavhiteshpatel-cloud/sandbox.git
```

```bash
cd sandbox && git checkout claude/quirky-lovelace-6e696k
```

The repository is private, so git will ask you to sign in to GitHub. If git asks you to install the command-line tools, accept. That's Apple's free Xcode command-line tools, and it also provides `python3`.

## 2. Ledger (install this first; every stream uses it)

```bash
cd ~/sandbox/cashflow/software/cashflow_ledger && bash deploy/install_mac.sh
```

Then open `config.json`:
- Set a stream's `start` date only when you actually begin it.
- Set `tax_set_aside_rate`. 25% is a placeholder, not tax advice.

Dashboard:

```bash
open ~/sandbox/cashflow/software/cashflow_ledger/data/reports/dashboard.html
```

Daily commands are in the ledger's README. The common ones:
- `python3 -m ledger visit --pay 100 --hours 1.75`
- `python3 -m ledger add income user_research 100`
- `python3 -m ledger status`

## 3. Buylist scanner (only if you want to test the card idea; $0)

```bash
cd ~/sandbox/cashflow/software/buylist_scanner && bash deploy/install_mac.sh
```

- It scans daily, with an afternoon retry. From about day 19–21 the report shows **Stage A: PASS / BORDERLINE / KILL**; before that it says "collecting history".
- No money is involved unless Stage A passes and you approve a test basket of about $350. See the README.
- To remove it:

```bash
launchctl unload ~/Library/LaunchAgents/com.buylist.scanner.plist && rm ~/Library/LaunchAgents/com.buylist.scanner.plist
```

## 4. Portfolio model (optional)

After a month of real numbers, copy `streams_finalists.json`, replace the estimates with what the ledger shows, and run:

```bash
cd ~/sandbox/cashflow/software/models && python3 portfolio_sim.py my_streams.json --tax-rate 0.25
```

## 5. Preserved: prediction-market monitor (kalshi-itf)

This is in the `newrev` repository, branch `claude/quirky-lovelace-6e696k`, folder `kalshi-itf/`. `main` is untouched.

```bash
cd ~ && git clone https://github.com/arnavhiteshpatel-cloud/newrev.git
```

```bash
cd newrev && git checkout claude/quirky-lovelace-6e696k && cd kalshi-itf && bash deploy/install_mac.sh
```

- It needs Python 3.11+, because the macOS system Python 3.9 can't read its `config.toml`. The installer finds a suitable Python and makes its own virtual environment.
- It only reads Kalshi's public market data and records paper trades. It has no order code, never logs in and needs no exchange key.
- **Do not enable live trading.** The research verdict stands: no out-of-sample edge.
- Alerts are optional. Put the ntfy topic in `config.toml`, and a Telegram token, if you use one, in `~/.config/itfmon/telegram_token` (chmod 600). The background job can't see shell environment variables, and `test-notify` warns if you rely on them.
- Disk use: full order books older than 30 days are trimmed automatically. Expect about 1–3 GB after the first month (see its README).
- Check it:

```bash
.venv/bin/python -m itfmon status
```

## 6. Preserved, not deployed

- **Atlas** (equipment-finance brokerage workbench): `sandbox/profit-engine/software/atlas_workbench/`, plus its Profit Engine deliverables. It was not modified by this mission, and it is a separate, full-time business.
- **eCPR converter (E02):** `sandbox/profit-engine/software/ecpr_converter/`. Verdict: preserve as is, no further development.
  - Its only add-on is the referral panel (G-01). It needs your approval to publish the converter, to join the vendors' referral programs, and to show a clear disclosure. It is worth about $40 a month in the base case.

## Backups

- **Ledger:** `data/backups/` (automatic, nightly, newest 30 kept). Also copy `data/` to iCloud Drive or a USB stick monthly.
- **Scanner:** `data/history.sqlite`. It is small, and losing it only resets the Stage A count.
- **Code:** in the git repositories. `git pull` gets fixes.
