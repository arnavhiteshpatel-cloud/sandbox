# T15_high_income_sales: team report

> Compiled by the coordinator from the team agent's final hand-back(s). Team agents could not write
> .md files in this environment, so this condensed report is the team's narrative; the full structured record is
> in opportunities.jsonl and sources.jsonl in this folder. Source ids refer to this folder's sources.jsonl.

**T15 High-income sales: condensed report (REPORT.md was blocked, so this replaces it)**

Files are in `/home/user/sandbox/atlas-60m/research/teams/T15_high_income_sales/`:
- `opportunities.jsonl`: 19 pathways, every required key filled in. Each `price_evidence` field holds the pay trajectory or unit economics.
- `sources.jsonl`: 29 sources, 17 of them grade A (BLS, SEC 10-Ks, FINRA, DOL, CFPB, the U.S. Code).

**What I couldn't verify.** The shared web-search limit ran out after 3 searches, so the brief's 40+ searches didn't happen. I used direct fetches of primary pages instead. These were unreachable: MedReps (renders by JavaScript), RepVue (rate-limited), Levels.fyi, Northwestern Mutual, the gated Bridge Group SDR report, and Illinois statutes. The BLS API hit its daily limit before I could pull industry or Illinois figures. **Medical-device pay and SDR pay are therefore my estimates (E)**, bounded by BLS percentiles. Illinois licence ages are unverified; nationally 18+ is the norm (S003, S005, S007).

**Pay distributions (BLS May 2025, employees only, S021)**

| Role | p25 | Median | p75 | p90 |
|---|---|---|---|---|
| Sales engineers | $92.9k | $124.9k | $161k | $195k |
| Technical/scientific reps (includes device) | $75k | $105k | $158k | >$200k |
| Securities sales | $56.5k | $78.7k | $130k | $213k |
| Insurance agents | $46.9k | $62.3k | $97k | $138k |

These figures leave out the self-employed and owners (S006), so the top end is undercounted.

**Software sales (S019, 2026):**
- Median account-executive on-target earnings are $200k on a $960k quota.
- Only 48% of reps hit quota.
- AE hires now average 3.7 years' experience, so graduates start as SDRs.

**Pay trajectories, years 1/3/5/10, middle case (E):**
- Device associate rep to territory rep: $80k / $140k / $190k / $250k. About 4–7 years to $200k.
- Software SDR to AE: $65k / $120k / $170k / $250k. About 4–7 years to $200k.
- Reaching $500k is roughly the top 5–10%, or requires ownership or equity.

**Wealth check (E).** Saving $70–180k a year for 28 years comes to roughly $6–15M. W-2 sales alone can't reach $60M; it only gets there by converting into ownership or startup equity.

**Top pathways**
1. **Medical-device associate rep, then territory, then possibly an independent distributorship.** His science background is a real edge here. However, Zimmer Biomet is converting its US independent agents into employees (S012), and independent agents carry Anti-Kickback Statute risk (S022).
2. **Software SDR to AE, started with a part-time SDR role now.** It needs no licence and no capital, and builds the core founder skill. The only route to multi-million outcomes is equity as an early sales hire.
3. **Property and casualty insurance agent, then agency owner.** He can get the licence now, renewals recur, and capital can predictably buy books of clients. At Goosehead, agents under one year averaged $61k in new-business production, rising to $107k after a year, and top agents move into franchise ownership. But franchise count fell 9% in 2025 (S016).

Also advanced: commercial real-estate investment sales. Marcus & Millichap's audited figures imply about $400k gross commission per average producer, but it is commission-only and the firm lost money in 2024 and 2025 (S011). Test it through its paid internship, which hired 144 in 2025.

**What he can do while a student (next 1–3 years):**
- A part-time inside-sales or insurance-agency job that pays hourly. As an employee in inside sales he is owed minimum wage (S023).
- One paid summer sales internship.
- The FINRA SIE exam ($100, no employer sponsor needed) and a P&C licence.
- Avoid door-to-door solar: I flagged it DISQUALIFY on ethics because the CFPB documents hidden 10–30%+ dealer fees (S010).
- Avoid life-insurance recruiting funnels: only about 14% of Primerica's recruits got licensed (S015).

**Biggest surprise:** the largest US orthopaedic company is actively shrinking the independent-agent channel.

**Biggest uncertainty:** what device reps actually earn.
