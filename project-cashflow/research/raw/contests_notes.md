# Contests, hackathons and other prize mechanisms: notes and expected value

Checked 2026-11-28, about 05:20–05:45 UTC. This was research only: nothing was registered, submitted or contacted.
The structured records are in `contests_opps.jsonl` (29 rows).

**How to read the numbers.** The win probabilities below are my own estimates. They come from verified prize counts and entrant or submission counts, and they assume Claude Code builds a competent, original entry with light human QA. They are not platform statistics.

## Bottom line

- **Nothing in this category is likely to pay cash by Dec 5, 2026.** Every cash-prize hackathon still open announces winners on Dec 13 or later.
- **Devpost payouts land in 2027.** Every Devpost rules page checked says prizes are delivered "within 60 days" of Devpost receiving the completed winner forms (affidavit and W-9/W-8BEN). That puts most payouts in January–February 2027.
- **Audit contests are close to zero for an AI-assisted newcomer in this window.** They also carry entry fees and ban risk.
- **Freelancer.com contests can pay quickly but are tiny.** Prizes are US$10–30, entry counts run from 26 to 119, and the fee is 10% or $5, whichever is greater.
- **If the user accepts a 2027 payout in exchange for upside, the best option is Reddit's Game of the Day hackathon (deadline Dec 8).** It allows AI, is open to non-students in most countries, and has 23 cash prizes.

## Per-mechanism assessment

### 1. Online hackathons (Devpost API plus rules pages; all verified live)

Devpost's API listed 54 open online hackathons. The ones with real cash that are open to non-students:

| Hackathon | Deadline | Cash | Registrants | Winners announced | AI coding | P(any prize) for a solid entry | P(paid before Dec 31) |
|---|---|---|---|---|---|---|---|
| #BuildHybridAI (Firebase) | Nov 30, 2pm PST | $30k (6 prizes) | 5,906 | ~Dec 21 | Explicitly allows Claude Code | ~1–2% | <0.5% |
| Reddit Game of the Day | Dec 8, 6pm PST | $35k (23 prizes) | 3,128 | ~Dec 17 | "Did you use AI? Fantastic!" (anti-"slop") | ~3–6% | <1% |
| Learn AR with SPECS R2 | Dec 7, 5pm EST | $2.5k (3 prizes) | 679 | ~Dec 17 | Built for coding agents | ~1.5–3% | <1% |
| QNX Global | Dec 15 | $50k (16 prizes) | 2,771 | ~Feb 4, 2027 | No ban found | ~2–4% | 0% |
| Codegeist (Atlassian) | Dec 22 | $120k (33 prizes) | 5,817 | ~Feb 15, 2027 | No ban found | ~2–4% | 0% |
| Kiroween (Kiro) | Dec 4 | $100k | 19,922 | ~Feb 3, 2027 | Judged on Kiro usage | <1% with Claude Code | 0% |
| Deck the Pixels | Dec 7 | $25k | 2,483 | ~Jan 22, 2027 | Photoshop GUI work, not code | n/a | 0% |
| AWS MSP AI | Dec 11 | $64k | 589 | ~Jan 28, 2027 | AI theme | Ineligible (AWS Partner Network employees only) | 0% |

**Where the odds come from**

- **Reddit:** past Reddit Devpost hackathons drew 708, 525 and 523 gallery submissions from roughly 3,000 registrants each. That makes about 23 prizes for about 600 entries, a baseline of roughly 4%. The most likely prize is a $1,000 Honorable Mention.
- **Firebase:** the comparable Chrome Built-in AI Challenge 2025 converted 14,082 registrants into 1,320 submissions, about 9%.
- **SPECS:** Round 1 had 1,238 registrants, 216 submissions and 3 winners.

**Expected value (EV, all paid in 2027)**

- Reddit: about $50–80, for roughly 15 Claude hours and 5–8 personal hours. The personal time covers the Reddit/Devvit account, playtesting and the demo post.
- Firebase: about $50–100. Only 2.5 days remain, and the user has to record the demo personally on a device that has an on-device model enabled.
- SPECS: about $20–40. It needs Lens Studio, a desktop GUI app, on the user's own machine.

**Student-only events.** These are relevant only if the user is a student: SLAY HACKS ($4.5k, Dec 7), Arbiter Hacks ($7.8k, Dec 20), Silicon Valley Buildathon, LaunchPad, SafeSpace, AccessED, Green Shift, AI OpenBuild and Ryze. Their prizes are mostly $125–$2k.

**Zyrelyx Global AI Hackathon.** It offers a single $15k prize and is students-only. Red flags: an unknown organizer, it is not managed by Devpost, and its judges section reads "Looking for judges."

**Other platforms**

- **lablab.ai, now renamed Starfield Labs:** "No hackathon is open right now" (verified).
- **ETHGlobal:** Cloudflare returned 403. Searches found no online ETHGlobal event in December 2026.
- **DoraHacks:** blocked by an AWS WAF challenge, and no December 2026 listing was found in search.

### 2. Smart-contract audit contests

**Code4rena.** It announced its wind-down on May 13, 2026 (theblock.co/post/401179). Its audits page shows only completed audits. The latest listed ends "27 May"; the page shows no year, but the date fits the 2026 wind-down.

**Sherlock.** Public contests appear to be replaced by the invite-only "Audit Engine."

- The public contests API lists 301 contests, all FINISHED; the last one ended Jul 29, 2026.
- Audit Engine requires KYC and an NDA.
- To be paid you need at least 2 Accepted issues and an Issues Ratio of 20% or more (docs.sherlock.xyz).

**Cantina, Morpho Midnight Adapter** (live, ends Dec 3)

- Prize: up to $400k. The pot is $150k if a valid Medium exists, and $40k is reserved for Low/Info reports ranked 1–10.
- 318 findings had already been submitted.
- Costs and conditions: a $30 entry fee (waived only above $1,000 in lifetime Cantina rewards), KYC, and a mandatory coded proof of concept.
- AI rule: "unchecked AI-generated" submissions mean a platform ban plus forfeiture.
- The code was already reviewed by Cantina and TrustSec.

**Cantina, Revert v4lend.** Evidence of an AI flood: 7,079 findings were submitted for a $50k pool. It ended Nov 3 and was still in "Reviewing Escalations" 25 days later.

**Immunefi, Base Everest** (ends Dec 1, 12:00 UTC)

- Pool: up to $250k, scaled by the most severe valid finding. It is $20k if there are no valid findings.
- Scope: about 135k lines of Rust and Solidity.
- A runnable proof of concept is required for every severity, plus KYC.
- Calendar: results Dec 24, payment Dec 25. This is the only audit item found with a payout date in 2026.
- AI rules: Immunefi prohibits AI or scanner reports that lack impact information, and it permanently banned accounts over ChatGPT reports in 2023.

**CodeHawks.** The site was blocked by a Vercel checkpoint. Its documented rules:

- Disqualification when more than 85% of a participant's submissions are invalid.
- "Participants suspected of relying excessively on AI ... risk disqualification."

**Industry context (secondhand).** Jump's Firedancer program began charging 1 SOL per report after AI spam, and curl dropped its bug bounty over AI slop.

**Assessment**

- P(any payout before Dec 31) for an AI-assisted newcomer: under 1–2%.
- Time: 20+ Claude hours and 10 personal hours to verify PoCs, because unverified output risks a ban.
- Spending the $30 fee uses 60% of the budget.
- **Not recommended.**

### 3. Superteam Earn

The public API returned only 10 global open listings. Every one is `agentAccess: HUMAN_ONLY`. Agent-allowed listings sit behind an authenticated agent API, which I did not register for.

- **Raenest Global Bounty**
  - $13k in total; 25 paid slots: top 5 at $1,000–1,500, plus 20 × $330.
  - 315 submissions across the writing, video and animation tracks; deadline Dec 13.
  - Winners committed by Dec 21.
  - Requires signing up to the Raenest fintech app with code "community" and publishing on Medium/Substack plus X under your own name.
  - P(paid slot) is about 5–8% for a strong, genuine article written after actually using the product.
  - P(paid before Dec 31) is about 4–7%. Payout speed after the announcement was not verified.
  - About 2 Claude hours and 3 personal hours; EV about $25–40.
  - Ethics: it must reflect real use and carry the #RaenestBounty hashtag as a sponsorship disclosure.
- **Superteam Ukraine article** (500 USDG, 22 entries, Nov 30): good odds, but restricted to Ukraine.
- **OOBE capital agent and SSR.FUN:** both require depositing funds and trading, so they are excluded under the no-trading rule.
- **MultiHopper:** requires $100k of real transaction volume, which is unrealistic.

### 4. Freelancer.com contests (public API, verified)

- **Volume:** only 153 contests are active site-wide, mostly graphic design. Just 3 sit in programming, data or Excel categories.
- **Telegram booking chatbot:** CAD 15 (about US$10.5), 34 entries, ends Nov 30. The buyer account was created the same day.
- **Branded PDF/Excel price list:** AUD 25 (about US$16.6), 119 entries.
- **Shopify setup:** INR 2,000 (about US$21.5), 67 entries; the buyer is not payment-verified.
- **Bulk SMS Android app:** US$30, a prepaid contest that is not guaranteed.
- **Fees and timing:** the freelancer contest fee is 10% or $5, whichever is greater. Contests have a 30-day judging period.
- **Expected value:** P(win) is about 1–3% per entry, so EV is under $1 per entry. A win could pay within days if the owner awards quickly, but the amounts are negligible.
- **Not worth personal time.**

### 5. Kaggle (indexed only; pages are JS-rendered)

- **Enveda CASMI:** $50k for the top 5; entry deadline Dec 7, close Dec 14.
- **Gemma 4 Developer Agent:** the entry deadline, Nov 25, has already passed.
- **Realism:** about 0% for a one-week newcomer, and payout would come after private-leaderboard verification.

### 6. Other mechanisms checked

- **Topcoder:** the API shows only 2 ACTIVE challenges.
  - Marathon Match 168 ends Dec 3 and has no per-match cash; it counts toward a tournament with a 2027 championship.
  - The AI-friendly "Combinator" challenge ($300/$200/$100) closed Nov 23.
  - Recent development challenges paid $300–600 for first place with 35–45 submissions each, so they are worth monitoring for new launches.
- **DEV.to:** the only active challenge is the MLH × DEV monthly writing challenge ($100), which requires an MLH hackathon project.
- **Paid writing programs** (for example the Sanity Guest Author Program, $250–750): "Content written by AI" is "Not a fit," and payment comes on publication, weeks away.
- **Apify Store:** 20% commission. The $1M Challenge ended Jan 31, 2026. A new Actor earns about $0 in its first weeks.
- **AI-agent earning platforms** (ClawTasks, MoltCities, BountyBot and others, per a Feb 2026 DEV write-up): no payouts reported, and paid bounties were paused or registration was broken. Not recommended.

### Excluded

- **AI-training rater platforms** (DataAnnotation, Outlier, Mercor and similar): using AI to do the work violates their rules. Reported: "contractors are prohibited from using LLMs" (Mercor spokesperson, via cybernews.com/tech/openai-fires-contractors/, secondhand; the page returned 403 to my fetch).
- Trading and gambling-style bounties: OOBE and SSR.FUN.
- Any task needing fake user feedback, such as the Superteam "Provide Feedback on Nosa" bounty, because AI-generated "user" feedback would be deceptive.

## Recommendation for the next 8 days (0–3 mechanisms)

1. **Reddit Game of the Day hackathon** (deadline Dec 8). This is the primary pick, if the user accepts a likely January–February 2027 payout.
   - Claude builds a polished, original Devvit Web daily game.
   - The user spends about 5–8 hours on setup, playtesting and submission.
   - Also fill in the optional feedback survey; it is a separate route to one of the five $200 awards.
2. **Superteam Raenest written track** (deadline Dec 13). This is conditional: only if the user is comfortable joining a fintech app and publishing under their own name.
   - It is the only option with a realistic December payout.
   - The user must genuinely use the product and edit the article themselves.
3. **Optional stretch: #BuildHybridAI** (Nov 30). Only if the user has a Chrome or Android device with Gemini Nano available and 3–4 hours before Sunday afternoon PST.

**Skip:** audit contests, Freelancer contests, Kaggle, Kiroween, Codegeist and QNX (good odds, but 2027 payouts), and agent-earning platforms. For cash by Dec 5, rely on the freelancing and bounty channels the other agents are covering.

## Gaps and caveats

- **Unverified sources:** ETHGlobal, DoraHacks, CodeHawks live listings, Kaggle pages, and Superteam's agent-only listings could not be checked.
- **Search budget:** the web-search budget ran out near the end, so no further sources were gathered on audit payout distributions.
- **Registrant counts** were current at check time and keep rising.
