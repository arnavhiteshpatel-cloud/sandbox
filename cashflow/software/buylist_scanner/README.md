# Buylist scanner (Card Kingdom buylist vs Mana Pool near-mint asks)

This is the measurement tool for opportunity **C-03** in Operation Cashflow. Once a day it:

1. downloads Card Kingdom's public buylist (what CK pays for each card) and Mana Pool's public lowest-ask file per language, condition and finish (`/api/v1/prices/variants`);
2. matches the same printing, finish **and language** by Scryfall ID, comparing against near-mint asks only;
3. prices every match after Mana Pool's 4.2% buyer fee, tax, shipping both ways and an allowance for cards CK grades below near-mint;
4. writes a dated CSV and a self-contained HTML report, and keeps a SQLite history.

From that history it measures what the business case actually depends on: how many new gaps appear each day and
how long they stay open.

**It is read-only.** It never logs in, buys, sells, lists or sends anything. Each run makes one request to each
source (both sites' robots.txt files allow this). Buying cards is your decision, made by hand on manapool.com.

Requirements: Python 3.9 or newer. It uses only the standard library, so the macOS system `python3` works.
No API keys and no paid services.

Each run downloads about 380 MB to a temporary folder inside `data/` (less when the servers compress it), parses it from disk in small chunks, and deletes it. A run takes about a minute and peaks at about 450 MB of memory.

If both price files are unchanged since the last scan (same publication timestamps), the run records nothing. That way a stale file can't count as a new day for the Stage A test.

Why the language-specific file: Mana Pool's simpler `/prices/singles` export does not say which language its near-mint price is for. That made some Japanese printings look like bargains when only cheaper other-language copies were listed. Under the earlier, lower cost assumptions, the language-correct join on 2026-12-05 found 73 qualifying printings, against 85 with the simpler file. The current defaults give 12 (see the cost model below).

## Install on a Mac (about 5 minutes)

```bash
cd ~/buylist_scanner          # keep it in your home folder, not Documents/Desktop/Downloads/iCloud
bash deploy/install_mac.sh
```

The installer:
- copies `config.example.json` to `config.json`;
- runs the tests if pytest is available;
- runs one scan;
- installs a launchd job (`~/Library/LaunchAgents/com.buylist.scanner.plist`) that scans daily at 09:17, with a second try at 15:17 that does nothing if the morning scan worked. If the Mac is asleep at those times, the scan runs when it wakes.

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
| `python3 -m buylist scan --offline CK_pricelist.json MP_variants.json [--date YYYY-MM-DD]` | Same, from saved files (for tests or backfills) |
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
| `sales_tax_rate` | 0.07 | your state's rate on marketplace purchases (0 only with a valid resale certificate) |
| `buy_fee_rate` | 0.042 | Mana Pool's buyer fee on singles; change it only if Mana Pool changes it |
| `buy_ship_per_card` | 1.35 | Mana Pool charges $1.35 per seller package under $60. The basket buys one copy per printing, so the default assumes one card per package. Use your real cart: shipping ÷ cards |
| `sell_ship_per_card` | 0.20 | postage plus packaging to CK ÷ cards |
| `downgrade_share` | 0.20 | your actual share of cards CK grades below NM |
| `downgrade_factor` / `downgrade_factor_foil` | 0.80 / 0.75 | CK's published EX payout for non-foils and foils |
| `min_net` / `min_margin` | $1.00 / 15% | raise these if early trades disappoint |
| `max_ck_buy` | $100 | keep it low at first; condition disputes cost more on expensive cards |
| `stage_a` | $1.60 a card, 40 a week to pass, under 25 to kill, 50% still open after 48 h | the red team's free test (below) |

With these costs the 2026-12-05 snapshot had 12 qualifying printings, all at $1.60 or more a card.

The suggested basket is budgeted at what checkout really costs: ask plus tax, buyer fee and shipping share. It takes one copy of each printing, because the feed only quotes the lowest copy's price. On that snapshot, $94.73 at checkout for 12 cards had an expected net of $25.07, before your time.

If your real carts put two cards in each seller package (`buy_ship_per_card` 0.68), the same snapshot gives 30 qualifying printings, and a $149.79 basket of 27 cards with an expected net of $51.75. Don't assume that until a real order shows it.

Ambiguous matches are skipped rather than guessed. These include:
- two Card Kingdom SKUs sharing one Scryfall ID;
- The List and World Championship reprints, unless Mana Pool's row is from the same set family;
- special foil treatments;
- languages that can't be told apart.

After your first real trades, `stats` shows realised net per card. Set the costs so the model matches what actually happened.

## Running the experiment (approval required before any purchase)

Red team RT1 set these pass and kill rules. Expect Stage A to fail: one snapshot shows about 12 printings at that level in total, not 40 new ones a week. It costs nothing to find out.

1. **Stage A: about 21 days, $0.** Let it scan daily. The report and `stats` show "Stage A: N new printings ≥ $1.60 in 7 days".
   - **PASS:** 40 or more new printings a week, and at least half of them still qualifying 48 hours later.
   - **KILL:** fewer than 25 a week. Stop here; nothing was spent.
   - **BORDERLINE:** in between. Run another week.
   - "New" means a printing that reaches $1.60 and had not done so in the previous 14 days. A price wobbling around the line counts once at most.
   - "Still qualifying" allows a 10-cent dip.
   - A verdict needs 14 days of history (at least 12 scans) before the 7-day window, so "new" means new. On a fresh install the report says "collecting history" until about day 19–21.
   - It also needs at least 6 scans in the 7-day window, so one missed day is fine. After the Mac has been off for longer, it says "insufficient recent scans" until the run catches up.
   - The test counts every printing at $1.60 or more with a Card Kingdom price of $1–$100, whatever you set in `rules`.
2. **Stage B: one checkout of about $350 (your approval needed).**
   - 30–40 cards from at most 15 sellers.
   - Build the cart by hand on manapool.com. Check each card's live price, language, finish and the seller's shipping.
   - Don't use the cart optimizer: Mana Pool says it is not meant for arbitrage.
   - Log the purchase with `trade-add`.
   - Ship the cards to Card Kingdom through its buylist; CK's own terms apply. Log the payout with `trade-sold`.
3. **Decide.**
   - Continue only if all hold:
     - net at least $1.50 a card;
     - at least 80% graded NM;
     - at least 90% of cards arrive within 7 days;
     - no more than 3 minutes of handling a card.
   - Stop if any of these:
     - net under $0.75 a card;
     - under 70% graded NM;
     - over 5 minutes a card.
   - The red team puts the maximum loss at about $150.

Platform risks to know:
- Mana Pool may limit orders that look like a dealer's or reseller's.
- Card Kingdom cuts its buy prices often; most gaps closed that way.
- The same list is sold to others for $7.99 a month (MTGPrice ProTrader).
- The scanner uses only Mana Pool's published price feeds; robots.txt allows `/api/`. Mana Pool's Terms also forbid automated downloading in general terms. If you want certainty, email Mana Pool and ask whether daily personal use of the price export is fine. That email is not sent by this tool.

## When it breaks

- **Exit code 3 (`SourceChanged`):** one of the sites changed its file format. The scan stops rather than guessing. Update the field names in `buylist/fetch.py` and `buylist/core.py`.
- **Exit code 4:** a download failed after 3 retries. The next daily run tries again.
- **Exit code 6:** `config.json` can't be read: a typo in a setting name, or broken JSON. The message names the problem.
- **Exit code 2:** a bad command-line value, e.g. a negative or `nan` cost in `trade-add`.
- **Exit code 5:** an unexpected error. The one-line message is in `data/scan.log`; the next run tries again.
- **The scan never runs on schedule:** the folder is probably inside Documents, Desktop, Downloads or iCloud Drive (or reached through a link into one), which macOS blocks for background jobs. Move it to your home folder and re-run the installer.
- **Leftover `data/download_*` folders:** a scan interrupted by a shutdown leaves one behind. The next scan deletes it.
- **The log:** `data/scan.log`.
- **Back up:** `data/history.sqlite` (small). Reports older than `keep_reports_days` are deleted automatically.

## Tests

```bash
python3 -m pytest -q tests
```

The fixtures are real subsets of both files: 42 Card Kingdom rows and the 76 matching Mana Pool variant rows. They include a raised-foil printing and non-English listings, which must both be excluded.
