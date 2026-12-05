"""PLAN: a small structured call between RETRIEVE and COMPOSE (Phase II orchestration).

A mid-size local model writes better when each call has one clear job (docs/phase2/changes/orchestration.md). UNDERSTAND
has already read the person; RETRIEVE has found candidate sources. PLAN decides, for this person and this turn:

    what they most need now (to be heard / to think it through / what scripture says / something practical; an
    explicit choice from the interface wins), the direct answer to a direct question, the 0–3 passages to centre and
    what each actually says (read from the passage and its checked reading note), where readings differ, one
    concrete next step, the one question worth asking back, cautions, and the length.

COMPOSE then writes from the plan. Everything here is deterministic except the one model call: the prompt is built
from the case file, the newest message and the cards; the model's JSON is validated against the cards (unknown source
numbers dropped, at most three passages, enums checked, strings capped), and the plan is rendered with the speakers
taken from the library's data, never from the model. A failed or empty plan returns None and COMPOSE proceeds without
one, as before.
"""
from __future__ import annotations

import re

from . import memory as M
from . import prompts as P

PLAN_MAX_TOKENS = 900
MAX_PASSAGES = 3
LENGTH_WORDS = {"short": "about 120–220 words", "medium": "about 220–400 words", "long": "about 400–650 words"}
NEED_TEXT = {
    "listen": "to be heard. Reflect back what they said and feel, in their own terms; keep teaching light (one source "
              "at most), no lecture, no list of advice",
    "think": "help thinking it through. Name the real tension, lay out the options honestly with what each would "
             "cost, and leave the decision with them",
    "scripture": "to know what the texts actually say. Explain each passage in its setting (who speaks, to whom, "
                 "why), keep the text, commentators and your own application clearly apart, and say where readings "
                 "differ",
    "practical": "something practical. Concrete, prioritised steps fitted to their constraints, with the words to use "
                 "where a conversation is needed; a teaching only where it helps them act",
}
STANCE_LENGTH = {"listen": "short", "think": "medium", "scripture": "long", "practical": "medium"}
# what the interface may pass (GuideOptions.stance; server/understanding.py STANCES) → plan need
MODE_ALIASES = {"listen": "listen", "heard": "listen", "be_heard": "listen", "reflect": "listen",
                "think": "think", "think_it_through": "think", "decide": "think",
                "scripture": "scripture", "study": "scripture", "texts": "scripture",
                "practical": "practical", "next_steps": "practical", "steps": "practical"}
CASE_NEED = {"comfort": "listen", "understanding": "think", "decision": "think", "study": "scripture",
             "mixed": "think"}
_CASE_KEYS = ("summary", "key_facts", "people", "feelings", "underlying_question", "values_in_tension", "options",
              "uncertainties", "blind_spots", "need", "ask_first", "clarifying_question")


def chosen_mode(mode: str | None) -> str | None:
    """The need the person chose in the interface, normalised; None when they did not choose."""
    if not mode:
        return None
    return MODE_ALIASES.get(str(mode).strip().lower().replace(" ", "_").replace("-", "_"))


def _cap(s, n: int) -> str:
    s = re.sub(r"\s+", " ", str(s or "")).strip()
    return s if len(s) <= n else s[:n].rsplit(" ", 1)[0] + " …"


def _case_text(analysis: dict) -> str:
    out = []
    for k in _CASE_KEYS:
        v = analysis.get(k)
        if v in (None, "", [], False) and k != "ask_first":
            continue
        if k == "ask_first" and not v:
            continue
        if isinstance(v, list):
            if k == "people":
                v = "; ".join(_cap(f"{p.get('name', '')} ({p.get('relation', '')}): {p.get('role', '')}", 160)
                              for p in v if isinstance(p, dict))
            else:
                v = "; ".join(_cap(x, 240) for x in v[:8])
        out.append(f"{k}: {_cap(v, 700)}")
    return "\n".join(out)


def speaker_line(card: dict) -> str:
    """Who speaks in a source, from the library's speaker data (never from the model)."""
    if card.get("speakers"):
        return "spoken by " + "; then ".join(
            sp["name"] + (f" to {sp['addressee']}" if sp.get("addressee") else "") for sp in card["speakers"])
    if card.get("verse_speakers"):
        return (f"commentary by {card.get('author') or 'a commentator'} on a verse spoken by " +
                "; ".join(sp["name"] for sp in card["verse_speakers"]) + " (the commentator's words, not the verse's)")
    if (card.get("kind") or "").startswith("commentary"):
        return f"commentary by {card.get('author') or 'a commentator'} (the commentator's words, not the root text's)"
    return ""


def _card_head(c: dict, used_before: bool = False, curated: str | None = None) -> str:
    who = f" — {c.get('kind') or 'source'}" + (f" ({c['author']})" if c.get("author") else "")
    sp = speaker_line(c)
    extra = []
    if c.get("cited_earlier"):
        extra.append("the person cited it earlier")
    if curated:
        extra.append(curated)
    if used_before:
        extra.append("already used in an earlier reply")
    if c.get("commentary_on"):
        extra.append(f"commentary on [{c['commentary_on']}]")
    return (f"[{c['n']}] {c['label']}{who}" + (f"; {sp}" if sp else "") +
            (f" ({'; '.join(extra)})" if extra else ""))


def card_digest(c: dict, chars: int = 560, note: str | None = None, used_before: bool = False,
                curated: str | None = None) -> str:
    """A source as the planner reads it: header, the start of its text, and its reading note's plain sense."""
    body = _cap(c.get("text") or "", chars)
    note = c.get("reading_note") or note or ""
    lines = [_card_head(c, used_before, curated), body]
    if note:
        lines.append("Reading note (Ananta's, not scripture): " + _cap(note, 320))
    return "\n".join(lines)


def situation_digest(kb_info: dict | None, budget_words: int = 110) -> str:
    """The best-matched situation as a few lines: title, two suggestions, pitfalls (Ananta's notes)."""
    sits = (kb_info or {}).get("situations") or []
    if not sits:
        return ""
    s = sits[0].get("situation", sits[0])
    parts = [f"Situation it resembles: {s.get('title', s.get('situation_id', ''))}."]
    pw = [x for x in (s.get("practical_wisdom") or [])[:2] if x]
    if pw:
        parts.append("Suggestions that often help (Ananta's notes): " + " ".join(str(x) for x in pw))
    pit = [x for x in (s.get("pitfalls") or [])[:2] if x]
    if pit:
        parts.append("Pitfalls: " + " ".join(str(x) for x in pit))
    words = " ".join(parts).split()
    return " ".join(words[:budget_words]) + (" …" if len(words) > budget_words else "")


def curated_for(cards: list[dict], kb_info: dict | None) -> dict[int, str]:
    """{card n: 'curated for "<situation>" (primary)'} for cards that are a matched situation's curated passage."""
    out: dict[int, str] = {}
    try:
        from .kb import ranges_overlap
    except Exception:
        return out
    for m in (kb_info or {}).get("situations") or []:
        s = m.get("situation", m)
        for lo in s.get("loci") or []:
            if not isinstance(lo, dict) or lo.get("use") not in ("primary", "supporting"):
                continue
            for c in cards:
                if c["n"] in out or c.get("work_id") != lo.get("work_id") or \
                        (c.get("kind") or "").startswith("commentary"):
                    continue
                if any(ranges_overlap(pid.split(":", 1)[1], None, str(lo.get("ref")), lo.get("ref_end"))
                       for pid in c.get("pids") or [] if ":" in pid):
                    out[c["n"]] = f'curated for "{s.get("title", s.get("situation_id", ""))}" ({lo["use"]})'
    return out


def plan_messages(analysis: dict, history: list[dict], cards: list[dict], user_notes: list[str],
                  kb_info: dict | None = None, mode: str | None = None, family: str = "default",
                  message_tokens: int = 900, earlier_refs: list[str] | None = None,
                  kb_plain: dict | None = None, used_before: set | None = None) -> list[dict]:
    last = history[-1]["content"] if history else ""
    parts = ["CASE (from the listening stage):\n" + M.fence("case", _case_text(analysis))]
    risk = analysis.get("risk") or "none"
    if risk not in ("none", "unknown"):
        parts.append(f"Risk noted: {risk} ({analysis.get('risk_kind') or 'unspecified'}). Safety comes before any "
                     f"teaching; the step must serve their safety.")
    if len(history) > 1:
        prev = [m["content"] for m in history[:-1] if m["role"] == "assistant"]
        if prev:
            parts.append("Ananta's previous reply began: " + M.fence("previous_reply", _cap(prev[-1], 400)))
    if earlier_refs:
        parts.append("Passages already used in earlier replies (do not centre them again unless asked): " +
                     "; ".join(earlier_refs[:8]))
    parts.append("The person's newest message:\n" + M.fence(
        "person_message", M.fit_text(last, message_tokens, family, keep="both", what="this message")))
    if cards:
        cur = curated_for(cards, kb_info)
        # curated passages first (small models favour what they read first); the numbers do not change
        order = sorted(cards, key=lambda c: (0 if c["n"] in cur and "(primary)" in cur[c["n"]] else
                                             1 if c["n"] in cur else 2, c["n"]))
        parts.append("CANDIDATE SOURCES:\n" + M.fence("sources", "\n\n".join(
            card_digest(c, note=(kb_plain or {}).get(c["n"]), used_before=c["n"] in (used_before or set()),
                        curated=cur.get(c["n"])) for c in order)))
    else:
        parts.append("CANDIDATE SOURCES: none. Choose no passages.")
    sit = situation_digest(kb_info)
    if sit:
        parts.append(sit)
    if user_notes:
        parts.append("Checks on what the person cited: " + " ".join(_cap(n, 300) for n in user_notes[:3]))
    cm = chosen_mode(mode)
    if cm:
        parts.append(f"CHOSEN NEED: the person asked for \"{cm}\" in this turn. Use it.")
    parts.append("Output the JSON plan now.")
    return [{"role": "system", "content": P.PLAN_INSTRUCTIONS}, {"role": "user", "content": "\n\n".join(parts)}]


def parse_plan(raw, cards: list[dict], analysis: dict | None = None, mode: str | None = None,
               last_message: str = "") -> dict | None:
    """Validate the model's plan against the cards. None when it is not a usable plan."""
    if not isinstance(raw, dict) or not any(raw.get(k) for k in ("understanding", "passages", "step",
                                                                   "direct_answer")):
        return None
    analysis = analysis or {}
    nums = {c["n"]: c for c in cards}
    passages, seen = [], set()
    for p in raw.get("passages") or []:
        if not isinstance(p, dict):
            continue
        try:
            n = int(str(p.get("n")).strip("[] "))
        except (TypeError, ValueError):
            continue
        if n not in nums or n in seen:
            continue
        seen.add(n)
        passages.append({"n": n, "says": _cap(p.get("says"), 450), "use": _cap(p.get("use"), 450)})
        if len(passages) >= MAX_PASSAGES:
            break
    need = raw.get("need") if raw.get("need") in P.PLAN_MODES else CASE_NEED.get(analysis.get("need"), "think")
    cm = chosen_mode(mode)
    length = raw.get("length") if raw.get("length") in LENGTH_WORDS else None
    if need == "listen" and not cm and _cap(raw.get("direct_answer"), 500):
        # A plan that answers a direct question is not "only listen": the person asked something (E-orch-2).
        need = "think"
    if cm:
        need = cm
        if length is None or (cm == "listen" and length == "long") or (cm == "scripture" and length == "short"):
            length = STANCE_LENGTH[cm]
    if length is None:
        length = {"listen": "short", "scripture": "long"}.get(need, "medium")
    if need == "listen" and length == "long":
        length = "medium"
    if len((last_message or "").split()) < 25 and length == "long" and need != "scripture":
        length = "medium"
    cautions = [_cap(x, 200) for x in (raw.get("cautions") or []) if isinstance(x, str) and x.strip()][:3]
    return {"understanding": _cap(raw.get("understanding"), 500), "need": need,
            "direct_answer": _cap(raw.get("direct_answer"), 500), "passages": passages,
            "views": _cap(raw.get("views"), 500), "step": _cap(raw.get("step"), 500),
            "question": _one_question(raw.get("question")), "cautions": cautions, "length": length,
            "chosen_by_person": bool(cm)}


def _one_question(q) -> str:
    """The plan's question as one question: a model often writes a preamble and the question (found in E-orch-1); the
    first sentence that asks something is kept."""
    q = _cap(q, 600)
    sents = re.split(r"(?<=[.!?])\s+", q)
    asks = [x for x in sents if x.endswith("?")]
    return _cap(asks[0] if asks else q, 300)


def render_plan(plan: dict, cards: list[dict]) -> str:
    """The plan as COMPOSE reads it, after the person's message."""
    nums = {c["n"]: c for c in cards}
    lines = ["PLAN FOR THIS REPLY (from Ananta's planning step: follow it, write naturally, never mention the plan, "
             "never print its labels; these are notes for you: use the ideas in your own words, speaking to the "
             "person as \"you\", and do not copy their sentences):",
             f"- What they need most now: {NEED_TEXT[plan['need']]}." +
             (" (They chose this themselves; safety guidance, if any, still comes first.)"
              if plan.get("chosen_by_person") else "")]
    if plan.get("understanding"):
        lines.append(f"- What is really going on (background for you; do not restate it to them): "
                     f"{plan['understanding']}")
    if plan.get("direct_answer"):
        lines.append(f"- Answer their direct question plainly and early: {plan['direct_answer']}")
    if plan.get("passages"):
        lines.append("- Centre on these sources only; for each, first say what it says (and who speaks), then "
                     "apply it as your own reading:")
        for p in plan["passages"]:
            c = nums[p["n"]]
            sp = speaker_line(c)
            lines.append(f"  [{p['n']}] {c['label']}" + (f" ({sp})" if sp else "") +
                         (f". What it says: {p['says']}" if p.get("says") else "") +
                         (f" How it bears here (your application; say where it stops fitting): {p['use']}"
                          if p.get("use") else ""))
    else:
        lines.append("- Sources: none fits well enough to centre. Do not force scripture in; if you mention a "
                     "teaching at all, keep it to one sentence.")
    if plan.get("views"):
        lines.append(f"- Where readings differ (attribute each view): {plan['views']}")
    if plan.get("step"):
        lines.append(f"- One concrete next step: {plan['step']}")
    elif plan.get("need") != "listen":
        lines.append("- One concrete next step: none was planned; offer one small, concrete thing they could do "
                     "this week that fits what they told you.")
    if plan.get("question"):
        lines.append(f"- The one question to ask back (at the end): {plan['question']}")
    if plan.get("cautions"):
        lines.append("- Do not: " + "; ".join(plan["cautions"]))
    lines.append(f"- Length: {plan['length']} ({LENGTH_WORDS[plan['length']]}).")
    return "\n".join(lines)


_REF_LIKE = re.compile(r"\b(?:G[iī]t[aā]|Bhagavad G[iī]t[aā]|Yoga S[uū]tra|Upani[sṣ]h?ad|Mah[aā]bh[aā]rata|"
                       r"R[aā]m[aā]ya[nṇ]a|Brahma S[uū]tra|Ku[rṟ]a[lḷ]|Manusm[rṛ]ti)[^\n.;:]{0,40}?\d+(?:\.\d+)*",
                       re.I)


def earlier_refs(history: list[dict], last_replies: int = 4) -> list[str]:
    """Scripture references named in Ananta's recent replies (deterministic; for non-repetition)."""
    out: list[str] = []
    replies = [m["content"] for m in history[:-1] if m.get("role") == "assistant"][-last_replies:]
    for r in replies:
        for m in _REF_LIKE.finditer(r or ""):
            s = re.sub(r"\s+", " ", m.group(0)).strip()
            if s not in out:
                out.append(s)
    return out[:10]


def used_before(cards: list[dict], refs: list[str]) -> set[int]:
    """Numbers of the cards whose verse was already named in an earlier reply ("Gītā 2.47" vs "Bhagavad Gītā 2.47")."""
    out: set[int] = set()
    if not refs:
        return out
    nums = [re.search(r"(\d+(?:\.\d+)+)\s*$", r) for r in refs]
    named = {(m.group(1), r.split()[0].lower()[:4]) for r, m in zip(refs, nums) if m}
    for c in cards:
        m = re.search(r"(\d+(?:\.\d+)+)", c.get("label") or "")
        if not m:
            continue
        title = (c.get("label") or "").lower()
        for num, w in named:
            if num == m.group(1) and (w in title or w[:3] in title):
                out.add(c["n"])
    return out
