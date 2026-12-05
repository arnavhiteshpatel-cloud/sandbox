# Team D/H: Procurement intermediary + government surplus (findings)
Retrieved 2026-12-05. Saved by the coordinator from Team D/H's hand-back (the team's own write was blocked). Raw samples in `raw/`. No registration, bids or contact.

## Verdicts
- **Procurement intermediary:** real business, **not Category A**. High-volume quoting (~100 quotes/week) needs a hired quoter → Category B. D-01 VALIDATE (paper-trade first, no registration). D-02 SAM.gov small-business set-aside reseller (nonmanufacturer-rule waiver $15k–$350k) VALIDATE. Buying a DIBBS/SAM course: REJECT.
- **Surplus:** selling alerts REJECT (D-08: GovAuctions.app sells flip scores + sold comps at $7/mo). Heavy-equipment valuation REJECT (D-09: Rouse/EquipmentWatch incumbents; Purple Wave/IronPlanet robots.txt block results pages). Flipping (D-07): 4-week paper test only.

## Part 1: Procurement
| Claim | Label | Source |
|---|---|---|
| FY26 contracts ≤$250k to recipients in IL/WI/IN/IA/MO/KY, NAICS 42: 305,688; DLA top agency ($685.1M) | observed | USAspending `spending_by_award_count` (raw/usaspending_aggregate_queries_2026-12-05.json) |
| Top recipients are prime vendors: Cardinal $347.1M, DMS Pharma $204.2M, SupplyCore $49.9M | observed | raw/usaspending_top_recipients_midwest_naics42_lt250k.json |
| DLA nationwide FY26: 2,970,608 awards $0–15k ($3.99B); 272,859 awards $15k–350k ($13.97B), incl. prime-vendor orders | observed | same API |
| GovParts LLC (IN) 1,451 DLA actions, $19.08M; Hoosier Industrial (IN) 1,051, $18.00M; GLA Global (IL) 540 | observed | raw/usaspending_dla_*.json |
| Offers on their ≤$15k awards: GovParts median 3 (1–8, n=21); Hoosier median 4 (1–18, n=25); mostly no set-aside | observed | /api/v2/awards/{id}, e.g. https://www.usaspending.gov/award/CONT_AWD_SPE7M126P5657_9700_-NONE-_-NONE- |
| Random 40 DLA $2–15k Midwest awards: many to OEMs (Oshkosh, AM General, Boeing); 10/40 "only one source" | observed | raw/usaspending_dla_small_award_competition.json |
| Micro-purchase threshold $15,000; simplified acquisition threshold $350,000, effective 2025-10-01 | verified | https://www.acquisition.gov/tableofeffectivedatesforMPTandSAT ; Federal Register 2025-16412 |
| Nonmanufacturer rule, limits on subcontracting, ostensible-subcontractor rule do not apply to small-business set-asides between the two thresholds | observed | https://www.ecfr.gov/current/title-13/section-121.406 |
| Prompt Payment: due 30 days after payment period starts; late interest 4.75% (Jul–Dec 2026) | observed | https://www.ecfr.gov/current/title-5/section-1315.4 ; https://www.fiscal.treasury.gov/prompt-payment/ |
| DIBBS quoting needs SAM registration + CAGE; micro-purchases auto-evaluated daily | third_party | https://www.dla.mil/Small-Business/Vendor-Opportunities/ (403; search snippets) |
| DIBBS blocks automated clients ("Request Rejected"); packaging/traceability rules unknown (master solicitation 403) | observed / unknown | https://www.dibbs.bsm.dla.mil/ |

**Live example solicitations** (public SAM CSV: 101 unique active Midwest solicitations, 36 for goods):
- Plastic bags, APHIS Kansas City, SB set-aside: https://sam.gov/opp/0674cd0a6de24221b339c71fe7f9331a/view
- Transport chain, Navy Crane IN: https://sam.gov/opp/18c670d2d5e34362b27881beaaa09571/view
- Hose assemblies, Rock Island IL: https://sam.gov/opp/f302a57d2f9541c0856acc739fe63618/view
- ORCA-Quest 2 camera, Argonne IL: https://sam.gov/opp/8b1c0f71c2b346a2bcd17ac60a321858/view
- Oxygen regulator, DLA Davenport IA: https://sam.gov/opp/71d520ac51714be3a64f76ff2ab49358/view
- Iowa DOT hydraulic cylinders RFQ: https://bidopportunities.iowa.gov/Home/BidInfo?bidId=3d657145-9afd-4836-b50e-50a1c1543222
- Iowa DNR tree saw "or equivalent": https://bidopportunities.iowa.gov/Home/BidInfo?bidId=56a47586-b0db-4c49-b9b8-efdca1ec7522 (bidding requires IMPACS/Jaggaer registration)

Out-of-state resellers win Midwest buys: Aerobase Group (FL) $36,677 hydraulics trainer in MO; L.A. Foods (CA) ~$30k Terre Haute food orders (observed, SAM award notices).

**Economics (estimated):** avg award $3k, gross margin 12–18%, win rate 3–8%, 15–30 min/quote → ~100 quotes/week to win 3–8 awards. With a hired quoter at $4.5k/mo: ≈ −$3.4k/mo at 5 awards, ≈ +$1.5k/mo at 15, ≈ +$6k/mo at 40. $500–$2k float covers only 1–3 open micro-awards over a 30–60 day cash cycle. 5 h/week is not enough.

**Courses/tools (saturation signal):** DIBBS Masterclass $85 (observed, govology.com); Launch & Bid Academy $1,597/$1,997 (observed); Skool UnderContract $97/mo (third_party); DIBBSFlow $299–$499/mo per CAGE (third_party); HigherGov $500/$2,500 per year (observed, highergov.com/pricing).

**Unverified:** GSA Schedule onboarding (gsa.gov 404), university portals, state bid tabulations.

## Part 2: Surplus
- **GSA Auctions API (observed):** 303 redirect to a signed S3 `active-auctions.json`, 964 lots. Fields: saleNo, lotNo, itemName, lotInfo, property address/state/zip, aucStartDt/EndDt, highBidAmount, biddersCount, reserve, aucIncrement, agency, contracting-officer contact, itemDescURL, imageURL. 122 lots in the six states; 502 with no bidders; median high bid $110. **No closed prices.** DEMO_KEY 30/hr, 50/day; free key 1,000/hr.
- **GSA "Auction Sale Data":** CC0, annual (third_party: https://catalog.data.gov/dataset/auction-sale-data; page timed out).
- **robots.txt (observed):** GovDeals Crawl-delay 5 (ToS unknown, 403); Public Surplus allows `*`; Municibid disallows /search; Purple Wave disallows /auction/results*; IronPlanet disallows search results; Bidadoo allows all, Crawl-delay 10.
- **Incumbents:** GovAuctions.app free / Pro $7/mo, ~55 sources, claims 540k+ sold comps (observed); Apify/Bright Data GovDeals scrapers (third_party); EquipmentWatch quote-only (observed); Rouse 400+ clients, $59B evaluated/yr, no public prices (observed); Sandhills/MachineryPulse/AuctionTime unreachable.

## Data sources
| Source | Access | Key | Reuse terms | Live-tested |
|---|---|---|---|---|
| USAspending API v2 | REST | No | US gov public | Yes |
| SAM Opportunities API | REST | SAM key; 10 req/day without role, 1,000/day with | Not stated | 404 with DEMO_KEY |
| SAM full opportunities CSV | Public file (S3 redirect, daily, ~241 MB) | No | Public | Yes |
| DLA DIBBS | Web UI | CAGE + account | DoD system | Blocked |
| GSA Auctions API | REST → S3 JSON | api.data.gov key (DEMO_KEY works) | Public | Yes |
| Iowa bids (`/Home/DT_HostedBidsSearch`) | Public JSON | No | Not stated | Yes |
| Chicago contracts (Socrata rsxa-ify5) | SODA | No | City open data | Yes |
| Cook County (Bonfire), IL BidBuy, MissouriBUYS, Indiana IDOA | JS/HTML | Registration to bid | Not stated | 200, no API |
| WI VendorNet/eSupplier, KY VSS/eMARS | JS app / login | Yes | Not stated | Not usable |
| GovDeals, Public Surplus, Municibid, Purple Wave, IronPlanet, Bidadoo | HTML | No | Terms not retrieved | robots.txt only |

Gaps: shared web-search budget ran out; GSA Schedule rules, university purchasing, Sandhills pricing, GovDeals terms unverified.
