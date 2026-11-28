# Workstream 5: alternative monetisation models
Checked 2026-11-28. Data: `alt_models.jsonl` has 27 rows: 21 models evaluated plus 6 brief rejections. Verdicts: 1 strong, 8 possible, 11 weak, 7 reject.

**Method.**
- About 23 WebSearch calls. Most are Upwork, Fiverr and vendor snippets, so they are *indexed* and may be stale.
- Direct fetches of pricing pages: Instrumentl, GrantStation, PrivSource, Deal Memo, Vetted Biz, AJE, Visible, LivePlan and Jungle Scout. Five Searchfunder posts were also read in full.
- Live Freelancer.com API scans by category and by exact phrase.
- Reddit through the Arctic Shift archive.
- Checks that the free data sources work: IRS 990 XML, ProPublica, Grants.gov and SAM.gov.

Nothing was contacted, applied to or signed up for.

**Caveats.**
- The probabilities and win rates below are my own **assumptions**, not observations.
- Upwork pages could only be seen as search snippets. Confirm the listings are live with the Upwork connector before acting on them.

## Ranked shortlist

| # | Model | Verdict | Evidence strength (best class seen) | Typical ticket | Owner min/sale | First $ | Repeat |
|---|---|---|---|---|---|---|---|
| 1 | **Grant prospect research** (nonprofits; white-label for freelance grant writers) | strong | **Medium-high**: open-paid-assignment (Upwork, indexed), established-purchasing-behavior (8+ catalog listings), existing-budget (Instrumentl $299–999/mo) | $150–600 | 60–90 | 2–5 wks | Monthly funder/deadline tracker |
| 2 | **SBA / bank business plans + projections** | possible | **High demand, extreme supply**: open-paid-assignment (Freelancer, verified-live), established-purchasing-behavior (dozens of gigs) | $150–$3,950 (most $300–1,500) | 150–240 | 2–6 wks | Low |
| 3 | **Sell-side documents for brokers**: business-broker CIM/teaser + CRE offering memoranda | possible | **Medium**: established-purchasing-behavior (Deal Memo, PrivSource $199/list, OM agencies $1,750–2,000). Only a stale $100 OM job is visible | $200–2,000 | 90–180 | 3–8 wks | Per listing (high) |
| 4 | **Nonprofit exec-comp comparability reports** (Form 990 peers) | possible | **Medium-weak**: established-purchasing-behavior (paid surveys, consultants); price anchors $99–1,500 | $250–750 (assumed) | 45–75 | 4–10 wks | Annual; CPA white-label |
| 5 | **Niche RFP digest + per-solicitation summary/compliance matrix** | possible | **Medium**: established-purchasing-behavior (bid-alert SaaS at $36–299/mo with public tiers) | $29–99/mo; $99–249 per RFP summary (assumed) | 20 per issue | 4–10 wks | High (subscription) |
| 6 | Commercial lease abstraction + rent-roll | possible | explicit-contractor-hiring (Upwork, $8–20/h, experience-gated); vendors $75–450/lease | $75–400/lease | ~120 per package | 4–8 wks | Medium |
| 7 | FDD financial digest (franchise buyers) | possible | established-purchasing-behavior (Vetted Biz $64–80/mo; attorneys $1,500–3,000) | $149–299 (assumed) | 60–90 | 4–10 wks | Low |
| — | Expert-network calls | possible (conditional) | established-purchasing-behavior | $250+/h (anecdotal) | 60–90 | 2–8 wks | Irregular. **Not Claude leverage** |

**Weak:**
- ETA deal sourcing: undercut by a $39 10-hour VA trial and AI lists at $149–299/mo.
- ETA deal-screening memo: no price evidence found.
- Investor updates: buyers want tools, not services.
- E-commerce research: about $50 gigs.
- Academic formatting: brand-dominated, and coursework creeps in.
- Translation QA: needs a fluent owner.
- Bookkeeper data cleanup: crowded, data-security burden.
- Patent search: credential and liability gate.
- Deposition summaries: AI tools at $25 per summary.
- WCAG audits: saturated.
- Etsy templates: slow and low-priced.

**Rejected:**
- Medical chronologies: protected health information, and AI already sells at $0.06–0.29/page.
- Trading signals and bots.
- Betting tools.
- MLM or "earn online" schemes.
- Fake reviews.
- Scraped personal-contact lead lists.
- Academic ghost-writing.

## Evidence behind the top 5

**1. Grant prospect research**
- *Paid assignments (indexed):*
  - Upwork "Experienced Grant Researcher Needed…" paid **$500 fixed** (range $300–600) for 100–300 opportunities, research only, posted 2026-06-30.
  - Upwork "Grant Writer & Research Specialist Needed" (woman/veteran-owned business, about Nov 2026) is fixed-price and tagged Grant Research & Prospect List.
- *Catalog prices (indexed):* $80/$150/$300 tiers, a $150 five-day package, and $250–600 tiers. Fiverr runs $50–400.
- *Existing budget (fetched):* Instrumentl costs **$299–$999/mo**, and GrantStation costs $199/yr. Grant teams already pay thousands a year for prospecting.
- *Why Claude wins:* the 2026 IRS e-file index lists **91,620 Form 990-PF** returns. They contain grants paid and are free as XML. The ProPublica API and the keyless Grants.gov `search2` API both worked from this container (248 hits for "food bank").
  - The core of prospect research is "who funded organisations like us, how much, and where". Claude can derive that from the filings with citations, rather than handing over keyword lists.
- *Gaps:*
  - Demand volume is moderate, and the Upwork posts seen are dated and may be filled.
  - Freelancer.com has essentially none (0 phrase hits).
  - Small-business "grant" buyers often expect money that doesn't exist. Screen them out.

**2. SBA plans**
- Live Freelancer briefs: Kruger Lodge GBP 250–750 (37 bids) and Retail Pro Forma $250–750 (49 bids). The Business Plans category has 22 active, median 15 bids.
- Upwork tiers run $1,600/$1,950/$3,950. Fiverr runs $50–2,000 across more than 15 SBA-specific gigs.
- AI fit is excellent, but supply is extreme. Assumption interviews and lender revisions push owner time to about 3 h per sale.

**3. Broker CIM/OM**
- Deal Memo sells white-label 40–50 page CIMs in 72 h to brokers, with a brokerage-owner testimonial.
- PrivSource sells AI buyer lists at $199/list or $299/mo.
- An OM agency charges $1,750–2,000 per OM. An Upwork CRE brokerage is hiring someone to build *Claude skills* for its offering memoranda and broker opinions of value. That is demand, but it also shows brokers will in-source.
- No open broker CIM jobs were found. The channel would be cold outreach.

**4. Nonprofit comp comparability**
- The IRS rebuttable-presumption process requires comparability data, and Form 990 asks about it. That gives a recurring, compliance-driven need. (Verify the specifics against Treas. Reg. 53.4958-6.)
- Survey reports sell at $99, older surveys at $1,000–1,500, and consultants also sell studies.
- Same buyers and same free 990 data as #1, so it can be sold as an add-on.

**5. RFP digest**
- Vendors with public tiers: BidNet $36–45/mo, Bid Banana $49.99, Periscope $109–274, Gov Contract Finder $99/$299, BidSparq $199–249, GovCon Giants $149.
- People pay for curation of data that is free on SAM.gov. The SAM.gov API needs a free key; it returned 404 without one.
- Recurring, but each subscriber is worth little.

## My honest pick: grant prospect research, sold first on Upwork

**Why this one clears "revenue − fees − $200 − $15 × hours > 0" in 30–60 days.**
- It is the only model where all of these hold at once:
  - (a) Buyers post paid, research-only assignments at $150–600 on a platform the project already targets.
  - (b) The work is bounded, citation-checkable and low-liability, so owner QA is about 75 minutes, not hours.
  - (c) Free government data gives Claude a visible quality edge over the cheap competitors: real 990-PF giving histories instead of keyword lists.
  - (d) A monthly tracker upsell exists.
- It also reuses the "research report" capability, so it is a *sharper* version of the original catalogue idea rather than a pivot.

**60-day P&L, all assumptions.** Price $250 per report, Upwork fee 15% (conservative), Connects about $30, $15/h owner time. Fixed hours: 3 h setup (template, a sample report on a public nonprofit) and 2.5 h for about 15 proposals at 10 minutes each.

| Paid reports in 60 days | Revenue | Fees + Connects | Owner hours | Hours × $15 | Net after $200 |
|---|---:|---:|---:|---:|---:|
| 1 | $250 | $67.50 | 6.75 | $101 | **−$119** |
| 2 | $500 | $105 | 8.0 | $120 | **+$75** |
| 3 | $750 | $142.50 | 9.25 | $139 | **+$269** |
| 3 + 1 tracker at $99/mo for 1 month | $849 | $157 | 9.75 | $146 | **+$346** |

- **Break-even is about 2 paid reports**, or 1 report plus 1 tracker client.
- My unvalidated estimate of reaching 2 or more paid reports within 60 days is about 35–50%. That compares with about 25–35% for SBA plans and about 15–25% for broker CIMs; the CIMs pay more per sale but have no visible open demand.
- Even the pick does not reach the preferred $600–1,000/month inside 60 days unless tracker or white-label repeat business starts.

**What would change my mind.**
- Check through the Upwork connector before committing: fewer than about 3 relevant grant-research posts per week, or more than 50 proposals per post.
- If that happens, make SBA plans the lead Upwork offer (more volume, more owner time).
- Keep sell-side documents (CIM/OM) as the higher-ticket second wave once a sample exists.

**Do this before selling** (research and prep only, nothing sent):
1. Build one sample report for a real, public nonprofit from its own 990 data. Disclose that it is unsolicited.
2. Write three Upwork catalog tiers: $150 for 25 funders, $250 for 50 funders plus 990 giving history, $400 for 75 funders plus an LOI-ready summary.
3. Disclose that the work is AI-assisted and human-reviewed. Never promise awards.
