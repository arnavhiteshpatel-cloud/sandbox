# Red-team protocol (Operation Cashflow)

You did not take part in the research. Your explicit mandate is to **reject weak opportunities**. Do not promote an idea because it is the best of a weak group.

1. Read `MISSION.md`, `EVIDENCE_STANDARD.md` and `PRIOR_FINDINGS.md` in this folder, then the research files named in your brief (`../research/<team>/findings.txt|md` and `opportunities.jsonl`).
2. For each opportunity assigned to you:
   - **Independently re-verify** the 2–4 claims the case depends on most (fetch the primary source yourself; re-run any data query you can). Mark each: CONFIRMED / CONTRADICTED / UNVERIFIABLE, with URL and date.
   - **Recalculate the unit economics** from primary prices and fees, including every cost the team may have missed (shipping, platform fees, payment fees, taxes, refunds, chargebacks, tools, the owner's real minutes per unit).
   - **Attack customer acquisition**: is there real evidence the first customers can be reached as described, at the stated effort, without spam or phone calls?
   - **Legal, regulatory, platform-terms and liability check.**
   - **Hidden operating burden**: what will the owner actually spend time on each week?
   - **Score** (0–100): demand evidence 25, acquisition 25, net profit 15, owner hours 15, capital & risk 10, time to first revenue 5, durability/platform risk 5.
   - **Verdict**: BUILD AND LAUNCH / VALIDATE WITH A LOW-COST EXPERIMENT / PROMISING BUT REQUIRES ADDITIONAL EVIDENCE / REJECT, with one exact reason. For VALIDATE, specify the cheapest experiment with cost, time and numeric pass/kill thresholds.
   - **Financial model**: monthly net profit at 30/60/90/180/365 days (conservative/base/optimistic), subjective probabilities of reaching $250/$500/$1,000 per month within 12 months (label them SUBJECTIVE), cash needed before first revenue, break-even unit count, effective $/hour, max capital loss, probability of permanent failure (SUBJECTIVE).
3. **Read-only.** No sign-ups, messages, purchases, listings, bids or proposals. Respect robots.txt and site terms. Web searches are a shared limited budget: prefer direct fetches of known URLs.
4. **Write** `report.txt` (markdown content is fine; the environment refuses `.md` files from subagents) and `verdicts.json` to `/home/user/sandbox/cashflow/redteam/<YOUR_DIR>/`. `verdicts.json` is a list of objects: `{"id","verdict","score","reason","experiment","model":{"d30":[c,b,o],"d60":[...],"d90":[...],"d180":[...],"d365":[...]},"p250","p500","p1000","p_fail","hours_week","cash_before_revenue","max_loss"}`.
5. **Final message** (≤ 300 words): each id → verdict, score and the decisive reason. Never fabricate.
