"""Generate deliverables/05_red_team_reports.md from every redteam/*/verdicts.json.

Usage: python3 make_redteam_md.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "deliverables" / "05_red_team_reports.md"
ORDER = {"BUILD AND LAUNCH": 0, "VALIDATE WITH A LOW-COST EXPERIMENT": 1,
         "PROMISING BUT REQUIRES ADDITIONAL EVIDENCE": 2, "REJECT": 3}
TEAMS = [
    ("RT1", "RT1_mtg_buylist", "Card buylist spread (C-03), other card games (C-05)"),
    ("RT2", "RT2_procurement_data", "E-rate contract briefs (H-01, H-03), federal transcription (D-01), accounting migrations (D-02)"),
    ("RT3", "RT3_participation_assets", "Plasma (N-01), paid user research (N-02), Sniffspot (O-01), Neighbor storage (O-02/N-22), car wraps (N-21/O-18)"),
    ("RT4", "RT4_small_streams", "Ten small add-on streams (G-01, K-01, A-01, I-01, K-02, L-04, K-03, E-11, M-04, J-06)"),
    ("RT5", "RT5_wave3", "Third-wave leads: lodger (W3b-05), sperm donation (W3a-01), parking (W3b-03), university studies (W3a-03), Turo (W3b-01), research blood (W3a-02)"),
]

PROSE = """
## Corrections the red teams forced

- **Card buylist (C-03), cut from about $110–225 a month to about $95 a month after tax at about 2.3 h/week, roughly $13 an hour before tax:**
  - Mana Pool charges $1.35 per seller package, not about $0.30 a card.
  - Card Kingdom pays 80% for EX non-foils and 75% for EX foils, not 85%.
  - The singles price export does not specify language (found by W2).
  - 56% of gaps close because Card Kingdom cuts its price.
  - The scanner was rebuilt on the language-specific feed. With one card per $1.35 seller package (the default since the second audit), the 2026-12-05 snapshot yields 12 qualifying printings; at two cards per package it would be 30.
- **E-rate briefs (H-01):**
  - The research team's bid counts were double-counted.
  - USAC's Open Data privacy policy bars harvesting emails for bulk mailing. That removes the only acquisition channel.
- **Federal transcription (D-01):**
  - Most awards are orders under existing vehicles, or were not competed.
  - About 3–5 suitable open notices a year, against a needed 12.
- **Plasma (N-01):** confirmed as the only lead that clears $250 a month on its own. It is personal time and depends on health and a nearby centre.
- **Wave 3 (RT5):**
  - **Lodger (W3b-05):** the research used asking rents; achieved rents are lower. The team also understated tenant law: in New York, anyone who stays 30+ days needs a court order to be removed (RPAPL 768), and most states treat a lodger as a tenant. Standard homeowner policies can exclude roomers, and depreciation on the room is recaptured when the home is sold. It is still the highest-value conditional option, but only for an owner with a spare room and the right to rent it.
  - **Sperm donation (W3a-01):** pay is verified at $100–150 a donation, but under 4% of applicants finish screening, and the first routine pay comes about 60–100 days after applying. Donors should assume they can be identified, through ID release at 18 and consumer DNA tests.
  - **Research blood (W3a-02):** not compatible with plasma. A research whole-blood or buffy-coat collection triggers an 8-week plasma deferral.
  - **Turo (W3b-01):** rejected. One personal car nets about $90–130 a month before tax after wear and depreciation, while the owner carries $250–2,750 of damage responsibility per claim and risks insurer non-renewal.
  - **University studies (W3a-03):** rejected as a planned stream. A re-check found almost no open, paid healthy-volunteer studies, worth about $20–80 a month even in a top academic metro. Worth registering for opportunistically, since they stack with plasma.

## A breach of site terms during red-teaming, and what was done

- **What happened.** RT1 fetched 409 Mana Pool card pages to measure seller depth. Mana Pool's robots.txt allows those pages, but its Terms forbid automated crawling or scraping without consent.
- **What was removed.**
  - The cached pages were deleted.
  - The derived table and the fetching and parsing scripts were removed from the repository. An earlier commit on this private branch still holds them.
- **What is no longer used.** The findings that rested on them (seller depth, how many top candidates are really buyable, cards per seller) are marked unusable for decisions.
- **What the scanner does instead.** It uses only Mana Pool's published price feeds.
"""


def money(x):
    return f"${x:,.0f}" if x is not None else "?"


def cell(t, n=260):
    t = " ".join(str(t).split()).replace("|", "/")
    return t if len(t) <= n else t[: n - 1] + "…"


def main():
    rows = []
    for team, folder, _ in TEAMS:
        for v in json.loads((ROOT / "redteam" / folder / "verdicts.json").read_text()):
            rows.append({**v, "team": team})
    rows.sort(key=lambda v: (ORDER.get(v["verdict"], 9), -(v.get("score") or 0)))
    L = ["# 05: Red-team reports", "",
         f"Five independent red teams re-checked the strongest leads from the 15 research teams and the follow-up "
         f"discovery waves. Each was told to try to reject. {len(rows)} verdicts in all. Full reports:", "",
         "| Team | Leads | Report |", "|---|---|---|"]
    L += [f"| {t} | {d} | `redteam/{f}/report.txt` |" for t, f, d in TEAMS]
    L += ["",
          "Scores are out of 100: demand 25, acquisition 25, net profit 15, hours 15, capital and risk 10, time to "
          "revenue 5, durability 5.", "",
          "- **p250** is the red team's subjective chance (ESTIMATED) of at least $250 a month in net profit before "
          "income tax at 12 months.",
          "- **Net/month** shows conservative / base / optimistic at 12 months. It is an ESTIMATE, before income tax.",
          "- Several survivors are conditional (their reason starts 'Conditional on'). They apply only to owners who meet the stated condition (a spare room, a "
          "fenced yard, donor eligibility). For other owners they are simply unavailable.", "",
          "| ID | Team | Verdict | Score | Net/month at 12 mo (c / b / o) | p250 | P(fail) | Hours/wk | "
          "Cash before revenue | Max loss | Decisive reason |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for v in rows:
        c, b, o = v["model"]["d365"]
        L.append(f"| {v['id']} | {v['team']} | {v['verdict']} | {v.get('score', '?')} | {money(c)} / {money(b)} / "
                 f"{money(o)} | {v.get('p250', '?')} | {v.get('p_fail', '?')} | {v.get('hours_week', '?')} | "
                 f"{money(v.get('cash_before_revenue'))} | {money(v.get('max_loss'))} | {cell(v['reason'])} |")
    L += ["", "*C-03 note:* its reason cites seller depth (\"1-4 copies per seller\", \"13-19 sellers\" per basket). Those figures "
          "came from the card-page fetches that breached Mana Pool's Terms (see the end of this file) and are not used for decisions. "
          "The $1.35 per-seller package fee is from Mana Pool's published terms and stands. The C-03 decision rests on the "
          "scanner's Stage A test and, only if that passes, a real test basket.",
          "", "## Survivors in full: reason and the cheapest test", ""]
    for v in rows:
        if v["verdict"] == "REJECT":
            continue
        L += [f"### {v['id']} ({v['team']}): {v['verdict']}, score {v.get('score')}", "",
              f"- **Why:** {' '.join(v['reason'].split())}",
              f"- **Cheapest test:** {' '.join(str(v.get('experiment', 'see report')).split())}", ""]
    OUT.write_text("\n".join(L) + PROSE, encoding="utf-8")
    print(f"wrote {OUT} ({len(rows)} verdicts)")


if __name__ == "__main__":
    main()
