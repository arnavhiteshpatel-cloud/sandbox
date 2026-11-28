# Executive action plan: only what you need to do, in order

**Strategy:** sell verified, source-linked business research on Upwork (primary). Run grant funder research on the same engine at ~30% effort (fallback). Why: FINAL_MONETIZATION_RECOMMENDATION.md.

**Everything is built:** 4 sample reports, production engine, QC, data pipelines, tracker, templates. Nothing has been sent, bought or published.

**Your total for the 14-day test: ≈ 9–12 hours, ≤ $50.**

---

### Today (≈ 2 h 15 min)
| # | Action | Where | Prepared material | Min |
|---|---|---|---|---:|
| 1 | Skim the 4 samples so you can talk about them | `PORTFOLIO/*/output/*.pdf` | PORTFOLIO/README.md | 25 |
| 2 | Update your Upwork profile: title, overview, skills, 8 portfolio images | upwork.com → Profile | MARKETPLACE_APPLICATION_QUEUE.md §A1; images in `PORTFOLIO/*/previews/` | 30 |
| 3 | Connect Upwork to Claude | claude.ai/directory/upwork → Connect | — | 5 |
| 4 | Submit 2 Project Catalog listings | Upwork → Project Catalog → Create | §B1, §B2 | 25 |
| 5 | Run the daily routine once. Open D1–D7, submit 3–4 proposals (say "submit #n") | claude.ai chat with the Upwork connector | §E prompt; templates C1/C2; attach the matching sample PDF | 30 |
| 6 | Log what you sent | `PROFITABILITY_TRACKER.xlsx` → Pipeline + Time Log | — | 5 |
| 7 | *(If Upwork asks you to buy Connects first)* buy the smallest pack | Upwork → Connects | Cap: $30 total | 5 |

### Tomorrow (≈ 1 h)
| # | Action | Where | Prepared material | Min |
|---|---|---|---|---:|
| 8 | Create 2 Fiverr gigs | fiverr.com → Become a seller | §A2 | 30 |
| 9 | Create a PPH profile + 1 Offer (business pack) | peopleperhour.com | §A3 | 15 |
| 10 | Approve or skip emails E1–E5. Send the approved ones yourself | Your email / their contact forms | OUTREACH_APPROVAL_QUEUE.md (prepared texts + published contacts) | 20 |

### Days 3–14 (≈ 20 min/day + jobs)
| # | Action | Min |
|---|---|---:|
| 11 | Twice daily, run the §E routine and submit about 2 proposals a day (~70% business / ~30% grant). Note the qualifying-post counts | 20/day |
| 12 | Reply to buyer messages within 4 working hours (Claude drafts; you approve). Use `CLIENT_INTAKE/SCOPE_CONFIRMATION_TEMPLATE.md` | 10 per thread |
| 13 | **Day 5 (Gate 0):** confirm Upwork lets you submit proposals. If not, tell Claude and switch to the Freelancer.com/Fiverr plan | 5 |
| 14 | When an order is funded, tell Claude "new job: [paste brief]". Claude runs the pipeline. You do the review gates in `QUALITY_CONTROL/QC_CHECKLIST.md` (spot-check 5 sources, recompute 2 numbers, read the summary), then send the delivery note | 60–90 per job |
| 15 | **Day 7:** review metrics with Claude (≥ 8 proposals, ≥ 1 reply?) | 10 |
| 16 | **Day 14:** apply the decision rules in FOURTEEN_DAY_VALIDATION_PLAN.md with Claude | 20 |

### Decisions only you can make (answer in one message whenever convenient)
1. **Country / time zone and legal name for platforms:** needed for Upwork ID checks and tax forms.
2. **Do you already have Upwork, Fiverr or PPH accounts?** If so, I adapt the profile text instead of a new setup.
3. **Postal address for email signatures** (CAN-SPAM). A business address or PO box is fine.
4. **Conflict boundary:** confirm we decline acquisition-research jobs in sectors or regions your acquisition initiative targets. Tell me which, and I'll add them to the screening prompt.
5. **Publishing:** this workspace stays local. Tell me if you want a private repository or another destination for backup. The current git remote is the public `sandbox` repo, so I won't push there.
