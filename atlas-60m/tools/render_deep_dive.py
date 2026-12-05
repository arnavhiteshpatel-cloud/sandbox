#!/usr/bin/env python3
"""Render research/deep_dives/<ID>/deep_dive.json (+ analyst hand-back narrative if present) into readable Markdown.

Usage: render_deep_dive.py <ID> <dest.md>
Generic renderer: walks the JSON, turning lists of dicts into tables and strings into paragraphs, so nothing the analyst
wrote is dropped. Key order follows the DEEPDIVE_BRIEF addendum schema.
"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TITLES = {
    "verdict_vs_team": "Verdict vs team view", "verdict_reason": "Why", "business_model": "Business model",
    "icps": "Ideal customer profiles", "offer": "Initial offer", "pricing": "Pricing", "market": "Market evidence",
    "competitors": "Competitors", "acquisition": "Customer acquisition", "regulatory": "Regulatory assessment",
    "operations": "Operations and fulfilment", "unit_economics": "Unit economics",
    "verified_numbers": "Decision-critical numbers re-verified", "answers_28": "The 28 research questions",
    "validation_1000": "The $1,000 validation challenge", "backing": "Proving backing-worthiness",
    "recession_behaviour": "Recession behaviour", "failure_modes": "Failure modes", "exit": "Exit path",
    "realistic_ceiling": "Realistic ceiling", "pathway_c": "Pathway C (capital engine -> larger enterprise)",
    "wrong_if": "What would make this recommendation wrong", "head_to_head": "Head-to-head vs a recurring B2B service",
    "higgsfield_specific": "Higgsfield-specific assessment", "launch_kit": "Launch kit",
}
Q28 = ["What is sold", "Who pays", "Why they pay", "Problem solved", "Purchase frequency", "Competitors",
       "How successful companies acquire customers", "Actual market prices", "Gross and net margins", "Sales cycle",
       "Licences/insurance", "Difficulty of establishing credibility", "Initial capital", "Capital to scale",
       "What $1,000 validates", "What invalidates", "Founder hours", "Can employees do it", "Recurring?",
       "What stops replication", "Operational risks", "Likely bottleneck", "What extra capital unlocks",
       "Recession performance", "Failure modes", "Exit", "Skills built even if it fails",
       "Can it generate capital for a larger venture"]


def cell(v):
    if isinstance(v, (dict, list)):
        v = json.dumps(v, ensure_ascii=False)
    return str(v if v is not None else "").replace("|", "\\|").replace("\n", " ")


def render(v, depth=3):
    out = []
    if v is None:
        out.append("_Not provided._")
    elif isinstance(v, str):
        out.append(v)
    elif isinstance(v, (int, float, bool)):
        out.append(str(v))
    elif isinstance(v, list):
        if v and all(isinstance(x, dict) for x in v):
            keys = []
            for x in v:
                for k in x:
                    if k not in keys:
                        keys.append(k)
            out.append("| " + " | ".join(keys) + " |")
            out.append("|" + "---|" * len(keys))
            for x in v:
                out.append("| " + " | ".join(cell(x.get(k)) for k in keys) + " |")
        else:
            for x in v:
                out.append("- " + (x if isinstance(x, str) else cell(x)))
    elif isinstance(v, dict):
        for k, x in v.items():
            label = TITLES.get(k, k.replace("_", " ").capitalize())
            if isinstance(x, (dict, list)) and x:
                out.append(f"{'#' * min(depth, 6)} {label}\n")
                out.append(render(x, depth + 1))
            else:
                out.append(f"**{label}:** {render(x, depth + 1)}")
            out.append("")
    return "\n".join(out)


def main(fid, dest):
    d = os.path.join(ROOT, "research", "deep_dives", fid)
    j = json.load(open(os.path.join(d, "deep_dive.json")))
    parts = [f"# {fid}: {j.get('name', '')}\n",
             "_Compiled by the coordinator from the deep-dive analyst's structured output (deep_dive.json) because analysts "
             "could not write prose files in this environment. Grades: A primary, B association/research, C press/company, "
             "D forum/listing, E estimate, U unknown. Source ids refer to research/deep_dives/" + fid + "/sources.jsonl and "
             "deliverable 14._\n"]
    hb = os.path.join(d, "ANALYST_SUMMARY.md")
    if os.path.exists(hb):
        parts.append("## Analyst's summary (verbatim hand-back)\n")
        lines = open(hb).read().splitlines()
        body = [l for l in lines if not l.startswith("# ") and not l.startswith(">")]
        parts.append("\n".join(body).strip() + "\n")
    order = list(TITLES.keys()) + [k for k in j if k not in TITLES]
    for k in order:
        if k not in j or k in ("id", "name"):
            continue
        v = j[k]
        if k == "answers_28" and isinstance(v, dict):
            parts.append("## " + TITLES[k] + "\n")
            for i, (qk, a) in enumerate(sorted(v.items()), 1):
                q = Q28[i - 1] if i <= len(Q28) else qk
                parts.append(f"**{i}. {q}.** {render(a)}\n")
            continue
        parts.append("## " + TITLES.get(k, k) + "\n")
        parts.append(render(v) + "\n")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    open(dest, "w").write("\n".join(parts))
    print(dest, sum(len(p.split()) for p in parts), "words")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
