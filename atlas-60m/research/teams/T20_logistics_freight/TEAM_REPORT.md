# T20_logistics_freight: team report

> Compiled by the coordinator from the team agent's final hand-back(s). Team agents could not write
> .md files in this environment, so this condensed report is the team's narrative; the full structured record is
> in opportunities.jsonl and sources.jsonl in this folder. Source ids refer to this folder's sources.jsonl.

T20 (Logistics, freight and transportation): I wrote 18 opportunity records and 35 sources. I could not write `REPORT.md` because writing it was blocked, so this message is the condensed report. Files are in `/home/user/sandbox/atlas-60m/research/teams/T20_logistics_freight/`: `opportunities.jsonl` and `sources.jsonl`.

**Research was limited.** The shared search cap ran out after 12 of the 40+ searches the brief asked for. FMCSA, BLS and BusinessWire returned 403 errors, and several other sites were rate-limited. I used about 45 direct fetches of primary sources instead: SEC 10-Ks, eCFR, CBP, FRED, CargoNet. Every number I could not check is labelled E or U.

**Landscape**
- **Load economics:** a truckload averages $1,717–$2,231 (A, S027/S008). Brokers keep 12–18% (S007/S009/S010/S006), so about $200–$350 per load. After overhead, operating margin is about 3% even at Landstar (A, S008).
- **Agent income is a power law:** 457 of Landstar's ~960 agents bring in 95% of revenue. The other ~500 average roughly $0.47M of revenue each, which is about $40–50k a year in commission (E) (A, S008).
- **Agent splits:** Armstrong advertises 70–75% to the agent and says others give 65–70% (C, S015).
- **Bond rule since Jan 2026:** if a broker's $75k bond is drawn below $75k, authority is suspended within 7 business days unless it is restored (A, S001).
- **Fraud:** about 3,600 cargo thefts a year (B, S028). Landstar reports fraud-based theft rising sharply, and Triumph calls fraud its most material factoring risk (A, S008/S027).

**Cycle**
- Cass shipments fell 31% from the August 2022 peak to January 2026 (S011).
- Truckload prices are now up 25% year on year and above the 2022 peak (A, S012). That squeezes broker margins: RXO's brokerage margin was 11.9% in Q4 2025 (S010).
- Warehousing prices never fell over the same period (A, S013).

**Top candidates**
1. **T20-001: freight agent under a host broker.** He works on the host's authority, bond and credit, so it needs about $500 to start. He keeps about $200 per load (E), so roughly 26 loads a month earns $5k and about 51 earns $10k.
   - Test with about $300: day 1, pick a host; week 1, 100 calls a day plus 5 plant visits.
   - By month 1, aim for 1,500 calls and 8 quote requests.
   - At 90 days, continue if he has 5 or more paid loads and one repeat shipper. Stop if he has fewer than 3 quote requests.
2. **T20-002: his own brokerage, as stage two.** The ceiling is $1–3M EBITDA (E). It needs about $170k of working capital per 100 loads a month (E), and a thin credit history pushes up the bond cost.
3. **T20-003: medical courier in Champaign-Urbana.** About $1,600 contribution per route (29%, E), so about 3.5 routes earns $5k a month. Prices are unverified.
   - Week 1: 20 in-person visits. By month 1, 40 conversations should yield 2 or more letters of intent.
   - At 90 days, continue with 2 or more paying customers at $4k+ a month; stop if the price is below $35/hour.

**Failure evidence:** Landstar's million-dollar agents fell from 524 to 457 between 2023 and 2025. RXO lost $290M in 2024 and $100M in 2025. FMCSA expected up to 17% of brokers could be forced out by the bond requirements (S002).

**Biggest surprise:** Customs broker exam pass rates are only 12–22%, and the licence requires age 21. A freight forwarding licence needs a qualifying individual with 3 years' experience.

**Biggest uncertainty:** How many cold calls it takes to win a freight shipper; I found no data. Also unverified: what agent contracts say about chargebacks and who owns the accounts, and medical courier prices.

Rejected: dispatch, Amazon delivery partner, owner-operator trucking, carrier vetting, factoring, dangerous-goods training. The other nine ideas are parked.
