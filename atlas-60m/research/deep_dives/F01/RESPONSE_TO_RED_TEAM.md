# F01 analyst response to red team

> Compiled by the coordinator from the team agent's final hand-back(s). Team agents could not write
> .md files in this environment, so this condensed report is the team's narrative; the full structured record is
> in opportunities.jsonl and sources.jsonl in this folder. Source ids refer to this folder's sources.jsonl.

## F01: response to the red team: **partially accept**, mostly agreeing with the critique

**Files changed:**
- Wrote `/home/user/sandbox/atlas-60m/research/deep_dives/F01/response_to_red_team.json`.
- Appended 4 new sources, F01-S039 to S042, to `sources.jsonl` in the same folder, which now has 42 entries.
- No other files were edited.

**Corrections I accept, with evidence:**
- **The model never counted the founder's tax-prep time.** This is the biggest flaw in my original base case. My own operations table puts about 6 hours on each return, but the model neither costs those hours nor cuts selling time in February to April.
  - The UIUC spring 2027 term runs January 19 to May 5, with finals May 7–13 (A, S041).
  - The Enrolled Agent exam cannot be taken in March or April.
  - Fix: in season 1 the founder prepares no returns himself. A contract EA/CPA signs and is paid per return, or the firm sells only bookkeeping and payroll until he is an EA.
- **Selling time while premed:** capping it at 0.25 of full-time in year 1 and 0.30 after that is right. My 0.5 was really the "goes full-time" case.
- **Churn:** Paychex's FY2026 10-K shows 82–83% annual client retention (A, S039). A new firm has no grounds to beat that, so I accept 1.8% a month base and 2.5% pessimistic.
- **Price:** my $500 monthly blend quietly assumed high tax-return attach, which I have no evidence for (U). I accept $450–475, with $450 for bookkeeping plus payroll as the floor.
  - Pilot's $99 tier does no job costing.
  - QuickBooks Live does not publish its prices (checked; S040).
- **The $1k test:** a $350 price floor leaves about $67 a month of contribution once a bookkeeper does the work, and "continue" at 5 clients was above the base model's own path. New rules:
  - Continue at 3 or more retainers averaging at least $450 (none below $400), each granting QuickBooks and payroll access within 14 days.
  - Before any capital, all clients must still be paying at month 6, with February deadlines met.
- **Tax-preparer penalty:** the penalty for an unreasonable position is the greater of $1,000 or 50% of the fee per return (A, S042). In season 1 the contract EA/CPA should sign the returns and carry that exposure.

**Partly accepted:**
- **Overlap with F05:** I was not allowed to read F05, so I could not check the 8 shared prospects. The principle stands: he should pick one.
- **Corrected outputs:**
  - I accept the student base ($38.7k SDE in year 3) and the full-time-from-year-2 row ($81k), but shade the student base to about $35k for the cost of outsourced returns in season 1.
  - I reject the optimistic row's $3.7M SDE in year 10 as a planning case. It needs 600 or more clients and a management layer the model does not cost, so in practice it requires acquisitions.

**Revised base year-3 SDE:** about **$35k**, range $30–40k. That is roughly $5–10k after charging a market wage for his time. If he goes full-time from year 2, about $80k.

**Revised verdict:** weakened further versus the team. It is legal, cheap to test and recurring. As a premed side business, though, it is mainly his own wage plus a vehicle for building capital and deal flow. It deserves backing only after the revised test passes, including the 6-month retention gate, or if he goes full-time.

**Still unverified (U):**
- QuickBooks Live prices.
- Tax-return attach rate.
- How willing trades owners are to give a student payroll and bank access.
- Whether a non-signing preparer is also exposed to that penalty.
