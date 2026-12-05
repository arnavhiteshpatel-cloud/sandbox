# T19_government_contracting: team report

> Compiled by the coordinator from the team agent's final hand-back(s). Team agents could not write
> .md files in this environment, so this condensed report is the team's narrative; the full structured record is
> in opportunities.jsonl and sources.jsonl in this folder. Source ids refer to this folder's sources.jsonl.

## T19 Government contracting: 17 opportunity records, 45 sources; REPORT.md not written

The harness blocked REPORT.md, so this message is the condensed report. The two files are complete:
- /home/user/sandbox/atlas-60m/research/teams/T19_government_contracting/opportunities.jsonl (17 records: 3 ADVANCE, 7 PARK, 7 REJECT, one of them flagged DISQUALIFY)
- /home/user/sandbox/atlas-60m/research/teams/T19_government_contracting/sources.jsonl (45 sources, mostly grade A)

**Method.** The shared search budget ran out after about 10 searches, so I did not get to the 40+ planned. I read primary systems directly instead: SAM.gov's public search and detail endpoints, the USAspending API, the Federal Register API, the DOJ press-release API, SEC company-facts data, Illinois BidBuy, the Illinois Higher Ed Procurement Bulletin, UIUC Purchasing and Champaign's OpenGov portal. I created no accounts and did not use Upwork or any personal connector. I did not view DLA DIBBS listings because that requires accepting a DoD consent banner.

**How the market works (with source ids)**
- **Thresholds:** micro-purchase $15k and simplified acquisition (SAT) $350k since 2025-10-01 (S001, S022). The FY26 defence act did not raise them (S004).
- **2025 FAR overhaul:** formal proposed rules came out 2026-06 and 2026-09 (S007, S024).
  - Commercial buying and micro-purchases move into FAR Part 12.
  - Micro-purchases can be awarded without competing quotes if the price is reasonable.
  - Buys above $15k must be set aside for small business.
  - The rule itself admits small-business participation has fallen for 20 years.
- **Consolidation into GSA:** an executive order moves about $490B a year of common goods and services buying to GSA (S009, S044). That likely shrinks open-market civilian RFQs.
- **DLA is the deep pool.** FY26: about 2.97M contract actions under $15k and 273k between $15k and $350k. Total $58.7B, of which $24.2B went to small business (S017). Small parts contracts are capped at $350k; Echelon Supply, a small distributor, took about $22.5M (S015, S017).
- **Set-aside programmes are unstable.** About 25% of 8(a) firms were suspended in early 2026 and the race presumption was removed (S010–S012). Fraud enforcement is real: $21.3M SDVOSB settlement, criminal SDVOSB convictions on 2026-11-17, $3.9M WOSB settlement (S028, S042, S027).
- **VA work is mostly closed to him.** VA Illiana in Danville sets work aside for service-disabled-veteran firms (S014); he is not a veteran.
- **CMMC (DoD cybersecurity rule):** effective 2025-11-10, three-year phase-in, exempts commercial off-the-shelf items (S023).
- **Payment:** federal Prompt Payment Act 30 days, with a 15-day goal for small business (S021).
- **UIUC:** one quote is enough under $10k, three quotes from $10k, formal bid at $100k or more (S020).

**Margin benchmarks.** MSC Industrial gross 40.9% / operating 8.0%; ABM 12.3% / 3.6%; Booz Allen operating 9.2% (S030–S032). A small reseller's margin is my estimate of 10–25% gross (E).

## Top 3 candidates

**1. T19-001 DLA bid-and-source parts distributor (ADVANCE)**
- No sales calls; awards are automated and price-driven.
- Assumed economics (E): average award $2,500, 18% gross, about $375 contribution per award, 8% win rate.
- Volume needed: about 14 awards a month for $5k/month owner profit; about $240k/month revenue with 2 analysts and about $300k working capital for $25k/month.
- Realistic ceiling about $0.5–2M EBITDA.

**2. T19-002 Local federal RFQ reseller (ADVANCE)**
- Buyers within driving distance: ERDC-CERL in Champaign (open solicitation W9132T27SC001), Illinois Army National Guard BPA W91SMC27Q9000 due 12-21, NOAA Lincoln janitorial 1305M327Q0052 (S014, S037).
- Assumed (E): about $12k award, about $2,000 contribution; lumpy. Run it alongside #1.

**3. T19-003 Lab-equipment sourcing for UIUC and DOE labs (ADVANCE)**
- Uses UIUC's under-$10k single-quote tier and public Argonne/Ames lab RFQs (S020, S038).
- Assumed (E): about $1,500 order at 25% margin; about 15 orders a month for $5k/month. Low ceiling.
- Watch the university conflict-of-interest rules if he works at UIUC.

**$1,000 test for #1 and #2**
- Budget: LLC about $150 (E), SAM registration free (about 10 business days), $600 float reserve.
- **Day 1:** LLC, EIN, bank account, start SAM registration.
- **Week 1–2:** get the CAGE code and DIBBS/PIEE access; build price history from 300 public award notices; pick 2–3 categories.
- **Month 1:** 100 DLA quotes on items costing $600 or less, plus 5 local RFQ responses.
- **Day 90:** 300 DLA quotes and 15 local responses.
- **Continue** at 6+ awards, 15%+ realised gross margin, zero rejections and payment within 30 days.
- **Pivot** if margin is under 12%: change categories.
- **Kill** at fewer than 3 awards from 300 quotes.

**Biggest surprise:** a small, price-driven DLA market that doesn't need a network, plus a federal R&D lab (ERDC-CERL) in Champaign itself.

**Biggest uncertainty:** real DIBBS win rates and margins. No public data exists, and all reseller economics above are my estimates.

## Failure and survivorship
- Small resellers hit with False Claims Act cases: $300k for selling Chinese goods as Trade Agreements Act compliant (S025); $525k for counterfeit parts (S029).
- Record $6.8B FCA recoveries and 1,297 whistleblower suits in FY25 (S026).
- Illinois janitorial is dominated by AbilityOne-type nonprofits (names suggest it; my inference), and medical supply by Medline and Cardinal (S039).
- Visible winners are survivors; I found no data on how many registered bidders never win.

## Could not verify
- Whether SBIR/STTR is authorised after September 2025.
- GSA schedule rules: the 2-year experience requirement and Startup Springboard alternative (from prior knowledge, E).
- The Illinois State Prompt Payment Act (site unreachable; about 90-day interest trigger from prior knowledge, E).
- Bid portals for Urbana, Champaign County, Unit 4 and USD116.
- Whether any Champaign census tract is a HUBZone.
- UIUC P-card limits.
- DIBBS internals.
- Status of the Illinois APEX Accelerator (free government-contracting counselling).
- SBIR rule that the principal investigator must be primarily employed by the company (likely rules out an undergraduate; E).
