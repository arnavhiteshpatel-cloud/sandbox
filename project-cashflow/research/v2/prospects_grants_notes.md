# Grant-consultant prospects for white-label funder reports: notes

Checked 2026-11-28. This was research only: no one was contacted, and no forms, applications or sign-ups were submitted.
Data file: `prospects_grants.jsonl` (37 records, sorted by fit_score). The best 20 records include an `outreach_draft`.

## Method
- **Scope.** I looked for small US grant consultancies and freelancers (solo to about 20 staff) with public evidence of at least one of three things:
  - (a) they deliver prospect or funder research, or grant calendars;
  - (b) they hire contractors;
  - (c) they publish prices for research.
- **Excluded firms.** The 8 grant consultancies already in `prospects_advisory.jsonl` are left out: BrainWaves, The Wilkinson Firm, Think and Ink, AM Crawford, Prestige Management, Pinnacle Consulting Group, Resurgens Impact and Keturah Parker. Large firms and competitors are used only as price evidence: Smarter Good (team of 70), Hanover Research and Grants Office.
- **Discovery sources:**
  - 25 WebSearch calls.
  - The AFP Greater Arizona *Consultants' Directory 2026* PDF.
  - The City of Boulder grant-writer list.
  - The Santa Barbara Grant Writers List, a Google Sheet linked from The Write Team's site.
  - The NIU NICNE consultant directory (Illinois).
  - An Association of Consultants to Nonprofits (Chicago) profile.
  - Idealist consultant, recruiter and job pages.
  - Thumbtack listings and firms' public Jotform intake forms.
  - A Community-Centric Fundraising consultant rate sheet (Google Sheet, Sept 2024).
- **Verification.** Each firm's own pages were fetched with curl, or with WebFetch where curl was blocked. Quotes are copied from the fetched text. Contact channels are copied exactly from the firm's own site. Emails that appear only in third-party directories (AFP PDF, ACN, Boulder list) were not used as `public_contact`. Named addresses were not built from patterns such as Communication Mark's "replace info with first name".
- **Sources I could not use:**
  - Blocked or gated: the GPA consultant directory (403), the GrowthZone directories of the Association of Nonprofit Specialists and Arizona Impact for Good (Cloudflare), BBB (403), Gusto job pages (403), and the NC Center for Nonprofits business finder (login).
  - Forbes Funds (Pittsburgh) timed out.
  - The Puget Sound Grantwriters freelance directory loads through a MembershipWorks widget. I did not scrape it, so it is worth checking by hand.

## Counts
| Evidence class | n |
|---|---:|
| explicit-contractor-hiring | 5 (fundRISING, HC Growth Strategies, Hayse Group, The Word Woman, Fox Advancement) |
| established-purchasing-behavior | 4 (Aurora Grants uses contractor writers; DH Leonard pays for FDO and GrantStation; Santicola teams with outside writers; Joyful partners with another LLC) |
| credible-prospect | 24 |
| speculative-target | 4 |
| open-paid-assignment / explicit-outsourcing-requirement / existing-budget | 0 |

- **Fit score:** 4 firms at 5, 11 at 4, 16 at 3, 5 at 2 and 1 at 1.
- **Contact channel:**
  - 10 have a generic business email (info@, admin@, support@).
  - 9 have a named or Gmail address published on their own site.
  - 13 have only a form or a booking calendar.
  - 5 have only a platform profile (Idealist, Thumbtack or ACN) or no channel.
- **Geography:** CA 7, AZ 5 (plus Summit, which is expanding into AZ), TX 4, IL 3, MN 2, PA 2, MD/DC 2, CO, NC, NY, TN, DE, NV/NM, GA/OH, and 5 not stated (Joyful, Capacita, Grants Collective, GrantWin, and DH Leonard, which is a remote team).
- **Firms that sell a standalone research report:** Fund It Forward, Get Fully Funded, Granting Growth, Boyd Grants, Bookworm, Remote Professional Grant Writers, GrantWin, Krista Kurlinkus, Capacita and Communication Mark. These are the clearest resellers of a white-label report.

## Price evidence: what consultants charge clients for prospect research
| Seller | What | Price | Source |
|---|---|---|---|
| Get Fully Funded (Alcoa, TN) | Written grant research report, about 10 foundation matches, plus a review call | **$800** ($200 deposit) | getfullyfunded.com PDF (uploaded 2019, so it may be outdated) |
| Remote Professional Grant Writers (Frisco, TX) | Grant research package | **from $750** | Thumbtack listing |
| Granting Growth LLC (DE) | Prospect research report, 5–10 opportunities with an assessment of each | **from $500**; $100/hr | own site |
| Raise the Bar Consulting (Tucson, AZ) | Grant-writing retainer that "include[s] prospecting and the creation of a 12-month calendar of leads" | **$2,000–6,000/month**; projects $2,500–25,000+ | /pricing (WebFetch) |
| Smarter Good (SF; large, not a prospect) | Prospect research and pipeline, up to 100 funders, 8–12 weeks | **from $4,500**; ongoing research from $4,000/mo | own site |
| Unnamed Long Island, NY firm (516 number) | "Grant Research & Help Desk" annual membership with a custom grant list | **$1,000/yr** | public Jotform 231178442803050 |
| Purple Mama Educational Consulting (TX) | Research/consulting | $75/hr | own site |
| Ensoterra (OR) | Hourly, small orgs, sliding scale | $80/hr | own site |
| Boulder city list (CO freelancers) | Grant research and writing | $50–125/hr | bouldercolorado.gov |
| Community-Centric rate sheet (2024) | Consultant retainers that include prospecting or grants calendars | $1,050–6,000/mo; $40–175/hr | Google Sheet |
| Earlier v2 research | Grants Office prospecting report $3,000; Upwork catalog research $150–600 | — | pricing_validation.jsonl |

- **Labour benchmark:** fundRISING pays a contractor **$50/hr** (100–120 hrs/month) to research and evaluate funding opportunities and maintain pipelines. Similar research-capable contract roles pay $35–100/hr (Pinnacle $35–45; Think and Ink $50–100, per the advisory file).
- **Read:**
  - Consultants resell a 10–40-funder research report for **$500–800+**, or bundle it into retainers of $2k–6k/month.
  - Their own labour for it is roughly 5–10 hours at $50–100/hr, or **$250–1,000**.
  - At $99 for the first report and $150 after, the wholesale report costs 15–30% of what they bill. That is a real margin for resellers and real time saved for retainer firms.
  - No consultant publishes what they would pay a data vendor; that price is still unvalidated.

## Top 10 (reasoning)
1. **fundRISING (DC metro), fit 5.**
   - This is the only open, paid contract role found for exactly this work. It pays $50/hr for 100–120 hrs/month to "research and evaluate foundation, corporate, and government funding opportunities" for 8–12 clients using Instrumentl and GrantWatch.
   - It is time-sensitive: priority review closes Nov 30 and the deadline is Dec 11, 2026.
   - Caveat: the role also covers coordination and QC, so we would replace only part of it. Their business contact is a booking link or LinkedIn; hiring@ is for applications.
2. **Summit Grant Strategies (CO, expanding into AZ), fit 5.**
   - Prospecting and a 12-month calendar are part of every engagement. They are entering Arizona, where our existing 990-PF sample applies directly.
   - A generic admin@ email is published.
3. **Fund It Forward (GA/OH), fit 5.**
   - They sell a standalone "Grants Research Report" whose promised fields (similar organisations funded, total annual giving, how to apply) are 990-PF fields.
   - The founder's email is on the team page.
4. **Aurora Grants & Consulting (Houston, TX), fit 5.**
   - "Our grant writers are independent contractors", so they already buy outside labour.
   - They pay for foundation databases and sell funding research on a one-off or ongoing basis. Texas is a large foundation state.
   - The only channel is the contact form.
5. **Boyd Grants (Conroe, TX), fit 4.**
   - Prospect research is a productised engagement of about 8 weeks with its own intake form. The founder is GPC-certified, and info@ is published.
   - The firm runs "The Grant Builder Collective", which may also be a channel to other grant writers.
6. **Raise the Bar Consulting (Tucson, AZ), fit 4.**
   - Prospecting and the 12-month calendar are bundled into $2k–6k/month retainers, so research time is unbilled overhead. The firm is AZ-focused.
   - No generic email is on their site.
7. **JAM Nonprofit Consulting (Phoenix, AZ), fit 4.**
   - A solo GPC whose first-listed service is "Grant Prospect Research". The Arizona sample is directly relevant, and there is a direct email.
8. **HC Growth Strategies (formerly Hozhonigo; NV/NM), fit 4.**
   - They actively recruit contractors for "Grant research, writing, and editing" into a talent portfolio, and deliver prioritised opportunity lists.
   - The client mix is federal- and tribal-heavy, which lowers the foundation share.
9. **Get Fully Funded (TN), fit 4.**
   - Published $800 research report with about 10 foundation matches. A $150 wholesale input leaves them a large margin.
   - The price is from a 2019 PDF.
10. **Krista Kurlinkus LLC (N. Illinois), fit 4.**
    - Their 4-day Funder Search & Evaluation intensive promises 20+ funders and a 12-month calendar, and pre-qualifies funders "by comparing their past grant recipients" (our method). info@ is published.
    - She also teaches about 11,000 grant-writing students, a possible referral channel.
    - Risk: the AI-forward team may build this in-house.

Honourable mentions: DH Leonard (pays for FDO and GrantStation; remote team; form only), The Write Team (built a 34-funder Santa Barbara tracker, which fits the monthly tracker), Hayse Group (hired a contract writer whose duties included prospect research), and Communication Mark (sells "Targeted Prospect Research").

## Caveats
- Hiring evidence for Hayse Group, The Word Woman and GrantWin comes from search snippets of listings that are now unpublished or blocked. It is dated or undated as noted in the file.
- Size is unverified for most firms. Fox Advancement, Grants Plus and Kim Joyce & Associates are probably at or above 20 staff. Kim Joyce explicitly says it does not hire outside contractors.
- Several firms (Krista Kurlinkus, GrantWin, Grants Plus) already have their own research staff or AI tooling. Pitch them on overflow capacity and filing-level evidence, not on access to data.
- No firm publishes what it would pay a data vendor; the $99/$150 wholesale price is still unvalidated.
- The outreach drafts promise no awards and disclose that the work is AI-assisted and human-checked. They state there are no prior clients and include an opt-out line.
