# Red team review: provisional monetisation strategy

*Reviewed Sat Nov 28, 2026. This is research only: nothing was contacted, applied to, signed up for, or posted.*

## Verdict

**Modify the primary, and promote the fallback to a parallel track from day 1.**

There is no fatal objection. People do buy grant prospect research:
- Marketplace listings sell it at $50–600 (`established-purchasing-behavior`).
- Upwork buyers post research-only jobs at $350–500 (`open-paid-assignment`, indexed).
- The 990 data pipeline works. I tested it end to end on live IRS files.

But the draft overstates three things:
1. **Why us.** Free and AI tools now do almost exactly the core deliverable for the target buyer. Candid launched an AI assistant in Aug 2026 that surfaces "funders that have supported your peers but not yet you". Candid also gives sub-$1M nonprofits a free year of Premium. Grantmakers.io and Grantable are free.
2. **Usefulness of the list.** About 80% of grant-paying private foundations tick "only contributes to preselected organizations". A "25–50 best-fit private foundations" list would mostly name funders the client cannot apply to.
3. **Volume and speed.** Only about 1–3 research-only grant posts a month are visible on Upwork. Catalog review "may take a few weeks". A 14-day test that relies on grants alone would probably end with too little data to make a decision.

**Fix:**
- Narrow the grant offer to a **Peer Funder Map**. It flags which funders are open to applications and adds community foundations and public-charity funders from 990 Schedule I, which can be matched to peers exactly by EIN.
- Drop the wholesale and tracker offers from the test.
- Run **business research packs in parallel on Upwork proposals** from day 1. That track has roughly 9× the posted job volume.
- On day 14, let measured results decide which track becomes the primary.
- Broker CIM drafting stays rejected for now.

---

## 1. What I checked

**Searches.** I used 12 WebSearch calls (budget ≤15). Marketplace figures from Upwork and Fiverr are **indexed** (search snippets only; both sites return 403 here).

**Direct fetches:**
- Pricing pages: Candid, Instrumentl, GrantStation, Grantmakers.io (home page and dataset page), and Candid's fundraising-assistant page and blog.
- PeoplePerHour search pages (live).
- Help-center articles from Upwork and PPH, read through the Zendesk API.
- The UMN open textbook chapter that quotes the Grant Professionals Association (GPA) code.
- The ProPublica API docs and an organization endpoint.
- The IRS Form 990 downloads page.
- About 2,600 posts through the Arctic Shift archive (r/nonprofit Jun–Oct 2025, r/grantwriting Jan–Nov 2026), plus the comments on 4 threads.

**Live data test.** I ran these scripts in the session scratchpad, which may be cleared:
- Downloaded the IRS 2026 e-file index (updated 2026-11-18).
- Pulled about 400 individual 990-PF and 990 XML returns out of the IRS batch zips using HTTP byte-range requests, without downloading the 70–513 MB archives.
- Measured the grant tables, the application-status flags and the recipient identifiers.

**Prior files I relied on:** `pricing_validation_notes.md`, `alt_models_notes.md` and `alt_models.jsonl`, `immediate_opps_notes.md`, `channels.jsonl`, `../raw/platforms_notes.md`, `../raw/integrations_notes.md`, and the newly arrived `prospects_advisory.jsonl` (grant-consulting segment).

---

## 2. Objections

Severity scale: **fatal** means the plan cannot work as designed. **Major** means it will probably miss the goal or the test cannot read the result unless this is fixed. **Minor** means it is a real cost or risk but easily managed.

| # | Objection | Severity | Evidence | Fix |
|---|---|---|---|---|
| 1 | **Free and AI substitutes now sell (or give away) the draft's core value, "who funded organisations like us", to the target buyer.** "Cheaper than Instrumentl for one-off needs" is undercut by free options. | **Major** | **Candid fundraising assistant** (blog dated Aug 31, 2026, fetched): returns "a tiered list of foundations, starting with funders that already support similar groups nearby" and can "surface funders that have supported your peers but not yet you". It is "available broadly to Candid search users"; the plan or price is not stated.<br><br>**Go for Gold** (candid.org pages, indexed): 501(c)(3)s under $1M revenue that earn a free Gold Seal by Dec 31, 2026 get a free year of Candid Premium (2 seats). There were 3,618 activations in 2025.<br><br>**Candid plans** (fetched): Free tier; Premium $219/mo, or $1,199/yr billed annually.<br><br>**Grantmakers.io** (fetched): "Forever free… No login required". Its Grantee Search shows "which foundations have donated to similar grantees".<br><br>**Other tools:** Grantable has a free AI tier for funder matching (vendor claim, indexed). Instrumentl offers a 14-day trial with no credit card (fetched).<br><br>**What small nonprofits say on Reddit:**<br>- r/nonprofit 2025-06-09: "Instrumentl… WAY out of our budget". The top reply (24 points): "just use the free trial… collect all the grants u need before the trial ends". Other replies: library Foundation Directory access (13 points), grantmakers.io, and GrantStation at $99 via TechSoup.<br>- r/nonprofit 2025-08-27: "$500/month makes me weep". | Stop competing on data access. **Sell done-for-you verification and packaging** to orgs with no grants staff: every row linked to the IRS filing, open or closed status checked against the funder's site, and a board-ready PDF and XLSX. Say plainly in listings that free tools exist and that what you sell is saved time. Target the 5–15 hours of staff time a DIY search costs. Don't claim a proprietary data edge. |
| 2 | **Most private foundations in a "best-fit" list will not accept applications.** | **Major** | In my sample of 111 grant-paying 990-PF filers from two 2026 IRS batches, **89 (80%; roughly 72–87% at 95% confidence)** ticked `OnlyContriToPreselectedInd` ("does not accept unsolicited requests").<br><br>Of 35 grant-paying foundations with assets of $1M or more, only 8 did not tick it. Only about 21–26% had deadline or application-submission text in the filing.<br><br>The median grant row was **$2,000** (interquartile range $400–5,627, 858 rows). One third of purpose fields were generic ("GENERAL SUPPORT", "UNRESTRICTED"). | Build the report around **access status**, in this order:<br>(A) **Open now**: foundations that do not tick the flag or that publish application info, checked against their website.<br>(B) **Relationship targets**: invitation-only funders that gave to the client's peers, clearly labelled.<br>(C) **Community foundations and public-charity funders from 990 Schedule I.** These are often the most accessible for small local nonprofits (practitioner knowledge, not measured here). In my sample, **568 of 568 Schedule I rows carried a recipient EIN**, so peer matching is exact. 990-PF rows had **0 of 858** with an EIN, so they can only be matched by name. |
| 3 | **Volume of research-only grant buyers on Upwork is too thin to read within 14 days.** | **Major** | Upwork indexes about **167–175 grant-writing jobs**, mostly writing-led or credential-gated: a $4,000 role "PhD required", an NSF SBIR proposal writer, UK government funding at $50–125/h.<br><br>Research-only fixed-price posts seen: $500 (2026-06-30), $399 ("research & opportunity tracking"), and $350 (a government proposal writer that includes research). Prior workstreams also found "no priced post this period".<br><br>For comparison, Upwork indexes about **1,516 Market Research jobs** and **117 Competitive Analyst jobs**. Capture dates are unknown, so treat both counts as rough. | Run **two proposal tracks** with the same report engine. Bid on every qualifying grant post, and fill the rest of the proposal budget with business-research posts. Let the thresholds in §6 decide the primary on day 14. |
| 4 | **The white-label wholesale offer to grant writers ($150 per client report) has no supporting evidence.** | **Major** (as a planned revenue line) | I found no published white-label per-report rate.<br><br>Grant consultancies that outsource hire **hourly 1099 contractors** (`explicit-contractor-hiring`, `prospects_advisory.jsonl`):<br>- BrainWaves: about 32 h/month for $1,600/month, "Research and identify grant prospects using internal software", "Comfortable with AI".<br>- Think and Ink: $50–100/h.<br>- AM Crawford: $55–85/h.<br>- Wilkinson Firm: 5–10% contingency (barred by the GPA code), or $75–150/h.<br>- Offshore postings on OnlineJobs.ph at very low wages.<br><br>Consultants also already own the tools. Instrumentl sells a Consultant Plan with per-client profiles (help center, indexed). A solo consultant on Reddit (r/grantwriting, 2026-05) says clients come "Word of mouth 100%" and "You must use AI if you want to be competitive." | Remove wholesale from the 14-day test. If a consultant asks: offer a **prepaid productised bundle**, for example 3 Peer Funder Maps for $357 a month (Starter scope, their branding). Pitch it against $50/h contractor time. Limit outreach to the few firms with an explicit contractor posting, not cold lists. |
| 5 | **Recurring tracker at $79–149/mo is unsupported.** | **Major** for the $600–1,000/mo goal; **minor** for the test | No observed purchases of human-curated grant trackers.<br><br>Cheap or free substitutes:<br>- GrantStation $199/yr (fetched), or $99 via TechSoup (anecdotal).<br>- Grant Gopher $10/mo (anecdotal).<br>- Instrumentl's own deadline tracking.<br>- Community-foundation newsletters, which r/nonprofit commenters recommend.<br><br>`pricing_validation_notes.md` already rates done-for-you monitoring "not supported" at $249 and "untested" at $99–199. | Drop it from the test and from revenue projections. After a delivered report, offer a **one-off 6-month refresh at $79**. Revisit a subscription only after 3 buyers ask for one. |
| 6 | **Acquisition and cash timing are underestimated for a 14-day window.** | **Major** | **Upwork Project Catalog** (help center, updated 2026-10-28, fetched): Top Rated sellers are reviewed "within two business days… For others, the process may take a few weeks".<br><br>**Upwork fixed-price payments:** the client has up to 14 days to approve, then there is a 5-day hold.<br><br>**PeoplePerHour:**<br>- Moderation time is unverified.<br>- New sellers must make 2 sales or bill £100 within 3 months.<br>- Clearing takes about 14 working days.<br>- Its "grant research" search shows only **5 offers**, 4 of them writing-led and 1 for UK business grants (fetched today). PPH buyers lean UK, where US 990 data is irrelevant.<br><br>**Fiverr:** passive for new sellers, with 14-day clearance. | Judge the test on **leading indicators** (qualifying posts, replies, interviews, contracts booked), not cleared cash. Submit the Catalog listing on day 1 but don't count on it. **Drop PPH for the grant offer**; keep it only for the business pack if at all. Use the Upwork connector for twice-daily manual searches, without polling. |
| 7 | **Owner time per sale is underestimated** (draft: 60–90 min; QA described as spot-checking 10–15 citations). | **Major** | The citations are mechanically correct when built from the XML. The real error is **fit and access status**, which needs a check of each funder's website or guidelines: about 2–4 minutes per funder, so 50–200 minutes for 25–50 funders.<br><br>Small-nonprofit buyers also need explaining to ("why can't I apply to these?"). Prior notes flag that small-business "grant" buyers expect money that doesn't exist.<br><br>Acquisition: 10–20 proposals per early win at about 10 minutes each comes to about 1.7–3.3 h, which is my estimate (no official data). | Plan on **2–3 h of delivery plus about 1.7–3.3 h of acquisition per early win**.<br>- Let Claude pre-check status on every row; the owner checks a 30% sample plus every "open now" funder.<br>- Use a fixed intake form (the client's EIN, 3–5 peer EINs, geography, grant size).<br>- Allow one revision round, defined in scope.<br>- Decline for-profit and individual "grant" buyers. |
| 8 | **The deliverable is differentiated from cheap gigs but not from tools.** | **Minor** | Fiverr gigs (indexed) deliver "the funding organization's name, contact details, the grant's deadline, a brief overview…", at $50–100 and 3 days for one gig. Upwork catalog tiers run $150–600.<br><br>The giving-history evidence beats these keyword-list gigs, but Candid and Grantable already ground their results in 990 data. | Make the differentiation visible on the listing: a sample page showing "Gave $X to [peer] in FY2024 (IRS filing link) · Accepts applications: No (990-PF Part XV) · Website checked 2026-12-xx". Few gig sellers show this. |
| 9 | **Some of the value depends on fundraising-strategy skill the owner lacks.** | **Minor** if the scope stays evidence-only; **major** if it includes advice | For the 80% that are invitation-only, the value lies in cultivation strategy. Solo consultants describe the valuable part as "deciding what story has a real chance" (r/grantwriting).<br><br>The owner cannot honestly claim fundraising experience, and the draft's earlier "winnability" idea (from the `immediate_opps_notes.md` buyer spec) would be unverifiable advice. | Sell **evidence, not judgment**:<br>- No winnability scores, no award predictions, no proposal writing.<br>- State: "This report shows documented giving and published application status; it is not fundraising advice and does not predict awards."<br>- Present relationship targets as facts only (who gave, how much, when). |
| 10 | **The data path has engineering friction.** | **Minor** (solved in testing) | The ProPublica API v2 organization endpoint returns about 120 summary fields per 990-PF (e.g. `contrpdpbks`) plus a PDF link, but **no grant-level table**.<br><br>The ProPublica website does link per-filing XML (`/nonprofits/download-xml?object_id=…`), but the request returned **403 "Security Check"** from this container.<br><br>The IRS route works:<br>- Batch zips accept byte ranges, so one return took **0.65 s**.<br>- However, batch `2026_TEOS_XML_05A`, which holds **39,253 of the 91,620 990-PFs (43%)**, uses **Deflate64**. Python's zipfile can't read it. The `inflate64` package fixed it (about 9 s per 100 returns).<br>- 990-PF recipients have no EIN, so matching is by name and there will be misspellings (Grantmakers.io itself warns of this). | Use the IRS bulk files with range requests and `inflate64`; don't scrape ProPublica's XML endpoint. Link each row to the ProPublica filing page or PDF for human-readable verification. Match 990-PF recipients by normalised name plus city and state, and match Schedule I rows by EIN. |
| 11 | **The draft misstates the data.** It says "Free IRS 990-PF XML data covers 91,620 foundations with grants paid". | **Minor** | The 2026 index lists **91,620 990-PF returns**, not foundations with grants paid.<br><br>In my samples, about **63–65%** reported grants paid (95/150 and 78/120). About 80% of those are invitation-only. So roughly 11–12k open-to-apply private foundations a year, a rough extrapolation. | Correct the wording in all sales copy and internal notes. Never present the count as "91k funders you can apply to". |
| 12 | **Compliance and ethics: manageable, but the rules must be built in.** | **Minor** | **Upwork:** AI is allowed unless the client restricts it, and disclosure is recommended. The prohibited-jobs article (fetched, 2026-11-02) has no grant-specific ban and says "conducting research… [is] permitted".<br><br>**PPH Offers policy** (fetched, 2026-09-25):<br>- Delivery within 5 days.<br>- "Let the Buyer know if the deliverable… will be primarily achieved using Artificial Intelligence".<br>- No "AI Slop" without saying so.<br>- No school work.<br><br>**GPA code** (quoted in the UMN text, fetched): "Members shall not accept or pay a finder's fee, commission, or percentage compensation based on grants." | Flat fees only, and never accept a contingency offer. No funding guarantees, and no "find you money" or "grants for your business" wording. Disclose AI and human review in every listing and proposal. Check each Upwork post for AI restrictions. Reject coursework and "grading rubric" jobs. Record the data date on every row. |
| 13 | **The $200 subscription (including $200/mo of API credit) is a cost and speed advantage, not a moat.** | **Minor** | Claude Code builds the pipeline quickly. The API credit covers bulk classification of roughly 1–1.5M grant rows a year with Haiku 5.5 ($0.10 in / $0.50 out per million tokens; my estimate is about $7 with the Batch API, or about $15 without it).<br><br>But Candid, Grantable and Grantmakers.io already hold structured 990 data. The credits can't be transferred and expire monthly (`integrations_notes.md`). Since the owner keeps the plan regardless, it is a sunk cost and doesn't change which offer to choose. | Use the credit for the one thing that tools and gig sellers skip: an **access-status and peer-match index** (Schedule I by EIN; 990-PF by name, with confidence scores). Measure the cost with `count_tokens`. Don't market it as AI magic. |
| 14 | **Broker CIM drafting is not a better primary.** | n/a (answers question 6) | Brokers' own platforms now generate CIMs: BizBen's "AI CIM Generator", Flippa's CIM Builder, Acquire.com's CIM builder, Tupelo, BizProVMS (IBBA-promoted), and AIVI starting at $79 (indexed).<br><br>Prior notes found no open broker CIM posts, a cold-outreach channel at 0.5–3.4% reply rates, 90–180 owner minutes per sale, and a conflict with the owner's acquisition initiative. | Keep it rejected for the test window. Revisit only if a broker inbound appears. |

---

## 3. Direct answers to the brief

**1. Why would a customer pay us instead of using Claude themselves?**
- Only for time and confidence, not for data.
- A plain chatbot without grant tables tends to name famous foundations. Candid's assistant and Grantable's free tier do give peer-grounded matches.
- Our case is: an org with no grants staff gets a verified, linked, board-ready list in 3–5 days, with access status checked by a human, for less than half a day of staff time.
- Grant consultants are the least likely to pay. They use AI and already own Instrumentl or Candid.

**2. Is the deliverable differentiated?**
- Yes against $50–150 gig lists. Few of them show giving evidence or access status.
- No against tools.
- It becomes defensible only with the access-status and Schedule I EIN-match design (objections 2 and 8).

**3. Is competition underestimated?**
- Yes.
- The draft names Instrumentl and Candid, but misses:
  - Candid's free and AI tiers, and the Go for Gold offer;
  - Grantmakers.io, Grantable and SeeGrant (free);
  - library access to the Foundation Directory;
  - GrantStation through TechSoup.
- On marketplaces, one search page showed at least 12 Fiverr grant-research gigs (indexed). Prior notes counted at least 8 Upwork catalog listings, and today's results showed further ones, such as "501(c)(3) Grant Research and Qualified Funders" and "A report of amazing grant opportunities".

**4. Is acquisition time underestimated?**
- Yes.
- Catalog review can take "a few weeks".
- About 1–3 research-only grant posts a month are visible.
- Upwork fixed-price cash takes up to 14 days plus a 5-day hold.
- PPH is the wrong market for US grant data.

**5. Are revision and communication costs underestimated?**
- Yes. Realistic is 2–3 h of delivery per report plus about 1.7–3.3 h of acquisition per early win, against the draft's 60–90 minutes.
- The main revision trigger will be invitation-only funders presented as prospects.

**6. Can the owner verify it?**
- Mostly yes, and this is a real strength. Every amount and year traces to a public IRS filing, and spot-checks are mechanical.
- Fit and access status need website checks, which the owner can do.
- Strategic judgment cannot be verified, so leave it out.

**7. Does it depend on skills the owner lacks?**
- Not if the scope is limited to evidence.
- It does if it drifts into fundraising strategy or writing.
- Pipeline engineering is within Claude Code's reach. Expect 4–6 owner hours of supervision, and the Deflate64 issue shows there will be snags.

**8. Are the recurring assumptions realistic?**
- No. Neither the tracker nor the wholesale offer has purchase evidence. Treat both as upside only.

**9. Are the prices supported?**
- **One-off reports at $150–400:** inside the observed bands:
  - Upwork catalog $80–600 and buyer posts $350–500 (indexed);
  - Fiverr $50–400 (indexed);
  - PPH offers 65–325 (fetched; display currency not confirmed).
- That is the upper half for a seller with no reviews, sold to price-sensitive buyers.
- **Wholesale at $150 and the tracker at $79–149:** unsupported. See §5.

**10. Is it compliant?**
- Yes, with the guardrails in objection 12.
- Also use only IRS bulk data, not ProPublica's bot-protected XML endpoint, and respect the ProPublica Data Terms when using its API.

**11. Does the $200 subscription create a genuine advantage?**
- A cost and speed advantage over human freelancers, yes.
- A moat over tools, no.
- It is sunk either way.

**12. Could another strategy do the same with less effort?**
- **Business research packs:** probably more first-sale chances per hour. There is about 9× more posted Upwork volume, the posted budgets ran $200–1,000 in Nov 2026, and the same engine and QC apply. But competition is heavier (prior scans saw 20–50+ proposals) and generic research is commoditised.
- **Broker CIM:** no (objection 14).
- **Best use of the 14 days:** run grants and business packs side by side and let the data choose.

---

## 4. Revised recommendation

| Element | Draft | Revised |
|---|---|---|
| **Primary offer** | Funder Prospect Report: 25–50 private foundations, $150/$250/$400 | **Modify** into a **Peer Funder Map** (details below) |
| **Buyers** | Small nonprofits plus freelance grant writers (white-label) | US 501(c)(3)s with roughly $100k–2M budgets and no grants staff. Grant writers only by inbound request |
| **Fallback** | Business research packs | **Keep, but run in parallel from day 1** on Upwork proposals: competitor pack and custom local-market brief. Drop the "acquisition screening model" (no demand evidence) |
| **Channels** | Upwork Catalog and proposals; PPH Offers; emails to grant consultants | **Upwork proposals** (primary, via the Upwork connector, twice daily, no polling). **Upwork Catalog** submitted on day 1 and not counted on. **Fiverr:** 1 grant gig and 1 competitor gig, passive. **PPH:** business pack only. **Grant-consultant emails:** none in the window, or at most 5 to firms with explicit contractor postings, sent by the owner after approval |
| **Recurring** | Tracker at $79–149/mo; wholesale at $150 | Out of the test. A $79 six-month refresh for past buyers |
| **Broker CIM** | Considered | Rejected for now (objection 14) |

**What the Peer Funder Map contains:**
- **Inputs:** the client's EIN, 3–5 peer organisations (EINs), geography and grant size.
- **Data:** the last 2–3 filings of 990-PF grants paid, plus Schedule I grants by community foundations and other public charities (EIN-exact).
- **Tiers in the output:**
  - Open now (status checked against the funder's site);
  - Relationship targets (invitation-only, labelled);
  - Community and public-charity funders.
- **Every row:** amount, year, purpose text, a filing link and the date checked.
- **Files:** XLSX plus a 6–10 page PDF.
- **Excluded:** writing, winnability scores, and buyers who are for-profits or individuals.

---

## 5. Pricing adjustments

| Offer | Draft price | Recommended launch price | After 5 reviews at 5 stars | Rationale |
|---|---|---|---|---|
| Peer Funder Map, Starter (15 funders from 3 peers, XLSX plus 2-page summary) | $150 | **$149** | $199 | Fiverr entry gigs are $50–100, but they deliver keyword lists. $149 is about the floor at which a 2 h report still contributes about $75–80 after a 15% fee and $15/h owner time |
| Peer Funder Map, Standard (30 funders from 5 peers, including Schedule I funders and an application calendar) | $250 | **$249** | $299 | Matches indexed Upwork catalog tiers ($150–250 and $250–450) and buyer posts ($350–500) |
| Peer Funder Map, Premium (50 funders, fit notes on the top 10, 1 revision) | $400 | **$399** | $449 | Upwork tiers reach $600. Keep the fit notes factual, not advice |
| Proposals on posted grant-research jobs | n/a | Quote to the post's budget if it is $150 or more. Decline below $150 unless it is a paid trial with stated follow-on work | Same | Posts seen: $350, $399, $500 |
| Wholesale to grant writers | ~$150 per client | **Not offered in the test.** If asked: $357/mo prepaid for 3 Starter maps | $129 per map at a 3-map minimum | Competes with $50–100/h contractor time. There is no white-label per-report evidence |
| Monthly funder and deadline tracker | $79–149/mo | **Withdrawn.** A $79 one-off six-month refresh for past buyers | Revisit only after 3 requests | No purchase evidence; free or cheap substitutes exist |
| Competitor intelligence pack (5 competitors) | $149–249 | **$149** on marketplaces; bid to the post's budget on $200–1,000 posts | $199 marketplaces, $249 direct | Consistent with `pricing_validation_notes.md` |
| Custom local market brief | $249–399 | **$249–349** | $349–399 | A generic industry report competes with $19–399 products |

---

## 6. The 14-day test (Nov 29 to Dec 12, 2026) and switch criteria

**Setup budget.** About 10 owner hours in days 1–3:
- Claude builds the pipeline and the owner supervises: 4–6 h.
- One sample Peer Funder Map on a real public nonprofit, marked unsolicited and anonymised if posted: 2 h.
- One sample competitor pack, already in `PORTFOLIO/`: 0.5 h.
- Profile, 2 Catalog listings and 2 Fiverr gigs: 2 h.

**Spend cap.** $50 or less (a qualifying Connects purchase and any ID fee). At about 12 Connects × $0.15 = $1.80 per proposal (third-party estimate), that allows about 20 paid proposals, plus whatever free Connects the account receives.

**Log every day** in `PROFITABILITY_TRACKER.xlsx`, for each track:
- qualifying posts seen;
- proposals sent;
- Connects spent;
- client views and replies;
- interviews;
- contracts and dollars booked;
- owner minutes, split into acquisition, delivery and communication.

A **qualifying post** is an Upwork post that meets all of these:
- the deliverable is research Claude can produce;
- the budget is $150 or more fixed, or $25/h or more;
- it was posted no more than 72 hours before you saw it;
- it has no AI ban and no credential gate.

| Gate or decision | Measurable threshold | Action |
|---|---|---|
| **Gate 0 (day 5)** | The Upwork profile is approved and can submit proposals | If not, put proposals on Freelancer.com (business track) and Fiverr gigs (both tracks), and restart the 14-day clock when Upwork approves |
| **Day 7 checkpoint** (this lines up with the Dec 5 renewal checkpoint in `README.md`) | At least 8 proposals sent in total, and at least 1 client reply | If there are 0 replies from 8 or more proposals, rewrite the profile, opening line and sample before sending more. Don't change offers yet |
| **Keep grants as primary (day 14), all must hold** | (a) At least **6** qualifying grant posts seen, i.e. 3 a week or more; (b) at least **1** paid grant contract of $150 or more, **or** at least **2** replies or interviews from 10 grant proposals or fewer; (c) sample QA: the owner verifies 25 rows in **60 minutes or less** with **at most 1** amount or year error, and the access-status flag matches the funder's site for **90% or more** of the funders checked | Grants become the primary. Business stays as a second track at 30% or less of proposals |
| **Switch the primary to business packs (day 14), any one triggers it** | (a) **Fewer than 6** qualifying grant posts in 14 days; **or** (b) **0** replies from **8 or more** grant proposals while the business track has **2 or more** replies; **or** (c) business books **1 or more** contracts and grants books **none**; **or** (d) the grant sample fails QA under (c) above | Business research packs become the primary. Keep the grant offer as a passive Catalog or Fiverr listing only, with no further proposal spend |
| **Both tracks weak** | **At most 1 reply** from **20 or more** proposals combined | The problem is positioning, not the offer. Rewrite the profile and samples, extend 7 days, and don't add new offers |
| **Unit economics guard** (any delivered job) | Net revenue ÷ all owner hours for that job (acquisition, delivery and messages) is **$40/h or more** on the first delivery. A $249 map must take **no more than 4 h in total** | If missed, cut the scope (fewer funders, fewer website checks) or raise the price by one tier before accepting a second order |
| **Quality kill switch** | Any buyer complaint that invitation-only funders were sold as "apply now", or any wrong amount or year | Fix the pipeline before the next delivery. If it happens twice, stop the grant offer |
| **Effort cap** | **12 owner hours or less** in total over the 14 days without a win | If reached, reduce to 1 proposal a day on the stronger track only |

**What "success" means at day 14.** Cleared cash is unlikely by then because of Upwork's payment timing. Success is **at least 1 contract booked and at least 2 more live conversations**. Under realistic hours, that is the minimum pace that can reach break-even (§7) within 30–45 days.

---

## 7. Unit economics with realistic hours

All volumes are assumptions. The Upwork fee is taken at 15% (conservative within its 0–15% range). Connects cost $1.80 per proposal, with 20 proposals a month. Owner time is $15/h. The $200 plan is included in every scenario.

| Scenario (a steady month after setup) | Revenue | Fees + Connects | Owner hours | Hours × $15 | Net after $200 |
|---|---:|---:|---:|---:|---:|
| 2 Standard maps at $249 | $498 | $111 | 9.4 (5.0 delivery, 3.4 acquisition, 1.0 admin) | $141 | **+$46** |
| 3 Standard maps at $249 | $747 | $148 | 11.9 | $179 | **+$220** |
| Blended: 1 map at $249, 1 competitor pack at $199, 1 local brief at $349 | $797 | $156 | 12.9 | $194 | **+$248** |
| 2 Starter maps at $149 | $298 | $81 | 8.4 | $126 | **−$109** |

**What the table shows:**
- **Month 1 is likely negative** because of the roughly 10 h ($150) of setup.
- Break-even needs **at least 2 Standard-tier sales a month**.
- The preferred **$600–1,000 a month within 15 h** needs 3–4 sales a month with acquisition under about 1 h per win, which only comes with reviews or repeat buyers.
- The draft's 60-day table (+$75 at 2 reports, 8 h) is in the right direction but assumes owner time about 15% lower than realistic.

---

## 8. Corrections and caveats

**Corrections to the draft:**
- "91,620 foundations with grants paid" should read **91,620 990-PF returns in the 2026 index**. About 63–65% report grants paid, and about 80% of those are invitation-only.
- "ProPublica APIs work" needs qualifying: **the API has no grant tables**, and its XML download endpoint is bot-protected. The IRS bulk files are the workable source.
- "Cheaper than Instrumentl for one-off needs": Instrumentl has a 14-day free trial, and Candid has free and AI tiers. Reposition on time saved and verification.

**Caveats:**
- The sample sizes are small: 111 grant payers for the access-status figure, 858 grant rows, and 80 990 filers for Schedule I. I only sampled 2026 batches 03A, 05A and 06A.
- Marketplace counts and prices are indexed snippets of unknown capture date.
- The Candid Go for Gold terms come from candid.org search snippets, not a direct fetch. The fundraising assistant's plan or price is not stated.
- The Reddit evidence is anecdotal and comes from 2025–2026 threads.
- Win rates and hours are estimates, not observations.

---

## Sources

**Fetched directly:**
- candid.org/find-funding/foundation-directory/pricing
- candid.org/fundraising-assistant/
- candid.org/blogs/10-ways-to-use-candids-new-fundraising-assistant/
- instrumentl.com/pricing
- grantstation.com
- grantmakers.io, and grantmakers.io/about/the-dataset/
- projects.propublica.org/nonprofits/api, and /api/v2/organizations/381359217.json
- irs.gov/charities-non-profits/form-990-series-downloads, and apps.irs.gov/pub/epostcard/990/xml/2026/index_2026.csv plus the batch zips
- support.upwork.com article 4408644453395 (Catalog review) and article 1500007578942 (prohibited jobs), through the Zendesk API
- support.peopleperhour.com articles 205218167 and 205218267 (Offers policies)
- peopleperhour.com/services/grant+research
- manifold.open.umn.edu (chapter 9, quoting the GPA code)
- The Arctic Shift archive for r/nonprofit and r/grantwriting (threads 1l7aq45, 1n1w52j, 1ms7ii0 and 1t6lvtj)

**Indexed (search snippets):**
- upwork.com/hire/grant-writers/cost, Upwork job and catalog pages (as cited above), and the Market Research and Competitive Analyst category pages
- Fiverr grant-research gig pages
- help.instrumentl.com/en/articles/6437177 (Consultant Plans)
- learning.candid.org/go-for-gold/378495, and Candid's 2025 annual report
- grantable.co/best-free-grant-databases
- Pages from BizBen, Flippa, Acquire.com and IBBA on CIM builders, and the AIVI listing on SourceForge

**Prior workstream files:**
- `pricing_validation_notes.md`
- `alt_models_notes.md` and `alt_models.jsonl`
- `immediate_opps_notes.md`
- `channels.jsonl`
- `prospects_advisory.jsonl`
- `../raw/platforms_notes.md`
- `../raw/integrations_notes.md`
