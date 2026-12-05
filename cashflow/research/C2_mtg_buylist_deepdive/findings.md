# C2: Deep dive on the Card Kingdom buylist spread (coordinator, 2026-12-05)

> **Correction (2026-12-05, after W2).** The `/prices/singles` export used below does not say which language its NM price is for. Re-joined on language-correct NM asks from `/prices/variants`, plus Mana Pool's 4.2% buyer fee:
> - W2's method: 109 of the 120 printings still net ≥ $1. The 2-copy snapshot value falls from about $547 to $393, roughly 28% lower.
> - The production scanner, with stricter ambiguity and margin rules: 73 qualifying printings, median net $1.39, $147 basket with expected net $116.84.
> - Scale the base case below down by about a quarter. See `research/W2_binding_buyer_spreads/findings.txt` and `software/buylist_scanner/`.

Follow-up to Team C's lead C-03 (`../C_marketplace_inefficiencies/findings.txt`, section 3). Its two decisive unknowns were:
- whether the gaps persist;
- whether the retail price used is a buyable near-mint price.

Both were tested here with public data only: no accounts and no purchases. Scripts are in `scripts/`, outputs sit next to this file.

## 1. Do gaps persist? Backtest over 90 days
- **Source:** MTGJSON `AllPrices.json.xz`, 2026-09-05 to 2026-12-04, daily. It holds Card Kingdom NM buylist prices, TCGplayer retail and Mana Pool retail. Script: `scripts/persist.py`.
- **Rule** (same as Team C): CK buy < $100 and ≥ 1.15 × the higher of TCGplayer and Mana Pool retail + $1.
- **Cost model:** 7% sales tax, $0.30 shipping in, $0.20 shipping to CK per card, and 20% of cards downgraded to EX at 85%.

| Measure (VERIFIED: our own computation on the published dataset) | Value |
|---|---|
| Card/finish series compared | 119,868 |
| Printings qualifying on a given day | median 300 (range 137–348) |
| New gaps opening | 136.7 per week |
| Gap duration (closed gaps, n = 1,778) | median 4 days; 77.5% last ≥ 2 days; 64.8% last ≥ 3 days |
| Median net per card on a gap's first day | $1.52 |

**Caveat:** MTGJSON's TCGplayer and Mana Pool "retail" values are not documented as near-mint lowest-ask prices. They may blend conditions, which would overstate the gaps. So this backtest shows that gaps **persist**, not that they are **buyable**. Section 2 checks that.

## 2. Buyable near-mint check, live today
- **Sources:**
  - Card Kingdom public price list API (`api.cardkingdom.com/api/v2/pricelist`, created 2026-12-04 21:11; robots.txt allows; 155,414 SKUs with `price_buy` and `qty_buying`).
  - Mana Pool public price API (`manapool.com/api/v1/prices/singles`, as of 2026-12-05 05:31 UTC; robots.txt allows). It gives the **lowest NM ask** (`price_cents_nm`, `price_cents_nm_foil`) and available quantity.
- **Join:** on Scryfall ID and finish. Script: `scripts/live_join.py`.

| Measure (OBSERVED, single snapshot) | Value |
|---|---|
| Printings CK is buying under $100 that have a Mana Pool NM listing | 84,726 |
| Median CK buy ÷ Mana Pool NM ask | 0.533. CK normally pays about half retail |
| CK buy ≥ NM ask | 11,151 printings, of which 996 net > $0 after costs |
| CK buy ≥ 1.15 × NM ask + $1 | 263 printings, all net-positive; median net $0.89 |
| Net ≥ $1 per card | 120 printings. 7 have special-foil names and are likely ID-sharing artefacts (e.g., raised-foil Nissa, $90 buy vs $4.85 ask). **113 are clean** |
| Clean set | median net $1.48 per card; median buy price $4.93; about **$517 net** if 2 copies of each were bought today |

## 3. What this means
- The spread is real and condition-correct on today's snapshot. The 90-day history says new gaps keep appearing (about 137 a week by the looser measure) and usually last 3+ days. A daily script can catch them without a fast bot.
- **Decisive unknown: per-seller shipping on Mana Pool.** The model assumes $0.30 per card of consolidated shipping. If each card comes from a different seller who charges $1–3 shipping, most of the $1.48 median margin disappears. Next to check:
  - Mana Pool's shipping rules: consolidation, free-shipping thresholds and fulfilment programme;
  - whether a cart optimiser can buy 20–40 qualifying cards from few sellers.
- **Other unknowns:**
  - CK's grading strictness for a new seller and its minimums (CK help pages returned 404 to Team C; THIRD-PARTY snippets say NM start, EX at about 85%, PayPal within 24 h of finalising, ship within 7 days);
  - Mana Pool seller condition accuracy;
  - CK `qty_buying` caps (2–30 per printing);
  - TCGplayer as a second source (no free NM-ask API; its robots.txt allows product pages with Crawl-Delay 10).
- **Owner labour is physical:** receive packages, check condition, sort and ship one box to CK. Estimate about 1–1.5 min per card plus about 30 min per shipment (ESTIMATED). At 150 cards a month, about 4–5 h a month.
- **Economics (ESTIMATED):** if half the clean margin survives real shipping, about $0.75/card. Then 150–300 cards a month gives about $110–225/month on about $750–1,500 of rotating capital. If shipping consolidates to about $0.30/card, about $220–450/month. This is a **portfolio component**; it reaches $250 alone only in the better case.
