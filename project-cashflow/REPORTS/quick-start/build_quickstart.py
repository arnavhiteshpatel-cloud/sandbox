#!/usr/bin/env python3
"""Builds QUICK_START_GUIDE.pdf (5 pages, Upwork research contracts only).

Run: python3 REPORTS/quick-start/build_quickstart.py
Checks that every repository file the guide names exists, then renders HTML -> PDF with Playwright.
"""
from __future__ import annotations

import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]                      # project-cashflow/
REPO = "arnavhiteshpatel-cloud/sandbox"
BRANCH = "claude/cashflow-income-validation-5u63xl"
GH = f"https://github.com/{REPO}/blob/{BRANCH}/project-cashflow/"
RAW = f"https://github.com/{REPO}/raw/{BRANCH}/project-cashflow/"


def f(path: str, raw: bool = False, label: str | None = None) -> str:
    """Link to a repository file (and record it for the existence check)."""
    USED.add(path)
    return f'<a href="{(RAW if raw else GH) + path}"><code>{label or "project-cashflow/" + path}</code></a>'


USED: set[str] = set()

P1, P2, P3, P4, P5 = "01-competitive-intelligence-fsm", "02-market-opportunity-hvac", "03-acquisition-model", "04-grant-funder-report", ""
SAMPLES = [
    ("Competitor Intelligence Pack: Field Service Software (Sample)", f"PORTFOLIO/{P1}", "FSM_Competitive_Intelligence_SAMPLE.pdf",
     "Sample built from public data: five field-service software vendors compared on positioning, published pricing, features, ratings and review themes, with every fact linked to its source. PDF report plus Excel workbook. Research is AI-assisted; I checked every source and number.",
     "Competitive Analysis · Market Research · Microsoft Excel · Report Writing · Data Visualization"),
    ("Market Opportunity Brief: HVAC & Plumbing by State (Sample)", f"PORTFOLIO/{P2}", "HVAC_Plumbing_Market_Opportunity_SAMPLE.pdf",
     "Sample built from Census data (County Business Patterns, SUSB, population and permits): which states offer the best opportunity for HVAC and plumbing businesses, with a transparent scorecard. PDF plus Excel. AI-assisted research; numbers verified against the source tables.",
     "Market Research · Industry Research · Market Analysis · Data Analysis · Microsoft Excel"),
    ("Acquisition Screening Memo + Excel Model (Sample)", f"PORTFOLIO/{P3}", "Acquisition_Screening_Memo_SAMPLE.pdf",
     "Sample screening memo and live Excel model for a small-business acquisition: SBA debt service, DSCR, cash returns and sensitivity tables, all formula-driven. Illustrative inputs, not investment advice. AI-assisted; every formula checked by hand.",
     "Financial Analysis · Due Diligence · Microsoft Excel · Business Research · Data Analysis"),
    ("Grant Funder Map: Arizona Hunger Relief (Sample)", f"PORTFOLIO/{P4}", "Arizona_Hunger_Relief_Funders_SAMPLE.pdf",
     "Sample funder map from foundations' own IRS 990-PF filings: 782 Arizona foundations and 7,570 grants, showing who funds food programs, how much, and whether each accepts applications. PDF plus Excel. AI-assisted; amounts checked against the filings.",
     "Grant Research · Prospect Research · Research Reports · Microsoft Excel · Data Analysis"),
]

SEARCH_PROMPT = """You are my Upwork research-contract scout. Use the Upwork connector.
I sell verified, source-linked research delivered as a PDF report plus Excel:
competitor analysis, market and industry research, acquisition/business
screening, and grant funder research. Samples are in my profile portfolio.

1. Search jobs posted in the last 72 hours for: market research, competitor
   analysis, competitive analysis, industry research, market analysis report,
   business research, feasibility research, acquisition research, grant
   research, funder research. Also pull the jobs matched to my profile.
2. Keep only jobs that meet ALL of these:
   - fixed price $250-1,000 (or hourly $30+/h with a clear report deliverable)
   - payment method verified; fewer than 20 proposals so far
   - deliverable is a report or spreadsheet built from public sources
   - no ban on AI tools; no credential required (PhD, CPA, licence)
   - not academic work, grant WRITING, data entry, lead scraping or surveys
3. Rank by: budget inside $250-1,000, client hire rate and total spend,
   fewest proposals, fit with one of my 4 portfolio samples.
4. Show the top 5 as a table: #, title, link, budget, posted, proposals,
   client spend / hire rate, Connects cost, one-line verdict.
5. For the top 3, draft a proposal of at most 150 words:
   - first line restates the client's decision in their words
   - what they get: every fact linked to a dated source, PDF + the Excel
   - 3 bullets: sources I'll use, what I'll compare, the output
   - name the most relevant portfolio sample
   - "I use AI tools for research and drafting and personally check every
     source and number before delivery."
   - 1-2 scoping questions; my price = the client's budget (min $250 in
     this range); delivery in 3-5 business days
6. Do NOT submit anything until I write "submit #n". Before submitting,
   show the Connects cost and my balance. Never boost. Skip any job costing
   more than 20 Connects unless I confirm.
7. If I write "save #n" or "hide #n", save or hide that job."""

REPLY_PROMPT = """Check my Upwork messages and offers. For each new client message,
summarise it in one line and draft a reply (max 120 words) that:
- answers their question directly; keeps all talk and payment on Upwork
- confirms scope in writing: deliverable, sources, how many companies or
  regions, format (PDF + Excel), deadline, price, one revision round
- proposes a fixed price with one funded milestone (two 50/50 milestones
  above $500); says work starts once the milestone is funded
- discloses AI-assisted research, human-checked; promises no outcomes
For any offer, show its terms (price, milestones, dates, fee %) and tell me
whether it matches what we agreed. Send nothing until I say "send #n"."""

FULFIL_PROMPT = """New Upwork contract. Read project-cashflow/HANDOFF.md and
project-cashflow/FULFILLMENT_TOOLKIT/research_pipeline/WORKFLOW.md, then run
the full pipeline on branch claude/cashflow-income-validation-5u63xl.

Client: [first name or company]
Contract: $[amount], due [date]
Job post + agreed scope (pasted): [paste the post and final messages]
Client files: [none] / [attached - client agreed to AI processing]

1. Scaffold with FULFILLMENT_TOOLKIT/research_pipeline/new_research_job.py
   (grant jobs: FULFILLMENT_TOOLKIT/grants/funder_report.py).
2. Research with dated sources, build the spec, render PDF + XLSX.
3. Run QUALITY_CONTROL/qc.py all and fix every blocker; then run
   QUALITY_CONTROL/INDEPENDENT_REVIEW_PROMPT.md in a fresh subagent.
4. Send me the PDF, XLSX, QC report and a draft delivery message.
5. List 5 facts and 2 numbers for me to spot-check, with links.
Keep client work in jobs/ (git-ignored). Never commit or push it."""

CSS = """
@page { size: Letter; margin: 0.42in 0.5in 0.45in 0.5in; }
* { box-sizing: border-box; }
body { font-family: Inter, "Helvetica Neue", Arial, sans-serif; font-size: 8.35pt; line-height: 1.34; color: #191919; margin: 0; background: #fff; }
.page { page-break-after: always; height: 10.1in; overflow: hidden; position: relative; }
.page:last-child { page-break-after: auto; }
.band { display: flex; justify-content: space-between; align-items: baseline; border-bottom: 2px solid #1f3a5f; padding-bottom: 3px; margin-bottom: 7px; }
.band .kick { font-size: 7.2pt; letter-spacing: .08em; text-transform: uppercase; color: #666; }
h1 { font-size: 14pt; margin: 0; color: #1f3a5f; }
h2 { font-size: 10pt; margin: 8px 0 3px; color: #1f3a5f; }
p { margin: 2px 0 4px; }
ol, ul { margin: 2px 0 4px; padding-left: 17px; }
li { margin: 1.5px 0; }
table { border-collapse: collapse; width: 100%; margin: 3px 0 5px; }
th, td { border-bottom: 1px solid #e7e7e7; padding: 2.5px 4px; text-align: left; vertical-align: top; }
th { background: #f3f5f8; font-weight: 600; font-size: 7.8pt; }
td.n, th.n { text-align: right; white-space: nowrap; }
code { font-family: "SFMono-Regular", Menlo, Consolas, monospace; font-size: 7.4pt; background: #f3f5f8; padding: 0 2px; border-radius: 2px; }
a { color: #1d5fbf; text-decoration: none; }
pre { font-family: "SFMono-Regular", Menlo, Consolas, monospace; font-size: 6.9pt; line-height: 1.25; background: #f6f8fb; border: 1px solid #c9d3e0; border-left: 3px solid #257de0; padding: 5px 7px; margin: 3px 0 5px; white-space: pre-wrap; }
.copy { font-size: 7pt; color: #257de0; font-weight: 600; letter-spacing: .04em; text-transform: uppercase; margin-top: 5px; }
.two { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.box { border: 1px solid #e0e4ea; border-radius: 4px; padding: 5px 8px; background: #fbfcfd; }
.warn { border-left: 3px solid #f2a600; background: #fff8e6; padding: 4px 8px; margin: 4px 0; }
.ok { border-left: 3px solid #00b894; background: #eefaf6; padding: 4px 8px; margin: 4px 0; }
.kpis { display: grid; grid-template-columns: repeat(4, 1fr); gap: 6px; margin: 4px 0 6px; }
.kpi { border: 1px solid #e0e4ea; border-radius: 4px; padding: 4px 7px; }
.kpi b { display: block; font-size: 12pt; color: #1f3a5f; }
.kpi span { font-size: 7.3pt; color: #666; }
.small { font-size: 7.4pt; color: #666; }
.foot { position: absolute; bottom: 0; left: 0; right: 0; font-size: 6.8pt; color: #888; border-top: 1px solid #e7e7e7; padding-top: 2px; display: flex; justify-content: space-between; }
"""


def esc(t: str) -> str:
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def page(n: int, title: str, body: str) -> str:
    return (f'<section class="page"><div class="band"><h1>{title}</h1><span class="kick">Project Cashflow quick start · page {n} of 5</span></div>'
            f'{body}<div class="foot"><span>Upwork research contracts only · checked against Upwork Help Center articles updated Oct–Nov 2026</span>'
            f'<span>{n} / 5</span></div></section>')


def build() -> str:
    U = "https://support.upwork.com/hc/en-us/articles/"
    p1 = f"""
<p><b>The business in one sentence:</b> you apply to research jobs that clients have <i>already posted and budgeted</i> on Upwork. Claude finds and screens them, drafts every proposal and produces each report. You approve, talk to clients and check the work.</p>
<h2>What we sell</h2>
<table><tr><th>Deliverable</th><th>Typical Upwork post</th><th class="n">Target price</th><th>Matching sample</th></tr>
<tr><td>Competitor analysis pack</td><td>"Analyse 5–10 competitors' pricing, features, reviews"</td><td class="n">$250–500</td><td>01 Field service software</td></tr>
<tr><td>Market / industry research brief</td><td>"Market size and trends for X in region Y"</td><td class="n">$300–800</td><td>02 HVAC &amp; plumbing</td></tr>
<tr><td>Acquisition or business screening</td><td>"Research small businesses / industries to acquire"</td><td class="n">$400–1,000</td><td>03 Acquisition memo + model</td></tr>
<tr><td>Grant funder research</td><td>"Find foundations that fund our nonprofit"</td><td class="n">$250–600</td><td>04 Arizona funder map</td></tr></table>
<p>Every report is a designed PDF plus the Excel behind it, with each fact linked to a dated public source. That verification is the selling point.</p>
<h2>How you get paid (fixed-price contracts only)</h2>
<ol><li>The client sends an offer and <b>funds the milestone upfront</b> (money held by Upwork). Never start before it is funded.</li>
<li>You deliver and click <b>Submit work</b>. The client has up to <b>14 days</b> to approve; with no response, the money releases automatically.</li>
<li>A <b>5-day security hold</b> follows, then you withdraw to your bank. Expect cash about 1–3 weeks after delivery (<a href="{U}211063718">Upwork: fixed-price payments</a>).</li>
<li>Upwork keeps a <b>service fee of 0–15%</b>, shown before you bid (<a href="{U}211062538">Upwork: service fee</a>).</li></ol>
<h2>Who does what</h2>
<table><tr><th style="width:50%">Claude (≈ 90% of the work)</th><th>You</th></tr>
<tr><td>Searches, screens and ranks open jobs through the official Upwork connector</td><td>One-time setup (≈ 2 h)</td></tr>
<tr><td>Drafts every proposal and client reply</td><td>Approve each one: type <code>submit #n</code> / <code>send #n</code></td></tr>
<tr><td>Researches, analyses, writes, builds charts, PDF and Excel</td><td>Agree the scope; accept offers on upwork.com</td></tr>
<tr><td>Runs automated QC plus an independent AI review</td><td>Check the deliverable (45–90 min) and click Submit work</td></tr>
<tr><td>Drafts the delivery message; shows earnings and Connects</td><td>Withdraw money; log hours</td></tr></table>
<h2>Realistic numbers (estimates, not guarantees)</h2>
<div class="kpis"><div class="kpi"><b>≈ 55%</b><span>chance of $0 in month 1 (new profile, no reviews)</span></div>
<div class="kpi"><b>$0–500</b><span>month 1 gross; first contract often lands in weeks 1–3</span></div>
<div class="kpi"><b>≈ $1,000/mo</b><span>month 6 base case: about 3 contracts × ~$350</span></div>
<div class="kpi"><b>≈ 15 h/mo</b><span>20 min/day applying + 2–3 h per contract</span></div></div>
<table><tr><th>Month-6 base case</th><th class="n">$/month</th><th>Notes</th></tr>
<tr><td>Revenue (3 contracts)</td><td class="n">1,050</td><td>Wins come from posts with budgets of $250–1,000</td></tr>
<tr><td>Upwork fee (≈10%)</td><td class="n">−105</td><td>Varies 0–15% per contract</td></tr>
<tr><td>Connects</td><td class="n">−30</td><td>$0.15 each; ≈ 15–25 proposals a month</td></tr>
<tr><td>Claude plan</td><td class="n">−200</td><td>Already paid for your other businesses; counted per your rule</td></tr>
<tr><td>Your time (≈ 15 h × $15)</td><td class="n">−225</td><td>Your own success test</td></tr>
<tr><td><b>Economic profit</b></td><td class="n"><b>≈ 490</b></td><td>Positive = success month. Month 1 is usually negative</td></tr></table>
<p class="small">Start-up cash: up to <b>$50</b> of Connects for the first 14 days. Nothing else to buy. Sources for these estimates: {f("FINAL_MONETIZATION_RECOMMENDATION.md")} and {f("BUSINESS_MODEL_COMPARISON.xlsx")}.</p>
<div class="warn"><b>Upwork rules we follow:</b> one account in your legal name; an honest profile (samples are labelled as samples); AI use disclosed; all messages and payments stay on Upwork; every proposal is confirmed by you, with no unattended auto-applying.</div>
"""

    port_rows = "".join(
        f"<tr><td><b>{i}.</b> {esc(t)}</td><td><code>{d.split('/')[1]}/</code> {f(d + '/previews/cover.png', True, 'cover.png')} · {f(d + '/previews/key_page.png', True, 'key_page.png')} · {f(d + '/output/' + pdf, True, 'PDF report')}</td></tr>"
        for i, (t, d, pdf, _, _) in enumerate(SAMPLES, 1))
    p2 = f"""
<h2>A. Create your account (≈ 45 min) · <a href="{U}24492534968211">Upwork sign-up guide</a></h2>
<ol><li>Go to <a href="https://www.upwork.com/">upwork.com</a> → <b>Sign up</b> and choose <b>"I'm a freelancer, looking for work"</b>. Use your legal name exactly as on your photo ID; country United States. You must be 18 or older.</li>
<li>When asked, verify your ID: a government photo ID plus a phone camera. Upwork may ask when you first submit a proposal, and you then have 7 days. It's free; skip the optional 35-Connect badge (<a href="{U}360001176427">ID guide</a>).</li>
<li><b>Settings → Tax information:</b> complete the US W-9. <b>Settings → Get paid:</b> add your bank account now, so payments aren't delayed later.</li>
<li>Verify your email; add a clear headshot (required). Time zone <b>Central</b>; availability <b>"Less than 30 hrs/week"</b>.</li></ol>
<h2>B. Profile text (copy exactly; titles and overviews may not contain links)</h2>
<div class="two"><div>
<p class="copy">Title</p><pre>Verified Market &amp; Competitor Research | Source-Linked Reports + Excel</pre>
<p class="copy">Hourly rate</p><pre>$40/hr  (you will mostly bid fixed prices)</pre>
<p class="copy">Skills (add all 15)</p><pre>Market Research, Competitive Analysis, Business Research, Industry Research, Research Reports, Data Analysis, Microsoft Excel, Report Writing, Market Analysis, Competitor Research, Grant Research, Prospect Research, Financial Analysis, Data Visualization, Due Diligence</pre></div>
<div><p class="copy">Overview</p><pre>I produce decision-ready research reports where every fact links to a dated public source.

- Competitor intelligence: positioning, published pricing, features, ratings, review themes with verbatim quotes, recent moves, openings
- Market and industry briefs: Census, BLS and permit data, growth, market structure and a transparent scorecard for a region or industry
- Acquisition screens: target industries, deal math and an Excel model
- Grant funder research: which foundations funded your peers and whether they accept applications (from IRS 990-PF filings)

How I work: I use AI tools (Claude) to collect, analyse and draft, then I check the work myself: sources opened, numbers recomputed, conclusions tied to evidence. You get a designed PDF plus the Excel behind it.

I'm new to Upwork, so my first clients get careful attention and fair fixed prices. Four full samples are in my portfolio.</pre></div></div>
<h2>C. Portfolio: 4 items (Profile → Portfolio → +; title ≤ 70 characters, description ≤ 600, 5 skill tags)</h2>
<table><tr><th style="width:40%">Title (copy)</th><th>Upload these files (click to download)</th></tr>{port_rows}</table>
<p class="small">Role, description and skill tags for each item: copy from {f("REPORTS/quick-start/PORTFOLIO_TEXT.md")}. Upload both PNGs as images and the PDF as a document, then <b>Publish</b> (drafts are hidden).</p>
<h2>D. Connect Upwork to Claude (5 min)</h2>
<ol><li>In a browser signed in to claude.ai, open <a href="https://claude.ai/directory/upwork">claude.ai/directory/upwork</a> and click <b>Connect</b>. Or: Customize → Connectors → search "Upwork" → Connect.</li>
<li>Sign in to Upwork and grant the requested permissions. Free on every Claude plan (<a href="{U}52050708559251">Upwork: Claude connector</a>).</li></ol>
<h2>E. Buy Connects (budget: $30 now, $50 maximum in 14 days)</h2>
<ol><li>Proposals cost Connects ($0.15 each; each job shows its cost), and new accounts may have to buy some before their first proposal (<a href="{U}211062898">Upwork: Connects</a>). In a <b>web browser</b>: <b>Connects → Buy Connects</b> → about <b>200 Connects ≈ $30</b>.</li>
<li>Add $20 more only after day 7, and only if you've had a reply. Skip Freelancer Plus, boosts, profile ads and the "Available now" badge.</li></ol>
"""

    p3 = f"""
<h2>How the automation works</h2>
<p>The official Upwork connector lets Claude <b>search jobs, pull jobs matched to your profile, submit proposals, reply to clients, show offer terms and track Connects and earnings</b>. Every action is a draft you approve, and the Connects cost is shown first. <b>Accepting an offer and payments happen on upwork.com</b>; Claude gives you the link. On a proposal thread, the client has to message first. Searches run when you paste the prompt; nothing applies unattended.</p>
<h2>1 · Copy this into a new claude.ai chat (Upwork connector on)</h2>
<p class="copy">Search, screen, rank and draft prompt</p><pre>{esc(SEARCH_PROMPT)}</pre>
<h2>2 · Review and approve (≈ 10 min)</h2>
<ol><li>Read the top-5 table; click a link to check the client (payment verified, past hires, reviews).</li>
<li>Pick 1–2 jobs, budgets <b>$250–1,000</b> first. To change a draft: <code>edit #2: shorter, mention the HVAC sample</code>.</li>
<li>Write <code>submit #2</code>. Claude shows the Connects cost and your balance; confirm.</li></ol>
<h2>3 · When a client replies (paste this)</h2>
<p class="copy">Client reply prompt</p><pre>{esc(REPLY_PROMPT)}</pre>
<div class="two"><div class="box"><b>Negotiating scope</b><ul>
<li>Fixed price; scope in writing: deliverable, sources, number of companies or regions, format, deadline, 1 revision round ({f("CLIENT_INTAKE/SCOPE_CONFIRMATION_TEMPLATE.md", label="scope template")}).</li>
<li>More scope only for more money or more time.</li>
<li>Prefer written Q&amp;A in Upwork Messages; no outcome guarantees.</li></ul></div>
<div class="box"><b>Accepting a contract</b><ol>
<li>Claude shows the offer: price, milestones, dates, fee %.</li>
<li>If it matches, open the link → <b>Accept offer</b> on upwork.com (binding).</li>
<li>Start (page 4) only once the milestone shows <b>Funded</b>.</li>
<li>Never take payment or contact off Upwork: it breaks the terms and voids payment protection.</li></ol></div></div>
"""

    p4 = f"""
<h2>1 · Start the job: paste this into Claude Code</h2>
<p>Open <a href="https://claude.ai/code">claude.ai/code</a> → new session → repository <b>{REPO}</b>, branch <b>{BRANCH}</b>. Attach client files only if the client agreed to AI processing ({f("CLIENT_INTAKE/DATA_HANDLING_AND_AI_POLICY.md")}).</p>
<p class="copy">Fulfilment prompt</p><pre>{esc(FULFIL_PROMPT)}</pre>
<h2>2 · What Claude uses (already built and tested)</h2>
<table><tr><th>Step</th><th>Tool in the repository</th></tr>
<tr><td>Job folder, brief, research plan</td><td>{f("FULFILLMENT_TOOLKIT/research_pipeline/new_research_job.py")}</td></tr>
<tr><td>16-step workflow and research prompts</td><td>{f("FULFILLMENT_TOOLKIT/research_pipeline/WORKFLOW.md")}</td></tr>
<tr><td>PDF + Excel report engine and charts</td><td>{f("FULFILLMENT_TOOLKIT/report_engine/render.py")}</td></tr>
<tr><td>Grant jobs (IRS 990-PF data)</td><td>{f("FULFILLMENT_TOOLKIT/grants/funder_report.py")}</td></tr>
<tr><td>Automated QC (sources, quotes, numbers, leftovers, Excel errors)</td><td>{f("QUALITY_CONTROL/qc.py")}</td></tr>
<tr><td>Independent AI review</td><td>{f("QUALITY_CONTROL/INDEPENDENT_REVIEW_PROMPT.md")}</td></tr></table>
<h2>3 · Where the finished files are</h2>
<ul><li>Inside the Claude Code session: <code>project-cashflow/jobs/&lt;date&gt;-&lt;job&gt;/output/</code> → <code>*.pdf</code>, <code>*.xlsx</code>, <code>*.QC_REPORT.md</code>. This folder is git-ignored, so client work never reaches the public repository.</li>
<li>Claude also sends the files into the chat. <b>Download them the same day</b> (cloud sessions are temporary) into a folder on your computer, e.g. <code>Documents/Project Cashflow/Clients/&lt;client&gt;/</code>.</li></ul>
<h2>4 · Your quality check (45–90 min; full version: {f("QUALITY_CONTROL/QC_CHECKLIST.md")})</h2>
<ol><li>The QC report says <b>0 blockers</b>.</li>
<li>Every question in the job post and agreed scope is answered, and nothing extra was added.</li>
<li><b>Spot-check 5 facts</b> Claude listed (10 for jobs of $500 or more): open the link and confirm the number or quote.</li>
<li><b>Recompute 2 headline numbers</b> in the Excel file.</li>
<li>Read the executive summary: is it specific to this client? Any stale dates?</li>
<li>Check the client's name is spelled right, with no placeholder text ([NAME], TBD) and no other client's name.</li>
<li>The delivery message says the work is AI-assisted and human-checked. If anything fails, tell Claude what to fix and re-check.</li></ol>
<h2>5 · Deliver and get paid</h2>
<ol><li>On upwork.com: <b>Deliver work → Your active contracts → [contract] → Submit work</b>. Attach the PDF and XLSX and paste Claude's delivery message. (Or ask Claude in the claude.ai chat to submit the milestone with your note and files; it drafts first.)</li>
<li>The client approves within 14 days (or it auto-releases). If they request changes, fix them within the agreed revision round and resubmit.</li>
<li>After the 5-day hold the money shows as <b>Available</b> on your Financial overview: withdraw it to your bank (or set automatic withdrawals). Then ask politely for feedback; reviews drive the next wins.</li></ol>
"""

    p5 = f"""
<h2>Launch checklist: today (≈ 2 h 15 min)</h2>
<table><tr><th>#</th><th>Do this</th><th>Where</th><th class="n">Min</th></tr>
<tr><td>1</td><td>Create the account, add photo, W-9 and bank details</td><td>Page 2 · A</td><td class="n">45</td></tr>
<tr><td>2</td><td>Paste title, overview, skills and the $40/hr rate</td><td>Page 2 · B</td><td class="n">15</td></tr>
<tr><td>3</td><td>Publish the 4 portfolio items</td><td>Page 2 · C</td><td class="n">30</td></tr>
<tr><td>4</td><td>Connect Upwork to Claude</td><td>Page 2 · D</td><td class="n">5</td></tr>
<tr><td>5</td><td>Buy about 200 Connects ($30), only if Upwork requires it before your first proposal</td><td>Page 2 · E</td><td class="n">5</td></tr>
<tr><td>6</td><td>Run the search prompt and submit 2–3 proposals</td><td>Page 3</td><td class="n">25</td></tr>
<tr><td>7</td><td>Download the tracker and log proposals and minutes</td><td>Below</td><td class="n">10</td></tr></table>
<p class="small">If Upwork is still reviewing your profile, steps 6–7 wait. Check daily; if it still can't submit proposals by day 5, ask Claude to rewrite the profile.</p>
<h2>Daily routine (15–20 min, once a day; add an evening run if you have time)</h2>
<ol><li>Open your claude.ai chat → paste the <b>search prompt</b> (page 3) → read the top-5 table (5 min).</li>
<li>Submit the best <b>1–2</b> proposals: <code>submit #n</code> (5 min).</li>
<li>Paste the <b>client reply prompt</b>; approve replies with <code>send #n</code> (5 min).</li>
<li>Log proposals in the tracker's <b>Pipeline</b> sheet and minutes in <b>Time Log</b> (2 min).</li></ol>
<h2>When a customer responds</h2>
<ol><li>Reply within <b>4 working hours</b> (Central time) using the reply prompt.</li>
<li>Agree scope and price in writing → client sends offer → accept on upwork.com once it matches → wait for <b>Funded</b>.</li>
<li>Paste the fulfilment prompt (page 4) → check the work → Submit work → withdraw after release.</li></ol>
<h2>Budget and 14-day success criteria (day 1 = the day you submit the first proposal)</h2>
<div class="two"><table><tr><th>Limit</th><th class="n">14 days</th></tr>
<tr><td>Cash for Connects</td><td class="n">≤ $50</td></tr>
<tr><td>Proposals</td><td class="n">20–25 (1–2/day)</td></tr>
<tr><td>Connects per proposal</td><td class="n">≤ 20 unless you OK it</td></tr>
<tr><td>Your hours without a win</td><td class="n">≤ 12</td></tr></table>
<table><tr><th>Checkpoint</th><th>Pass</th><th>If not</th></tr>
<tr><td>Day 7</td><td>≥ 8 proposals, ≥ 1 reply</td><td>Claude rewrites the profile and opening lines</td></tr>
<tr><td>Day 14</td><td>≥ 1 funded contract, or ≥ 2 replies from ≤ 15 proposals</td><td>Keep going at 1/day. Fix positioning; no new channels</td></tr>
<tr><td>Each job</td><td>≥ $40 net per hour you spent on it</td><td>Raise the price next time</td></tr></table></div>
<h2>Track real earnings and hours</h2>
<ol><li>Download {f("PROFITABILITY_TRACKER.xlsx", True)} to your computer and keep it there. Don't upload a filled-in copy to the public repository.</li>
<li><b>Pipeline:</b> one row per proposal. <b>Time Log:</b> minutes per day. <b>Revenue:</b> money when it reaches "Available" (gross, Upwork fee). <b>Expenses:</b> Connects purchases.</li>
<li><b>Monthly</b> calculates economic profit = revenue − fees − expenses − $200 − $15 × hours. Positive = success.</li>
<li>Cross-check in your claude.ai chat: <code>Show my Upwork earnings, payment history and Connects balance for this month.</code></li></ol>
"""
    return f"<!doctype html><html><head><meta charset='utf-8'><title>Project Cashflow Quick Start</title><style>{CSS}</style></head><body>" + \
        page(1, "What we sell, who does what, what to expect", p1) + page(2, "Set up Upwork (one time, ≈ 1 h 45 min)", p2) + \
        page(3, "Find and win research contracts", p3) + page(4, "Fulfil a contract and get paid", p4) + \
        page(5, "Launch today, then 20 minutes a day", p5) + "</body></html>"


PORTFOLIO_MD = "# Portfolio text for Upwork (copy into Profile → Portfolio → +)\n\n" + "\n".join(
    f"## {i}. {t}\n- **Role:** Researcher and analyst (sample project)\n- **Description:** {d}\n- **Skill tags (5):** {s}\n"
    f"- **Files:** `project-cashflow/{p}/previews/cover.png`, `project-cashflow/{p}/previews/key_page.png`, `project-cashflow/{p}/output/{pdf}`\n"
    for i, (t, p, pdf, d, s) in enumerate(SAMPLES, 1))

JS = r"""const {chromium} = require('playwright');
(async () => { const [,, html, pdf] = process.argv; const b = await chromium.launch(); const p = await b.newPage({viewport: {width: 720, height: 970}});
await p.goto('file://' + html, {waitUntil: 'load'});
await p.emulateMedia({media: 'print'});
const over = await p.evaluate(() => [...document.querySelectorAll('.page')].map((e, i) => {
  const foot = e.querySelector('.foot'); const kids = [...e.children].filter(c => c !== foot);
  const bottom = Math.max(...kids.map(c => c.getBoundingClientRect().bottom)); const d = Math.round(bottom - foot.getBoundingClientRect().top);
  console.log('page', i + 1, 'slack', -d); return d > -2 ? i + 1 : 0; }).filter(Boolean));
if (over.length) { console.error('OVERFLOW on pages ' + over.join(',')); process.exit(2); }
await p.pdf({path: pdf, format: 'Letter', printBackground: true, preferCSSPageSize: true});
await b.close(); })().catch(e => { console.error(e); process.exit(1); });"""


def main() -> None:
    for t, *_rest in SAMPLES:
        assert len(t) <= 70, t
    for *_r, d, _s in [(s[0], s[1], s[2], s[3], s[4]) for s in SAMPLES]:
        assert len(d) <= 600, d
    (HERE / "PORTFOLIO_TEXT.md").write_text(PORTFOLIO_MD)
    html = build()
    missing = [p for p in sorted(USED) if not (ROOT / p).exists()]
    if missing:
        sys.exit(f"Missing files referenced by the guide: {missing}")
    out = ROOT / "QUICK_START_GUIDE.pdf"
    with tempfile.TemporaryDirectory() as td:
        (Path(td) / "g.html").write_text(html, encoding="utf-8")
        (Path(td) / "g.js").write_text(JS)
        subprocess.run(["node", str(Path(td) / "g.js"), str(Path(td) / "g.html"), str(out)], check=True, cwd="/tmp")
    from pypdf import PdfReader
    n = len(PdfReader(str(out)).pages)
    print(f"{out} pages={n} files_checked={len(USED)}")
    if n != 5:
        sys.exit("Guide must be exactly 5 pages")


if __name__ == "__main__":
    main()
