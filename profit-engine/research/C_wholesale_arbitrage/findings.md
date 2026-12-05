# Team C/G — Wholesale→marketplace, pricing inefficiencies, arbitrage, resale
Retrieved 2026-12-05. Labels per EVIDENCE_STANDARD. Nothing bought, listed, bid on, or contacted. eBay search pages were **not** fetched: eBay's robots.txt (observed, `v30.2_COM_August_2026`) states "use of robots or other automated means to access the eBay site without the express permission of eBay is strictly prohibited" and disallows `/*_kw`. A direct eBay help-page fetch also hit a bot checkpoint. All eBay listing figures below come from search-engine snippets → `third_party`.

## Verdict (short)
**No wholesale-to-marketplace or scanner mechanism survives.** The owner's earlier failures (eBay wholesale dropship, FBA, Walmart) are consistent with what we found: the gap that a scanner would detect is either (a) negative (surplus/grey supply sets the eBay price below distributor cost), (b) closed by policy (retail arbitrage banned; MAP/UMAP; brand "unauthorized source" policies), or (c) not legally/technically observable at scale (sold-price data is restricted). One mechanism is kept alive at **PROMISING BUT REQUIRES MORE EVIDENCE**: used/surplus industrial-parts auction lots resold through a third-party lister/consignor, tested first as a **zero-purchase paper trade**. Confidence low.

## 1. Data access reality (sold prices)
| Source | Sold data? | Access / price | Automated-use terms | Label |
|---|---|---|---|---|
| eBay Browse API | No — active listings only | Free dev tier | API License Agreement (page 403, not read) | third_party (vendor page apify.com; consistent with eBay docs) |
| eBay Marketplace Insights API (`item_sales/search`) | Yes, ≤90 days, max 10,000 items/call, category ID required | **Limited Release** "available only to select developers approved by business units"; forum reports of refusals ("unable to grant access… reserved for eBay's approved partners") | n/a | third_party (eBay docs via search snippets; direct fetch returned no content) |
| eBay Product Research (ex-Terapeak) | Yes, up to 3 years | Free in Seller Hub; requires ≥1 active listing or a sale in last 90 days | Manual UI only; scraping barred by User Agreement/robots.txt | third_party (eBay help snippets) |
| eBay sold-search UI | Yes | Reportedly signed-in only since July 2026 | robots.txt prohibits automated access (observed); Jan-2026 User Agreement update explicitly bans scraping bots incl. LLM bots (third_party: theregister.com 2026-01-22, ecommercebytes 2026-01-21) | observed/third_party |
| Keepa API (Amazon price + sales-rank history) | Price/rank history, not unit sales | From €49/mo (20 tokens/min); €129 (60/min); €459 (250/min); €879 (500/min) | Licensed API | third_party (revenuegeeks; keepa.com JS page unreadable) |
| PriceCharting API | **No** historic sales ("Historic prices and historic sales are not supported") | Paid subscription; CSV only for "Legendary" | Internal use only; redistribution needs commercial license | observed (pricecharting.com/api-documentation) |
| 130point | Shows accepted Best-Offer prices (US only) | Free web | Availability intermittent (forum reports) | third_party |
| WorthPoint | Archive of sold prices | Price page 403 | — | unknown |
| Sandhills Auction Values / AuctionTime | Heavy-equipment auction results | Free registration (web) | No API/licensing terms found | third_party |
| Walmart | No public sold-data API found | — | — | unknown |
| Facebook Marketplace | No | — | Meta ToS 3.2.3 bars automated collection without prior permission | third_party (developers.facebook.com snippet) |

**Implication:** a lawful sold-price scanner for eBay must run on Marketplace Insights (not available to us) or on manual Product Research. That alone kills a scalable eBay-side scanner product.

## 2. Marketplace and supply-side policy reality
- **eBay:** "Dropshipping, where you fulfill orders directly from a wholesale supplier, is allowed"; buying from "another retailer" to ship to the buyer is not allowed; penalties up to suspension (observed, ebay.com/help id=4176 fetched 2026-12-05).
- **Amazon:** drop shipping only if you are seller of record; buying from another online retailer that ships direct is prohibited; MFN can be restricted (third_party: seller-forum quotes; Amazon policy page not fetchable).
- **Walmart:** seller of record; packaging policy prohibits shipping in other retailers'/manufacturer-identifying boxes for DSVs (third_party snippets of marketplacelearn.walmart.com).
- **Rockwell/Allen-Bradley:** warranty only for products "purchased from an authorized source"; no firmware/software licence for unauthorized purchases; calls "new" items on marketplaces grey/possibly counterfeit (third_party: rockwellautomation.com search snippets, 12 regional copies).
- **Goodman HVAC:** "No warranty coverage is offered on Goodman brand equipment purchased by consumers over the Internet" (observed, goodmanmfg.com/support/internet-purchases).
- **Standard Motor Products:** unilateral MAP policy with a MAP administrator (third_party snippet of standardbrand.com PDFs). Dorman: not found (unknown).
- **Turn14:** dealer needs "professional retail storefront, shop facility, or proprietary website", sales-tax licence + FEIN, vehicle expertise, value-added services (installation, tuning, content), single-industry focus, and an opening "buy-in" order of unstated size (observed, turn14.com/become_customer).
- **Meyer / Keystone / D&H:** approved dealer account required; criteria not published (third_party integrator pages; D&H: "no cost to open an account", no stated minimums found).
- **Grainger Liquidation (B-Stock):** reseller certificate + sales-tax number + EIN; wire transfer only within 2 business days; no inspection; binding bids; buyer pays freight via carrier; must resell in US (observed, bstock.com/grainger/faq). Grainger also runs its own eBay store (search snippet shows "993K items sold", third_party) — the distributor already arbitrages its own excess.
- **Zoro sales policy:** 403, not read (unknown).

## 3. Fee schedules used (observed unless noted)
- eBay, no store: 13.6% of total sale ≤$7,500 + 2.35% above; $0.40 per order >$10 (ebay.com help id=4822). Heavy Equipment / Printing Presses / Food Trucks: 3% ≤$15k.
- eBay, Basic+ store: most categories and most Business & Industrial 12.7% ≤$2,500 + 2.35% above; Motors P&A 11.5% ≤$1,000; Basic store $27.95/mo ($21.95 annual) (ebay.com help id=4122).
- Amazon referral: Automotive & Powersports and Business/Industrial/Scientific 12%, $0.30 min (third_party; Amazon's own page not fetchable). 2026: FBA +$0.08/unit avg (observed, aboutamazon.com).
- Walmart referral 6–15% by category (third_party).

## 4. Observed price gaps (only what we actually saw)
Only one SKU produced comparable public numbers, all via search snippets (`third_party`), **2026-12-05**:
- Allen-Bradley 1756-L71 (ControlLogix 5571): Zoro $4,554.99; MRO Supply $9,277.63; North Coast $10,999.15 (login price); IAC surplus $2,970; eBay listing marked sold (new) **$1,449** (Aug, ebay.de page; exact URL among results not isolable).
- Direction: **eBay < distributor by 68–87%.** Buying "wholesale" at even a 30% discount off Zoro ($3,188) and selling at $1,449 loses ≈$1,950 before fees. The real gap runs the opposite way (surplus → plant buyers), but Rockwell's authorized-source policy and corporate procurement rules block that channel for newcomers, and incumbents (PLC Center, Radwell, IAC, large eBay surplus stores with 5k–88k sales) already occupy it.

**Generic eBay break-even** (estimated; assumptions: $100 sold price, no store, 3% promoted listing, 3% returns/write-offs, $12 seller-paid shipping): fees 13.6+0.40+3+3 = $20; + $12 shipping → cost must be <$68 to break even, <$58 for 10% net. Requires distributor cost ≤58% of the eBay sold price on goods where MAP/UMAP or the brand itself limits the discount. We found no category where that is publicly visible.

**Categories checked for "weak MAP + dropship to resale-cert holders":** obsolete/NOS industrial automation (supply is surplus, not distributors; brand warranty hostile), auto aftermarket via Turn14/Meyer/Keystone (storefront + buy-in; UMAP; massive eBay competition), HVAC (warranty void online), commercial kitchen parts (no distributor terms found — unknown), IT/electronics via D&H/TD Synnex (requirements unpublished; razor margins — unknown). **No category met the criterion with evidence.**

## 5. Scanner as a product
Competitors (observed 2026-12-05 unless noted): Threecolts Seller 365 (incl. Tactical Arbitrage) $69/$129/$199 mo; SellerAmp SAS $19.95/$29.95/$49.95; ZIK Analytics $39.90 / $59.90 (enterprise from $89.90); Keepa API €49+ (third_party); Apify sold-comp scrapers from $3.50/1,000 records (third_party; ToS-risky). **ProfitGuru ($25/$50) closed new sign-ups and ends service 2026-12-01** (observed, profitguru.com/closing, no reason given) — a live signal of weak economics in this niche.
Our scanner would have no data advantage (no Marketplace Insights), would compete with $20–$70/mo incumbents, and would sell to a churn-heavy hobbyist audience. Selling it: REJECT. Using it internally: the owner already tried these channels; the problem is not detection, it is that the gaps are negative or policy-blocked.

## 6. Different mechanism: used/surplus industrial parts lots → eBay via a third party
- Supply: plant-closure / MRO auctions (GovDeals premium 12.5% per Sourcewell contract doc, third_party; other houses 10–18%).
- Owner won't handle goods → needs a consignor/lister. Only published benchmark: Automa.Net 50% commission for its eBay/Amazon fulfilment option (third_party snippet; page 403). eBay's own consignment covers apparel/handbags only (third_party).
- Unit economics (estimated; assumptions: lot hammer $800, 15% premium, $150 freight to consignor = $1,070 landed; consignor keeps 50% of gross after it absorbs eBay fees; sell-through over 6–12 months): gross $3,000 → owner $1,500 → +$430/lot; gross $2,000 → −$70; gross $1,500 → −$320. Break-even gross ≈ 2.1× landed cost. ~5 h/lot of research → **−$64 to +$86/h**, capital locked 6–12 months. Viable only if a consignor at ≤35% exists and lots reliably resell ≥2.5× landed — **unproven**.
- Next experiment (no purchase): paper-trade 20 closed industrial lots with legible part numbers; price each manually in eBay Product Research; record hammer, premium, freight quote. Proceed only if median gross/landed ≥2.5× and a consignor's written rate ≤35% is found.

## 7. Other arbitrage mechanisms (net profit/hour, estimated)
| Mechanism | Key evidence | Est. net $/h | Verdict |
|---|---|---|---|
| B-Stock/Grainger pallets | wire-only, no inspection, freight to buyer, condition "new to salvage", ±5% variance (observed bstock.com/grainger) | $0–15 after 3PL; negative with returns risk | REJECT (handling) |
| Gov surplus vehicles → retail | GovDeals 12.5% premium (third_party); TX dealer licence above 5 vehicles/yr, curbstoning $1,000–$4,000/vehicle (third_party txdmv snippets) | $15–40 but needs transport, title work | REJECT (owner constraint, licensing) |
| Expired-domain flipping | ~1% annual sell-through typical (namecheap blog, NamePros, third_party); renewals ≈$10–12/yr per .com (estimated) | $0–10 first 2 years; negative for novices | REJECT |
| Facebook Marketplace regional gaps | physical pickup/delivery; Meta ToS bans automated collection | $10–20, physically intensive | REJECT |
| HVAC equipment online | Goodman: no warranty on internet purchases (observed) | n/a | REJECT |
| Tickets/gift cards | excluded per brief (ToS) | — | not evaluated |

## Gaps / unknowns
Amazon & Walmart fee pages, Zoro terms, WorthPoint pricing, eBay API License Agreement, Automa.Net terms all returned 403/JS-only — not inferred. No eBay sold data was retrieved programmatically (by design). Distributor reseller discounts off list are unpublished (unknown).
