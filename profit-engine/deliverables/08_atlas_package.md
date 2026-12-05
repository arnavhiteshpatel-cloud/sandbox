# 08 Atlas package: competitive advantages for the equipment-finance brokerage

Date: 2026-12-05. Atlas is the owner's existing project, so this package does not restart it. It adds tools, data and a test plan.

**Verdict: BUILD AND LAUNCH, dealer/vendor-led.** Independent red team RT3 scored it 70/100, the strongest Category B opportunity this project found.

- **The software is internal tooling.** It makes Atlas faster and more accurate. It is not a moat and not a product to sell.
- **The public-data lead feed is a side experiment**, to be killed if it does not produce.

## 1. What exists now

| Asset | Where | Status after audit and fixes | Use it for |
|---|---|---|---|
| **Atlas Workbench** (one HTML file, works offline) | `software/atlas_workbench/dist/atlas_workbench.html` | Calculator and commission maths independently verified to 1e-6 (audit). Funder-match and pipeline import/export defects AW-01..05 fixed; see `09_independent_audit.md` for re-verification status. | Payment quotes with advance payments and residuals; buy-rate vs sell-rate commission; funder shortlist by state, ticket, time in business, FICO and equipment; deal-structuring simulator; objection scripts; a simple pipeline |
| **Funder database**, 36 funders | `research/L_atlas/funders.csv` | Published criteria only. "null" means the funder does not publish it. Label per row. | Choosing where to send a deal; recruiting funder relationships |
| **Category map**, 14 categories | `research/L_atlas/categories.csv` | Analyst scores, labelled `estimated` | Choosing a vertical |
| **Compliance map** | `research/L_atlas/compliance.md` | Statute text read for FL, MO, NY and federal TCPA/Reg Z; the rest is third_party | Pre-launch legal checklist (section 4) |
| **Signal Engine** | `software/signal_engine/` | 22 tests pass. Audit defects SE-01..12 fixed (one critical). Runs daily on a laptop. | 90-day side test of public-data prospecting (section 5) |
| **Financial model** | `deliverables/10_financial_dashboard.html`, tabs "Atlas" and "Signal funnel" | Interactive; every figure is an estimate | Planning hires, sensitivity, kill rules |

## 2. Where Atlas can actually win (and where it cannot)

| Atlas cannot win on | Because |
|---|---|
| New units from big OEM dealers | Captive finance (Kubota, Bobcat, CAT) owns those deals |
| Under $30k point-of-sale | Clicklease is embedded in 2,123 dealer pages (observed sitemap) |
| Instant multi-lender quotes | LeaseQ, Taycor and others already do it |
| Start-up truckers | Funders restrict them: real estate, 25% down, GPS. Lead lists are saturated (RT2, RT3) |

| Atlas can win on | Evidence |
|---|---|
| **Used construction and vocational equipment, $25k–$300k, Midwest** | 14 of 36 funders name construction. B–C paper suits brokers. Independent used-equipment dealers have no captive finance arm (Team L, estimated) |
| **Speed and fit** | The Workbench shortlists funders whose published box fits the deal, which avoids blind multi-submits. The red team found funders penalise undisclosed dual submission (CHB guide, observed) |
| **Dealer-embedded quoting** | A dealer gets a monthly payment figure in minutes and a soft-pull pre-qualification link (L-02, to validate) |
| **Established-business signals** | Contractors registering 3+ truck fleets, $250k+ permits and heavy-industry federal awards under $2M are visible days to weeks before a dealer calls (Signal Engine). They supplement the dealer channel; they do not replace it |

**Honest moat assessment:** nothing here stops a competitor from copying it. The durable advantages are relationships (dealers, funders) and execution speed. The tools only lower the time per deal.

## 3. Economics

Source: RT3 and the dashboard. All figures are estimates.

- **Per deal:** $40–75k ticket; 4–6 points + spread; **about $3,000 net revenue per funded deal** (conservative $2,500, optimistic $3,500). No credit risk; minor clawback risk on early defaults.

**Owner EBITDA by year** (dashboard 10 at its default inputs; reps counted as expected values)

| Case | Y1 | Y2 | Y3 | Y4 | Y5 |
|---|---|---|---|---|---|
| Conservative | −$2k | $24k | $67k | $95k | $95k |
| Base | $37k | $96k | $168k | $294k | $336k |
| Optimistic | $112k | $204k | $390k | $536k | $791k |

RT3's own hand estimates were close: base Y5 $321k, conservative $120k, optimistic $800k. The dashboard is the version to use, because its inputs can be changed. On the owner's $300–400k income target:
- **Base case:** reached in Y5.
- **Optimistic case:** reached in Y3.
- **Conservative case:** never reached.

**$1–3M EBITDA** would need 25–60 productive reps, or funding the deals with its own capital and a credit facility. RT3 judges that not credible within 5 years on $100k.

**Sensitivity**, the numbers that decide it:
1. **Deals per productive rep.** 4 vs 2.5 per month moves Y5 from about $336k to about $142k on the dashboard.
2. **Net revenue per deal.** ±$1k moves Y5 by about ±$209k ($128k at $2,000; $545k at $4,000).
3. **Funded deals per active dealer.** Team L's 0.1–0.3 per month is unvalidated. This is what the 30-day plan measures first.

**Hiring plan (RT3):**

| When | Hire |
|---|---|
| Y1 | Solo; part-time processor or VA from about month 9 |
| Y2 | One experienced rep who brings funder relationships |
| Y3 | Two or three more reps and a full-time processor |
| Y5 | Sales manager at 6+ reps |

Reps are paid 40% of commission (1099) and ramp for 6 months. Expect about half to fail.

**Maximum realistic loss:** $40–75k out of pocket (tools, registration and bond, travel, rep draws), plus forgone salary.

## 4. Compliance checklist (do before the first deal)

This is not legal advice. Items marked *verify* need a lawyer or the regulator's own page.

1. **Missouri:** RSMo 427.300.5 requires brokers to register with the Division of Finance and hold a **$10,000 surety bond**, renewed each January 31 (statute text observed). It is ambiguous whether a lease/PMSI-only broker must register. **Ask counsel; budget the bond (about $100–300/yr premium, estimated).**
2. **California:** AB 2116 reportedly requires a licence for providers *and brokers* from 2028-07-01 (third_party, **verify**). Funders already ask about a California Financing Law licence (observed: Amur, SLIM). Avoid CA deals until this is checked.
3. **New York:** EFAs and loans up to $2.5M are covered, and a broker presenting offers is a "provider" (observed §801/802). Pass the funder's disclosure on unaltered.
4. **Business-purpose documentation on every application.** Reg Z exempts business-purpose credit (observed). Sole proprietors buying mixed-use items (pickups, mowers) are the risk.
5. **TCPA:** no autodialed or prerecorded calls to cell numbers without prior express consent, including B2B cells (observed 47 CFR 64.1200). Hand-dial, scrub against the DNC list, and store consent records.
6. **CAN-SPAM** on every email: honest headers, physical address, working opt-out.
7. **No advance fees** (banned in FL, GA, KS). **No undisclosed dual submissions.** Never alter funder disclosures.
8. **Watch list:** TX/CT/VA registration applies **only if Atlas brokers MCA/sales-based financing**. Stay out of MCA unless registered.

## 5. The 90-day test plan

The first 30 days in detail are in `11_first_30_days.md`.

| Test | What | Success | Kill or adjust |
|---|---|---|---|
| **A. Dealer channel (L-02/L-03)** | 40 independent Midwest used-construction/vocational dealers. Personal emails and visits (drafts in `07_customer_acquisition/atlas_dealer_outreach.md`). Offer: same-day payment quotes + a soft-pull pre-qualification link | ≥8 meetings, ≥4 dealers sending deals, ≥2 funded deals by day 90 | <3 meetings after 40 contacts → change the offer or vertical (medical/dental or trailers per `categories.csv`) |
| **B. Signal side test** | Hand-work 300 Signal Engine equipment leads (tier B/C, contractors and established fleets). Personalised email only; log every outcome with `signalengine mark` | ≥2 funded deals from 300 leads (RT3 kill line) | <2 funded → stop direct outreach; keep the engine for dealer-meeting prep only |
| **C. Funder panel** | Get approved with 6–8 funders covering A–D paper in the target vertical (from `funders.csv`: e.g. NMEF, Maxim, CHB, Dakota, SLIM, Amur, Quality, Stearns) | Approved on ≥6 by day 45 | Fewer → join AACFB (directory of broker-friendly funders) |

Every outreach message is a draft until the owner authorises it. This project sent nothing.

## 6. Weekly KPIs (track in the Workbench pipeline or a sheet)

| KPI | What it tells you |
|---|---|
| Dealers contacted, meetings, active referring dealers | Dealer channel |
| Applications, approvals, funded deals, average ticket, net revenue per deal | Conversion and deal economics |
| Days from application to funding | Speed |
| Funders submitted per deal | Fit; aim for ≤1.5 |
| Signal leads worked, replies, funded (from `signalengine status` + `lead_status`) | Side-test progress |
| Owner hours per funded deal | Owner efficiency |

## 7. Open questions this project could not answer

- Real funded-deal rates per dealer and per rep. These are the biggest unknowns; no public data exists.
- California AB 2116 text and effective scope; Utah, Georgia and Kansas statute text (sites blocked automated fetches).
- Whether Pawnee Leasing still funds (site stale since 2022). National Funding's broker programme is closed.
- Typical (not maximum) funder payouts. Funders publish only maximums ("up to 15 points").
