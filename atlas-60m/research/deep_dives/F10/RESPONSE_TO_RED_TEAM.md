# F10 analyst response to red team

> Compiled by the coordinator from the team agent's final hand-back(s). Team agents could not write
> .md files in this environment, so this condensed report is the team's narrative; the full structured record is
> in opportunities.jsonl and sources.jsonl in this folder. Source ids refer to this folder's sources.jsonl.

## F10 red-team response

I partially accept the red team's critique: I accept almost all of it, and reject one point. The response is written to `/home/user/sandbox/atlas-60m/research/deep_dives/F10/response_to_red_team.json`. I added one source to `sources.jsonl`: F10-S040, the SBA SOP sections on pledging personal real estate as collateral and on life insurance. I did not edit any other file.

**Debt-service coverage is fragile — accepted.** I re-ran the numbers and they match the red team's. On a $1.2M-revenue, $300k-SDE company bought with a 10%, 10-year loan:

| Scenario | Coverage at 3.0x SDE | Highest price that keeps 1.25x |
|---|---|---|
| As stated by the seller | 1.37 | 3.29x SDE (0.82x revenue) |
| Seller's cash flow 15% overstated | 1.04 | 2.49x |
| 10% of revenue lost after the sale | 0.94 | 2.22x |
| Manager's wage at the BLS Illinois mean ($135k) | 1.19 | 2.85x |

- **Proposed buying rule:** pay at most 2.7x cash flow, checked against 3 years of tax returns and bank deposits.
- **Proposed checks:** commission a light earnings review (~$10–20k) even though the SBA does not require one. The deal must still cover debt service at 1.0x after a 10% revenue loss.

**Also accepted:**
- Big consolidators paying roughly 1.5–1.8x revenue: the founder cannot match their earnouts, which SBA loans prohibit.
- The thin local supply of sellers.
- The 24-month employment clock realistically starts at graduation. The base delay is now 66 months, with the purchase at about age 24.5–25.
- The unlimited personal guarantee, verified in the SOP. At about 24 he likely owns no real estate to pledge.
- The uncle's money cannot fix coverage. The base case now assumes none.
- Lender appetite for a 24-year-old buyer is unverified.
- Company value must be shown net of acquisition debt. I flagged this in my notes but the decision table does not deduct it.
- The coordinator's harmonised corrections.

**Partially rejected: the -$273k cash shortfall.** Most of it comes from how the template works. It spreads a one-day purchase over many months and charges loan payments and owner draws against revenue that, in reality, arrives in full at closing. The real cash needed at closing is about $60–130k (equity, due diligence and a cash buffer).

I agree the tuck-in pace was too fast: about one add-on every 18–24 months, not three a year.

**Revised base case, year 10:**
- Revenue about $2.0–2.4M.
- Cash flow before owner pay about $0.40–0.48M.
- EBITDA after paying a market-rate manager about $0.30–0.37M.
- Founder's equity about $0.9–1.0M after debt.

I accept the corrected table's $405k cash flow.

In year 3 the business makes about -$2.4k, because nothing has been bought yet. His roughly $35–40k income that year is a technician's wage.

**Test redesigned as the red team suggested:**
- At least 3 owners must state an asking price of 3x cash flow or less.
- His employer must sign a non-binding letter with a pricing formula and agree to share tax returns.
- One SBA lender pre-screen must say whether part-time work counts toward the 24 months.
- The canvass of 30 owners happens before he takes a job, so he is not approaching his employer's competitors while employed there.

**Revised verdict:** F10 fails as a primary near-term option. It stays a post-graduation option, conditional on an explicit decision against medicine. The cheap parts can run now: a summer technician job, the state certificate, the owner price canvass and the lender pre-screen. Compared with the team's view it is still "weakened", and more so than before.

**What would change my mind:** an upgrade if the test produces those price statements, a signed letter with a pricing formula, and a lender willing to finance a 24-year-old. A downgrade to reject if owners expect consolidator prices or he chooses medical school.
