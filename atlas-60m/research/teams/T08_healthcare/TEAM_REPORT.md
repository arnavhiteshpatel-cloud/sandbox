# T08_healthcare: team report

> Compiled by the coordinator from the team agent's final hand-back(s). Team agents could not write
> .md files in this environment, so this condensed report is the team's narrative; the full structured record is
> in opportunities.jsonl and sources.jsonl in this folder. Source ids refer to this folder's sources.jsonl.

**T08 Healthcare: condensed report.** REPORT.md could not be written: the write was blocked for subagents. As you instructed, everything else is in `/home/user/sandbox/atlas-60m/research/teams/T08_healthcare/opportunities.jsonl` (18 records: 3 ADVANCE, 6 PARK, 9 REJECT, none DISQUALIFY) and `sources.jsonl` (46 sources, S001–S046) in the same folder.

**How the research was done.** The shared search budget ran out after only 4 WebSearch calls, against 40+ requested. I switched to about 60 WebFetch calls on primary pages (eCFR, CMS, BLS, AAPC, NHA) plus three things I analysed locally: the ClinicalTrials.gov API, a CMS file of newly registered providers (NPI numbers), and two PDFs (the AMA 2025 prior-authorization survey and a 2010 Illinois health-law survey by Illinois bar health-law attorneys). Pages I could not reach: the official Illinois statute site, FDA, HHS, MGMA/HFMA, BizBuySell, ModivCare investor relations, and most vendor pricing pages.

**What a non-physician can legally do in Illinois**
- **He cannot own a medical practice.** Illinois still bans corporate ownership of medical practices (the "corporate practice of medicine" rule); the 1997 Berlin case exempts only hospitals (S004, S028). He can own a business that sells non-clinical services to practices.
- **Percentage fees are legal for billing only.** Under 225 ILCS 60/22.2(d), a billing company may charge a percentage if the practice controls its charges and collections go into the practice's own account. Subsection (f) bans percentage fees for marketing, management or negotiating with insurers (S003, S029).
- **Courts enforce this.** Vine Street (2006) and Center for Athletic Medicine voided percentage contracts; in the second, a practice lost any remedy on a $4.4M damages claim (S028).
- **Federal rules:**
  - Medicare pays a percentage-fee billing agent only when the money lands in the provider's account (S008).
  - The federal anti-kickback law carries up to $100k in fines and 10 years in prison (S010).
  - The government's watchdog (OIG) has said percentage billing fees raise upcoding risk (S006).
  - HIPAA contracts (BAAs) are mandatory for anyone handling patient data (S011).

**How the money flows (landscape economics)**
- **Billing:** small-practice billing charges 4–10% of collections, most commonly 5–7% (S001, S002, S025, S037). Offshore firms start at 2.99% (S026).
- **Credentialing:** about $99 per insurer application offshore (S026), and some billing vendors include it free (S001).
- **Prior authorization burden:** practices handle 40 per physician per week, taking 13 staff hours (S036).
- **Scale players earn thin margins:**
  - Henry Schein (supplies): 31% gross, 5.6% operating (S018).
  - Privia (physician management): 1.6% operating (S017).
  - ModivCare (medical transport broker): lost money and filed Chapter 11 in August 2025 (S021).

**Top 3 candidates (all figures are my estimates unless graded)**

*T08-001 Credentialing and insurer enrollment for newly independent clinicians (counselors, social workers, therapists, NPs)*
- **Economics:** a $1,200 package (6 insurers at $200) minus $450 of labour and $150 to win the client leaves about $600. Maintenance at $75/month adds about $62 each.
- **Volume needed:** about 10 new clients a month for $5k/month owner profit.
- **Leads:** CMS publishes weekly files of newly registered providers with practice phone numbers. One week showed 238 new Illinois providers (S046).
- **$1k test:**
  - Day 1: pull Illinois leads from the weekly file.
  - Week 1: make 200 contacts offering $149 per insurer.
  - Month 1: reach 5 paying clients and $3k booked.
  - Day 90: 12 or more clients at under 5 hours per application.
  - Kill if fewer than 3 clients by day 60.

*T08-002 Billing for small outpatient practices (physical therapy, behavioral health, chiropractic), structured to fit the Illinois rule*
- **Economics:** a clinic collecting $60k/month pays 6% ($3,600); after about 45% labour that leaves roughly $1,900/month. Winning a client costs about $1,500, recovered in under a month.
- **Volume needed:** about 6 clients for $5k/month; 55 for $50k/month.
- **$1k test:** offer free 90-day audits of denied and underpaid claims to 30 practices. Continue at 2 or more signed contracts at 5.5% or more within 90 days; kill if none after 10 audits.

*T08-003 Clinical-trial patient pre-screening for community research sites.* This is where his research background is a real advantage.
- **Local demand:** 1,066 industry-funded recruiting trials list Chicago; 30 list Champaign, including AstraZeneca, Pfizer and Amgen trials (S039).
- **Economics:** a $150 fee per qualified referral minus about $80 of ads and screening time leaves about $70, so about 80 referrals a month are needed for $5k/month.
- **$1k test:** 40 site pitches, one pay-per-referral pilot, $600 of ads approved by the site's ethics board (IRB). Continue if ad cost is no more than half the fee; kill if no pilot after 40 pitches.

**Failure and survivorship evidence**
- ModivCare's bankruptcy, the voided Illinois billing contracts, and Owens & Minor's $1.1B net loss in 2025 (including the distribution business it sold).
- Aspen Dental's consumer-protection settlements in three states (S041).
- Published med-spa averages count only surviving spas (S032).
- BLS flags AI coding tools as a threat to coding jobs (S016), and federal rules require insurers to automate prior authorization by 2027 (S014).

**Biggest surprise:** before the 2009 law change, standard percentage billing contracts were unenforceable in Illinois. The statute's possible 2027-01-01 repeal date is unresolved.

**Biggest uncertainties (not verified)**
- Real prices for trial recruitment.
- Whether therapist networks such as Headway, Alma and Grow Therapy offering free credentialing shrink the T08-001 market.
- Whether billing companies need an Illinois collection-agency licence.
- What small billing companies sell for.
- The full Carter-Shields holding (opinion not read).
