# R05 deep-dive analyst summary

> Compiled by the coordinator from the team agent's final hand-back(s). Team agents could not write
> .md files in this environment, so this condensed report is the team's narrative; the full structured record is
> in opportunities.jsonl and sources.jsonl in this folder. Source ids refer to this folder's sources.jsonl.

## R05 = T05-004: obsolete / hard-to-find automation and MRO parts sourcing, PO-first, for central Illinois plants

**Verdict vs team: WEAKENED.** The team parked it with a $50k year-3 base. My base is about $10k SDE in year 3, and earnings after a market wage stay negative for all 10 years. It is a cheap way to test demand, but it is not a wealth path. **For this founder it is worse than equipment-financing brokerage.**

All four files are written and validated in `/home/user/sandbox/atlas-60m/research/deep_dives/R05/`:
- `deep_dive.json`: full schema, q01–q28, the launch kit, plus two extra keys: `middleman_vs_equipment_finance` and `model_results`.
- `model_spec.json`: every PARAMS key, with p/b/o values, grade and source. It runs in `build_model.simulate`, and a test build produced a workbook.
- `sources.jsonl`: R05-S001 to S034.
- `prospects.csv`: 76 real plants. 69 come from the EPA Toxics Release Inventory (TRI): each filed a report in 2022–24, which means at least 10 full-time employees. The other 7 come from the Decatur and Vermilion economic-development lists and the Champaign County EDC.

### Base-case SDE (`build_model.simulate`)
| | Year 1 | Year 3 | Year 5 | Year 10 |
|---|---|---|---|---|
| Pessimistic | −$4.4k | −$4.6k | −$5.4k | −$9.1k |
| **Base** | **−$0.2k** | **$10.3k** | $12.2k | **$12.7k** |
| Optimistic | $17.9k | $64.7k | $280k | $854k |

- **Base, after a market wage:** −$11.7k in year 3 and −$9.3k in year 10.
- **Base active accounts:** 12.6 at month 36, 16.6 at month 120.
- **Base minimum cumulative cash:** about −$4.0k. The $1,000 budget does not cover the working capital.
- **Hired sellers:** the base has none. I tested base plus one rep from year 3: year-3 SDE falls to about −$43k, so reps destroy value at base economics.
- **Optimistic case:** assumes 25% gross margin, $1,200 of monthly revenue per account, 2.5% monthly churn, plus 1 rep in years 3–5 and 2 from year 6. It is the only case where this becomes a real business.
- **Red-team conventions followed:** fractional_staffing = 1, founder delivery FTE = 0.15, founder selling effort 0.20 in year 1 and 0.25 from year 2 (base). Close rate, order frequency and churn are all graded E.

**How the model maps the business:** a "customer" is an active plant account that sends repeat requests for quotes (RFQs). Monthly revenue per account is RFQs × win rate × average order value:
- **Base:** $650 a month at 82% variable cost, so **$117 of monthly gross profit per account**.
- **Pessimistic:** $46. **Optimistic:** $300.

### The five numbers that matter most
1. **Realized gross margin of about 18%, range 12–25% (E).** The team assumed 25–50%. A broker without stock buys at other dealers' public prices:
   - Artisan Technology Group, in Champaign, lists four used Allen-Bradley 1747-L542 processors at $385–$605, and says it supplies resellers (C).
   - Industrial Automation Co, Classic Automation and MRO Electric all advertise 2-year warranties and same-day quotes (C).
   - For calibration: Grainger's low-touch online segment, which holds its own supply, makes 29.9%; full-service distributors make 39–45% (A, 10-K and SEC XBRL data).
2. **About $117 of gross profit per active account per month (E)**, so it takes about 43 accounts to earn $5k a month. The founder can personally serve only about 10.
3. **About 3.5 founder hours per won order, counting lost quotes (E).** That is roughly **$35–45 of gross profit per hour**, which is a wage, not a business.
4. **Plants pay in 41–69 days (A).** That is the receivables range of Grainger, MSC, Fastenal, Applied and DXP. Flex-N-Gate in Urbana defaults to net 45 after receipt (C). Dealers sell on card or prepay unless he has approved credit. Card float is limited for him: federal rules (Reg Z 12 CFR 1026.51, A) bar issuers from opening a consumer card for anyone under 21 without independent income or a cosigner. So he must fund parts, about $4–6k by around 10 accounts.
5. **The reachable market is small (A, Census County Business Patterns 2023).**
   - 588 manufacturing establishments and about 32.8k employees across Champaign, Vermilion, Macon, McLean, Piatt, Douglas, Coles and Sangamon counties. About 195 of them have 20+ employees.
   - Another 582 establishments sit in a 60–120-minute ring (Peoria, Tazewell, Kankakee and others).
   - Big corporates (ADM, Caterpillar) are reachable only through their own procurement systems. At ADM, only an internal ADM user can start a new-supplier request, which then needs a W-9 and bank-payment (ACH) forms (C).

### Other primary findings
- **PLCCenter is no longer independent.** plccenter.com now permanently redirects to radwell.com, so the channel has consolidated.
- **Some competitor pages were unreadable.** Radwell, DO Supply, PDF Supply, Galco, Zoro, eBay and euautomation.com all returned 403, so their prices are unknown (U). The old eu-automation.com domain now redirects to an unrelated German site.
- **Counterfeits are real for obsolete parts.** In a 2012 GAO report, all 12 obsolete or rare parts that went to lab testing were "suspect counterfeit," sourced from 396 online vendor responses (A, though it covers military electronics).
- **Vendor setup:**
  - Flex-N-Gate's terms require insurance naming the buyer as additional insured, covering general, product, recall, auto and workers' comp. They also allow the buyer to withhold payment and offset amounts owed.
  - General liability insurance has a median cost of about $45 a month (Insureon, C).
  - No licence or age bar applies, and he can sign contracts at 19. A one-person vendor is still a hard sell to plants, and the large plants route MRO through incumbent distributors.
- **A 19-year-old on approved-vendor lists:** realistic at small and mid-size plants (W-9, ACH form, insurance certificate). Hard at the large corporates.

### Middleman vs equipment-financing brokerage
**Worse, on every axis that matters for him.** The finance-side figures are my estimates (E): I was not allowed to read the other deep dives, so I did not re-verify them.
- **Per deal:** about $120–150 of gross profit per parts order, versus finance commissions usually in the thousands per funded deal.
- **Per hour:** a fraction of what finance referrals likely earn.
- **Working capital:** the parts broker carries 45–60 days of receivables; a finance broker is paid by the lender when the deal funds.
- **Liability:** the parts broker carries warranty, dead-on-arrival and counterfeit exposure.
- **Defensibility:** the supply is public, so a plant can go straight to the dealer he quoted.

The parts model's only advantages are faster first revenue and credibility on the plant floor. It is best used as a door-opener: the same plants buy equipment, so a parts desk could feed finance referrals.

### Fatal risks
1. **Disintermediation.** Every source he uses (Artisan, IAC and others) sells directly and is visible on Google; Artisan is about 10 minutes from campus.
2. **Margin and time.** About 18% gross margin and about $40 per hour can never pay for staff, so it cannot scale beyond the founder.
3. **Working capital** for a cardless 19-year-old against 45–60-day payment terms.
4. **One counterfeit or dead-on-arrival part** on a line-down order ends the account and his reputation.
5. **Premed time competition.** The base case assumes 0.20–0.25 FTE of selling forever, which caps it near 17 accounts.

### $1,000 test, in brief
- **Spend:** $200 mileage, $40 line cards, $45 phone, $150 insurance only if a plant requires it, $565 working capital for the first orders.
- **Day 1 (free desk test):** price 30 real obsolete part numbers across 4–6 dealers to measure the actual spread.
- **Then:** 60 plant contacts over 90 days.
- **Continue if:** at least 15 RFQs from 8+ plants, 4+ won POs, realized gross margin ≥20%, 3+ plants send a second RFQ, ≤3.5 hours per won order, no bad debt.
- **Kill if:** fewer than 8 RFQs, fewer than 2 POs, gross margin under 12%, more than 5 hours per order, or any unresolved counterfeit or DOA incident.
- **Pivot if:** RFQs come in but the win rate or margin is low. Options: a stocking test on repeat SKUs, a referral deal with a dealer, or equipment-finance referrals to the same plants.

### What would make me wrong
- Plants pay a premium above 30% for a local 24-hour sourcing desk and do not go to the dealer directly.
- Dealer discounts for resellers of 15–25% exist. Artisan advertises reseller sales but publishes no discount (U).
- The typical order is above $2,000 (drives and HMIs) rather than about $800, which doubles gross profit per hour.
- Radwell's prices, which I could not see, sit far above the smaller dealers', creating a visible arbitrage.
- Win rates above 40%, with accounts sending RFQs weekly.
- The founder goes full-time much sooner than a premed path implies.
- The RFQ log shows repeat SKUs that justify stocking. That route (buy surplus lots cheaply, sell at 40–60% gross margin) is the only real ceiling-raiser, but it is a different, capital- and skill-heavy business that competes with an established surplus dealer in Champaign.

**Ceiling:** a solo broker part-time earns about $10–25k a year in SDE. Full-time with staff at optimistic economics, about $100–300k. Only a stocking surplus or repair house could reach $0.5–2M EBITDA, and that needs inventory capital plus testing and repair skills he doesn't have.

**Evidence gaps (U):** I could not see Radwell or EU Automation prices, dealer reseller discounts, or any sale prices for a broker like this. The Census API now requires a key, so I used the CBP flat file. I did not re-verify the Illinois LLC fee or the resale and manufacturing-exemption forms (the pages returned 404).
