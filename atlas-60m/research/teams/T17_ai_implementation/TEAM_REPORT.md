# T17_ai_implementation: team report

> Compiled by the coordinator from the team agent's final hand-back(s). Team agents could not write
> .md files in this environment, so this condensed report is the team's narrative; the full structured record is
> in opportunities.jsonl and sources.jsonl in this folder. Source ids refer to this folder's sources.jsonl.

## T17 AI implementation and business automation: condensed report

**Bottom line:** of three ways to do this, only one works as a starting point. A plain implementation firm is a wage business, and building software first repeats the pattern behind most failed AI projects. The model that works is a managed service: a recurring monthly fee for a finished back-office result, priced against offshore outsourcing (BPO) and US clerical wages. It should run human plus AI in one repeatable vertical.

**Files:** in `/home/user/sandbox/atlas-60m/research/teams/T17_ai_implementation/` there are `opportunities.jsonl` (20 records: 3 ADVANCE, 11 PARK, 6 REJECT) and `sources.jsonl` (49 sources). Writing REPORT.md was blocked. As you instructed, the detail (unit economics, the $1k validation plans, kill numbers) is in the JSONL fields.

**Coverage:**
- Only 18 web searches ran before the shared search budget ran out, short of the 40+ you asked for. I then fetched about 45 primary pages directly.
- Fortune, the BLS wage tables, FMCSA and HHS were rate-limited or returned 403. The MIT NANDA report itself was not read; I used press coverage.

### Landscape economics
- **Adoption is real but measured value is thin.**
  - Census: 19.8% of US firms use AI. Finance & Insurance is at 33.9%. Use by firms under 20 employees is flat (A, S004).
  - McKinsey: only 37–39% of companies see any EBIT impact, and about 6% are high performers (B, S003).
  - MIT NANDA: about 95% of efforts show no P&L return, and 5% of custom tools reach production. The method is weak (S001, S037). Its useful finding: successful buyers "treat AI procurement like BPO… accountable to business metrics", and the clearest ROI is replacing back-office BPO spend.
- **Implementation is commoditised.**
  - Upwork automation jobs pay a median $22–30/hr, and job volume is down 34% from its July 2025 peak (D, S019).
  - Most AI dev firms on Clutch charge $24–49/hr (C, S021).
  - Even Accenture runs at a 31.9% gross margin and 14.7% operating margin (A, S011).
- **The software layer is near-free.**
  - Extraction costs about $0.04–0.05 per page on Parseur (S032), and Nanonets quotes under $2 per invoice (S033).
  - Model calls cost fractions of a cent per document (S031). Rossum's entry plan starts at $18k a year (S012).
- **Managed IT services (MSPs) are the closest comparable for the managed-service model.**
  - Top-quartile firms earn over 19% EBITDA; the median is about 10% (B, S007).
  - 10% of MSPs are unprofitable (B, S009).
  - Small MSPs sell for 3–4x EBITDA, against an 8.9x median on larger deals (B, S008).
  - Kaseya: 48% of MSPs say AI and automation is their clients' top need, but only 13% earn meaningful revenue from it (B, S009).
- **Big platforms and vertical startups are absorbing the work.**
  - Platforms now charge per outcome: Intercom Fin $0.99 per resolution, Salesforce Agentforce $2 per conversation, Sierra per outcome, and Microsoft bundles agents into Copilot (S027–S030).
  - Vertical startups already sell directly in freight (Vooma, HappyRobot), lending (Heron), healthcare (Infinitus) and insurance (Instafill, Coverflow) (S016–17, S044–47).
  - The value that survives is work for small firms that cuts across systems, has many exceptions, and carries liability.
- **Outcome-based pricing:** a per-certificate price is capped by substitute labour, about $1–5 (E). So the workable structure is a base retainer with a turnaround guarantee, a "month free if measured hours saved miss baseline" clause, and per-unit overage. Every pilot starts with a time study.

### Top candidates

**1. T17-001: back-office service desk for independent property and casualty insurance agencies.** It handles certificates of insurance, policy changes, loss runs and standard renewal forms, with human checking of every output. The agency stays the licensed party.
- **Market:** about 37,000 independent agencies; hiring staff is their stated key challenge (B, S038).
- **Economics (E):** $2,000/mo per agency, about $1,300 contribution (65%).
- **Agencies needed:** about 5 for $5k/mo owner profit, 9 for $10k, 26 for $25k, 54 for $50k.
- **Year-3 owner income:** $25k / $100k / $280k (low / base / high).
- **$1k test:**
  - Day 1: write the offer and list 150 agencies within driving range.
  - Ask the Illinois insurance department where unlicensed clerical work ends.
  - Week 1: build an ACORD 25 certificate demo and hold 30 interviews.
  - Month 1: 60 conversations leading to 3 paid 30-day pilots at $300–500.
  - Day 90: at least 2 retainers at $1,500/mo or more.
- **Continue if:** 3+ pilots, 2+ retainers, 40%+ time saved and no checking errors. **Kill if:** fewer than 2 pilots from 60 conversations, under 30% saved, or agencies say their management software already does it.

**2. T17-019: back-room automation team for MSPs, under the MSP's brand.** This solves the credibility problem of being 19: the MSP owns the trusted client relationship.
- **Economics (E):** about $3k/mo revenue per partner, $1.8k contribution.
- **Partners needed:** 3 for $5k/mo, 6 for $10k, 17 for $25k, 36 for $50k.
- **Year-3 owner income:** base $85k.
- **$1k test:**
  - Week 1: two demo automations and 20 MSP owners contacted.
  - Month 1: 40 conversations and 3 partner agreements.
  - Day 90: 2+ paid projects of $3k+ each.
- **Continue if:** $8k+ booked through partners. **Kill if:** fewer than 2 partners sign.
- **Strategic value:** it builds relationships with MSP owners, who are the future targets of the higher-ceiling plan to buy MSPs (T17-013, parked as stage 3).

**3. T17-005: document intake and prep for small CPA and bookkeeping firms.**
- **Demand:** bookkeeping-clerk jobs are projected to fall 6% (A, S039).
- **Economics (E):** about $1k/mo per firm, $600 contribution. It takes about 17 firms for $10k/mo.
- **Weaknesses:** tax season clashes with the spring semester, and practice-management software may absorb the feature.
- **Test:** sell between May and September; 3 paid setups needed to continue.

**Sequence:** start with T17-001 or T17-019 (years 0–2). Turn the repeated service into vertical software (T17-014) or add a second vertical (years 2–4). Only then buy small MSPs or service firms at 3–5x EBITDA. That last step is where outside capital, including the uncle's, would convert predictably into returns.

### Failure and survivorship evidence
- **Builder.ai:** an "AI" company that relied on human engineers. It raised $450M+ and went insolvent in May 2025 (S024).
- **Bench:** raised over $100M, then shut down overnight with $65M in liabilities (S025).
- **Hyperscience:** cut staff and lost its CEO in 2022 (S022).
- **UiPath:** valued at $35B in 2021; now about $1.6B in revenue growing 11–13% (S010, S048).
- **The course economy:** the FTC has acted against "AI business opportunity" income schemes (A, S026), and most AI-agency income stories come from course sellers.
- **AI roll-ups:** the "workslop" research suggests their margin gains may be overstated (S036).

### Rejected (6 records)
- Per-invoice accounts-payable processing.
- AI voice receptionists.
- Horizontal Upwork automation work.
- Customer-support AI implementation.
- Direct Microsoft Copilot consulting.
- Mortgage processing: likely licensing exposure under the SAFE Act (E/U).

### Biggest surprise and biggest uncertainty
- **Biggest surprise:** the strongest evidence-backed opening is a channel, not a product. MSPs report clients' AI demand at 48% but only 13% earn meaningful revenue from it.
- **Biggest uncertainty:** how many certificates and policy changes an agency actually handles, and how long each takes. Also unknown: Illinois's licensing line for outsourced certificate work, and how far agency-management software (Applied, Vertafore) will absorb the job.

### Not verified (U)
- Prices for insurance outsourcers (ReSource Pro, Patra) and Clay-style sales-ops retainers.
- Copilot Studio dollar prices.
- AI features in CPA practice software.
- Klarna's reported 2025 walk-back on AI customer service.
- BLS wages for insurance clerks.
