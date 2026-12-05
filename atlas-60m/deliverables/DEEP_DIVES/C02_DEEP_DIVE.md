# C02: UGC / AI-video ad-creative businesses: compliance-first hybrid (real-creator + disclosed AI) creative-testing studio for DTC brands (T10-001 + T09-003 merged), with TikTok Shop affiliate management (T09-006) assessed as an add-on

_Compiled by the coordinator from the deep-dive analyst's structured output (deep_dive.json) because analysts could not write prose files in this environment. Grades: A primary, B association/research, C press/company, D forum/listing, E estimate, U unknown. Source ids refer to research/deep_dives/C02/sources.jsonl and deliverable 14._

## Analyst's summary (verbatim hand-back)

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

## Verdict vs team view

weakened

## Why

Team base year-3 owner income ($120k T10-001, $90k T09-003, $70k T09-006) is not supported. Rebuilt in the standard model with public prices, base year-3 owner SDE is ~$30k (E) for a founder who stays premed (15 h/week), and the business earns ~$0 above a $70k market wage. The cause is structural: creative retainers are month-to-month (Icon, Superside, Billo managed) and the best-documented tenure is ~12 months at a $10k+ agency (Adcrate, self-reported), so at ~10%/month churn steady-state clients = new clients per month / churn = ~5. The blind scorers' ranks 37/40/42 of 76 and $35-50k income are FAIR for T10-001 and T09-003 (my base $30k, upside $150-300k if he goes full-time and retention is >=12 months). T09-006 (TikTok Shop affiliate management) is ranked too generously: pricing unpublished (U), single-platform dependence, evidence grade D; I would place it ~50/76. Compared head-to-head with a generic recurring B2B service at 85-95% annual retention, the same sales effort produces ~4x the year-3 and ~12x the year-5 owner earnings and a sellable asset. Answer to the founder: UGC/AI ads is an acceptable part-time cash-and-skills business ($2-5k/month while in school), not attractive as the primary $60M vehicle; Higgsfield-based production adds nothing defensible; TikTok Shop/e-commerce services are weaker still.

## Business model

Sell DTC/Shopify brands that already spend $20k-$300k/month on Meta and TikTok a month-to-month creative-testing retainer: each month deliver 8 (Test, $2,500) or 16 (Scale, $4,500) new ad concepts x 3 hooks, built from 2-4 real-creator UGC clips bought from public marketplaces (soona $89-259, Billo $99+, Insense $100+), disclosed AI B-roll/variants (Google Omni 1080p ~$0.10/s, Luma/Runway/Higgsfield as alternatives), contract editors, and a written testing plan and readout of hook rate, CTR and CPA versus the client's control ads. Every contract carries a compliance schedule: no synthetic person presented as a customer (16 CFR 465.2, 255.2(c)), AI performers disclosed (NY GBL 396-b; TikTok AIGC label), written likeness/usage releases. Win clients by founder outbound: find brands in the free Meta Ad Library, send a 2-minute Loom teardown of one live ad, sell a $950 paid pilot (4 concepts x 3 hooks) credited to month 1 of a retainer. Founder does strategy and QA for up to ~3-4 clients; beyond that hire contract strategists (~6 clients each). TikTok Shop affiliate management is offered only as an add-on to existing clients already live on TikTok Shop.

## Ideal customer profiles

| name | firmographics | pain | budget_evidence | source_ids |
|---|---|---|---|---|
| Low-claim Shopify DTC brand (food, home, accessories) | US/Canada Shopify brands ~$2-20M revenue, 5-50 staff, 20-200 active Meta ads, $20-150k/mo paid social; founder or head of growth buys creative. 85,147 Shopify Plus domains globally and 1,358,312 US Shopify stores (Store Leads, C) | Creative fatigue; needs 10-30 new concepts/month; in-house editors uneven; human UGC marketplaces deliver raw clips not tested ads | Competitor price points brands already pay: Icon $1,000/mo for 6 human ads; Billo managed $2,000/mo + videos; Insense $2,800-3,500 per 6-8 ads; Superside Teams $6k+/mo; Creative Milkshake $7-50k/mo; Adcrate $10k+ | ["C02-S030", "C02-S022", "C02-S018", "C02-S020", "C02-S024", "C02-S025", "C02-S023"] |
| Claims-sensitive health/beauty/supplement DTC brand | Skincare, oral care, supplements, functional food brands $1-30M revenue running UGC-heavy ads; regulatory exposure on structure/function, cosmetic-vs-drug and 'non-toxic'/green claims | Creators improvise claims; platform rejections (Meta health & wellness policy; TikTok misleading-content policy) and FTC exposure ($53,088 per knowing rule violation) | Same retainer market; compliance angle supports a $300-500/month premium (E, untested) | ["C02-S015", "C02-S016", "C02-S012", "C02-S010"] |
| Media-buying agency needing white-label creative overflow | US performance agencies (part of 39,052 advertising-agency and 93,903 marketing-consulting establishments, QCEW 2024) managing Meta/TikTok spend for DTC clients | Clients demand creative volume; agencies lack editors/strategists | Icon sells 'Agency Whitelabel' at volume pricing; Insense Agency plan $640-800/mo + 7% fee; white-label margins thin (~25%, team E) | ["C02-S027", "C02-S029", "C02-S022", "C02-S019"] |

## Initial offer

Paid pilot $950 (4 concepts x 3 hooks, 10 business days, credited to month 1). Retainer tiers: Test $2,500/mo (8 concepts x 3 hooks, 2 real-creator clips), Scale $4,500/mo (16 x 3, 4 real-creator clips), month-to-month after a 90-day initial term. Optional TikTok Shop affiliate add-on $750-1,000/mo for existing clients (pricing U). Guarantee: no synthetic customer testimonials, disclosed AI performers, written releases for every real face/voice.

## Pricing

**Our price:** $950 pilot; $2,500-4,500/mo retainer (base model blend $2,800/mo)

**Rationale:** Sits above Icon's $1,000 for 6 human ads and Billo/soona per-clip floors ($89-99) because it sells tested concepts + hooks + readout, and below Superside ($6k+), Creative Milkshake ($7k+) and Adcrate ($10k+). Production alone cannot be priced above ~$100-170 per finished ad because Icon and Billo set public anchors.

### Competitor prices

| competitor | price | source_id | grade |
|---|---|---|---|
| Icon | $1,000/mo for 6 human UGC ads filmed & edited ('no AI / 100% real') | C02-S022 | C |
| Billo | From $99 per 15s video; packs $1,000/10, $2,500/28, $5,000/57; managed from $2,000/mo + video costs | C02-S018 | C |
| Insense | UGC from $100/video; platform $400-650/mo + 7-20% fee; managed $2,500/mo excl. creators; $3,500 for 8 videos or $2,800 for 6 ads | C02-S020 | C |
| soona UGC (absorbed Trend) | $89-259 per video, no commitment | C02-S021 | C |
| Superside | Pro from $499/mo + per-task; Teams from $6k/mo, month-to-month | C02-S024 | C |
| Creative Milkshake | From $7,000; typical $7,000-50,000/mo | C02-S025 | C |
| Adcrate | $10k minimum + % of spend; 90-day term then month-to-month | C02-S023 | C |
| #paid | No public pricing (creators set rates) | C02-S026 | C |


## Market evidence

### Counts

| geo | metric | value | source_id | grade |
|---|---|---|---|---|
| US | Advertising agency establishments (NAICS 541810, private, 2024 avg) | 39,052 estabs; 214,674 employees; avg pay $128,662 | C02-S027 | A |
| Illinois | Advertising agency establishments (541810) | 1,459 estabs; 13,633 employees | C02-S027 | A |
| Champaign County IL | Advertising agency establishments (541810) | 5 estabs; 22 employees | C02-S027 | A |
| US | Marketing consulting establishments (541613) | 93,903 estabs; 319,916 employees | C02-S029 | A |
| US | Motion picture & video production establishments (512110) | 25,298 estabs | C02-S028 | A |
| US | Live Shopify stores | 1,358,312 (of 3,416,423 global), updated 2026-11-27 | C02-S030 | C |
| Global | Shopify Plus domains (proxy for $1M+ revenue brands) | 85,147 | C02-S030 | C |
| Global | Competing self-serve AI ad tools / marketplaces | Dozens (Creatify, Arcads, MakeUGC, Captions, Topview, Pika, HeyGen, Synthesia; Higgsfield 30M+ users, $700M run-rate per team source T10-S004) | C02-S001 | C |

**Notes:** Demand is not the constraint: tens of thousands of brands buy ad creative and the free Meta Ad Library exposes every live advertiser. Supply is effectively unlimited: 39k agency establishments plus nonemployer freelancers (not counted; Census CBP/NES API now requires a key, fetch failed), marketplaces with 1,288+ (Icon) to 5,000+ (Billo, team source) creators, and free platform generative tools. Champaign has no local market of relevance (5 agency establishments); the business is national and remote. Number of competing 'UGC/AI creative studios' specifically is U (no directory); treat as thousands.


## Competitors

| name | pricing | positioning | weakness | source_id |
|---|---|---|---|---|
| Icon | $1,000/mo for 6 human ads | Pivoted from 'The AI Admaker' to '100% real' human UGC; $30M+ raised; 200+ editors | Volume template output; partner copy makes unsubstantiated claim 'AI UGC is illegal as of June 9, 2026' | C02-S022 |
| Billo | $99+/video; managed $2k+/mo | Self-serve human UGC marketplace | Raw clips; brand does strategy/testing | C02-S018 |
| Insense | $400-800/mo platform + fees; managed $2.5k+/mo | Creator marketplace + managed service | Platform fees 7-20%; quarterly auto-renew | C02-S019 |
| soona (incl. former Trend) | $89-259/video | Low-price human UGC + product photo | Trend wound down after acquisition - commoditised | C02-S021 |
| Superside | $499/mo Pro; $6k+/mo Teams | AI-agent + human creative subscription | Generalist; above small-brand budgets | C02-S024 |
| Creative Milkshake | $7-50k/mo | Performance creative agency | Out of reach for <$50k/mo spenders | C02-S025 |
| Adcrate | $10k+ + % spend | Hybrid AI/human performance creative at scale (2,241 concepts/month) | Only $100k+/mo spenders | C02-S023 |
| Self-serve AI ad tools (Creatify, Arcads, MakeUGC, HeyGen, Higgsfield) | $10-150/mo | Brand makes AI ads itself | No strategy; AI-actor 'testimonial' use creates 16 CFR 465 / NY 396-b exposure for the brand | C02-S001 |
| Meta / TikTok native generative tools | Free | Automated variants inside ad managers | Variations of existing assets, not new angles | C02-S014 |

## Customer acquisition

### Channels ranked

| channel | why | cost_per_month | expected_conversion | grade |
|---|---|---|---|---|
| Founder cold email + Loom ad teardown to brands found in Meta Ad Library | Free prospect discovery; proof-of-work replaces credentials; age invisible | $45-90 (domain/inboxes/warm-up) (E) | ~400-600 touches -> 8-15 calls -> 1-2 paid pilots -> ~50% to retainer (E; no public DTC cold-email benchmark found - U) | E |
| Partnerships with media buyers / small performance agencies (white-label or referral 10-15%) | They already hold the budget relationship; creative is their bottleneck | $0 cash; referral fee 10-15% of first 3 months (E) | 1 active partner per ~30 approached; 0.3-0.5 clients/month per active partner (E) | E |
| X/LinkedIn public teardowns of live ads (content) | How Adcrate/Icon-type shops acquire; compounds slowly | $0; 3-4 h/week | Inbound unlikely before month 6 (E) | E |
| Upsell existing clients (TikTok Shop affiliate add-on, Scale tier) | Only cheap expansion revenue available | $0 | 20-30% of clients take an add-on (E) | E |
| Paid ads for the agency itself | Incumbents compete for the same audience; CAC unknown | not recommended < proof | U | U |

### Funnel

**Touches per week:** 100

**Reply or connect rate:** 3-6% (E/U)

**Meeting rate:** 1.5-3% of touches (E)

**Close rate:** 15-25% of meetings to paid pilot; 40-50% of pilots to retainer (E)

**Cycle days:** 14-45

**Grade:** E

**Notes:** Team T09/T10 funnels were estimates; T09's Upwork-derived figures are grade D and excluded. No public conversion benchmark for cold outbound to DTC founders was retrievable (U). At 100 touches/week, expect ~0.5-1 new retainer per month in base.



## Regulatory assessment

| requirement | authority_or_statute | founder_can_do_at_19 | cost_usd | source_id |
|---|---|---|---|---|
| No fake or misrepresented consumer testimonials (AI 'customers', actors posing as users, creators who never used product) | 16 CFR 465.2(a)-(b) (FTC Consumer Reviews and Testimonials Rule) | yes | 0 | C02-S010 |
| Agency liability as intermediary; 'actual consumers' must be real or disclosed; material connections disclosed | 16 CFR 255.1(f), 255.2(c), 255.5 (FTC Endorsement Guides) | yes | 0 | C02-S011 |
| Exposure size: civil penalty for knowing rule violations | 16 CFR 1.98(d): $53,088 per violation (15 U.S.C. 45(m)(1)(A)) | yes | 0 | C02-S012 |
| Conspicuous disclosure of AI synthetic performers in ads (actual knowledge); $1,000 / $5,000 penalties | NY GBL 396-b (S8420-A, Ch. 617 of 2025, effective ~2026-06-09) | yes | 0 | C02-S013 |
| Label AIGC in TikTok ads or ad is rejected/restricted | TikTok Ads Policy - Misleading and False Content | yes | 0 | C02-S016 |
| Meta: no deceptive commercial practices; health claim limits; unlabeled realistic AI organic content loses recommendations from 2026-12-02 | Meta Advertising Standards; Meta AI labelling update | yes | 0 | C02-S014 |
| Likeness/voice consent and digital-replica contracts (TN ELVIS Act; CA AB 2602/1836); Illinois BIPA if face/voice prints are captured for avatars (740 ILCS 14 - text not fetched, U) | Tenn. HB2091 (2024); Cal. AB 2602/AB 1836; 740 ILCS 14 | yes | 300 | T10-S018/T10-S044 (team sources, not re-fetched) |
| Health/supplement/cosmetic claim substantiation (FTC Health Products Compliance Guidance; FDA cosmetic vs drug; DSHEA structure/function) | FTC Act s.5/s.12; FD&C Act (not re-fetched this session, U) | needs partner | 0 | U - client supplies substantiation; founder must not invent claims |
| CAN-SPAM for cold email (accurate headers, physical address, opt-out) | 15 U.S.C. 7704 (not re-fetched, U) | yes | 0 | U |
| Business entity and contracts (age of majority 18; can contract at 19); Illinois LLC filing fee | Illinois Secretary of State (fee not verified this session, E ~$150) | yes | 150 | U |
| Media/professional liability (E&O) insurance and capped liability in contracts - AI tool vendors give no IP indemnity below Enterprise | Contract; Higgsfield Terms s.12-13 (user indemnifies, no non-infringement warranty); Higgsfield pricing (indemnification only Enterprise) | yes | 1000 | C02-S003 |

## Operations and fulfilment

### Steps

| step | who | hours_per_unit | tools |
|---|---|---|---|
| Angle research in Meta Ad Library + client data | Founder/strategist | 0.25 | Meta Ad Library (free) |
| Brief + script (claims checked against client substantiation) | Founder/strategist | 0.6 | LLM, compliance checklist |
| Order real-creator clips (2-4 per client/month) | Founder | 0.2 | soona $89-259, Billo $99+, Insense $100+ |
| Key frames + AI B-roll/variants (3-5 tries per usable clip) | Editor | 1.0 | Google Omni 1080p ~$0.10/s; Luma/Runway/Higgsfield |
| Voice/sound, edit, 3 hooks | Editor | 2.0 | CapCut, ElevenLabs |
| QA incl. disclosure/label check | Founder | 0.25 | Checklist |
| Client review/revision | Founder | 0.4 | Frame.io/Drive |
| Performance readout (hook rate, CTR, CPA vs control) | Founder/strategist | 0.25 | Client ad account (view access) |

### Tools

| tool | price | purpose |
|---|---|---|
| Google Gemini Omni 1.2 Flash (API) | $0.07/s 720p; $0.104/s 1080p | Cheapest primary-source video generation |
| Luma Plus/Pro | $30/mo 10k credits; $90/mo 40k (Veo 3.1 140 cr/s; Kling 4.0 1080p 79; Seedance 2.0 1080p 126) | Multi-model access |
| Runway Pro | $35/mo 2,250 credits (Gen-4.5 12 cr/s ~ $0.19/s) | Editing/Aleph, Gen-4.5 |
| Higgsfield Plus | $59/mo or $30/mo annual, 1,200 credits (Seedance 2.5 1080p 80 cr/5s) | Optional aggregator; see higgsfield_specific |
| Real-creator UGC | $89-259/clip (soona); $99+ (Billo); $100+ (Insense) | Human core of each concept |
| ElevenLabs / HeyGen / Creatify | $6-55/mo (team sources T10-S053/S012/S011, not re-fetched) | Voice, disclosed avatars |
| Cold email infrastructure | $45-90/mo (E) | Outbound |


## Unit economics

**Price per unit:** $2,800/client/month (blend of $2.5k Test and $4.5k Scale); pilot $950

**Variable cost per unit:** ~$1,190/month: editing 8 concepts x ~3 h x ~$20/h offshore = ~$500 (rate E/U: Upwork evidence withdrawn), 2 creator clips $200-300, generation credits ~$200, QA/tools ~$180

**Gross margin pct:** ~57% before strategy labour; ~30% after a $4.5k/mo strategist serving 6 clients

**Cac:** ~$400 cash + ~12-15 founder hours per client won (E)

**Ltv:** At 10%/mo churn (10-month life): ~$16k gross profit before strategy, ~$8.6k after strategist; at 5% churn double; at 15% two-thirds

**Payback months:** <1 month cash; ~2-3 months including founder time

**Grade:** E

**Notes:** Production is a commodity: Icon's $1,000/6 ads = ~$167 per finished human ad and Billo's $99 clip set the ceiling, so margin comes only from strategy and testing. Generation cost per 30s concept with 3 hooks (~40 usable seconds, 3-5 tries) ranges ~$12-20 on Google Omni 1080p to ~$95-160 on Higgsfield Seedance 2.5 1080p at monthly Plus pricing (E calc from S002/S006).


## Decision-critical numbers re-verified

| claim | team_value | verified_value | changed | source_id | grade |
|---|---|---|---|---|---|
| Higgsfield plan prices | Starter $19/270cr; Plus $59/1,200; Ultra from $129/3,000; Team $79/seat | Starter $19; Plus $59 monthly or $30/mo annual; Ultra $99 first month then $129 (or $45/mo annual); Team $60/seat monthly ($45 annual); Scale $119.99/seat | True | C02-S001 | C |
| Higgsfield cost per generated second (Seedance 2.5 1080p) | ~$0.45/s | 80 credits per 5s at ~$0.049/credit = ~$0.79/s on monthly Plus; ~$0.40/s on annual Plus | True | C02-S002 | C |
| Google video generation price | Gemini Omni 1.2 Flash ~$0.07/s 720p, $0.10/s 1080p | $0.07/s 720p, $0.104/s 1080p, $0.209/s 4K; Omni 1.1 routed to 1.2 from 2026-12-03; no Veo line on the page | False | C02-S006 | C |
| Sora status | API shut down 2026-09-24; consumer app status unverified | Consumer web/app discontinued 2026-04-26; API discontinued 2026-09-24; data deleted after export window | True | C02-S009 | A |
| Runway Gen-4.5 cost | ~$0.19/s (Pro) | Pro $35/2,250 credits; Gen-4.5 12 credits/s = $0.187/s (Max ~$0.12/s) | False | C02-S005 | C |
| Veo 3.1 / Kling 4.0 via Luma | Veo 3.1 ~$0.42/s; Kling 4.0 1080p ~$0.24/s | Veo 3.1 140 cr/s = $0.32-0.42/s; Kling 4.0 1080p 79 cr/s = $0.18-0.24/s (Pro vs Plus). Kling's own price page not extractable (U) | False | C02-S007 | C |
| Human UGC price floor | Billo $99; soona $89-259; marketplace floor $25 (JoinBrands) | Billo from $99/15s; soona $89-259; Insense from $100/video + 7-20% fee (JoinBrands not re-checked) | False | C02-S018 | C |
| Managed UGC / creative retainer prices | Icon $1,000/6 ads; Insense $3,500/8; Superside $6k+; Creative Milkshake $7-50k; Adcrate $10k+ | All confirmed. Icon is now month-to-month ($0 today, $1,000/mo after 3 days, money-back guarantee); Insense also lists $2,800 for 6 ads | False | C02-S022 | C |
| Client tenure / churn | T09: 14% of agency clients leave within a year; T10/T09 assumed 5-7 month life for DTC creative clients | AgencyAnalytics: <6 mo 2%, 6-12 mo 12%, 62% stay 2+ yrs (generic agencies, B). Adcrate claims 12-month average tenure (C). DTC creative-retainer tenure itself unverified (U); model base 10 months | False | C02-S031 | B |
| NY synthetic performer law | Disclosure required; $1,000/$5,000; effective ~2026-06-09 | Confirmed; applies to whoever creates the ad with actual knowledge; media exempt; the A version removed the 'agent or employee' wording | False | C02-S013 | A |
| FTC penalty per violation | Unverified | $53,088 per knowing violation of a trade regulation rule (16 CFR 1.98(d), for penalties assessed after 2025-01-17) | True | C02-S012 | A |
| Platform AI-label rules for ads | Meta 2026-12-02 reach penalty; TikTok/YouTube label realistic AI; paid-ad rules unverified | TikTok ads: undisclosed AIGC 'will be rejected or restricted' (new). Meta's Dec-2 rule covers organic recommendations; a general commercial-ad AI disclosure rule was not confirmed (U) | True | C02-S016 | C |
| Number of competing firms | 'Thousands' (unquantified) | US 39,052 advertising-agency and 93,903 marketing-consulting employer establishments (2024); Illinois 1,459 agencies; Champaign County 5 | True | C02-S027 | A |
| Small agency exit multiple | 2.5-4x SDE (D) / 3-6x (E) | Empire Flippers asking 2.4x and 3.6x annual profit (D, asking prices, n=2); no closed-deal data retrieved | False | C02-S032 | D |
| Year-3 base owner income | T10-001 $120k; T09-003 $90k; T09-006 $70k | ~$30k SDE (base model, founder still premed); p ~$4k; o ~$315k. Blind scorers' $35-50k is about right | True | model_spec.json (E) | E |
| TikTok US ownership risk (T09-006) | Unverified | TikTok USDS Joint Venture formed 2026-01-22 (Oracle, Silver Lake, MGX 15% each; ByteDance 19.9%). Ban risk reduced; policy and fee risk remain. TikTok Shop fees/TSP rules not retrievable (401/empty pages, U) | True | C02-S033 | D |

## The 28 research questions

**1. What is sold.** What is sold: a month-to-month creative-testing retainer: 8-16 new ad concepts x 3 hooks per month built from real-creator UGC plus disclosed AI variants, plus a testing plan and readout; $950 paid pilot as the entry point. TikTok Shop affiliate management is an optional add-on.

**2. Who pays.** Who pays: founders or heads of growth at Shopify/DTC brands spending ~$20-300k/month on Meta and TikTok (US 1.36M Shopify stores; 85k Plus domains globally, C), and secondarily media-buying agencies needing white-label creative.

**3. Why they pay.** Why they pay: ad creative fatigues, and Meta's Andromeda delivery rewards creative volume and diversity (team source T10-S051, C). In-house editors are slow or uneven. Marketplaces sell raw clips, not tested ads.

**4. Problem solved.** Problem solved: a steady supply of new, compliant, testable ad angles without hiring a $5-9k/month strategist and editors.

**5. Purchase frequency.** Purchase frequency: monthly. Competitors run month-to-month (Icon, Superside Teams) or a 90-day initial term (Adcrate). Pilots are one-off.

**6. Competitors.** Competitors: Icon, Billo, Insense, soona, #paid, Superside, Creative Milkshake, Adcrate, self-serve AI tools (Creatify, Arcads, MakeUGC, HeyGen, Higgsfield), free Meta/TikTok generative tools, and thousands of freelancers. The US has 39,052 advertising-agency establishments (QCEW 2024, A).

**7. How successful companies acquire customers.** How successful firms acquire customers: founder-led outbound using the Meta Ad Library, public content (teardowns on X/LinkedIn), partner and affiliate programmes (Icon pays partners $1,000 + 20% revshare), and referrals from media buyers.

**8. Actual market prices.** Market prices (C, all observed 2026-12-05): Icon $1,000/month for 6 human ads. Billo $99/15s video, managed from $2,000/month plus videos. Insense managed $2,500/month excluding creators, or $3,500 for 8 videos. soona $89-259 per video. Superside $6k+/month. Creative Milkshake $7-50k/month. Adcrate $10k+/month plus % of spend.

**9. Gross and net margins.** Margins (E): gross ~57% while the founder does strategy, ~30% once strategists are hired. Base-model SDE margin at year 3 is ~18% ($30k on $167k revenue); EBITDA after a market wage for the founder is ~0. AgencyAnalytics survivors report >20% operating margin for 68% of owners (B, skewed sample).

**10. Sales cycle.** Sales cycle: 2-6 weeks to a paid pilot, then 30-45 days to a retainer decision.

**11. Licences/insurance.** Licences/insurance: no licence. LLC (Illinois fee ~$150, U) and E&O/media liability insurance (~$600-2,000/yr, E). A 19-year-old can sign contracts. Compliance obligations are 16 CFR 465 and 255, NY GBL 396-b and the platforms' AIGC labels.

**12. Difficulty of establishing credibility.** Credibility: moderate difficulty. Proof-of-work (spec ads, Loom teardowns) substitutes for a track record and his age stays invisible in email, but he has no case studies until the first pilots produce numbers.

**13. Initial capital.** Initial capital: ~$700-1,000 (spec ads, credits, email infrastructure, pilot delivery reserve).

**14. Capital to scale.** Capital to scale: $10-60k of working capital for strategists ahead of revenue. Capital does not buy retention, which is the binding constraint.

**15. What $1,000 validates.** What $1,000 validates: whether brands pay $950 for a pilot from an unknown 19-year-old, whether pilot ads match the client's control on hook rate/CPA, delivery hours per concept, and the first renewal. It cannot validate 12-month retention.

**16. What invalidates.** What invalidates: no paid pilot after 600 targeted touches and 15 calls; first retainers cancelling within 2-3 months; delivery above 6 h/concept or gross margin below 45%; pilot ads consistently below the client's control.

**17. Founder hours.** Founder hours: ~13 h per client-month for strategy, QA and comms, plus ~5 h/week of outbound. At 15 h/week in term that supports 2-3 clients; summers 5-6.

**18. Can employees do it.** Can employees do it: yes. Editors and strategists are hireable (BLS median film/video editor $75,420, team source T09-S028, A). Quality control and client retention depend on the strategist, so it is not fully delegable early.

**19. Recurring?.** Recurring: nominally yes (monthly), but realised tenure is short. The best public datapoint is Adcrate's self-reported 12-month average tenure at $10k+ clients (C). Small DTC clients are likely 6-10 months (E).

**20. What stops replication.** What stops replication: very little. Tools are the same for everyone (Higgsfield, Google, Runway sell to all). Only per-client testing data, relationships and a compliance reputation are partial moats.

**21. Operational risks.** Operational risks: creator no-shows; AI tool outages, throttling and suspensions (Higgsfield Terms 16.2); client misuse of AI faces as 'customers'; IP claims on outputs with no vendor indemnity; key editor leaving.

**22. Likely bottleneck.** Likely bottleneck: founder selling time and client churn. With 10%/month churn, holding 8 clients means signing ~0.8 new clients every month indefinitely.

**23. What extra capital unlocks.** What extra capital unlocks: strategist capacity and a seller. The model shows this subsidises rather than accelerates unless churn is at or below 5%/month (see capital_ladder).

**24. Recession performance.** Recession: negative. 42% of agency churn is from budget cuts (B). Creative production is a discretionary line, and AI gives brands a cheaper DIY fallback. Lower-cost studios may gain share from $7k+ agencies, but at lower prices.

**25. Failure modes.** Failure modes: becoming a commodity production shop; pilot treadmill without retainers; founder exam-season delivery failures; a compliance incident (a client runs a synthetic 'customer'); price deflation; dependence on one or two clients.

**26. Exit.** Exit: weak. Small founder-dependent agencies sell at ~2-4x SDE, often with earn-outs (Empire Flippers asking 2.4x and 3.6x annual profit, D). Under ~$250k SDE they are often unsellable. Value accrues to tool vendors (Higgsfield valued at $5.4B on $700M run-rate, team source C), not studios.

**27. Skills built even if it fails.** Skills built even if it fails: direct-response copy and creative strategy, Meta/TikTok performance analytics, B2B outbound selling to founders, contractor management, and advertising-law compliance. These are highly transferable to running his own DTC brand or any B2B service.

**28. Can it generate capital for a larger venture.** Can it generate capital for a larger venture: only modestly. Base case is ~$20-40k/yr while a student. Its real value is the skills and a buyer network among DTC founders for a later recurring B2B service or own-brand venture.

## The $1,000 validation challenge

### Spend items

| item | usd | why |
|---|---|---|
| Video generation credits for 6 spec ads (Google Omni API pay-as-you-go and/or Luma Plus 1 month $30) | 100 | Cheapest primary-priced generation; spec ads are the proof-of-work |
| Higgsfield Plus, 1 month ($59), optional | 59 | Directly tests whether Higgsfield's presets cut hours per concept enough to justify ~4-8x per-second cost vs direct APIs; cancel within the month |
| 2 real-creator UGC clips for spec ads (soona/Billo public rates) | 200 | Hybrid offer needs a human core; also measures real lead time and quality |
| Editing/voice tools (CapCut Pro, ElevenLabs Starter) for 2 months | 40 | Production |
| Cold-email domain + 2 inboxes + warm-up, 2 months | 90 | Deliverability for ~1,200 touches |
| Pilot delivery reserve (creator clips + contract editor for first 1-2 paid pilots) | 360 | Spent only once a pilot is paid; the pilot fee replenishes it |
| Illinois LLC filing (only after the first payment clears) | 150 | Liability separation; fee unverified (E) |

### Day1

- Pick 2 low-claim niches (pantry food, home cleaning) and 1 claims niche (skincare)
- Build a 300-brand list from the free Meta Ad Library (brands with 20-200 active ads) plus prospects.csv
- Write the one-page compliance schedule (no synthetic customers, AI disclosure, releases) and pilot SOW
- Set up email domain and start warm-up

### Week1

- Produce 6 spec ads (2 per niche) and time every step; target <=5 h/concept
- Benchmark the same concept on Google Omni vs Higgsfield (cost and minutes)
- Record 30 Loom teardowns of live ads
- Send the first 100 personalised touches

### Month1

- ~400-500 touches plus 30 Looms
- Target >=8 calls and >=1 paid $950 pilot
- Approach 30 small media-buying agencies for white-label/referral
- Deliver the first pilot in 10 business days; capture hook rate/CTR/CPA vs control

### Day90

- Cumulative >=1,200 touches
- Target >=3 paid pilots and >=2 retainers at >=$2,500
- Measure month-2 renewal of the first retainer, gross margin per client and founder hours per client
- Decide continue/pivot/kill on the thresholds below; plan a 6-month retention checkpoint because 90 days cannot measure churn

**Continue if:** By day 90: >=3 paid pilots ($2,850+ collected), >=2 retainers >=$2,500/mo with the first renewed at least once, >=1 in 3 pilot concepts at or above the client's median hook rate or CPA, delivery <=5 h/concept, gross margin >=50%. Re-check at month 6: average monthly churn <=8% (at most 1 of the first ~6 retainers lost per 2 months)

**Pivot if:** >=10 qualified calls but <=1 paid pilot, or pilots sell but 0 of 3 convert to a retainer. Pivot to a recurring B2B service with contractual retention (see head_to_head), keeping creative only as an add-on

**Kill if:** <1 paid pilot after 600 targeted touches and 15 calls; or the first 2 retainers cancel within 3 months (>20%/month churn); or delivery >6 h/concept or gross margin <45%

**Why this tests real demand:** Money changes hands: a paid $950 pilot and a renewing retainer are the only evidence. Spec ads, a website or an LLC prove nothing. Renewal rate is the decisive number because the model shows churn, not price or margin, determines whether the business compounds.


## Proving backing-worthiness

**Smallest credible demonstration:** 6 consecutive months with >=5 active retainers, average monthly churn <=6%, gross margin >=50% after contract editors, and at least one client won through a repeatable channel the founder did not personally source (partner referral or a hired SDR test). Short of that, capital only pays a strategist to keep a leaky bucket full.

**Accelerate vs subsidise:** At base churn (10%/month) extra capital subsidises: a $5k/month seller adds ~0.9 clients/month that last ~10 months, so the model shows -$23k EBITDA in the hire year and only +$26-33k/year later. Capital accelerates only if churn is proven <=5%/month, which no public datapoint for small-brand creative retainers yet supports. Uncle-level capital ($500k+) is not useful for this business.


## Recession behaviour

Negative to mixed. 42% of agency churn is budget cuts (AgencyAnalytics 2026, B). DTC brands are early cutters, and AI tools give a $10-150/month DIY fallback. A cheaper hybrid studio may take share from $7k+ agencies at lower prices. Expect churn to rise from ~10% to ~15%/month and prices to fall 10-20% (E).

## Failure modes

- Pilot treadmill: pilots sell, retainers do not renew past month 2-3
- Commoditisation: priced against Icon's $167/ad and Billo's $99 clips
- Founder capacity: exam weeks collide with delivery deadlines; a 15 h/week cap means 2-3 clients
- Compliance incident: a client re-uses an AI presenter as a 'real customer' and the studio is liable as intermediary (16 CFR 255.1(f)) - $53,088/violation exposure
- Tool risk: Higgsfield/Runway suspend accounts without notice, models are withdrawn (Sora consumer app shut 2026-04-26, API 2026-09-24), or vendors give no IP indemnity
- Client concentration: 1-2 clients are >50% of revenue
- Platform policy: Meta/TikTok AI-label reach penalties reduce the value of AI-heavy creative

## Exit path

**Path:** Most likely: no sale (wind down) or a client-list sale to another studio with an earn-out. At >$250k SDE with a strategist layer, a sale to a performance agency at 2-4x SDE (D/E).

### Comps

| deal_or_benchmark | multiple | source_id | grade |
|---|---|---|---|
| Empire Flippers #96497 agency/service listing (asking) | 3.6x annual net profit | C02-S032 | D |
| Empire Flippers #98632 service/media listing (asking) | 2.4x annual net profit | C02-S032 | D |
| Trend.io (UGC marketplace, $3M seed, 1,500+ brands) acquired by soona 2023, terms undisclosed, then wound down in 2026 | U (undisclosed) | T09-S004/T09-S006 (team, C) | C |
| Higgsfield Series B $5.4B on ~$700M run-rate (tool vendor, not studio) | ~7.7x run-rate revenue | T10-S004 (team, C) | C |


## Realistic ceiling

As a premed side business: $20-60k/yr owner SDE (mostly his wage). Full-time owner-operator: $150-400k SDE with 20-40 clients and 5-8 strategists/editors. $1M+ EBITDA only at Adcrate scale (45+ staff, $10k+ retainers, $100k+/month-spend clients), which takes years and a sales team. No credible organic path to $3M EBITDA.

## Pathway C (capital engine -> larger enterprise)

The studio is a training ground and a source of buyer relationships, not a capital engine. Best routes: (1) use the creative/testing engine to launch and scale his own DTC product, where creative skill compounds into an owned asset with inventory turns that capital can fund; or (2) after 6-12 months, pivot the client relationships into a contract-based recurring B2B service with 85-95% retention (see head_to_head). The cash it can bank (base ~$60k cumulative by year 3, model) is seed money, not scale capital.

## What would make this recommendation wrong

- Hybrid studios that sell testing (not production) retain small-brand clients >=18 months on average (churn <=5%/month): then base SDE roughly doubles and sellers become accretive
- Disclosed-AI creative performs at parity with human UGC after the Meta/TikTok label changes and the studio's cross-client performance data becomes a real moat
- The founder drops premed or takes a gap year: at 0.8 FTE selling, the optimistic case ($150-300k year-3 SDE) becomes plausible
- FTC 465/NY 396-b enforcement makes compliance-certified creative a must-buy, letting a compliance-first studio charge a premium
- Upmarket clients ($10k+/month, $100k+ spend) are reachable by a 19-year-old through partners

## Head-to-head vs a recurring B2B service

**Comparison:** Best version of C02 (hybrid creative-testing studio, $2.8k/month, 42% variable, 10%/month churn) vs a generic recurring B2B service ($2k/month, 35% variable, 85-95% annual retention = 0.43-1.35%/month churn, 12 clients per delivery hire). Same founder sales capacity (0.3 FTE year 1, 0.35 after; 1.5 new clients per FTE-month), same CAC, fixed costs and seller plan. Simulated with tools/build_model.py simulate(); grade E (structure) on C/B inputs.

### Owner income

#### Year1 sde

**C02:** 21000

**B2b 90pct retention:** 20000


#### Year2 sde

**C02:** 41000

**B2b 90pct retention:** 65000


#### Year3 sde

**C02:** 30000

**B2b 85pct:** 122000

**B2b 90pct:** 134000

**B2b 95pct:** 144000

**B2b 90pct with one third slower sales:** 70000


#### Year5 sde

**C02:** 25000

**B2b 90pct:** 297000


#### Year10 sde

**C02:** 17000

**B2b 90pct:** 1459000


#### Active clients end year5

**C02:** 13

**B2b 90pct:** 40



**Durability:** Average client life ~10 months (C02, E) vs ~8-20 years (B2B at 0.43-1.35%/month). Steady-state clients = monthly inflow / churn: with ~0.5 new clients/month, C02 plateaus near 5 clients, while the B2B service keeps compounding toward 40+ and beyond. C02 prices are deflating (AI, $89-99 human clips); B2B retainers can carry 3%/yr escalators.

**Capital usefulness:** A $60k/yr seller producing ~10 clients/year adds ~$150k of lifetime gross profit in C02 (10-month life x ~$1.5k GP) vs ~$700k+ in the B2B service (5-year horizon x ~$1.2k GP). Capital is subsidy for C02 and accretive for B2B once close rates are known.

**Exit value:** Year-5 EBITDA after a market wage: C02 ~$1k -> enterprise value ~$0 (unsellable, founder-dependent); B2B ~$273k x 3-5x (E/D) = ~$0.8-1.4M. Year 10: C02 ~$0 vs B2B ~$1.4M EBITDA x 4-5x = ~$6-7M (E).

**Verdict:** On every axis the generic recurring B2B service dominates for this founder. C02's only advantages are speed to first dollar (~1-3 months) and cheap validation. Use C02 as a summer cash and skills project, or as an add-on to a retention-based service, not as the core vehicle.


## Higgsfield-specific assessment

### What it adds

- One subscription to many third-party models (Seedance 2.0/2.5, Kling 3.0, Veo 3, Nano Banana, Seedream, FLUX.2) plus presets and camera-motion templates: faster iteration for a non-technical operator
- Image models 'Unlimited' on Plus/Ultra annual (Nano Banana, Seedream), useful for key frames
- Higgsfield Speak 2.0 avatars at 14 credits/5s for disclosed presenter clips
- Commercial use on paid plans; no ownership claim on outputs (Terms 4.4)

### What it does not add

- No proprietary model: it resells models anyone can buy directly, often cheaper. Seedance 2.5 1080p costs ~$0.79/s on monthly Plus ($0.40 annual) vs Google Omni 1080p $0.104/s, Luma Seedance 2.0 1080p ~$0.28-0.38/s, Runway Gen-4.5 $0.19/s
- No defensibility: every competitor and every client can buy the same $30-129 plan; Higgsfield sells directly to brands (businesses are most of its revenue per team source T10-S004)
- No IP indemnity except Enterprise; the user indemnifies Higgsfield and non-infringement is disclaimed (Terms s.12-13); Seedance faced Disney/Paramount cease-and-desists (team source T10-S008)
- Client confidentiality risk: inputs/outputs may be used for training unless on Enterprise (Terms 4.4), a problem for unreleased products
- Operational risk: suspension 'immediately and without notice' (Terms 16.2), 7-day refund window, unlimited access 'for personal, human use only', Trustpilot 19% 1-star (surprise renewals, refunds refused)
- Positioning risk: buyers are moving toward '100% real' (Icon pivoted away from AI), and NY GBL 396-b plus TikTok AIGC rules require disclosure of AI performers

**Net:** Use Higgsfield, if at all, as one optional tool (~$30-59/month), and only if the week-1 benchmark shows it saves more editor time than its 4-8x per-second premium over direct APIs. Never market the business as 'Higgsfield-based production'. Rank impact: none positive; slightly negative if the studio's identity depends on it.

### Source ids

- C02-S001
- C02-S002
- C02-S003
- C02-S004
- C02-S006
- C02-S007
- C02-S005


## Launch kit

**Cold call script:** (Use only for agency partners with public main lines; DTC brands via email.) 'Hi, this is [name]. I run a small creative-testing studio for DTC brands. I noticed your clients run a lot of UGC on Meta. Do you ever get stuck when a client needs 10 new concepts by Friday? We do white-label pilots: 4 concepts x 3 hooks for $950, no fake customers, AI always disclosed. Would a 15-minute look at a sample be worth it?'

### Cold emails

- Subject: your [product] ad from [date]. Hi [first name], I recorded a 2-min teardown of the [hook] ad you're running in the Meta Ad Library: [Loom]. Two hook ideas inside that I'd test next. If useful, I run $950 pilots (4 concepts x 3 hooks, real creators + disclosed AI B-roll, 10 days), credited to month one if you continue. Worth a look? [name]
- Follow-up 1 (day 3): One more angle for [product]: [one-line hook]. Happy to send the 3-hook version as a free still mock-up so you can judge before any pilot.
- Follow-up 2 (day 8): Closing the loop. If creative volume isn't a bottleneck right now, no worries. If it is, the pilot slot for [month] is open. Reply 'pilot' and I'll send the one-page scope and compliance schedule.

**Linkedin message:** Hi [name], I made a quick teardown of one of [brand]'s live Meta ads with 2 hook ideas: [Loom]. No pitch unless it's useful.

**Voicemail:** Hi, [name] from [studio], calling about white-label ad creative for your DTC clients. I'll send a 2-minute sample by email. Thanks.

### Discovery questions

- How many new concepts do you launch per month, and who makes them?
- What's your current winner rate and how do you define a winner (hook rate, CPA)?
- Monthly spend on Meta/TikTok?
- What claims are you allowed to make, and where's the substantiation?
- Have you used AI presenters, and how are they disclosed?
- What would make a pilot a success in 30 days?

### Objections

| objection | response |
|---|---|
| We use Icon/Billo already | Keep them for raw clips; we sell the testing layer: angles, hooks and a readout against your control. The pilot is judged on your numbers. |
| You're a student / no case studies | That's why the pilot is paid, small and judged on your ad account metrics, and why the spec ads are already made for your product. |
| AI ads look fake | The human creator is the core. AI is used for B-roll and variants and is always disclosed. We never present a synthetic person as a customer. |
| Too expensive | $950 is less than one Superside week and an eighth of Creative Milkshake's minimum; it's credited to month one. |

**Proposal outline:** 1) Goals and control ads; 2) Pilot scope (4x3), timeline 10 business days; 3) Testing plan and success metrics; 4) Compliance schedule (16 CFR 465/255, NY 396-b, platform AIGC labels, releases); 5) Price and credit to retainer; 6) Retainer tiers; 7) Usage rights and IP (client owns deliverables; no vendor indemnity for AI outputs - liability cap)

### Suppliers or partners

| name | role | source_id |
|---|---|---|
| soona UGC | Human creator clips $89-259 | C02-S021 |
| Billo | Human creator clips from $99 | C02-S018 |
| Insense | Creator marketplace (UGC from $100 + fee) | C02-S019 |
| Google Gemini Omni API | Video generation $0.07-0.10/s | C02-S006 |
| Luma | Multi-model generation | C02-S007 |
| Higgsfield (optional) | Aggregator UI | C02-S001 |

### Software stack

| tool | price | purpose |
|---|---|---|
| Google Omni / Luma Plus | pay-as-you-go / $30 mo | generation |
| CapCut Pro | U (~$10-20/mo, E) | editing |
| ElevenLabs Starter | $6/mo (team source) | voice |
| Loom | free tier (E) | teardowns |
| Cold email infra | $45/mo (E) | outbound |

**Student weekly schedule:** 15 h/week in term: 5 h outbound (100 touches + 5 Looms, in two blocks), 2 h calls, 6 h strategy/QA for 2-3 clients, 1 h contractor management, 1 h metrics. Hand editing to contractors from day 1; take no client whose deadlines fall in exam weeks without a buffer.

### Weekly metrics

| metric | target |
|---|---|
| Personalised touches | 100 |
| Calls booked | >=2 |
| Paid pilots (cumulative by day 60) | >=2 |
| Hours per concept | <=5 |
| Gross margin per client | >=50% |
| Monthly churn (rolling) | <=8% |

### First 10 actions

- Choose niches and write the compliance schedule
- Build the 300-brand list from the Meta Ad Library
- Warm up the email domain
- Make 6 spec ads; log hours and cost on Google vs Higgsfield
- Record 30 Loom teardowns
- Send 100 touches/week
- List 30 media-buying agencies for white-label outreach
- Draft the pilot SOW and release forms
- Sell and deliver the first $950 pilot
- Report pilot metrics vs control and pitch the retainer


## rank_fairness_check

### Blind ranks

**T10-001:** 40

**T09-003:** 37

**T09-006:** 42


**Blind income:** $35-50k year-3

**My base year3 sde:** 30000

**Assessment:** Fair for T10-001 and T09-003 (they are one business and should be scored together). T09-006 is too high: TikTok Shop pricing and fees unretrievable (U), evidence grade D, single-platform dependence; suggest ~50/76. Relative to a generic recurring B2B service with 85-95% retention, all three should rank below it.


## founder_question_answer

Are UGC, AI advertising, Higgsfield-based production or e-commerce attractive enough? UGC/AI ad creative: attractive enough as a cheap, fast part-time business (first revenue in 1-3 months, ~$2-5k/month realistic while in school) and for skills, but not as the main $60M vehicle: churn, price deflation and zero defensibility cap it. Higgsfield-based production: no; it is a resold tool with no moat and a cost premium. E-commerce services (TikTok Shop affiliate management): weaker; platform-dependent and pricing unverified. Owning an e-commerce brand is a different question (not assessed here) where these creative skills would be an advantage.

## unverified_or_failed_fetches

- Census CBP/Nonemployer API now requires a key (redirect to missing_key); used BLS QCEW instead
- Kling direct API pricing page (no extractable content)
- TikTok Shop seller fees and TikTok Shop Partner requirements (401 / empty page)
- Meta general (non-political) ad AI-disclosure rule
- FE International / Capstone agency multiples (404 / no report)
- #paid pricing (not public)
- Illinois LLC fee, BIPA text, CAN-SPAM text, FTC health-claims guidance (not re-fetched)
- Cold-email conversion benchmarks to DTC brands (none found)
- Small DTC creative-retainer tenure (no public data; the model's 10%/month churn is an estimate)
