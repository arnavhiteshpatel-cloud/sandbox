# Team L: Project Atlas — equipment-finance brokerage advantage (findings)
Retrieved 2026-12-05. Saved by the coordinator from Team L's hand-back (the team's own write was blocked). Companion files: `funders.csv` (36 funders, published criteria only, null = not published), `categories.csv` (14 categories, scores `estimated`), `compliance.md` (state table), `opportunities.jsonl` (L-01..L-06). Several official sites (CA leginfo/DFPI, Utah DFI, Justia, some dealer locators) refused automated fetches: those items are `third_party` or `unknown`.

## Market
- ELFA Oct-2026 MLFI (observed): approval 77.5% overall, 80.5% small-ticket; delinquency 1.8%; losses 0.45% overall, 0.70% small-ticket; 2026 forecast record $141.3B; main risk named: Fed rate hikes.
- ELFA 2025 SEED (2024 data, third_party): volume $146.9B; dollar-weighted approval 61.8% (67.5% in 2023); net charge-offs 47 bp; agriculture 19.5% of volume, construction 10.6%.
- Industry Horizon 2026 (third_party, trade press): industry ≈ $1.51T; 55.2% of $2.7T equipment+software investment financed; 87% of buyers used financing. Share financed: medical 82%, ag 73%, construction 70%, computers 47%.
- Brokers/intermediaries originate ≈ 11% of new volume ($22B; 2025 Monitor 100, third_party).

## Broker economics (observed unless noted)
- Stated maximum commissions: TimePayment and Ameris (ex-Balboa) up to 15 points; Maxim up to 15%; North Mill up to 11. Typical payouts not published.
- App-only ceilings: Ameris $500K (hard collateral), AFG $500K, North Mill $300K, PEAC $250K, FinPac $200K, Quality $150K (needs 2 yrs TIB). C.H. Brown has no pure app-only: 3 months bank statements on every deal.
- Speed: TimePayment seconds (≤4 h over $25K); Ameris 1 h; Targeted Lending ≤4 h; SLIM 4–8 h under $250K; C.H. Brown 1 business day. Full financials (2 yrs statements + returns) above the app-only ceiling (e.g. >$150K at C.H. Brown and Quality).
- Ticket bands: micro $500 (TimePayment)–$30K (Clicklease); small $5K–$400K (FinPac, Maxim, C.H. Brown, Dakota); mid up to $1–5M (Quality, FinPac Commercial, AFG).
- Decline rules: C.H. Brown's 2026 broker guide publishes ≈40 knock-out rules; Quality publishes app-only scoring rules (MCA payments or NSFs on statements, scores < 625, recent bankruptcy, …) — usable for a deal router and the simulator.

## Compliance (see compliance.md)
- FL and MO exempt leases and purchase-money deals (most equipment deals); **MO still requires broker registration + $10K bond**.
- NY CFDL covers loan-style equipment deals (EFAs) up to $2.5M; a broker presenting offers is treated as a "provider".
- Reported California broker licence from 2028 (AB 2116): **unverified — check first**. Also verify Utah registration scope, Georgia and Kansas statute text.

## Dealer channel
- Clicklease sitemap lists 2,123 partner dealers: a target list and a sign of competition below $30K.
- Kubota robots.txt blocks its locator API; MachineryTrader blocks dealer pages; Kioti dealer list is plain HTML with no robots block (collect slowly); Haas, Felling, Big Tex, Diamond C, NAFEM returned 403 (manual only); IronPlanet blocks search; AED/EDA directories not confirmed; Google Maps ToS prohibits scraping.
- Funder lists to reuse: AACFB EXPO26 exhibitor PDF (25+ broker-friendly funders), Monitor Funding Source directory, ELFA FundingSource (JS, may need login).

## Differentiation
Competitors: instant soft-pull decisions under $30K (Clicklease), multi-lender instant quotes (LeaseQ), dealer portals (Taycor). Atlas can stand out with: a $25K–$300K used-equipment dealer financing link, a credit-box router, Midwest construction-equipment depth, TCPA-safe outreach. Best bets: used construction equipment in the Midwest (14 funders, B–C paper) and a mid-ticket dealer link with soft-pull prequalification.

## Scaling inputs (estimated unless labelled)
| Input | Value |
|---|---|
| Average ticket | $40K–$75K |
| Net points | 4–6 |
| Revenue per funded deal | $2K–$4.5K |
| Rep output after ramp | 2–6 funded deals/month |
| Rep pay | 30–50% of commission (1099) |
| Processors | 1 per 30–40 funded deals/month |
| Acquisition cost per funded deal | $300–$800 via dealers |
C.H. Brown receives deals from ≈120 of 500+ brokers it markets to (third_party). Avtech: 54% of customers return (funder claim). No primary data on rep productivity or CAC was found.

## Verdicts
L-01 credit-box router: SUITABLE FOR ATLAS ONLY. L-02 dealer financing link, L-03 construction specialisation: VALIDATE WITH A LOW-COST EXPERIMENT. L-04 new-trucking-authority leads, L-05 training simulator: PROMISING BUT REQUIRES MORE EVIDENCE. L-06 standalone compliance tracker: REJECT.

## Checks before relying on this
Pawnee Leasing site looks stale (latest news 2022) — confirm it funds. National Funding's broker program is closed ("at full capacity"). Verify CA AB 2116, Utah scope, GA/KS statutes.
