# C03 analyst response to red team

> Compiled by the coordinator from the team agent's final hand-back(s). Team agents could not write
> .md files in this environment, so this condensed report is the team's narrative; the full structured record is
> in opportunities.jsonl and sources.jsonl in this folder. Source ids refer to this folder's sources.jsonl.

## C03 response to red team: overall "partially accept"

I accepted every correction except one, and rejected none outright. The response is in `/home/user/sandbox/atlas-60m/research/deep_dives/C03/response_to_red_team.json`. I added two BLS wage sources (C03-S040 and S041) to `sources.jsonl` and changed no other files.

**Corrections accepted:**
- **Founder selling time capped at 0.25 FTE in year 1 and 0.30 after:** accepted. My own term-time schedule gives only 6–7 hours a week to selling, so my original 0.30/0.40 was inconsistent with it.
- **Fractional delivery staff:** accepted. With the cap and fractional staff I get exactly the coordinator's corrected base: year-3 SDE $14,967, year 5 $26.4k, year 10 $40.1k.
  - My "peaks at $37k in year 5" claim came from the model hiring a whole full-time driver too early, so I withdrew it.
  - My year-10 figure of $15k was too low for the same reason.
- **Delivery staff cost:** accepted. The 2025 Champaign-Urbana mean wage for maintenance workers is $26.48 an hour (BLS, A). Selling filter change-outs inside units needs staff at that level, not an $18–19 an hour driver.
- **Founder delivery time charged at market wage:** accepted. It doesn't change SDE (profit before paying the founder), but it shows the business is mostly his own wage: EBITDA after that wage is $8.9k in year 5.

**Red-team criticisms:**
- **Commodity pricing caps the business:** accepted.
- **Inconsistent bar for rejecting C03 while keeping finalists with lower year-3 numbers:** partially accepted. The selection rule should be stated as year-10 enterprise value plus whether capital speeds growth. On that rule C03 still fails: its corrected year-10 value is $63k, and extra capital only subsidises it.
- **Validation test:** accepted. I added a priced change-out offer and a 6-month churn checkpoint.

**Head-to-head against the generic B2B service:** accepted as flawed. Every service input was my own untested estimate, and 1.2 retainer sales a month at $2k for a 19-year-old with no network was the weakest number in the dive. I withdrew the "5–10x better" claim and re-ran it with the corrected caps:

| Service inputs | Year-3 SDE |
|---|---|
| My original generic inputs | $118k |
| $1.5k retainers, 0.6 sales a month | $37–43k |
| $1k retainers, 85% retention | $24k, about the filter programme's level |

So the service wins by about 1.5–3x at plausible inputs, and only if he can actually close retainers.

**The red team's two questions:**
- **Change-out labour at $5 a filter:** each account would bring in about $375 a month instead of $250, and contribute about $105–170 instead of $105.
  - It loses money on scattered homes, which need $12–15 a filter.
  - Year-3 SDE rises to about $24–30k (my estimate; untested).
  - It doesn't change the ceiling or let a sales rep pay for himself.
- **Pricing buffer sales to F07's calibration customers:** I hadn't, because the brief barred reading other deep dives. My estimate is about $100–300 a month revenue per technician, which makes it a cross-sell, not a business.
  - I could not verify the red team's point that regulated labs need ISO 17034-accredited reference materials (the pages returned 403). It is consistent with Hanna selling separate COA and "FDA" grades.

**Revised base year-3 SDE:** $15.0k.

**Revised verdict:** rejecting C03 as a primary candidate is justified. The filter programme remains the best of the three e-commerce models, but only as a sub-$1,000 proof that he can sell and run repeat B2B accounts.
