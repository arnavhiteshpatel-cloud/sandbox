# C03 deep-dive analyst summary

> Compiled by the coordinator from the team agent's final hand-back(s). Team agents could not write
> .md files in this environment, so this condensed report is the team's narrative; the full structured record is
> in opportunities.jsonl and sources.jsonl in this folder. Source ids refer to this folder's sources.jsonl.

## C03 benchmark: "real e-commerce". Verdict: weakened compared with the team's view

I picked the HVAC-filter and turn-consumables delivery programme for property managers (T11-003) as the best of the three for this founder and modelled it. On one driver model with checked inputs, base year-3 owner earnings (SDE, profit before paying the founder) are:

| Model | Team's year-3 base | My year-3 base | Notes |
|---|---|---|---|
| T11-003 filter delivery | $55k | ~$21k | Peaks ~$37k in year 5 |
| T12-001 pH/EC calibration solutions | $45k | ~$14k | |
| T11-002 mini-Pattern reseller | $60k | ~$9k | Needs about $40k of cash he cannot finance |

All files are in /home/user/sandbox/atlas-60m/research/deep_dives/C03/:
- **deep_dive.json**: all schema keys, plus the extra `head_to_head` key.
- **model_spec.json**: every required parameter with pessimistic/base/optimistic values; it builds a workbook with tools/build_model.py without errors.
- **sources.jsonl**: 39 sources.
- **prospects.csv**: 15 rows (11 Champaign-Urbana property managers or housing bodies, plus 4 suppliers).

**Were the blind scorers fair?** Mostly yes.
- **T11-003 at rank 32:** fair. $20–30k is about right, and about $15–18k of my $21k is effectively the founder's own wage.
- **T12-001 at rank 34:** fair to slightly generous on income. The chemistry fit is real, but the market is tiny and the hydroponics retail channel is shrinking.
- **T11-002 at rank 60:** fair, arguably generous. It is the worst fit: no capital, no network, thin margins, and brands can walk away.

## Why the filter programme wins, and why it is still modest
- **How it sells:**
  - Local cold calls and office visits; the buyer is the maintenance supervisor.
  - A standing order invoiced net-30.
  - About $250 a month per account, about $105 a month contribution, about 2% monthly churn (E).
- **It needs no marketplace fees, no ad spend and no inventory financing.**
- **The ceiling is set by local demand.**
  - Champaign County has only 37 residential and 9 non-residential property-manager businesses (Census County Business Patterns 2023, A).
  - At about 1 new account a month while he is a student, the base case levels off around 45–50 accounts.
- **Delivery-only pricing has to be lower than the team assumed.**
  - Filterbuy sells MERV 8 filters at $5.09 each in a 12-pack with free shipping (C).
  - Its business arm claims prices "up to 40%" below distributors (C).
  - So the team's $7.50 per filter is not credible; I used $6.00–6.50 (E).
  - Our wholesale filter cost is unknown publicly; I assumed $2.80–3.50 (E/U).
- **Model results (base):** year 1 SDE about −$0.4k, year 3 $21k on $66k revenue, year 5 $37k.
  - Pessimistic loses money; the 90-day kill rule is designed to stop it.
  - Optimistic reaches $103k in year 3 and $219k in year 5, but only with a full-time founder, one sales rep and several cities.

## The 5–10 numbers that matter, re-checked
1. **Amazon referral fee:**
   - Business, Industrial & Scientific is 12%; Lawn & Garden, Pet, Home & Kitchen and Everything Else are 15%; Professional plan $39.99 a month (A, sell.amazon.com).
   - The T12 team had quoted the Beauty/Health rate (8%/15%). **Changed.**
2. **FBA fees, 2026 (C, AMZ Prep transcription of the rate card; Amazon's own page needs a login):**
   - A pack of three 4 oz bottles is "large standard": $4.60 (12–16 oz) or $5.04 (1–1.25 lb), plus the 3.5% surcharge since 2026-04-17.
   - Storage is $0.78 per cubic foot (Jan–Sep) and $2.40 (Oct–Dec).
   - The low-inventory fee is $0.32–2.09 per unit; the team had $0.32–1.11. **Changed.**
   - Returns processing is $3.39–4.66.
   - Amazon's own page confirms fees rose about $0.08 per unit from 2026-01-15 (A).
3. **Walmart (A):** referral 12% for Industrial & Scientific, 15% for home/garden and pet. Fulfilment $3.45 (up to 1 lb), +$1 if the price is under $10; storage $0.75, $2.25 at peak. **Confirmed.**
4. **Ad costs:**
   - Fees plus ads equal 96.6% of Amazon's own retail sales in Q3 2026 (B, Marketplace Pulse).
   - 49% of sellers name fees and 46% name ads as their main margin worry (B).
   - No measured 2026 ad-cost benchmark (ACoS) could be fetched; several pages returned 404. Jungle Scout plans on a 25% ACoS target and 10% conversion (D). I used 15% of sales (E).
5. **Competing calibration-solution prices (C):**

   | Brand | Product | Price |
   |---|---|---|
   | Atlas Scientific | pH 4/7/10 bottle | $12.99 each |
   | Atlas Scientific | 4/7/10 set | $23.99 |
   | Atlas Scientific | 3 pouches | $9.99 |
   | Bluelab | pH 4/7 or 2.77 EC, 250 mL | $14 |
   | Bluelab | same, 500 mL | $23 |
   | Hanna | pH 4 buffer | $18.99–124.99 across sizes |
   | Hanna | GroLine pH 7.01, 25 sachets | $49.99 |
   | Hanna | EC 12880, 500 mL | $21.99 |

   Apera, General Hydroponics and Amazon/Walmart listings could not be fetched (U).
6. **Calibration-solution costs (C/E):**
   - A 4 oz bottle with cap costs $0.58, falling to $0.38 at volume.
   - Lab-grade potassium chloride works out to about $0.30 per litre of EC standard.
   - A 3-pack costs about $3.69 before labour and leaves about $5.45 (27%) on Amazon at $19.99.
   - A wholesale case to shops makes about 53%, but only about $40 a month per shop.
7. **Hydroponics channel (A):** GrowGeneration's 2025 sales fell 14.4% to $161.7M with a $24.0M loss, and it closed 27 stores in 2024–25. This is new evidence against T12-001's wholesale channel.
8. **Pattern 10-K (A):** 93% of revenue comes from Amazon and inventory turns 5.0x. New point: "a substantial portion" of its brand agreements can be terminated "for convenience upon 60 days' notice". That is a structural risk for T11-002.
9. **Inventory financing (C):**
   - 8fig needs more than $100k in trailing-12-month sales, at least $8k in each of 6 months, and more than $12k average over the last 3 months.
   - Kickfurther needs $400k a year (or $200–400k with major-retailer orders).
   - Neither is available to this founder.
10. **Thrasio (C):**
    - Raised a $1B Series D in October 2021.
    - Went through Chapter 11 and emerged in June 2024 with "$90 million in fresh capital".
    - Its site now says it "is no longer operating".
    - The court site returned 403, so docket figures are unverified.

## Regulation
- **Filter programme:**
  - Illinois business registration (REG-1) and sales-tax collection, since property managers are end users (A).
  - Marketplaces collect Illinois tax on marketplace sales (A).
  - General liability insurance with a certificate for vendor onboarding (E: about $500–1,200 a year).
  - Business auto cover; insurance for an under-25 driver is unknown and costly.
  - Entering occupied units for filter swaps is only possible through the property manager's notice to tenants.
- **T12-001 only:**
  - OSHA hazard labels and safety data sheets are required only for formulations classed as hazardous (A). Avoid borate for pH 10.
  - Dilute buffers are generally not DOT hazardous materials (E).
  - California Prop 65: the warning duty is split between maker and retailer (A). The exemption for businesses under 10 employees could not be fetched (E, verify).
  - Amazon's dangerous-goods paperwork rules sit behind a login (U).
- **FDA:** not applicable to any of the three.

## head_to_head: filter programme vs a generic recurring B2B service
I ran both through the same model with the same founder time. The service assumes $2k a month retainers, 90% annual retention, 25% variable cost, and one $5k-a-month staff hire per 8 clients.

| | Filter programme (base) | B2B service (base) |
|---|---|---|
| **Year-3 SDE** | $21k | $119k |
| **Year-5 SDE** | $37k | $232k |
| **Contribution per closed sale** | ~$105/month | ~$1,500/month (~14x) |
| **Annual retention** | ~78%, commodity | 85–95% (premise) |
| **Does extra capital help?** | Little: demand-capped, a rep doesn't pay back in 24 months | Yes once retention is proven: each hire supports ~$12k/month contribution |
| **Year-5 exit value** | ~$58k (EBITDA after a $45k wage × 3); $75–150k on an SDE basis | ~$0.86M (EBITDA after wage × 4, E) |

- **Caveat:** the service's pessimistic case loses money (year-3 SDE −$32k). Whether a 19-year-old with no network can close $1–3k monthly retainers is unproven.
- **Conclusion:** the service wins on income, durability, use of capital and exit value. The filter programme wins only on how easy the first sale is and on recession volume.

## $1,000 validation (filter programme)
- **Planned spend: about $610, with $390 held back unspent.**
  - $160 liability insurance, bought only when a property manager asks for a certificate.
  - $250 of filters, bought only against signed pilot orders.
  - $40 printing, $100 mileage, $60 hand truck and labels.
- **Day 1:** build a 60-target list and make 10 calls.
- **Week 1:** 40 calls or office visits and 6–8 free filter audits.
- **Month 1:** 3 signed pilot orders with price and quantity, one delivery timed, one invoice paid.
- **Continue (day 90):** 6 or more paying accounts, at least $1,500 a quarter of standing orders, at least 80% of pilots reordering, at least $2.50 contribution per filter.
- **Pivot:** 3–5 accounts, or price forced below $5.50 a filter. Move to change-out labour or turn kits and retest for 60 days.
- **Kill:** fewer than 3 paying accounts after 80+ decision-maker contacts, under 50% reordering, delivered cost above $5 a filter, or losses above $700.

**Capital ladder:**
- $10k of pallet inventory accelerates profit, adding about $4k a year, but only once there are about 15 accounts.
- $50k for a van and driver subsidises until Champaign is saturated.
- $100k for a sales rep subsidises.
- $500k and up only makes sense as an acquisition of a facility-supply distributor, which is not useful yet.

## Biggest risks and what could make this wrong
- **Main risk:** property managers treat filters as a commodity and leave over about $0.50 a filter, with Filterbuy, Second Nature (2,500+ property-management clients) and Amazon Business one click away. The founder also caps out at about 40 accounts during term.
- **This would be wrong if:**
  - Property managers pay $7 or more per filter, or $5 or more for change-out labour (an account worth more than $400 a month makes reps pay back).
  - Pallet filter cost turns out below $2.50.
  - Churn is under 10% a year.
  - For T12-001: a new listing sells 500+ units a month at under 15% ad cost (Amazon data unknown).
  - For T11-002: a brand gives 55–60% off retail with consignment terms.

## Could not verify
- Amazon's own rate card, dangerous-goods page and search listings (login or 503).
- Hanna's per-size prices; Apera and General Hydroponics pages.
- The Census API (it now needs a key), so I used the County Business Patterns 2023 download files instead.
- BizBuySell exit multiples (403).
- Thrasio court filings (403).
- Prop 65 statute text (403).
- City of Champaign rental-registration counts (403).
- Distributor filter prices (quote-only).
- Some Champaign websites would not resolve (unit4schools.org, campuspm.com, hunsingerapartments.com) and were skipped.

I used only public pages. I contacted no one and did not sign up, buy or submit any form.
