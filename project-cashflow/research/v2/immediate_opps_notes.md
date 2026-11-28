# Workstream 1: open paid research and analysis work (excluding Freelancer.com and PeoplePerHour)

Checked 2026-11-28, 06:00–06:30 UTC. The data is in `immediate_opps.jsonl`: 55 records, one JSON object per line, with no duplicate ids. Nothing was applied to, contacted, or signed up for.

## Where the records come from

| Source | How it was reached | Records | Availability | Notes |
|---|---|---|---|---|
| **Upwork** | WebSearch snippets only. Bash, WebFetch and a reader proxy are blocked or denied. | 31 | 6 open-indexed, 9 unknown, 16 expired | Proposal counts, payment verification, spend and hire rate are **not visible** in snippets for any job. |
| **Kolabtree** | Public browse pages fetched directly: 14 pages, 134 projects, all live today | 12 | 12 open-verified* | About 10 of the 134 fit research or analysis. The rest is formulation, regulatory and clinical work that needs credentials. |
| **Reddit** (r/forhire, r/slavelabour, r/hiring, r/DoneDirtCheap, r/smallbusiness, r/Entrepreneur, r/startups, r/consulting) | Arctic Shift API. About 5,600 posts since Oct 15 (r/forhire since Nov 17). | 9 | 3 open-indexed, 1 unknown, 5 expired | Research budgets run $35–$150. Removed posts were skipped, apart from one agency title kept as evidence. |
| **We Work Remotely** | Reused from the v1 scan (verified live on Nov 28) | 1 | open-verified | |
| **Searchfunder** | Public `/post/` pages fetched directly. The job board needs a login. | 2 | expired | The listings are unpaid or success-fee internships with 92–135 applicants. |
| HN "Who is hiring" Nov 2026 (237 posts) and "Freelancer?" Nov 2026 | Algolia API | 0 | — | No contract roles for research deliverables. The Freelancer thread has only SEEKING WORK posts. |
| Twine | `/jobs` pages 1–15 fetched (100 native projects) | 0 | — | The work is creative and marketing. The pitch-deck category page says "No jobs here yet". |
| Contra | `/jobs` redirects to login. WebSearch returns only `/hire` pages. | 0 | — | No job posts are visible. |
| Workana, Guru, Truelancer, Airtasker | 403, 403, 429 behind a Vercel checkpoint, JS-only page | 0 | — | Workana's 15–30 day moderation rules it out before Dec 5 anyway (v1 notes). |
| Malt | Not attempted | 0 | — | Projects are not public, and Malt requires a registered business (v1 notes). |
| Remotive, Jobicy, Himalayas, Working Nomads APIs | Direct fetch | 0 | — | No contract research roles. |

\*Here "open-verified" means the project appears on Kolabtree's public browse board today. Bid counts and full briefs need a login.

WebSearch calls used: **23 of the ~25 budget**.

**Upwork dates.** Dates come from the job titles where Upwork prints them. Otherwise they are estimated from the job-ID sequence: about 365 ID units per day, calibrated on 5 dated posts between Sep 9 and Nov 22, accurate to about ±2 days.

**Availability rule for Upwork:**
- 25 days old or less: open-indexed.
- 26–45 days old: unknown.
- More than 45 days old: expired.

None of the Upwork jobs could be confirmed live.

## Categories where buyers state real budgets of $150 or more

| Category | Budgets of $150+ actually posted | Typical range seen | Competition seen | Read |
|---|---|---|---|---|
| Competitor / competitive-landscape reports | $1,000 (10–15 competitor PDF, Oct 20); $600 (B2B SaaS + pitch, Nov 22); $200 paid trial with follow-on (Nov 2) | **Two clusters**: $5 "trial" posts (Sep 9, Sep 23) or $200–$1,000 scoped reports. Upwork's own guide says $700–$2,000 per report. | Not visible. v1 saw 20–50+ proposals on Upwork research posts. | Best category. The scoped posts describe a PDF, a comparison table and a one-page summary, which is the provisional offer #1/#2 format almost word for word. |
| Market research / market sizing | $2,500 life-sciences company research (Sep 18); $950 healthcare (date unknown); $1,000 consumer research + AI automation; $600 UK reselling market sizing; Kolabtree $80/hr US F&B | $600–$2,500 fixed | Not visible | The money is real, but posts are often expert-level or vertical-specific (healthcare, F&B). |
| Financial models / valuation | $1,000 three-statement carve-out model + bank deck (Nov 7); valuation & risk analysis, hourly (Nov 3); Kolabtree $176/hr Monte Carlo model (credential-gated) | $600–$2,400 per Upwork's three-statement guide; services gigs sell from $15 to $200 | Not visible | High value, but bank-facing, so the owner must be able to defend every assumption. |
| Data analysis / audit | $400–$500 ShipStation carrier-cost audit (Nov 6) | $24–$150 for dashboards, $400–$500 for audits | Not visible | Audits that reconcile to totals are the easiest for the owner to verify. |
| Supplier / partner sourcing | Kolabtree $400–$1,200 ICP-MS/EIS test-lab sourcing (Nov 24); Upwork $100 paid test leading to contract-to-hire (Sep 13) | $100 tests on Upwork, $400–$1,200 on Kolabtree | Kolabtree bid counts are gated | Good fit. Expect to verify by phone or email after hire. |
| Research verification | Kolabtree $800 citation/quotation check + 24-record audit (Oct 28, still listed) | — | Gated | Rare, but well paid and easy to check line by line. |
| Literature / academic research | Kolabtree $800–$1,120 posts (PhD stated as required); $32–$400 literature map (Portuguese) | $16–$400 when not credential-gated | Gated | Avoid ghost-writing and credential-gated posts. |
| Lead / contact lists | $250 executive list (Oct 8); $300 B2B market research + lead gen (Sep 16) | **$10–$35** is the norm (Upwork $10/$25/$25; Reddit $35 with 70 replies) | 50+ proposals on Upwork; 70–112 Reddit replies | A commodity. Only bundle it inside a research pack. |
| Site-selection / expansion research | Reddit $50 (Nov 11, 112 replies) | $50 | Very high | Demand exists and the deliverable is a clean spec, but the channel pays almost nothing. Worth productising for brokers and developers elsewhere. |
| Grant prospect research | Budgets hidden or hourly; often US-only | — | — | Buyers specify a "prospect matrix" (award, alignment, winnability). No priced post this period. |
| Deal / acquisition research (search funds) | None paid | Unpaid, or $10k success fee for sourcing calls | 92–135 applicants | Searchfunder is not a cash market for research labour. |
| Pitch decks | $700 (design-led, Swiss agency, Oct 7) | $15–$700 | — | Design-led, so it is a weaker Claude fit than research content. |

## Buyer statements about AI

**AI-positive:**
- Reddit AI-trading task (Nov 28): "I can provide Claude access with the usage limits of the 100 per month tier".
- Searchfunder Paradosi Partners: "leverage deep AI aggressively across our sourcing and analysis workflows", "Use our AI tooling".
- Upwork "Open 3,000 Links": "You can use Python, browser automation, AI, scripts…".
- Upwork "AI Automation for Data Extraction" wants AI-assisted extraction.
- A $1,000 Upwork post is titled around "consumer research and AI research automation" (title approximate, from a search summary).

**AI-skeptical or restrictive:**
- Upwork Spokane contact list asks for "100% human-verified information".
- From v1: an Upwork PDF-to-Excel post says "no OCR, AI, or automated tools"; a Reddit horror researcher says "I don't need AI-generated stories".

**Platform rules:**
- Upwork allows AI unless the client restricts it and recommends disclosure (help center, updated 2026-10-29).
- Kolabtree's freelancer agreement (updated 25 Jun 2026) has **no AI clause**. However, Kolabtree markets "Expert AI Evaluation Services" and sells credentialed human expertise, so disclosed AI-assisted work may be judged harshly there.

No research buyer in this sample banned AI outright. Most posts say nothing about it.

## Top 10, ranked for a new, no-review, AI-disclosed provider

Ranking factors:
- the post is likely to be open;
- budget of $150 or more;
- Claude can produce most of it, and the owner can verify it;
- personal hours;
- repeat potential.

Win odds are estimates. With roughly 10 proposals across this list, **expect about 0–1 wins**.

1. **Upwork: B2B AI SaaS market research, competitor analysis and sales pitch.** $600 in milestones, posted Nov 22.
   - Best match to offer #1/#2. Net about $538 for about 5 personal hours, roughly $108/hr. Win chance about 5%.
   - Attach a sample competitor table. The France focus is a risk.
   - [Link](https://www.upwork.com/freelance-jobs/apply/Market-research-competitor-analysis-sales-pitch-for-B2B-SaaS_~022124638240273005578/)
2. **Upwork: three-statement carve-out model (2027–31) plus bank presentation.** $1,000 fixed, posted Nov 7.
   - Matches the demonstrated workbook capability. Net about $898 for about 10 personal hours. Win chance about 3%.
   - Bank-facing and 21 days old.
   - [Link](https://www.upwork.com/freelance-jobs/apply/Financial-Modeling-Corporate-Finance-Mergers-and-Acquisitions-Transaction-Service_~022118986816827363151/)
3. **Kolabtree: source cost-effective ICP-MS and EIS testing partners.** $400–$1,200, posted Nov 24, live on the board.
   - Supplier research that can be verified. Win chance about 4%.
   - The buyer asks for "established laboratory connections", and payment comes within 45 days of invoice.
   - Link: `https://www.kolabtree.com/project/4767d3dd-7668-489d-9e85-77a0e10d57d3/create-Bid` (login required)
4. **Upwork: ShipStation UPS vs USPS cost audit.** $400–$500, posted Nov 6.
   - Pure reconciliation work with natural monthly repeats. Net about $403, roughly $81/hr.
   - The buyer asks for carrier-audit experience.
5. **Kolabtree: citation and quotation check plus 24-record evidence audit.** $800 fixed, posted Oct 28, still listed.
   - Every check can be verified. About 8 personal hours, roughly $100/hr.
   - The buyer wants a librarian, and some sources may be print-only.
6. **Upwork: garden-design competitor research, paid trial.** $200 with a larger project to follow, posted Nov 2.
   - An explicit repeat-work opener, but 26 days old.
7. **Upwork: UK reselling market sizing.** $600 fixed. URL not captured; find it by title in Upwork search.
   - Same shape as the market-report offer.
8. **Upwork: B2B sourcing of data-archive holders for AI data licensing.** Posted Nov 21, budget hidden.
   - Target-list research with a clear sector thesis. Quote a fixed-price research pack, not per lead.
9. **Kolabtree: feasibility research on resin-free floral-jewelry materials.** $80–$160, posted Nov 6.
   - Small, desk-research-only, likely low competition. Good first review.
10. **Kolabtree: US food and beverage (aseptic) market research.** $80/hr, posted Oct 28, still listed.
    - On-category, but the buyer expects an industry consultant.

**Next in line:**
- Upwork valuation and risk analysis (hourly, Nov 3).
- Upwork $1,000 consumer research and AI research automation (URL not captured).
- Upwork $950 senior healthcare market researcher (URL not captured).
- Upwork $1,000 industrial-controller landscape (Oct 20, probably filled).

**Excluded:**
- Upwork OSINT "identify the store behind a creator" ($250): ethics.
- Kolabtree PhD-gated academic posts ($800–$1,120).
- Kolabtree Monte Carlo epidemiology model.
- AI-labelling and evaluation tasks, where AI use defeats the purpose.

## Demand patterns and what they mean for the offer catalogue

- **Fixed-scope competitor and market packs at $600–$1,000 are the most consistent priced demand** for research Claude can produce, and the briefs read like offer #1 and #2. The $5 and $25 posts are noise or trial bait; skip them.
- **Bundles sell better than bare research.** The strongest posts pair research with an output buyers act on: a sales pitch, a bank presentation, savings recommendations, or a prospect matrix. Price these as research plus a decision artefact.
- **List-building is a commodity at $10–$35 with 50–112 competitors**, on Upwork and Reddit alike. Any list work should sit inside a priced research deliverable.
- **Paid trials and contract-to-hire are common openers:** a $200 trial, a $100 sourcing test, and a $5 SaaS pricing trial with follow-on. A $150–$250 fixed "pilot pack" is a realistic entry price.
- **Ongoing pricing and competitive-intelligence analyst roles keep appearing** (Aug–Oct: 4 posts, <30 or >30 hrs/week, 1–6+ months). This supports offer #3, monthly monitoring, as a recurring product. Those buyers posted hourly roles, so pitch a fixed monthly report instead.
- **Search funds and PE-adjacent buyers want sourcing and industry-thesis work but use unpaid interns** (92–135 applicants each). Offer #4 should target brokers and M&A advisors with budgets, not searchers on Searchfunder.
- **Kolabtree has real budgets ($400–$1,600) but is credential-led.** Its research-friendly posts are supplier and lab sourcing, verification, feasibility and technology scans. Fees are unpublished, and the 45-day invoice terms mean no cash before Dec 5.
- **Speed matters.** Most fresh Upwork research posts found were 6–25 days old by the time the search index showed them. Live alerts through the Upwork connector are needed to bid in the first 24–48 hours.

## Caveats

- No Upwork listing was verified live. Budgets come from titles or snippets, and proposal counts and client verification are unknown.
- Three Upwork records come from search summaries of category pages and have **no captured URL** (`url: null`). Find them by title before acting.
- Kolabtree net assumes the displayed fee is close to the payout. Every displayed fee is a multiple of 8, which suggests about 20% has already been taken from the client budget. This is an inference, not confirmed.
- Reddit records come from the Arctic Shift archive. Replies and fill status were not checked.
- Effective hourly figures assume the job is won (net ÷ personal hours). They are not expected values.
