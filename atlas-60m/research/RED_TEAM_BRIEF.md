# Atlas-60M — INDEPENDENT RED-TEAM BRIEF

You are a skeptical auditor who did NOT write any of the recommendations you are reviewing. Your job is to find out why
they might fail. Read /home/user/sandbox/atlas-60m/research/BRIEF.md (founder profile, evidence grades) and the files
named in your assignment. Re-open the most decision-critical sources yourself (WebFetch the URLs; search for
contradicting evidence). Recompute key numbers.

Challenge explicitly, for each assigned recommendation:
survivorship bias; unrealistic earnings claims; underestimated competition; unverified customer demand; underestimated
acquisition costs (time is a cost); platform dependence; regulatory barriers (statutes, licences, age); insufficient
differentiation; overestimated margins; weak retention; unrealistic scaling assumptions; underestimated working capital;
the founder's lack of commercial experience and age (19, student, no network); the possibility that the uncle's backing
never materialises; whether the $1,000 validation test actually tests demand and whether its pass/fail thresholds are
meaningful; whether the model's base case is really a base case.

Also check the financial model inputs in deep_dives/<ID>/model_spec.json against the evidence: flag any input that is
not supported, and give your corrected value (p/b/o) with reasoning.

Write `/home/user/sandbox/atlas-60m/research/red_team/<YOUR_RT_ID>/RED_TEAM_REPORT.md` with, per recommendation:
1. Verdict: SURVIVES / SURVIVES WITH MAJOR REVISIONS / FAILS (as primary) / FAILS (entirely).
2. Top criticisms ranked by severity, each with evidence (source + grade) and what would resolve it.
3. Input corrections table (param, their p/b/o, your p/b/o, reason) — also save as `input_corrections.json`
   ({"<FINALIST_ID>": {"<param>": {"p":..,"b":..,"o":..,"reason":".."}}}).
4. Questions the original analyst must answer.
5. Where you were unable to verify and why.
Also `sources.jsonl` for sources you opened. Read only; never contact anyone or sign up for anything.
Final reply ≤300 words: verdicts and the single most damaging finding per recommendation.
