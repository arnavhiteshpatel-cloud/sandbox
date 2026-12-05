# Buylist scanner (Card Kingdom buylist vs Mana Pool near-mint asks)

This is the measurement tool for opportunity **C-03** in Operation Cashflow. Once a day it:

1. downloads Card Kingdom's public buylist (what CK pays for each card) and Mana Pool's public lowest-ask file;
2. matches the same printing and finish by Scryfall ID;
3. prices every match after tax, shipping both ways and an allowance for cards CK grades below near-mint;
4. writes a dated CSV and a self-contained HTML report, and keeps a SQLite history.

From that history it measures what the business case actually depends on: how many new gaps appear each day and
how long they stay open.

**It is read-only.** It never logs in, buys, sells, lists or sends anything. Each run makes one request to each
source (both sites' robots.txt files allow this). Buying cards is your decision, made by hand on manapool.com.

Requirements: Python 3.9 or newer. It uses only the standard library, so the macOS system `python3` works.
No API keys and no paid services.

## Install on a Mac (about 5 minutes)

```bash
cd ~/buylist_scanner
bash deploy/install_mac.sh
```

The installer:
- copies `config.example.json` to `config.json`;
- runs the tests if pytest is available;
- runs one scan;
- installs a launchd job (`~/Library/LaunchAgents/com.buylist.scanner.plist`) that scans daily at 09:17. If the Mac is asleep then, the scan runs when it wakes.

Open the report:

```bash
open data/reports/latest.html
```

Remove the schedule:

```bash
launchctl unload ~/Library/LaunchAgents/com.buylist.scanner.plist && rm ~/Library/LaunchAgents/com.buylist.scanner.plist
```

## Commands

| Command | What it does |
|---|---|
| `python3 -m buylist scan` | Download, compute, store, then write `data/reports/spreads_DATE.{csv,html}` and `latest.html` |
| `python3 -m buylist scan --offline CK.json MP.json [--date YYYY-MM-DD]` | Same, from saved files (for tests or backfills) |
| `python3 -m buylist stats` | Gap persistence (new per day, median run length) and realised trade results |
| `python3 -m buylist trade-add --name "Card" --qty 2 --unit-cost 3.10 --shipping-in 1.50` | Log a purchase you made by hand; prints a trade id |
| `python3 -m buylist trade-sold ID --unit-payout 5.00 --shipping-out 0.80 [--downgraded]` | Log what Card Kingdom actually paid |

## The cost model (edit `config.json`)

Expected net per card is:

```
CK price × (1 − downgrade_share × (1 − downgrade_factor)) × (1 − payout_fee_rate)
− [ask × (1 + sales_tax_rate + buy_fee_rate) + buy_ship_per_card + sell_ship_per_card]
```

| Setting | Default | Replace with |
|---|---|---|
| `sales_tax_rate` | 0.07 | your state's rate on marketplace purchases |
| `buy_ship_per_card` | 0.30 | real inbound shipping ÷ cards, from your first orders. **This is the biggest unknown**: Mana Pool seller shipping varies, and buying single cards from many sellers can cost more than the gap |
| `sell_ship_per_card` | 0.20 | postage plus packaging to CK ÷ cards |
| `downgrade_share` / `downgrade_factor` | 0.20 / 0.85 | your actual CK grading results |
| `min_net` / `min_margin` | $1.00 / 15% | raise these if early trades disappoint |
| `max_ck_buy` | $100 | keep it low at first; condition disputes cost more on expensive cards |

After your first real trades, `stats` shows realised net per card. Set the costs so the model matches what actually happened.

## Running the experiment (approval required before any purchase)

1. **Weeks 1–2, no money.** Let it scan daily. On about day 10, run `stats`. Continue only if both hold:
   - median run of at least 2 scans;
   - at least 30 new qualifying printings a week, at the cost model above.
2. **Week 3, one test basket** (only with your approval).
   - Up to $50 on manapool.com, from at most 3 sellers.
   - Check every card's live price and the seller's shipping before checkout.
   - Log it with `trade-add`.
3. Ship the cards to Card Kingdom with its buylist (paid by check, PayPal or store credit; CK's own terms apply). Log the payout with `trade-sold`.
4. **Decide.**
   - Continue only if realised net per card is at least $1 and no card was rejected.
   - Size later baskets so the scanner's expected monthly net, after your hours, still clears your target.
   - Otherwise stop. Your total loss is capped at the test basket.

## When it breaks

- **Exit code 3 (`SourceChanged`):** one of the sites changed its file format. The scan stops rather than guessing. Update the field names in `buylist/fetch.py` and `buylist/core.py`.
- **Exit code 4:** a download failed after 3 retries. The next daily run tries again.
- **The log:** `data/scan.log`.
- **Back up:** `data/history.sqlite` (small). Reports older than `keep_reports_days` are deleted automatically.

## Tests

```bash
python3 -m pytest -q tests
```

The fixtures are real subsets of both files: 42 rows each, including a raised-foil printing that must be excluded.
