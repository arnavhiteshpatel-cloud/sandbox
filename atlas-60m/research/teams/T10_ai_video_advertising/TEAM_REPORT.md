# T10_ai_video_advertising: team report

> Compiled by the coordinator from the team agent's final hand-backs (team agents could not write .md files). The ADDENDUM at the end supersedes figures that relied on Upwork marketplace observations, which were withdrawn because they came from the user's personal connector. Structured record: opportunities.jsonl and sources.jsonl.

# Team 10 — AI video and AI advertising: condensed report

The REPORT.md write was refused (subagents can't write report files), so this reply is the report, per the coordinator's fallback. The full records are in two files: 18 opportunities in `/home/user/sandbox/atlas-60m/research/teams/T10_ai_video_advertising/opportunities.jsonl` and 56 sources in `/home/user/sandbox/atlas-60m/research/teams/T10_ai_video_advertising/sources.jsonl`. Both are valid JSONL.

**Method and gaps.**
- **Web search:** the shared budget ran out after about 6 searches, not the 50+ asked for.
- **Direct page fetches:** about 60, of pricing pages, terms of service, statutes and regulator releases.
- **Upwork:** 8 read-only job searches through the connected account. No proposals or messages were sent.
- **Pages I could not read:**
  - Kling's own price list.
  - Hailuo, AdCreative.ai and Claid pricing, and Photoroom's dollar prices.
  - SAG-AFTRA's AI terms for commercials.
  - The Illinois biometric privacy law (BIPA) text.
  - Veo 3.1's per-second price on Google's page.
  - Meta and TikTok rules on AI disclosure in paid ads.

## 1. Landscape and costs

**Higgsfield** resells models it does not own: Veo 3/3.1, Kling 3.0, Seedance 2.0/2.5, Wan, Nano Banana, FLUX.2, Seedream and GPT Image (S001, S002, S035).
- **Size:** valued at $5.4B in August 2026, with a $700M annualised run rate the company reports itself (S004). Businesses now provide most of its revenue.
- **Plans:** Starter $19 for 270 credits, Plus $59 for 1,200, Ultra from $129 for 3,000, Team $79 per seat. Commercial use comes only with paid plans (S001).
- **Terms:** you may use and sublicense outputs commercially. But the user indemnifies Higgsfield, there is no non-infringement warranty, and outputs may be used to train its models (S040).
- **Complaints:**
  - A deleted post boasting that it "ended 20+ creative jobs".
  - Allegations of review astroturfing.
  - "Unlimited" queues throttled, and accounts banned after heavy use.
  - Refunds only within 7 days with zero credits used.
  - 19% one-star reviews on Trustpilot.
  - (S003, S035)

**OpenAI shut down the Sora 2 API and its whole Videos API on Sep 24, 2026, with no replacement** (S031). Disney and Paramount sent ByteDance cease-and-desist letters over Seedance 2.0 (S008).

**Generation cost per usable second.** I applied the 3–5 tries per usable clip that Higgsfield's own testing reports (S002, vendor data).

| Route | Cost per generated second | Cost per usable second |
|---|---|---|
| Google Gemini Omni 1.2 Flash, 720p / 1080p (S033) | $0.07 / $0.10 | $0.21–0.52 |
| Seedance 2.0 720p via Luma (S010) | ~$0.15 | $0.46–0.77 |
| Runway Gen-4.5 (S034) | ~$0.19 | $0.56–0.93 |
| Kling 4.0 1080p via Luma | ~$0.24 | $0.71–1.19 |
| Veo 3.1 via Luma | ~$0.42 | $1.26–2.10 |
| Higgsfield Seedance 2.5 1080p | ~$0.45 | $1.35–2.25 |
| Creatify avatar video (S011) | $0.68–0.98 per 15-second video | — |
| Human UGC, Billo (S028) | from $99 per 15-second video | — |

- Google's flagship price fell from $0.75 per second (Veo 3, mid-2025) to about $0.07 by December 2026 (S032, S033).
- A 30-second concept with 3 hooks therefore costs about **$10–45 in generation** (my estimate).

**Labour is also a commodity.** These are offers posted on Upwork in the last week (S036), not completed transactions:

| Who was hiring | Pay offered | Output expected |
|---|---|---|
| An e-commerce brand | $900–1,200/month | About 50 concepts, brand pays the credits |
| An agency | $450/month | 30+ finished ads |
| A DTC portfolio | $1,000/month | 2 ads a day, each with 3 hooks |
| Hourly postings | $8–35/hour | Typically 20–50+ applicants |

So a brand can build its own AI ad line for about **$1.5–2.5k a month, or $30–50 per concept**. That is the ceiling on what anyone can charge for production alone.

**Self-serve tools and platforms compete on price:**
- Self-serve AI ad tools cost $10–150 a month (Creatify, MakeUGC, Arcads, Captions, Topview, Pika).
- Meta reported more than 1M advertisers making 15M ads in one month with its own AI tools, back in 2024 (S051).
- Meta now subsidises Marpipe's catalog-video tool for some brands (S050).

**Where people still pay for services:**
- **Adcrate:** $10k a month minimum plus a share of ad spend, 45+ staff, about 50 concepts per person per month, and a claimed average client tenure of 12 months (S046).
- **Superside:** from $6k a month (S027).
- **Icon:** launched as "The AI Admaker" and now sells **"6 Human UGC ads … $1000 (no AI / 100% real)"** (S022). That pivot is the strongest market signal I found.

## 2. Compliance and rights findings

- **FTC fake-reviews rule (16 CFR 465):** bans testimonials from people who don't exist, with civil penalties (S015).
- **FTC Endorsement Guides §255.2(c):** an ad showing "actual consumers" must use real ones, or clearly disclose that they aren't (S045).
- **FTC case against Rytr:** an AI testimonial-writing tool was charged as deceptive (S038).
- **New York synthetic-performer law:** effective about June 9, 2026. Ads must conspicuously disclose AI-generated performers, with fines of $1,000 for a first violation and $5,000 after (S019).
- **Tennessee ELVIS Act:** protects voice and likeness, and also makes liable anyone distributing a tool built mainly to copy people's likeness without permission (S018).
- **California AB 2602 / AB 1836:** digital-replica contracts need specific described uses and representation for the performer; dead performers' replicas need the estate's consent (S044).
- **HIPAA:** a practice needs patient authorisation to use health information in marketing (S054).
- **Platforms:** Meta's December 2, 2026 update can cut recommendation reach for unlabeled realistic AI content (S042). TikTok and YouTube require labels on realistic AI content (S016, S017).
- **Copyright:** purely AI output isn't protected without enough human authorship (S039).
- **Indemnity:** Higgsfield and Runway give users none (S040, S041). Topview and Creatify offer indemnity or IP assignment only on enterprise plans. A studio carries the IP risk itself, so it needs E&O insurance and liability caps in contracts.

**Rule for any model we pursue:**
- No synthetic person is ever presented as a customer.
- AI presenters are always disclosed.
- Real faces or voices are used only with written consent.

**T10-004 (synthetic "customer" AI testimonials) is DISQUALIFIED.** A large share of today's "AI UGC" demand sits exactly here.

## 3. Verdict: arbitrage or defensible business?

Selling AI-made videos because they're cheap to make is **temporary arbitrage, and it is already mostly gone**: generation and labour costs are being passed straight through to buyers. What survives is a **strategy-led creative-testing agency** that uses AI to lower its costs. That is a legitimate business with **low defensibility**: its moat is testing data, client relationships, speed and a compliance reputation. It can realistically pay the owner $100–400k a year. It is not a $60M path on its own.

## 4. Top candidates

1. **T10-001 (ADVANCE): compliance-first hybrid creative-testing studio** for DTC and app brands spending $20–300k a month on ads. Gross margin about 58% while the founder does the strategy, about 40% once strategists are hired.
2. **T10-014 (ADVANCE): compliance-led video for aesthetic, dental and elective-medical practices.** Higher willingness to pay and a good fit for a premed. Estimated $2.5k a month for 8 videos at about 55% gross margin. Market prices here are unverified, so this is the first thing to test.
3. **T10-002 (ADVANCE, as a fallback channel only): white-label production for marketing agencies.** About $60 per concept with about 25% margin; this is labour arbitrage.

## 5. The strongest model, T10-001, in detail

**Price tiers:**

| Tier | Price | What's included |
|---|---|---|
| Pilot | $950, credited to month 1 | 4 concepts × 3 hooks |
| Test | $2,500/month | 8 concepts × 3 hooks |
| Scale | $4,500/month | 16 concepts × 3 hooks, plus 4 real-creator UGC clips |
| Engine | $7,500/month | 28 concepts × 4 hooks, 8 real-creator clips, localization of winners |

- Optional bonus of $250 for each ad that becomes a winner.
- Every contract includes a compliance schedule.

**Workflow per concept, about 285 minutes in total (estimate):**
1. Angle research in the Meta Ad Library: 15 minutes.
2. Brief and script, drafted with an LLM: 30 minutes.
3. Compliance check: 10 minutes.
4. Key frames with Nano Banana or Seedream: 20 minutes.
5. Video clips with Seedance, Kling or Omni, including rerolls: 50 minutes.
6. Disclosed AI presenter (Creatify or HeyGen) or real UGC selection: 15 minutes.
7. Voice and sound with ElevenLabs: 10 minutes.
8. Edit in CapCut: 50 minutes.
9. Three hook variants: 25 minutes.
10. QA: 15 minutes.
11. Client review and revision: 30 minutes.
12. Performance readout: 15 minutes.

That splits as about 3.2 hours of editor time, 1.2 hours of strategist time and 0.25 hours of QA.

**Unit economics for the Scale tier ($4,500):**

| Cost line | Founder does strategy | Hired strategist |
|---|---|---|
| Editor | $560 | $560 |
| QA | $250 | $250 |
| Generation credits | $400 | $400 |
| Real-creator UGC | $550 | $550 |
| Tools | $120 | $120 |
| Strategist | $0 | $830 |
| **Total delivery cost** | **$1,880** | **$2,710** |
| **Gross margin** | **58%** | **40%** |

**Capacity and hiring:**
- One editor handles 40–50 concepts a month; one strategist handles 6–7 clients.
- Add an editor when an editor's bookings pass 35 concepts a month for two weeks running.
- Hire the first strategist when the founder holds more than 5 clients.
- Hire a QA lead at 4 editors.
- Hire a sales development rep only after a close rate of at least 20% and month-3 retention of at least 75%.

**Margin at 5 / 15 / 40 clients (average $4k each):**

| | 5 clients | 15 clients | 40 clients |
|---|---|---|---|
| Monthly revenue | $20k | $60k | $160k |
| Gross margin | ~62% | ~43% | ~34% |
| Operating profit before founder pay | ~$11k/month (essentially his wage) | ~$21k/month | ~$28k/month (~17%) |

Clients needed for a given monthly owner profit: about 3 for $5k, 5–6 for $10k, 25–30 for $25k and 55–60 for $50k.

**Acquisition:**
- Target Shopify brands with 20–200 active ads in low-claim categories, and avoid supplements at first.
- Send 25 personalised touches a day, each with a Loom teardown of one of their live ads.
- Use 6 clearly labelled spec ads and a "we never fake a customer" policy as proof.
- Partner with media buyers.
- Cash cost to win a client is about $300–800 (estimate); lifetime gross profit is about $12.6k at 7 months' tenure (estimate).

## 6. $1,000 validation test

**Budget:**
- About $350 for two months of tools.
- About $120 for domain and outbound tooling.
- $150 of credits for spec ads, plus a $150 reserve for pilot delivery.
- About $230 in reserve, part of which can buy one optional $100 human-UGC benchmark.

**Steps:**
- **Week 1:** make 6 spec ads, time each one, and build a list of 300 brands.
- **Weeks 2–4:** send about 400 touches and 30 Looms, aiming for at least 12 calls and at least 1 pilot at $950.
- **Days 30–60:** deliver pilots, measure hook rate, CTR and CPA against the client's existing ads, and pitch retainers.

**Day-90 decision:**
- **Continue** if there are at least 3 paid pilots and 2 retainers of $2,500 or more, at least 1 in 3 pilot ads reaches the client's median hook rate, delivery takes 5 hours or less per concept, and gross margin is at least 55%.
- **Pivot** to T10-002 or T10-014 if calls happen but nobody pays $950.
- **Kill** if there is no paid pilot after 600 touches and 20 calls, no pilot converts to a retainer, or delivery takes more than 6 hours per concept.

## 7. What I could not verify

- Whether disclosed AI-presenter ads perform as well as human UGC after Meta's December 2026 labelling change. This is the biggest economic uncertainty.
- Prices for medical-practice marketing retainers.
- How long small clients actually stay on AI creative retainers.
- Exit multiples for agencies.
- The pages listed under Method and gaps above (BIPA, SAG-AFTRA, Kling's own prices, Veo 3.1 pricing, paid-ad AI disclosure rules).
- The Sora consumer app's current status.
- California's effective dates for AB 2602 / AB 1836.
- The Illinois LLC filing fee.

**Biggest surprise:** the market is moving away from AI, not towards it. Icon dropped its AI positioning for "100% real" human ads, OpenAI killed the Sora API, and New York now fines undisclosed AI performers in ads, while Higgsfield's revenue keeps soaring.

---

ADDENDUM (supersedes the affected parts of my earlier report): Upwork data withdrawn per your note.

Before your note arrived I had run 8 read-only Upwork job searches through the connected account. I sent nothing and applied to nothing. I have now removed everything that came from them:
- Deleted sources T10-S036, S037, S055 and S056 from sources.jsonl, which now holds 52 sources.
- Removed those IDs from every source_ids list in opportunities.jsonl (18 records).
- Relabelled every claim that relied on them as "E: unverified, marketplace observation withdrawn".
- Both files still parse as valid JSONL.

These figures in my earlier report should now be treated as unverified (E):
- Offshore AI ad editors at $450–1,500/month for 30–50 ads.
- In-house AI ad line at about $1.5–2.5k/month, or $30–50 per concept.
- Editor capacity of 40–50 concepts/month.
- One-off AI UGC at $5–50 and real-estate listing videos at $50.
- Localization at about $0.90 per localized minute.
- AI product-photo freelancers at $5–16/hr.

Unchanged, because it rests on public primary pages:
- Generation prices: Google's per-second price fell from $0.75 to about $0.07 (S032/S033). Luma, Runway and Higgsfield prices are from their own pages.
- Higgsfield terms, controversies and funding.
- OpenAI's Sora API shutdown on 2026-09-24 (S031).
- The compliance findings: the FTC fake-reviews rule and Endorsement Guides, the NY synthetic-performer law, the ELVIS Act, California AB 2602/1836, HIPAA marketing authorisation, Meta's Dec-2026 AI-label reach penalty, and the Copyright Office report.
- Service price anchors: Adcrate $10k+, Superside $6k+, Icon $1,000 for 6 human ads, Billo $99/video.

The verdict and the ranking (T10-001, then T10-014, then T10-002) hold. Producing AI ads as such is temporary arbitrage. The strategy-led testing agency is a legitimate business with low defensibility. The claim that labour is a commodity now rests on inference rather than marketplace data. The figures to confirm first from public sources are editor capacity per month and the brand's in-house cost ceiling.

Files are in /home/user/sandbox/atlas-60m/research/teams/T10_ai_video_advertising/:
- opportunities.jsonl
- sources.jsonl

No further use of personal-account connectors.
