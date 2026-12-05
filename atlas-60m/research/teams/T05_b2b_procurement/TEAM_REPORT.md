# T05 — B2B procurement and distribution: team report

> Compiled by the coordinator from the team agent's final hand-back(s). Team agents could not write
> .md files in this environment, so this condensed report is the team's narrative; the full structured record is
> in opportunities.jsonl and sources.jsonl in this folder. Source ids refer to this folder's sources.jsonl.


---

## Hand-back 1

T05 (B2B procurement and distribution): `opportunities.jsonl` has 18 records (3 ADVANCE, 9 PARK, 6 REJECT) and `sources.jsonl` has 30 sources. **REPORT.md does not exist:** the environment blocked me from writing .md files. The full draft, including the 28-question deep dives and $1k test plans, is ready and I can send it as text if you want it.

**Research was cut short.** The shared web-search budget ran out after 16 of the 40+ searches asked for, and page fetches were rate-limited. So packaging, restaurant-equipment and used-lab margins are my estimates (grade E), not verified.

**Top 3:**
1. **T05-001 Used and refurbished lab equipment, starting with consignment.** Assumes a $3k average sale and about 30% profit per unit after fees and freight. That means ~7 sales a month for $5k owner profit, ~78 a month for $50k, which then ties up about $350–470k in inventory. Founder's chemistry background is a real edge; first sale possible in weeks.
2. **T05-002 Commission-only US sales rep for foreign lab-product makers.** Commissions are 5–9% when selling through distributors and 7–14% when selling direct (MANA survey, 2005 data). Needs no inventory money, but about $1M a year in sales to clear $5k a month. Main value is finding a product line worth taking on exclusively later.
3. **T05-003 Custom packaging broker paid by customer deposits.** Estimated 20–35% gross margin, repeat orders, door-to-door selling is feasible for him; easy for competitors to copy.

**Biggest surprise:** big distributors earn a 30–45% gross margin but only 7–8% operating margin (MSC, Global Industrial, Henry Schein). Owens & Minor booked a $772M loss on its medical distribution unit when putting it up for sale. Plain resale of common products is a dead end for a newcomer.

**Biggest uncertainty:** the real buy-to-sell spread and how fast used lab equipment actually sells (sold prices, not asking prices), and whether outside resellers can buy UIUC surplus.

Files are in /home/user/sandbox/atlas-60m/research/teams/T05_b2b_procurement/:
- opportunities.jsonl
- sources.jsonl

---

## Hand-back 2

## T05 condensed report (B2B procurement and distribution)

All source IDs (S0xx) refer to `T05_b2b_procurement/sources.jsonl`. E = my estimate; U = unknown.

### 1. Landscape economics

**Gross margin tracks how much service the distributor provides. Operating margin is thin almost everywhere.**

| Distributor (FY2025) | Gross margin | Operating margin | Source |
|---|---|---|---|
| Fastenal | 45.0% on $8.20B sales | not captured | S001 |
| Grainger High-Touch | 41.7% | not captured | S002 |
| Grainger Endless Assortment (low-touch online) | 29.9% | not captured | S002 |
| MSC Industrial | ~40.8% | 8.0% (opex 32.5% of sales) | S003 |
| Global Industrial | 35.5% | 7.1% | S005 |
| Henry Schein | ~30.9% (Q4) | ~7.4% non-GAAP | S006 |
| Avantor / VWR distribution | — | ~11.5%, vs ~26.7% on its own products | S009, S010 |
| Owens & Minor | ~21% (guidance) | — | S007 |
| Core-Mark (2019) | 5.5% | opex ≈ 90% of gross profit | S011 |

- Owens & Minor booked a $772M loss when it put its distribution unit up for sale (S007, S008).
- Avantor's lab business cut prices to defend market share (S009).
- Customers pay for technical selection, VMI (vendor-managed inventory), local stock and credit, not for introductions. Owning proprietary or exclusive lines beats reselling commodities.

**Manufacturer's reps (S004, MANA survey of 402 members, data from 2005).** Commission ranges (low / average / high):

| Selling to | Low | Average | High |
|---|---|---|---|
| OEMs | 5% | 6% | 7% |
| Distributors | 5% | 7% | 9% |
| End users | 7% | 11% | 14% |

The main risk is the manufacturer terminating the rep once the accounts are open.

**UIUC lab purchasing (S019–S021).**
- Labs buy through the iBuy contract catalogs: Fisher, VWR, DOT, Neta, Thomas.
- Contract pricing is below the public web price, and contracted vendors are preferred.
- Picking a quote other than the lowest of three must be justified in writing.
- Universities also pool spend through consortium agreements (S022).
- Takeaway: new commodity consumables are closed to an outsider. The openings are used equipment, specialty foreign lines (best listed through a small approved distributor) and services.

**Importing and sourcing.**
- China sourcing agents charge 5–10%; 7–10% on $2–5k orders and 3–4% above $100k; or $500–1,000 flat per supplier search (S014–S016).
- Factories usually want 30% up front and 70% before shipment (S017). The split can be negotiated (S018).

**GPOs (group purchasing organisations).** Vendor fees run 0.25–3% of spend (S026). Healthcare GPOs fall under the anti-kickback safe harbor (S027, S028).

**Working capital needed (C = monthly cost of goods, E):**

| Model | Working capital |
|---|---|
| Commission rep | ~0, plus 2–4 months of living costs |
| Buy only after the customer's PO, pay supplier by card | 0–0.5 × C |
| Deposit-funded custom packaging | ~0.6–0.8 × C |
| Import paying 30/70 and selling net-30 (~90 days of COGS tied up) | ~3 × C |
| Used equipment bought outright | 2–7 × C |

### 2. Top 3 candidates

**T05-001: Used and refurbished lab equipment, starting on consignment**

Per unit (E): $3,000 sale − $1,500 acquisition − $300 marketplace fees − $150 testing and freight − $150 sourcing = **$900 contribution (30%)**.

| Owner profit / month | Fixed costs / month | Units / month | Revenue / month |
|---|---|---|---|
| $5k | $1k | ~7 | ~$21k |
| $10k | $1k | ~13 | ~$39k |
| $25k | $8k | ~37 | ~$111k |
| $50k | $20k | ~78 | ~$234k |

At the $50k level it ties up ~$350–470k in inventory.

Price evidence is asking prices only, grade D (S024): a Waters e2695 HPLC at $35.5k, an Agilent Q-TOF GC/MS at $130k. ALT claims 12k+ units in stock (S023).

**$1k test:**
- **Day 1:** register for sales tax; pull 100 **sold** comparables across 15 item types; set a maximum buy price of 40% of the median sold price.
- **Week 1:** buy 2–4 items for ≤$300 at UIUC surplus, GovDeals or Public Surplus; offer 20 local labs and Research Park startups a 75/25 consignment split.
- **Month 1:** test and list everything; get 3 sales; record actual margin and days to sell.
- **90 days:** at least $3k of sales, ≥35% gross margin, ≥50% of listings sold within 60 days, ≥2 consignors.
- **Decision:** continue if those are hit. Pivot to consignment-only, or to restaurant/industrial equipment, if gross margin is 25–35% or sourcing is the constraint. Kill if gross margin is below 25% or under 30% of listings sell.

**T05-002: Commission-only US rep for foreign lab-consumable makers (Midwest)**

At a blended 8% commission, $10k of sales earns $800 and leaves about $650 after costs; fixed costs are ~$700/month.

| Owner profit / month | Territory sales needed / month |
|---|---|
| $5k | ~$88k (~$1.05M/yr) |
| $10k | ~$165k |
| $25k (with sub-reps) | ~$500k |

Realistic rate through university catalog distributors is 5–9%. No inventory money is needed, but first revenue takes about 6 months.

**$1k test:**
- **Day 1:** list 60 exhibitors at Pittcon, Analytica and SLAS that have no US rep.
- **Week 1:** interview 15 lab managers (not his own lab); send 30 pitches offering a non-exclusive 6-month trial at 10–12% commission with a 6-month commission tail after termination.
- **Month 1:** sign 1–2 manufacturers; run 10 demos; ask DOT, Neta or Thomas whether they would list the line.
- **90 days:** at least one paid order; 5 labs saying they would buy through iBuy.
- **Decision:** continue with 2+ signed manufacturers and $10k+ in the pipeline. Pivot to industrial/OEM components if labs are locked into catalogs. Kill if no manufacturer signs after 60 contacts.

**T05-003: Custom printed packaging broker, paid by customer deposits (Central IL / Chicago)**

Per order (E): $3,000 order at 25% gross margin = $750 gross profit; a first order contributes $350 after a $300 acquisition cost; a reorder contributes about $650; blended ~$500.

| Owner profit / month | Fixed costs / month | Orders / month |
|---|---|---|
| $5k | $0.5k | ~11 |
| $10k | $0.5k | ~21 |
| $25k | $8k | ~66 |
| $50k | $18k | ~136 |

Competitors: Packlane, Arka, EcoEnclose, noissue, Uline.

**$1k test:**
- **Day 1:** quote 5 standard SKUs with 3 domestic converters and 2 Asian factories.
- **Week 1:** visit 20 food producers and cafes.
- **Month 1:** 2 orders with deposits of at least 50%.
- **90 days:** 3–5 orders, ≥25% gross margin, at least one reorder.
- **Decision:** kill if gross margin is below 18%, there are fewer than 3 orders from 40 visits, or customers go direct to the converter.

Rejected: sourcing agent, medical consumables distribution, GPO, construction materials, reagent repackaging, and finder/introducer. Each fails on disintermediation, scale or regulation. Highest-ceiling idea, parked: **T05-012**, exclusive US stocking distribution of a foreign line once T05-002 has proved demand.

### 3. Failure evidence and survivorship bias

- Owens & Minor's $772M loss plus a $106M goodwill impairment (S008).
- Avantor's price cuts (S009).
- MSC's operating margin fell from 10.2% to 8.0% in one year (S003).
- Core-Mark's operating costs ate ~90% of gross profit (S011).
- MANA stopped publishing commission data because too few members responded, so successful reps are the ones we see (S004).
- Sourcing-agent fee pages are written by the agents themselves (grade D).
- Paying the 70% before shipment leaves the buyer little leverage (S017).
- Used-equipment listings are asking prices; failed resellers are invisible.

### 4. Not verified

The search budget ran out after 16 searches and page fetches were rate-limited. These remain unverified:
- Actual used lab equipment spreads, how fast it sells and return rates. **Highest priority.**
- How UIUC sells surplus equipment and whether outside resellers can buy it.
- UIUC dollar thresholds for quotes and bids, and how a new vendor gets onto iBuy.
- MANA commission rates for lab products specifically (members-only), and the age of the 2005 data.
- Margins for packaging brokers, restaurant-equipment dealers and construction-materials distributors.
- NAW / MDM wholesale benchmarks.
- Fastenal's operating margin, and full audited figures for Henry Schein and Owens & Minor.
- Whether the Owens & Minor distribution sale went through.
- Export-control classification of used analytical instruments.
- Which conflict-of-interest rules apply if the founder is a university employee.
- How 2025–26 federal research funding affects demand for used vs new equipment.
