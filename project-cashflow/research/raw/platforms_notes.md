# Freelance platform facts for a new profile (checked 2026-11-28)

Scope: freelancer-side fees, application costs, onboarding, AI policy, payment protection, and newcomer tactics that the platforms document themselves. Nothing was signed up for, applied to, or contacted.

## How these facts were gathered

- **Upwork, Fiverr, PeoplePerHour, Malt and Workana**: their help-center pages return 403 to WebFetch and browsers, but the public Zendesk article API works: `https://<tenant>.zendesk.com/api/v2/help_center/en-us/articles/<id>.json` (Upwork tenant `upwork`, Fiverr `fiverr`, PeoplePerHour `peopleperhour`; for Malt and Workana use their own help domains, `help.malt.com` and `help.workana.com`). These rows are marked **official-fetched** and carry the article's own `updated_at` date. The link given is the article's normal public URL.
- **Freelancer.com and Contra**: pages were fetched directly with curl (**official-fetched**, retrieved 2026-11-28).
- **Guru, Toptal and Upwork's legal pages (upwork.com/legal)** are blocked (403). Their rows come from search snippets of the official page and are marked **official-snippet**, meaning the page itself was not fetched.
- **third-party** means a blog or review site. Use those numbers only as estimates.
- **unverified** means no reliable source was found. None of those values were guessed.

---

## 1. Upwork

| Fact | Value | Source URL | Date / confidence |
|---|---|---|---|
| Freelancer Service Fee | 0% to 15% per contract. Set by "factors that help support a balanced and competitive environment". Shown when you submit a proposal or receive an offer. Locked once a proposal, offer or contract is sent. | https://support.upwork.com/hc/en-us/articles/211062538-Learn-about-the-Freelancer-Service-Fee | updated 2026-11-01, official-fetched |
| Fee discounts and refunds | No regular discounts. The fee is refunded on any amount refunded to the client. Exceptions: Any Hire (0%), Direct Contracts (reduced), Enterprise (typically 10%). | same | 2026-11-01, official-fetched |
| Direct Contracts fee | 0% on Freelancer Plus (fetched). 5% on Basic (snippet only). | https://support.upwork.com/hc/en-us/articles/211062888-What-is-Freelancer-Plus ; https://support.upwork.com/hc/en-us/articles/360025040794 | 2026-11-01 fetched / 5% figure is official-snippet |
| Connect price | $0.15 USD each, sold in bundles or a custom amount. Can be bought on the web only, not in the app. Search snippets of Upwork's resource pages give a minimum purchase of 10. | https://support.upwork.com/hc/en-us/articles/211062898-About-Connects-costs-uses-balances-and-expiration | 2026-11-06, official-fetched (minimum 10 is official-snippet) |
| Connects per proposal | Shown on each job post. Can change while the job is live, based on "project size, scope, market demand, and activity on the job post". Upwork publishes no range. Third-party estimates: typically 2–16, some jobs 16–24, one tracker reports an average of 12 and a median of 11. | same; third-party: snipework.com, decidenett.blogspot.com 2026-11 | official-fetched (no range) / range is third-party |
| **Gate for new freelancers** | "Some new freelancers must first make a qualifying Connects purchase or join Freelancer Plus before they can submit any marketplace proposal, including one in response to an invitation." The same gate also applies before Free Connects and activity offers unlock. Completing your profile or ID verification does not unlock them. | https://support.upwork.com/hc/en-us/articles/211063018-How-to-respond-to-an-invitation-to-apply-on-Upwork ; https://support.upwork.com/hc/en-us/articles/57221802476179 | 2026-11-06, official-fetched |
| Free Connects on Basic | The help center calls it a "variable Basic monthly offer". Upwork resource pages say Basic "may include 10 Connects per month", depending on offers at signup, and mention a "one-time bonus of up to 50 Connects" for new freelancers. | https://support.upwork.com/hc/en-us/articles/57221525626643 ; https://www.upwork.com/resources/is-upwork-free ; https://www.upwork.com/resources/how-to-get-free-connects | help center fetched 2026-11-06 / 10 and 50 are official-snippet, and amounts vary by account |
| Connect expiry | Roll over with no limit. Each Connect expires 1 year after issue, with no reminder emails. | 211062898 (above) | 2026-11-06, official-fetched |
| When Connects come back | Only if the client cancels the job before a contract is made, or Upwork removes the post for a ToS violation. Not returned if your proposal is declined, someone else is hired, the client never views it, the job expires, or you withdraw. | https://support.upwork.com/hc/en-us/articles/57221525626643-Connects-charges-returns-refunds-and-transaction-history | 2026-11-06, official-fetched |
| Boosted proposals | Optional extra bid on top of the base cost. Top-four, first-price auction. You pay your full bid if you finish in the top 4 or the client interacts with the proposal; otherwise the boost is returned. The base cost stays spent. | same | 2026-11-06, official-fetched |
| Connects not needed for | Replying to an invitation, accepting a direct offer, Talent Accelerator jobs, existing contracts. The new-freelancer gate above still applies. | 211062898 | 2026-11-06, official-fetched |
| Freelancer Plus | 100 Connects a month (90–100 in the first month), full Uma access, 0% fee on Direct Contracts, instant job alerts. The help center does not print the price ("check Membership plan"). Third-party sources mostly say $19.99/mo; one outlier says $21.99. | https://support.upwork.com/hc/en-us/articles/211062888-What-is-Freelancer-Plus | 2026-11-01 fetched / price is third-party, unverified |
| Eligibility | 18 or the age of majority, whichever is older. Blocked: Iran, North Korea, Crimea, Cuba and Cuban nationals, LPR, DPR, SDN-listed people. Russia and Belarus suspended since 2022-05-01. Syria not supported because of payment partners. Users suspended before cannot rejoin. | https://support.upwork.com/hc/en-us/articles/211067778-Who-s-eligible-to-join-and-use-Upwork | 2026-11-01, official-fetched |
| Profile approval | "Once your profile is approved, you can search for projects…". Upwork's beginner guide says profiles are reviewed "based on quality and current marketplace demand", so a profile can be rejected for being in an oversupplied skill area. The Title and Introduction fields cannot contain URLs or domain-style text. Turnaround time: **unverified**. | https://support.upwork.com/hc/en-us/articles/24492534968211-How-to-sign-up-as-a-freelancer-on-Upwork ; https://www.upwork.com/resources/upwork-for-beginners | 2026-11-06 fetched / demand quote is official-snippet |
| ID verification | May be required at actions such as submitting a proposal. You have 7 days to verify or the account may be put on hold. Needs a government photo ID; the ID country must match the profile country; names must match across ID, withdrawal method and tax info. A video or photo "visual" check is possible. Unverified accounts cannot submit proposals or withdraw. The optional ID badge costs 35 Connects (not refunded if you fail). | https://support.upwork.com/hc/en-us/articles/360001176427-How-to-verify-your-identity-as-a-freelancer | 2026-11-02, official-fetched |
| Contact rules | No contact details in your profile, proposals or pre-hire messages. All communication stays on Upwork until a contract starts. | 211063018 | 2026-11-06, official-fetched |
| Fixed-price protection | The client funds each milestone upfront (minimum $5). After you click Submit, the client has 14 days to approve or request changes; with no response, funds auto-release. Then a 5-day security hold applies before funds are Available. You have 7 days to respond to or dispute a refund request. You can dispute if a client refuses to release payment. | https://support.upwork.com/hc/en-us/articles/211063718-How-payments-for-milestones-and-fixed-price-contracts-work ; https://support.upwork.com/hc/en-us/articles/211062568-How-Upwork-protects-your-payments | 2026-10-19 / 2026-11-02, official-fetched |
| Hourly protection | Billed weekly (Mon–Sun UTC). The client reviews until Friday. Funds are available the following Wednesday, about 10 days after the week ends. Covers time from the time tracker only, not manual time or bonuses. Bonuses have a 5-day hold. | https://support.upwork.com/hc/en-us/articles/211063668-How-payments-for-hourly-contracts-work | 2026-11-01, official-fetched |
| Withdrawal | Enter tax info first. A new method becomes active after 3 calendar days. Direct to Local Bank: $0.99 (minimum $5+, arrives within about 4 business days, noon UTC cutoff). US ACH: free for a US tax address, $2.99 for a non-US tax address from 2026-09-01. USD wire: $50. Instant Pay (US): $2. PayPal, Payoneer and Direct to Wallet (BD, ID, PK, PH, KE) are available, but the Upwork fee for these is not stated. The beneficiary name must match your verified name. | https://support.upwork.com/hc/en-us/articles/211060918-How-to-get-paid-on-Upwork ; https://support.upwork.com/hc/en-us/articles/211060578 ; https://support.upwork.com/hc/en-us/articles/211063898 | 2026-10-31 / 10-30 / 10-29, official-fetched |
| **AI use: disclosure** | "We recommend that you inform your clients upfront about using generative AI technology on their projects, and ensure that they have not prohibited the use of all or certain generative AI tools for their projects." | https://support.upwork.com/hc/en-us/articles/22983791592595-How-to-use-Uma-Upwork-s-Mindful-AI-as-a-freelancer | 2026-10-29, official-fetched |
| **AI use: prohibited** | The User Agreement lists as misleading conduct: "using generative AI or other tools to substantially bolster your job proposals or work product if such use is restricted by your client or violates any third-party's rights". In short, AI is allowed unless the client restricts it. A 2023 Trust & Safety post says freelancers may use generative AI tools "unless expressly restricted by the client". | https://www.upwork.com/legal ; https://community.upwork.com/t5/Announcements/Trust-and-Safety-AI-Update-April-2023/ba-p/1294843 | official-snippet (legal page 403, wording not fetched) |
| AI-written proposals | Upwork's own Uma drafts proposals. Basic gets about 10 Uma messages a week; Plus gets full access. Client restrictions still apply. | 22983791592595 | 2026-10-29, official-fetched |
| **Bots and automation** | Any script, extension or third-party service that sends requests, collects data or acts "faster or more frequently than a human" is prohibited without an approved API key. No exceptions. Penalty: temporary restriction or permanent block. Even with a key, spamming proposals and scraping are off-limits. Job-watcher, auto-refresh and macro extensions are named examples. | https://support.upwork.com/hc/en-us/articles/43342677368467-Use-bots-and-other-automation-properly | 2026-11-02, official-fetched |
| AI training | Your content and work product may be used to train Upwork AI unless you or the other party opt out. Fraud and trust-and-safety training cannot be opted out of. | https://support.upwork.com/hc/en-us/articles/23808634769683 | official-snippet |
| Newcomer tactic: Talent Accelerator (pilot) | For new freelancers with no Upwork history. Limited invite-only group, chosen by skills, demand and readiness signals. Upwork-managed short fixed-price **paid** project, no Connects needed, standardized evaluation. 5 stars earns 6 months of Plus and 500 Connects; 4 stars earns 3 months and 200 Connects. | https://support.upwork.com/hc/en-us/articles/51482764713747-Learn-about-Upwork-s-Talent-Accelerator-program | 2026-10-28, official-fetched |
| Newcomer tactic: Rising Talent | Requires an invite from Upwork, OR a rating of 4.8+ and $250+ earned in 12 months. Also requires a 100% profile, a proposal or work in the last 90 days, the ID-verified badge, a withdrawal method, and no negative feedback. Benefits: badge, 30 Connects, ability to offer consultations. Not reachable in 7 days unless invited. | https://support.upwork.com/hc/en-us/articles/211063228-How-to-become-a-Rising-Talent-on-Upwork | 2026-11-01, official-fetched |

## 2. Fiverr

| Fact | Value | Source URL | Date / confidence |
|---|---|---|---|
| Seller fee | The freelancer receives 80% of the client's cleared payment, so the fee is 20%. The buyer separately pays 5.5% plus $3.50 on orders under $200 (snippet). | https://help.fiverr.com/hc/en-us/articles/34069565843985-How-Fiverr-works-for-freelancers | 2026-11-28, official-fetched |
| Clearance | Revenue is available 14 days after the order is completed. It is 7 days for "Seller Plus, TRS, and Pro Talent" freelancers. Early payout (1% fee) is only for eligible accounts, TRS or Seller Plus Premium. | https://help.fiverr.com/hc/en-us/articles/360010639617 ; https://help.fiverr.com/hc/en-us/articles/4402267122449-Early-Payout | 2026-11-27, official-fetched |
| Order auto-complete | Completes 3 days after delivery if the client takes no action. The client can extend the review by up to 5 days, more than once. If requirements are not submitted within 14 days, the order auto-cancels. | 360010639617 | 2026-11-27, official-fetched |
| Withdrawal | PayPal: $0, minimum $1, about 24h. Payoneer bank transfer: $1, minimum $20, 1–3 business days in local currency or 5–7 days as a USD wire. Payoneer account: $3, minimum $10. Waits: 24h after your first withdrawal, 24h after adding or changing a method, 48h after changing your phone. Maximum $5,000 per transaction. You must be 18+ to withdraw. | https://help.fiverr.com/hc/en-us/articles/360010530058-Withdrawing-your-earnings-managing-payout-methods | 2026-11-27, official-fetched |
| Cost to apply | There are no proposals or Connects. Buyer Requests were replaced by "Briefs" (2023, third-party). Briefs are now "fully replaced" by **Mira AI Headhunter**, according to a search snippet of the help article; that article now returns 404. | https://help.fiverr.com/hc/en-us/articles/37552341279633 (404 via API) | official-snippet |
| Mira (inbound leads) | Matches talent "based on multiple criteria such as previous projects completed on Fiverr and experience level", which disadvantages new sellers. Jobs with a budget under $250 are **not sent to talent**. Rolling out gradually. | https://help.fiverr.com/hc/en-us/articles/48756531483537-Finding-talent-with-Mira | 2026-11-27, official-fetched |
| Gig limits | New freelancers can have up to 4 active Gigs; Level 1/2 up to 10. Minimum price $5. Gigs go through automatic review. Some categories are "vetted-only", with evaluation taking up to 4 weeks. | https://help.fiverr.com/hc/en-us/articles/360010451397-Creating-a-Gig ; https://help.fiverr.com/hc/en-us/articles/10174705352081 | 2026-11-28 / 2026-11-27, official-fetched |
| ID verification | New freelancers "may be required" to verify before their Gigs appear in the catalog. Steps: phone (no VOIP), personal/business info (EU DSA), government ID plus selfie (physical ID, no VPN). The task stays locked until your first Gig is published. "Some new freelancers may also be required to pay a one time fee" for ID verification; the amount is **unverified**. It is free with Kickstart. | https://help.fiverr.com/hc/en-us/articles/6348992414097-Verifying-your-identity-as-a-new-freelancer | 2026-11-27, official-fetched |
| Seller Plus Kickstart | $15 a month, for new unleveled freelancers. Includes keyword and pricing data, AI Gig feedback, promotions and coupons, an onboarding session, ID verification, and priority support. Refund if cancelled within 48h. Whether it gets the 7-day "Seller Plus" clearance is **unverified**. | https://help.fiverr.com/hc/en-us/articles/27291415082257 | 2026-11-27, official-fetched |
| Level 1 threshold | Success score 5+, rating 4.4+, response rate 80%, 5 orders, 3 unique clients, $400 earned. | https://help.fiverr.com/hc/en-us/articles/360010560118 | 2026-11-28, official-fetched |
| Profile approval | Freelancers are reviewed at signup and Gig creation and are "subject to Fiverr's approval". Community threads report "We cannot approve your seller profile" rejections, with category saturation cited; that reason is unofficial. | https://help.fiverr.com/hc/en-us/articles/360050063113 ; https://community.fiverr.com/forums/topic/325033-we-cannot-approve-your-seller-profile/ | official-snippet / community |
| Age | 18+. Ages 13–17 only via a parent's or guardian's account. | 360010530058 ; https://www.fiverr.com/legal-portal/legal-terms/terms-of-service | fetched / ToS is snippet |
| **AI policy** | AI is permitted "across all service categories". Output must be "meaningfully refined and customized". "Generic, unmodified, or reused AI output does not meet Fiverr's quality standards." You must honor an explicit client request for non-AI work and disclose your workflow if the client states that preference. Gigs need not disclose every tool. Prohibited: deepfakes, unauthorized likeness, falsified documents or identities, misrepresentation, harmful content, manipulating public perception. Penalty for a trust breach, including misrepresenting AI use: cancellation, full refund, possible **permanent suspension**. | https://help.fiverr.com/hc/en-us/articles/34998793899665-Using-AI-on-Fiverr-Guidelines-for-freelancers-and-clients | 2026-11-27, official-fetched |
| Automation | Community Standards prohibit "artificial tools and/or automated processes (through software, scripts, bots…) to send mass messages", and AI imagery used to create or verify an account. | https://help.fiverr.com/hc/en-us/articles/32242973123985-Our-Community-Standards | 2026-11-28, official-fetched |
| Disputes | Resolution Center on the order page. Chargebacks are handled under the Seller Protection Program; recovered funds for completed orders carry a 45-day clearance. | https://help.fiverr.com/hc/en-us/articles/360010978618 | 2026-11-27, official-fetched |
| New-gig boost | No official document found that says new Gigs get a visibility boost. | — | unverified |

## 3. Freelancer.com

| Fact | Value | Source URL | Date / confidence |
|---|---|---|---|
| Project fee | Fixed-price: 10% or $5, whichever is greater, **charged when you accept the award** (and on any overage). Hourly: 10% of each payment. Contests: 10% or $5. | https://www.freelancer.com/feesandcharges | fetched 2026-11-28 (page © 2026) |
| **Cost to bid** | Bidding is free. "Free members receive initially 6 bids per month". You need a **minimum account balance of $20** before placing any bid; it "must remain available (unreserved) until the Freelancer's bid is accepted or withdrawn". It can be set higher for higher-risk profiles, regions or high-value projects. Below the threshold you cannot bid or accept invitations. Freelancer.com may refuse withdrawals that would take you below the minimum. | same ; https://www.freelancer.com/about/terms | fetched 2026-11-28 |
| Memberships (monthly) | Basic $4.99 (50 bids). Plus $9.99 with a 1-month free trial (100 bids, "High Value Project Bidding"). Professional $49 (300). Premier $99 (1500). Annual plans are discounted. | https://www.freelancer.com/membership | fetched 2026-11-28 |
| Bid upgrades | Sponsored bid: 0.3% of the max budget plus $0.90 (minimum $1.90, maximum $14.90). Highlight: $1. Sealed: $0.10. | feesandcharges | fetched 2026-11-28 |
| Withdrawal | Express, PayPal, Skrill and Payoneer card: $1 each. International wire: $25. Local bank deposit is listed as free. **Minimum withdrawal $50 after fees.** Maximum $10,000 a month. The **first withdrawal may be delayed up to 15 days**. Freelancer.com may require "Verified by Freelancer" KYC before any withdrawal. | feesandcharges ; /about/terms §20 | fetched 2026-11-28 (User Agreement "last modified 05 June 2025") |
| KYC | Government ID, a keycode photo, and 2 recent utility bills or bank statements. Review takes 2–3 business days. | https://www.freelancer.com/page.php?p=info/kyc_policy | fetched 2026-11-28 |
| Age | Must not be "under the age of 16". | /about/terms §3 | fetched 2026-11-28 |
| Milestones and disputes | Milestone Payment System holds escrowed funds. Dispute: after 4 days (14 if the freelancer filed), either side can move to paid arbitration at $5 or 5%, whichever is greater; the fee is refunded to the winner. | feesandcharges | fetched 2026-11-28 |
| Penalties | Taking work off-platform: 30% of the max budget. Chargeback when the freelancer is at fault: $25 or 10%. Inactivity (6 months without login): up to $14/month. | feesandcharges | fetched 2026-11-28 |
| AI policy | No AI clause found in the User Agreement or Code of Conduct (text searched for AI and artificial intelligence). An "AI Bid Writer" exists for Plus, Professional and Premier plans; the freelancer remains responsible for the content. Some individual clients ban AI-written bids in their posts. | /about/terms ; https://www.freelancer.com/info/codeofconduct ; https://www.freelancer.com/support/project/ai-bid-writer | fetched / AI Bid Writer is official-snippet (JS page) |
| Automation | "You will not use any robot, spider, scraper or other automated means to access the Website … including … our API … without our express written permission." | /about/terms §33 | fetched 2026-11-28 |
| Code of Conduct | "I will not underbid to avoid fees." "I will only bid on projects that I plan to complete." | /info/codeofconduct | fetched 2026-11-28 |

## 4. PeoplePerHour (PPH)

| Fact | Value | Source URL | Date / confidence |
|---|---|---|---|
| Service fee (lifetime billing per buyer) | 20% below £250. 7.5% from £250 to £5,000. 3.5% above £5,000. All excluding VAT. Minimum fee £1 per invoice. | https://support.peopleperhour.com/hc/en-us/articles/205218337-Freelancer-commission-fees | 2026-11-08, official-fetched |
| Proposal credits | 15 free credits a month, with no rollover. 1 credit per proposal. Bought credits roll over (price **unverified**). Featured Proposal needs an extra Featured credit. Since 2024-03-21 the first proposal on a job is no longer free, because of bots posting "low quality AI Slop". | https://support.peopleperhour.com/hc/en-us/articles/205217547 | 2026-11-24, official-fetched |
| Application | Verify email, then fill the form: genuine photo, title, location (checked against your IP), skills, about. Then "choose between our two subscriptions" (PPH only, or TopAccess) and a moderation team reviews you. Review time is **unverified**. Whether a paid subscription is mandatory, and its price, is **unverified**; a third-party source gives TopAccess at $29.95/mo. | https://support.peopleperhour.com/hc/en-us/articles/4408655983633-Freelancer-Application-Process | 2026-11-24, official-fetched |
| Decline reasons | Contact details in the profile, a location that does not match your IP, or a profile photo that is not genuine. | https://support.peopleperhour.com/hc/en-us/articles/360039120094 | 2026-08-30, official-fetched |
| Qualifying period | New freelancers have 3 months to make 2 sales or bill £100, with an average of 4+ stars. Otherwise the account becomes "limited". Paid extensions are available. | https://support.peopleperhour.com/hc/en-us/articles/205217837 | 2026-11-23, official-fetched |
| Payment and clearing | Ask for funds in escrow before starting, or use pre-funded milestones. After an invoice is paid, processing takes up to 3 working days. Funds become withdrawable after a clearing period of about **14 working days**. Withdrawal processing takes about 2 working days; PayPal and Payoneer then arrive in minutes, international bank in 3–7 days. | https://support.peopleperhour.com/hc/en-us/articles/205217797 ; https://support.peopleperhour.com/hc/en-us/articles/205218447 | 2026-11-05 / 11-06, official-fetched |
| Disputes | You must have offered revisions before raising one. The freelancer pays a Dispute Fee (amount **unverified**). WorkStream messages are the sole evidence. | https://support.peopleperhour.com/hc/en-us/articles/205218397 ; https://support.peopleperhour.com/hc/en-us/articles/205218317 | 2026-07-27 / 09-17, official-fetched |
| **AI policy** | Offers policy: "Let the Buyer know if the deliverable you create will be primarily achieved using Artificial Intelligence (AI)." PPH's own AI ranks proposals as "Recommended" or "Low relevance". | https://support.peopleperhour.com/hc/en-us/articles/205218167 ; https://support.peopleperhour.com/hc/en-us/articles/360019616474 | 2026-09-25 / 08-23, official-fetched |
| Age and countries | — | — | unverified |

## 5. Contra

| Fact | Value | Source URL | Date / confidence |
|---|---|---|---|
| Freelancer commission | "Contra is always commission-free for all creatives." Pro costs $29/mo or $199/yr. | https://contra.com/pricing | fetched 2026-11-28 |
| Free-plan limits | Job opportunities: "Limited" on Free, "Unlimited" on Pro (exact cap **unverified**). Pro is boosted in Discover and jobs. | same | fetched 2026-11-28 |
| Platform fee (paid by client) | Free plan: $15 per payment of $1–$499, $29 per payment of $500+. $0 if the freelancer is on Pro. Plus client card processing of 2.9% + 30¢ (more for international cards or conversion). | https://help.contra.com/en/articles/9322934-fees-overview | article dated 2026-08-06, official-fetched |
| Payouts | Standard payouts are free; faster payouts cost 2% on Free and nothing on Pro. Processor fees are passed to the freelancer: bank $0–$8 with 0.4–1% FX, PayPal 2%, Payoneer capped at $3, USDC 2% (Free) or 1% (Pro). Not supported: Russia, Iran, North Korea, Cuba, Syria. | https://client-help.contra.com/en/articles/9708244-payout-options-for-contractors | 2026-08-06, official-fetched |
| Milestones | The client deposits each milestone. The client has **120 hours** to accept or request revisions, otherwise funds release to the freelancer's wallet. A help-center snippet says "within three days", which conflicts. | https://contra.com/policies/terms | fetched 2026-11-28 |
| Hourly | "Invoice-billed hourly rate projects hold no upfront funds in escrow and carry a risk of non-payment." | same | fetched 2026-11-28 |
| Disputes | A dispute holds funds for up to 3 months. If it is still unresolved with no escrow agent or order, funds release to the freelancer. | same | fetched 2026-11-28 |
| Eligibility | 18+ or the age of majority. Business use only. ID checks run through Stripe and Persona. | same | fetched 2026-11-28 |
| AI policy | The terms describe only Contra's own "Indy AI" tool. No rule on AI-made deliverables was found. | same | unverified |

## 6. Guru

| Fact | Value | Source URL | Date / confidence |
|---|---|---|---|
| Free plan | 10 bids a month (1 bid per quote). 9% job fee on Basic; paid tiers go down to 5%. Paid-tier prices conflict between sources. | https://www.guru.com/pricing-freelancer/ | official-snippet (403 when fetched) |
| SafePay | The employer funds SafePay. Arbitration costs $25 or 5% of the balance, waived if the balance is $50 or less. The employer pays a 2.9% handling fee. | https://www.guru.com/safepay/ ; https://www.guru.com/help/freelancer/cost-of-arbitration-freelancer/ | official-snippet, pages about 800 days old |
| Withdrawal | PayPal: no Guru fee, minimum $25. Wire (non-US): $9, minimum $50. Non-US bank: $1, minimum $100 (blog). Payoneer removed 2023-10-05. | https://www.guru.com/help/freelancer/paypal/ ; https://www.guru.com/help/freelancer/wire-transfer/ | official-snippet, may be stale |
| AI policy, approval time, age | — | — | unverified |

## 7. Brief notes on the rest (what matters to a newcomer)

| Platform | Key fact | Source URL | Date / confidence |
|---|---|---|---|
| Toptal | Fewer than 3% accepted, through 5 stages (language, skills, live screen, test project, ongoing tracking). The test project alone takes 1–3 weeks. **Not viable within 7 days.** | https://www.toptal.com/top-3-percent | official-snippet (page about 3.5 years old) |
| Arc.dev | Vetted network (technical, English and remote-readiness checks). Developer-side fees and vetting time **unverified**. Treat as not viable within 7 days. | https://arc.dev | third-party only |
| Braintrust | 0% fee taken from talent; the client pays 15%. Talent goes through network vetting. Time to first job **unverified**. | https://usebraintrust.com/frequently-asked-questions | official-snippet |
| Malt | Freelancer fee 5%; some France, Spain and Belgium projects pay 10% for the first 6 months. **Requires an already-registered business** (sole trader or company) in an "open" country; registration from blocked countries is refused. Eligible projects pay out within 10 days of client validation. | https://help.malt.com/hc/en-150/articles/29539691425938 ; https://help.malt.com/hc/en-150/articles/29511599491090 | 2026-11-25, official-fetched |
| Workana | Profile moderation takes **15–30 days**, and you cannot submit proposals until approved (paid "Priority Moderation" exists). Commission per client: 20% on $0–300, 10% on $301–3,000, 5% above. The client pays 4.5%. Proposals are free, with optional plans (Explorer about $1/day, 52 extra connections/week). | https://help.workana.com/hc/en-us/articles/27631123168279 ; https://help.workana.com/hc/en-us/articles/360041235874 ; https://help.workana.com/hc/en-us/articles/360040846094 | 2026-10-29 / 11-25, official-fetched |

---

## Ranking for a new profile doing small technical/data jobs, aiming for a first paid contract within about 7 days (by 2026-12-05)

The ranking is a judgment built on the facts above, not a sourced fact. "Contract" here means the job is awarded. Cash you can actually withdraw by Dec 5 is close to impossible everywhere except Contra, because of review windows and holds.

| Rank | Platform | Cash cost before the first application | Fee on a $100 first job (freelancer side) | Onboarding gate | Earliest withdrawable after client approval | AI stance | Verdict |
|---|---|---|---|---|---|---|---|
| 1 | Upwork | $0 if free Connects are granted. Some new accounts must first buy Connects ($0.15 each, minimum purchase reportedly 10 = $1.50) or join Plus. Each proposal is about 2–16+ Connects (third-party estimate) = about $0.30–$2.40+ | 0–15%, shown before you submit | Profile approval depends on demand; ID verification can be demanded at proposal time (7-day window) | Fixed-price: 5-day hold after approval (client has up to 14 days to approve). Hourly: about 10 days. | Allowed unless the client restricts it; disclosure recommended; no bots, so a human submits everything | Best odds: largest flow of small jobs, escrow, Talent Accelerator pilot for new accounts. Risks: approval and Connects gate. |
| 2 | Freelancer.com | **$20 minimum balance** that stays effectively locked; 6 free bids a month | 10%, minimum $5, taken when the award is accepted | Light. KYC may be required before withdrawal (2–3 business days). Age 16+ | First withdrawal delayed up to 15 days; $50 minimum withdrawal | No platform AI rule found; no automated access | Fast awards on small jobs, but the deposit, $5 minimum fee and $50 minimum withdrawal hurt micro-jobs. |
| 3 | Fiverr | $0, or $15/mo Kickstart; possible one-time ID fee (unverified) | 20% | Gig review plus ID/phone verification before Gigs list; 4-Gig cap | 14-day clearance (7 days for Seller Plus/TRS/Pro) | Allowed if refined; honor non-AI requests; misrepresentation can mean a ban | Passive. A new Gig depends on organic discovery, and Mira favors sellers with Fiverr history and skips jobs under $250. Run in parallel; do not count on it. |
| 4 | PeoplePerHour | 15 free proposal credits a month; a subscription choice at application (cost unverified) | 20% (minimum £1) | Moderation review (time unverified); 3-month qualifying period | About 14 working days of clearing | Must tell the buyer if an Offer's deliverable is primarily AI | Workable if approved quickly; UK/EU-leaning buyers. Long clearing time. |
| 5 | Contra | $0 (free plan has "limited" job access) | 0% for you, but the client pays $15 on payments under $500 (free plan) | Light (ID through Stripe/Persona) | Released to your wallet when approved, or after 120h; standard payouts free; 0–3 days in most countries | No deliverable rule found | Cheapest to start, but job volume for small data/tech tasks is unverified and creative-leaning. |
| 6 | Guru | 10 free bids a month | 9% | Unverified | Unverified | Unverified | Low priority; facts are stale. |
| — | Toptal / Arc / Braintrust / Malt / Workana | — | — | Multi-week vetting; Malt needs a registered business; Workana moderation takes 15–30 days | — | — | Not viable for the Dec 5 goal. |

**Practical constraint across platforms:** Upwork's help center and Freelancer.com's terms both ban automated access, and Fiverr's ban automated mass messages. So Claude Code can draft proposals and deliverables, but a human must browse, submit and message by hand. On Upwork, also check each job post for an AI restriction before using AI on that job.

## What I could not verify

1. **Upwork**:
   - The service-fee percentage a brand-new freelancer actually sees on small jobs. Only the 0–15% range is official.
   - An official range for Connects per proposal.
   - The exact free Connects for a new Basic account (the help center says "variable").
   - The minimum Connects purchase that counts as "qualifying", and which accounts get that gate.
   - The current Freelancer Plus price.
   - Profile approval turnaround.
   - Upwork-side fees for PayPal and Payoneer.
   - The current User Agreement wording on AI. upwork.com/legal returns 403; the quote is from a search snippet.
   - Details of dispute mediation.
2. **Fiverr**:
   - The amount of the one-time ID-verification fee, and who is charged.
   - Whether Kickstart members get the 7-day clearance.
   - Any documented visibility boost for new Gigs.
   - Current profile-approval criteria.
   - The exact help-center text saying Mira replaced Briefs (the article now returns 404).
   - Whether programming or data subcategories are vetted-only.
3. **Freelancer.com**:
   - Whether the $20 minimum is set higher for a given country or category for this user. It is "as notified".
   - How fast awards come for new profiles. Speed is an inference, not a sourced fact.
   - The full AI Bid Writer text (the page is rendered with JavaScript).
4. **PeoplePerHour**:
   - Application review time.
   - Whether a paid subscription is mandatory to apply, and its price.
   - Prices for proposal credits and featured credits.
   - The dispute fee amount.
   - Age and country rules.
5. **Contra**: the free-plan job-application cap, demand for small data/tech jobs, any AI rule for deliverables, and the 120h versus 3-day milestone conflict.
6. **Guru**: current plan prices, current withdrawal fees (sources are about 800 days old), AI policy, and approval process.
7. **Arc.dev and Braintrust**: vetting duration and developer-side fees. **Toptal**: total time to acceptance.
8. Any platform's measured "time to first contract" for new profiles. No official data exists.
