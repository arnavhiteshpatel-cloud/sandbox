# C02 deep-dive analyst summary

> Compiled by the coordinator from the team agent's final hand-back(s). Team agents could not write
> .md files in this environment, so this condensed report is the team's narrative; the full structured record is
> in opportunities.jsonl and sources.jsonl in this folder. Source ids refer to this folder's sources.jsonl.

## C02 benchmark (UGC / AI-video ad creative): weaker than the teams said; the blind scorers' ranks are fair

The deliverables are written to `/home/user/sandbox/atlas-60m/research/deep_dives/C02/`:
- `deep_dive.json`: every schema key, plus the extra keys `head_to_head`, `higgsfield_specific`, `rank_fairness_check`, `founder_question_answer` and `unverified_or_failed_fetches`.
- `model_spec.json`: all required parameters with p/b/o values. I test-built it with `tools/build_model.py` and it builds without errors.
- `sources.jsonl`: 35 sources, C02-S001 to S035. Every C02 source id cited in the deep dive resolves.
- `prospects.csv`: 20 real DTC brands. Each website was checked with a live fetch on 2026-12-05. Headquarters are marked U where the site doesn't state them. I did not check each brand's ad spend; that should be checked in the Meta Ad Library before any outreach.

I did not use Upwork or any personal-account connector. I treated T09's Upwork-based figures as grade D and left them out of the economics.

**Verdict vs teams: weakened. Blind ranks 37, 40 and 42 of 76 with $35–50k year-3 income: fair.**
- T10-001 and T09-003 are really one business, so I merged them into a single best version: a hybrid studio built on real creators plus disclosed AI, compliance first.
- In the standard model, base year-3 owner earnings (before paying the founder anything) come out at about **$30k (grade E)**. That assumes he stays premed at about 15 hours a week. Pessimistic is about $4k and optimistic about $315k.
- After charging a $70k market wage for his time, base profit is about $0. It is a part-time job, not an asset.
- The teams' base figures ($120k for T10-001, $90k for T09-003, $70k for T09-006) are not supported.
- T09-006, TikTok Shop affiliate management, is ranked too generously. I would put it around 50 of 76:
  - its pricing and fees could not be retrieved (TikTok Shop pages returned 401 or were empty);
  - the evidence is grade D;
  - it depends on a single platform.
- TikTok's US joint venture was formed on 2026-01-22 according to Wikipedia (grade D). That lowers the risk of a US ban, but not the risk of policy changes.

**What decides it is client churn, not price or margin.**
- Retainers in this market are month-to-month: Icon, Superside Teams, Billo managed.
- The best public tenure figure is Adcrate's self-reported 12 months, and that is for $10k+ clients.
- The number of clients a studio can hold levels off at new clients per month divided by monthly churn. At about 10% a month churn and about 0.5 new clients a month, that is about 5 clients.

**The numbers that matter most:**
1. **Production prices are fixed by others (C).**
   - Icon: $1,000 a month for 6 human-made ads, explicitly "no AI / 100% real". Icon originally launched as "The AI Admaker".
   - Per-video prices: Billo from $99, soona $89–259, Insense from $100 plus a 7–20% fee.
   - Retainers above that: Insense $2,800–3,500 for 6–8 ads, Superside from $6k a month, Creative Milkshake $7–50k, Adcrate $10k+ plus a share of ad spend.
2. **Client tenure is unknown (U), and the model assumes 10% a month.**
   - Across agencies generally, 62% of clients stay two years or more (AgencyAnalytics 2026, B). That sample skews towards SEO and PPC agencies, not ad-creative studios.
3. **Generation is cheap and keeps getting cheaper (C).**

   | Route | Price per second of video |
   |---|---|
   | Google Gemini Omni 1.2 Flash, 1080p | $0.104 |
   | Runway Gen-4.5 | $0.19 |
   | Veo 3.1 via Luma | $0.32–0.42 |
   | Higgsfield Seedance 2.5, 1080p, monthly plan | about $0.79 (team said $0.45) |
   | Same, annual plan | about $0.40 |

   - Sora's consumer app was discontinued on 2026-04-26 and its API on 2026-09-24 (A). The team had not established the app's status.
4. **Compliance is real and can be checked (A).**
   - The FTC rule on fake reviews and testimonials (16 CFR 465.2) bans synthetic or misrepresented testimonials.
   - The FTC Endorsement Guides make an ad agency potentially liable as an intermediary (§255.1(f)).
   - The civil penalty is **$53,088 per knowing violation** (16 CFR 1.98(d)). The team had this as unverified.
   - New York's synthetic-performer disclosure law (GBL 396-b) fines $1,000 for a first violation and $5,000 after.
   - TikTok's ad policy: AI-generated content that isn't disclosed "will be rejected or restricted" (C). This is new versus the team.
   - Meta's 2026-12-02 rule removes unlabeled realistic AI content from recommendations, but it covers organic posts. I could not confirm a general AI-disclosure rule for Meta ads (U).
5. **Competitor count (A):** BLS QCEW 2024 counts 39,052 advertising-agency establishments in the US, 93,903 marketing-consulting establishments, 1,459 agencies in Illinois and 5 in Champaign County. The local market is irrelevant; this business is national and remote.

**Head-to-head against a generic recurring B2B service** ($2k a month retainers, 85–95% annual retention), run through the same model with the same founder sales capacity:

| Owner earnings | UGC/AI studio | B2B service |
|---|---|---|
| Year 3 | $30k | $122–144k |
| Year 3, if B2B sales are a third slower | $30k | $70k |
| Year 5 | $25k | $297k |
| Year 10 | about $17k | about $1.46M |
| Active clients at end of year 5 | 13 | 40 |

- **Capital:** a hired seller adds about $150k of lifetime gross profit in the studio versus about $700k+ in the B2B service. In the studio, extra capital props up a business that keeps losing clients; in the B2B service it adds to returns.
- **Exit value at year 5:** about $0 for the studio, which depends on the founder, versus roughly $0.8–1.4M for the B2B service at 3–5x EBITDA (E/D).
- **The studio's only advantages:** first revenue in 1–3 months and cheap validation.

**Higgsfield specifically**
- **What it adds:**
  - one subscription to many third-party models (Seedance, Kling, Veo 3, Nano Banana), with presets;
  - unlimited image generation on annual plans;
  - Speak avatars.
- **What it doesn't add:**
  - no model of its own, so no edge: competitors and clients can buy the same $30–129 plan;
  - per second it costs about 4–8x direct access on the monthly plan, about 4x on annual;
  - no IP indemnity except on Enterprise: the user indemnifies Higgsfield, and it disclaims non-infringement (Terms §12–13, updated 2026-10-23);
  - client inputs and outputs may be used for training unless on Enterprise, which matters for unreleased products;
  - it can suspend accounts "immediately and without notice";
  - refunds only within 7 days;
  - 19% one-star reviews on Trustpilot (D).
- **Recommendation:** at most an optional tool, kept only if the week-1 benchmark shows it saves more editing time than it costs. Never market the business as "Higgsfield-based production".

**Answer to the founder's question**
- **UGC/AI ads:** fine as a part-time cash and skills business, realistically $2–5k a month while in school. Not attractive as the main path to $60M.
- **Higgsfield-based production:** no.
- **E-commerce services (TikTok Shop affiliate management):** weaker still.
- **Owning a brand:** a separate question I did not assess. These creative skills would help there.

**$1,000 test ($999 itemised):**
- **Spend:**
  - $100 in generation credits;
  - $59 optional Higgsfield Plus for the benchmark;
  - $200 for 2 real-creator clips;
  - $40 for editing and voice tools;
  - $90 for cold-email setup;
  - $360 reserve for delivering pilots, spent only once a pilot is paid;
  - $150 Illinois LLC fee (fee is my estimate), filed only after the first payment.
- **Sales plan:** about 1,200 personalised touches over 90 days, each with a short video teardown of one of the brand's live ads, selling $950 paid pilots.
- **Continue** if by day 90 there are:
  - at least 3 paid pilots;
  - at least 2 retainers of $2,500+, with the first one renewed;
  - at least 1 in 3 pilot concepts at or above the client's own ads;
  - delivery of 5 hours or less per concept;
  - gross margin of 50% or more.

  Then re-check at month 6 that churn is 8% a month or less.
- **Kill** if any of these happens:
  - no paid pilot after 600 touches and 15 calls;
  - the first 2 retainers cancel within 3 months;
  - delivery takes more than 6 hours per concept;
  - gross margin falls below 45%.
- **Pivot** if calls happen but at most 1 pilot sells, or if 0 of 3 pilots become retainers: move to a recurring B2B service with contractual retention.

**Biggest risk:** client churn, which no public source measures for small-brand creative retainers. A 90-day test can't measure it either; the month-6 renewal data is what will settle it.

**Fetches that failed (all logged in the JSON):**
- the Census CBP and Nonemployer APIs now require a key, so I used BLS QCEW counts instead;
- Kling's own price page;
- TikTok Shop fees and partner-programme rules;
- Meta's general ad AI-disclosure rule;
- agency exit multiples from FE International and Capstone;
- #paid, whose pricing is not public.

The Illinois LLC fee, the Illinois biometric privacy law (BIPA) and CAN-SPAM were not re-fetched and are labelled U.
