# T26_investment_capital_allocation: team report

> Compiled by the coordinator from the team agent's final hand-back(s). Team agents could not write
> .md files in this environment, so this condensed report is the team's narrative; the full structured record is
> in opportunities.jsonl and sources.jsonl in this folder. Source ids refer to this folder's sources.jsonl.

## T26 – Investment and capital allocation: condensed report

Writing REPORT.md was blocked, so this is the condensed report, as your update asked. The three data files are complete and parse cleanly; they're listed under "Files" at the end.

**Two gaps up front:**
- **No web searches.** The shared search budget was already used up before my first query, so I ran 0 of the 40+ searches the brief asked for. Everything came from fetching about 45 known primary URLs directly, plus three data downloads (Fed DFA zip, Nareit workbook, FRED CPI).
- **Sources I couldn't open:** SPIVA, the Chague Brazil day-trading paper, NCREIF, Cliffwater, BizBuySell, the full DMS yearbook, Kalshi fees, and the Illinois estate-tax and sports-betting-age rules. They are marked U wherever used.

### 1. Long-run returns
All nominal unless marked real.

**Public markets (Damodaran, S001; real figures use FRED CPI 1928–2025 of 3.04%, S033):**

| Asset, 1928–2025 | Return | Real | Note |
|---|---|---|---|
| S&P 500 | 10.02% | ~6.8% | worst years -43.8% (1931), -36.6% (2008) |
| T-bills | 3.37% | ~0.3% | |
| 10-yr Treasury | 4.54% | | |
| Baa corporate bonds | 6.63% | | |
| Home prices (no rent) | 4.20% | ~1.1% | |

- **Forward view:** Damodaran's start-2026 implied return is about 8.4% (S028). UBS/DMS show global equities earned only 3.5% real since 2000 (S002). Plan on 5–9% for stocks.
- **Equity REITs:** 10.77% for 1972–2025, with -37.7% in 2008 (my calculation from Nareit data, S020).

**Private markets (Cambridge Associates, net to investors, to June 2026):**

| Index | 10-yr | 25-yr | Versus public markets |
|---|---|---|---|
| US private equity | 15.01% | 12.77% | -36 bps vs Russell 3000 over 10 yrs (S016) |
| US venture capital | 17.57% | 9.79% | about +0.1% over 25 yrs (S017) |
| Private real estate funds | 5.86% | 6.30% | lags REITs by 0.2–3.1 pts (S018) |

- **Private credit (Fed note, S021):** about 2–4 points a year above leveraged loans, but only about 33% recovered on default.
- **Search funds (S013, S014):** investors' aggregate IRR is 30% (international) and 33.9% (US). The median international fund returned 1.1x, and 31 of 152 acquisitions lost capital. The median deal was 5.7x EBITDA, against 11–17x for public companies in the same sectors (S029).
- **Asset-light service industries:** 25–32% return on capital, against 9% for the whole market (S030).

### 2. What it takes to reach $60M by 50 (wealth_math.csv)
Level yearly savings for 31 years, with returns net of fees and taxes:

| Return | Needed per year | Lump sum today instead |
|---|---|---|
| 5% | $848k | $13.2M |
| 7% | $588k | $7.4M |
| 10% | $330k | $3.1M |
| 15% | $120k | $0.8M |
| 20% | $42k | $0.2M |

- **If $60M means today's money,** the target is about $129M at 2.5% inflation, and the figures roughly double.
- **Saving $250k a year at 7%** reaches only $25.5M.
- **Taxes over 31 years:** a 7% return becomes about 5.8% a year held in a taxable account, and 3.8% if all gains are taxed yearly as income. This is an Illinois top-rate investor: 28.75% on long-term gains, 45.75% on short-term.
- **Business sale needed:**
  - Selling at 40 requires a $47M pre-tax stake ($41M with the QSBS tax break). That means about $7.8M EBITDA at a 6x multiple, or $5.9M at 8x.
  - Owning only 30% of the company raises the required company value to $157M.
- **Example path:** a business with $5M EBITDA sold at 40 for $30M, plus $250k a year of savings, reaches about $55M at 50.

### 3. Business equity is the dominant route
- **Fed DFA, mid-2026:** for the top 0.1% of households, 57.3% of assets are corporate stock, which includes privately held company shares. Another 17.0% is unincorporated private businesses. Homes are 7.0% and 401(k)-type accounts 0.8%. For the bottom 50%, homes are 46.9% (S006).
- **Survey of Consumer Finances 2022:** among families that own a business, the median business is worth $90k but the mean is $1.62M (S005). Top business income comes from working owners and falls about 75% when they leave (S007).

### 4. Tax levers
- **QSBS (§1202, after the July 2025 law):** gains are excluded 50%, 75% or 100% after 3, 4 or 5 years, up to $15M or 10x basis, for companies with assets up to $75M (S003). Health, consulting and finance businesses are excluded.
- **Other statutes:** §1031 real-estate exchanges (45/180-day windows), §453 installment sales, §1014 step-up at death, and the §199A 20% pass-through deduction, now permanent.
- **2026 limits:** $15M estate exemption, $7,500 IRA and $24,500 401(k) (S004, S012).

### 5. What to avoid
- **Day trading:** under 1% of Taiwan day traders are persistently profitable, and 97% lose (S024, S023).
- **CFDs:** 74–89% of EU retail accounts lose money (S008).
- **Active stock trading:** the most active US households earned 11.4% a year against the market's 17.9% (S009).
- **Crypto:** most retail app users lost money on bitcoin (BIS, S010).
- **Sports betting:** it reduced household savings (S026). I found no strong evidence of persistent profits from prediction markets.

### 6. Recommended order as wealth grows
1. Reinvest in the owned business while each new dollar returns more than about 15%. Keep a cash reserve.
2. Put the surplus into a Roth IRA, then a Solo 401(k), then low-cost index funds.
3. Around ages 25–40, buy businesses at 3–6x EBITDA under a holding company. Choose the company type early so QSBS can apply.
4. Above $10–20M, diversify into real estate, PE and REITs.

**Verdicts on the 16 records:** advance T26-001 to 006 and 012; park 007 to 011; reject 013 to 016.

### Files
All in /home/user/sandbox/atlas-60m/research/teams/T26_investment_capital_allocation/:
- opportunities.jsonl (16 strategy records)
- sources.jsonl (44 sources)
- wealth_math.csv (116 rows)
