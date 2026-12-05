"""The guidance pipeline.

    screen (deterministic safety) ─┐
    UNDERSTAND (LLM → case file + search plan)
    RETRIEVE (hybrid search per query + pinned user-cited verses + narratives + concepts)
    COMPOSE (LLM, streamed; sources numbered)
    [deep mode: CRITIQUE → REVISE]
    VERIFY (deterministic quotes/markers/references) → final

`Guide.respond()` yields events consumed by the HTTP layer (server-sent events):
    {"type": "stage", "stage": "listening|searching|reflecting|writing|checking"}
    {"type": "safety", "level": ..., "resources": [...]}
    {"type": "sources", "items": [...]}             (cards, before writing starts)
    {"type": "delta", "text": "..."}                (streamed draft)
    {"type": "final", "text": ..., "citations": [...], "notes": {...}, "verification": {...},
                      "analysis": {...}, "timing": {...}}
"""
from __future__ import annotations

import json
import re
import time
from dataclasses import dataclass, field
from typing import Iterator

from ..library import passage_admitted, passage_in_conversation
from ..llm.client import LLM, LLMError
from ..search.core import Library, Retriever
from ..textutil import detect_script
from . import memory as M
from . import plan as PL
from . import prompts as P
from .knowledge import Knowledge, concept_note, doctrine_note, narrative_note
from .safety import resource_kind, resources_for, safety_addenda, screen, screen_turns, unsafe_for_person_at_risk
from .verify import _SCRIPTURE_VOICE, _qtext, iter_quotes, phonetic_in, quote_in, source_cue, verify

CONCEPT_VERSE_FLOOR = 0.81     # chosen on the scenario set: eval/results/retrieval_pipeline.json
_INDIC_OR_IAST = re.compile("[\u0900-\u0DFF]|[āīūṛṝḷṅñṭḍṇśṣḥṃĀĪŪṚṢŚ]")
# classical commentators whose commentaries the library holds verse by verse (edition id ".cm.<lang>.<slug>")
_COMMENTATORS = [
    ("shankara", "Śaṅkara", r"[sś][aā][nṅ]kar|shankar"), ("ramanuja", "Rāmānuja", r"r[aā]m[aā]nuj"),
    ("madhva", "Madhva", r"\bmadhv"), ("abhinavagupta", "Abhinavagupta", r"abhinava"),
    ("sridhara", "Śrīdhara", r"[sś]h?r[iī]dhar"), ("madhusudana", "Madhusūdana Sarasvatī", r"madhus[uū]dana?\s+saras"),
    ("vallabha", "Vallabha", r"vallabh"), ("vedanta-desika", "Vedānta Deśika", r"de[sś]h?ika"),
    ("jayatirtha", "Jayatīrtha", r"jayat[iī]rth"), ("nilakantha", "Nīlakaṇṭha", r"n[iī]laka[nṇ][tṭ]h"),
    ("anandagiri", "Ānandagiri", r"[aā]nandagiri"), ("purushottama", "Puruṣottama", r"puru[sṣ]h?ottam"),
    ("dhanapati", "Dhanapati", r"dhanapati"),
]
_COMMENTARY_ASK = re.compile(r"(?i)commentar|bh[aā][sṣ]h?ya|interpret|\bgloss|exegesis|advaita|dvaita|"
                             r"\bschools?\b|[aā]c[aā]rya|acharya|" + "|".join(rx for _, _, rx in _COMMENTATORS))
_WIN_WORD = re.compile(r"[a-z]{4,}")
_WIN_STOP = set("that this with from have they them their what when which would could should there these those "
                "into about does said says your more also than then only such very been were will shall".split())


def _best_window(text: str, query: str, size: int = 1300) -> str:
    """The stretch of a long passage (a commentary on one verse can run to 30,000 characters) that shares the most
    words with the question, cut at line breaks; the beginning when nothing matches."""
    if len(text) <= size + 100:
        return text
    want = {w[:6] for w in _WIN_WORD.findall(query.lower()) if w not in _WIN_STOP}
    lines = [ln for ln in text.split("\n") if ln.strip()]
    best, best_score = None, -1
    for i in range(len(lines)):
        win, j = [], i
        while j < len(lines) and len(" ".join(win)) + len(lines[j]) <= size:
            win.append(lines[j])
            j += 1
        if not win:
            win = [lines[i][:size]]
        got = {w[:6] for w in _WIN_WORD.findall(" ".join(win).lower())}
        score = len(want & got)
        if score > best_score:
            best, best_score = win, score
    out = "\n".join(best or [text[:size]])
    return ("… " if not text.startswith(out[:40]) else "") + out + (" …" if not text.rstrip().endswith(out[-40:]) else "")

# The conversation is no longer cut to a fixed window of exchanges (audit D1): each stage gets the recent turns
# verbatim as far as its token budget allows (memory.budgets), plus the facts ledger and summaries of older turns.
# This is now only a floor: COMPOSE always keeps at least the last few exchanges that fit.
MAX_HISTORY_TURNS = 10


@dataclass
class GuideOptions:
    depth: str = "standard"          # standard | deep
    max_sources: int = 8
    region: str | None = None        # for crisis resources (IN, US, UK, CA, AU)
    tradition: str | None = None     # user-selected tradition, if any
    memory: list[str] = field(default_factory=list)   # user-approved memory items to include (the relevant ones)
    past_conversations: list[str] = field(default_factory=list)   # summaries of relevant earlier conversations
    state: dict | None = None        # the conversation state (memory.py) stored with this conversation
    concept_verses: int = 2          # legacy retrieval only: source cards from matched concepts' key verses
    # Phase II retrieval (ananta/search/guide_retrieval.py; docs/phase2/changes/retrieval.md)
    commentary_cards: int = 2        # classical commentary on the top verse cards, added after the sources
    reading_notes: bool = True       # Ananta's reading note per source card (labelled notes, never quotable)
    notes_budget_chars: int = 2400   # total size of the reading-note block in the context
    # Ablation switches (docs/phase2/changes/orchestration.md; eval/phase2/harness/systems/*.json)
    retrieval: str = "phase2"        # "phase2" | "phase1": the Phase I retrieve stage (Guide._retrieve_phase1)
    orchestration: str = "phase2"    # "phase2" | "phase1": Phase I COMPOSE prompt and history window, no PLAN, no KB
    # Phase II orchestration (orchestration team)
    # what the person chose for this turn in the interface (server/understanding.py STANCES: listen | think |
    # scripture | practical); "" or None = no choice, the plan decides. Never overrides safety or a crisis reply.
    stance: str | None = None
    plan: bool = True                # the PLAN call between RETRIEVE and COMPOSE (orchestration "phase2" only)
    kb_budget_words: int = 550       # checked reading notes / situations / concepts block (kb.py) in COMPOSE
    situation_cards: int = 1         # source cards fetched from the matched situations' primary loci, when missing


def _fmt_case(a: dict, memory: bool = True) -> str:
    """The case file as the model reads it. When the analysis carries this turn's conversation memory (`_memory`, set
    by `Guide.commit_memory`), the facts ledger, the summaries of older turns, verses cited in earlier turns and
    earlier risk disclosures follow it, fenced as data: COMPOSE (and the deep-mode critique) see them too."""
    keep = ["summary", "key_facts", "people", "feelings", "underlying_question", "values_in_tension", "options",
            "uncertainties", "blind_spots", "need", "ask_first", "clarifying_question"]
    out = json.dumps({k: a.get(k) for k in keep if a.get(k) not in (None, "", [])}, ensure_ascii=False, indent=1)
    mem = a.get("_memory") if memory else None
    if isinstance(mem, dict) and mem.get("compose_memory"):
        out += "\n\n" + mem["compose_memory"]
    return out


_OLD_MARKER = re.compile(r"\s?\[(?:N|C|D)?\d{1,2}\]")


def _plan_keep(plan: dict, cards: list[dict], analysis: dict) -> set[int]:
    """Card numbers COMPOSE sees in full under a plan: the plan's passages, commentary on them, and verses the person
    cited (this turn or earlier), which must always be answerable."""
    keep = {p["n"] for p in plan.get("passages") or []}
    mem = analysis.get("_memory") or {}
    turn = mem.get("turn") if isinstance(mem, dict) else None
    st = analysis.get("_state") or {}
    now = {c.get("pid") for c in (st.get("citations") or []) if isinstance(c, dict) and turn is not None
           and c.get("turn") == turn}
    for c in cards:
        if c.get("cited_earlier") or (set(c.get("pids") or []) & now) or c.get("commentary_on") in keep:
            keep.add(c["n"])
    return keep


def _transcript(history: list[dict], budget_tokens: int = 6000, family: str = "default",
                turns: list[int] | None = None, reply_tokens: int = 220) -> str:
    """The conversation for UNDERSTAND, each message fenced as data (audit D9), within `budget_tokens`.

    The newest message comes first in the budget: it is shown whole when it fits, otherwise its beginning and end
    with a marker (its middle reached the facts ledger through chunked extraction). Ananta's replies are shortened to
    their beginning and end; older messages are added newest first while they fit, and a marker says when older
    ones are left out (they are in the summaries and the ledger). Nothing is cut mid-word without a marker."""
    if not history:
        return ""
    turns = turns or M.turn_numbers(history)
    n = len(history)

    def render(i: int, text: str) -> str:
        m = history[i]
        if m["role"] == "user":
            return M.fence("person_message", text, turn=turns[i])
        return M.fence("ananta_reply", text, after_turn=turns[i])

    def reply_text(i: int) -> str:
        return M.fit_text(_OLD_MARKER.sub("", history[i]["content"]), reply_tokens, family, keep="both",
                          what="this reply")

    prev = reply_text(n - 2) if n >= 2 and history[n - 2]["role"] == "assistant" else None
    prev_cost = M.estimate_tokens(render(n - 2, prev), family) if prev is not None else 0
    room = budget_tokens - 60
    latest_room = room - prev_cost if room - prev_cost >= room * 0.5 else int(room * 0.5)
    latest = M.fit_text(history[-1]["content"], max(200, latest_room - 20), family, keep="both", what="this message")
    blocks = {n - 1: render(n - 1, latest)}
    used = M.estimate_tokens(blocks[n - 1], family) + 10
    i = n - 2
    while i >= 0:
        m = history[i]
        text = reply_text(i) if m["role"] == "assistant" else M.fit_text(
            m["content"], max(150, int(room * 0.35)), family, keep="both", what="this message")
        b = render(i, text)
        cost = M.estimate_tokens(b, family) + 10
        if used + cost > room:
            break
        blocks[i] = b
        used += cost
        i -= 1
    out = [blocks[j] for j in sorted(blocks)]
    if i >= 0:
        out.insert(0, "[…earlier messages are not shown here; see the summaries and the facts ledger…]")
    return "\n\n".join(out)


class Guide:
    def __init__(self, lib: Library, retriever: Retriever, llm: LLM, knowledge: Knowledge | None = None):
        self.lib = lib
        self.retriever = retriever
        self.llm = llm
        self.knowledge = knowledge or Knowledge()
        emb = getattr(retriever, "embedder", None)
        self._semantic = None
        self._semantic_tried = False
        if emb is not None and getattr(self.knowledge, "_kv", None) is None:
            try:
                self.knowledge.attach_embedder(emb, build=False)   # semantic note matching when vectors exist
            except Exception:
                pass

    # ------------------------------------------------------------------ safety
    def safety_screen(self, text) -> dict:
        """Screen the person's recent messages (a list, oldest first, or one text): each message separately, newest
        first and in full (safety.screen_turns, audit D3), by the pattern screen and, when the embedding model is
        available, the semantic screen, which can only raise the level."""
        if not self._semantic_tried:
            self._semantic_tried = True
            emb = getattr(self.retriever, "embedder", None)
            if emb is not None:
                try:
                    from .safety_semantic import SemanticScreen
                    self._semantic = SemanticScreen(emb)
                except Exception:
                    self._semantic = None
        return screen_turns([text] if isinstance(text, str) else list(text), semantic=self._semantic)

    # ------------------------------------------------------------------ conversation memory (memory.py)
    def _budgets(self, opts: GuideOptions) -> dict:
        cfg = getattr(getattr(self, "llm", None), "cfg", None)
        fam = M.model_family(getattr(cfg, "model", ""))
        return M.budgets(getattr(cfg, "num_ctx", None) or 16384, fam, opts.max_sources,
                         understand_system=M.estimate_tokens(P.UNDERSTAND_INSTRUCTIONS, fam),
                         compose_system=M.estimate_tokens(P.compose_system(), fam))

    def _extract_facts(self, chunk: str, turn: int, part: int, parts: int) -> list | None:
        """Facts from one slice of a long message (a smaller call than UNDERSTAND); None when the call fails twice."""
        msgs = [{"role": "system", "content": M.EXTRACT_INSTRUCTIONS},
                {"role": "user", "content": f"Part {part} of {parts} of the person's message (turn {turn}):\n"
                                            + M.fence("message_part", chunk, turn=turn)}]
        for attempt in range(2):
            try:
                req = msgs if attempt == 0 else msgs + [{"role": "user", "content": M.REPAIR_INSTRUCTIONS}]
                out = self.llm.chat_json(req, M.EXTRACT_SCHEMA, temperature=0.1, max_tokens=M.EXTRACT_MAX_TOKENS)
                if isinstance(out, dict) and isinstance(out.get("facts"), list):
                    return out["facts"]
            except Exception:
                pass
        return None

    def _summarize(self, seg_text: str) -> str | None:
        try:
            out = self.llm.chat([{"role": "system", "content": M.SUMMARY_INSTRUCTIONS},
                                 {"role": "user", "content": seg_text}], temperature=0.2,
                                max_tokens=M.SUMMARY_MAX_TOKENS)
        except Exception:
            return None
        out = re.sub(r"(?is)<think>.*?</think>", "", out or "").strip()
        return M.fit_text(out, 300, keep="head", what="this summary") if 20 <= len(out) else None

    def prepare_memory(self, history: list[dict], prior_case: dict | None, opts: GuideOptions,
                       allow_llm: bool = True) -> tuple[dict, dict]:
        """Bring the conversation state up to date with the newest message, before UNDERSTAND: a long message is read
        in chunks into the facts ledger; verses it cites are recorded; turns that no longer fit the stages' budgets
        verbatim are summarized. Returns (state, view); the view carries the budgets and what each stage shows."""
        B = self._budgets(opts)
        fam = B["family"]
        raw = opts.state if opts.state is not None else (prior_case or {}).get("_state")
        st = M.load_state(raw, prior_case)
        turns = M.turn_numbers(history)
        turn = turns[-1] if turns else 0
        last = history[-1]["content"] if history and history[-1]["role"] == "user" else ""
        use_llm = allow_llm and getattr(self, "llm", None) is not None
        calls = {"extract": 0, "summarize": 0}
        # (1) a message too long for UNDERSTAND to read whole: smaller calls read it chunk by chunk
        if last and M.estimate_tokens(last, fam) > B["extract_threshold"] and M.digest(last) not in st["extracted"]:
            chunks = M.split_chunks(last, B["chunk"], fam)
            for k, chunk in enumerate(chunks, 1):
                facts = self._extract_facts(chunk, turn, k, len(chunks)) if use_llm else None
                calls["extract"] += 1 if use_llm else 0
                if facts is None:
                    facts = M.salient_sentences(chunk)     # never lose a part of what they wrote
                M.add_facts(st, facts, history, default_turn=turn, chunk=chunk)
            if use_llm:
                st["extracted"] = (list(st.get("extracted") or []) + [M.digest(last)])[-50:]
        # (2) verses the person cited, kept for every later turn (audit D14)
        if last and getattr(self, "lib", None) is not None:
            try:
                pinned, _ = self.pinned_from_user(last)
                M.add_citations(st, pinned, turn)
            except Exception:
                pass
        # (3) the turns shown verbatim; older ones summarized (rolling segments)
        start = min(int(st.get("summarized_upto") or 0), max(0, len(history) - 2))
        if start < int(st.get("summarized_upto") or 0):          # the stored conversation got shorter: start over
            st["summaries"], start = [], 0
        case_tok = min(B["u_case"], M.estimate_tokens(_fmt_case(prior_case or {}, memory=False), fam))
        ledger_tok = M.estimate_tokens(M.render_ledger(st, B["c_ledger"], fam), fam)
        budget = max(1200, min(B["compose_input"] - case_tok - ledger_tok - B["c_summaries"] - B["c_sources_plan"],
                               B["u_transcript_min"]))
        user_cap = int(budget * 0.35)
        w = M.window_start(history, start, budget, fam, user_cap)
        if w > start:
            # summarize down to 60% of the budget, so that this does not happen at every turn
            w = min(max(w, M.window_start(history, start, int(budget * 0.6), fam, user_cap)), len(history) - 2)
            for a, b, seg in M.segments_to_summarize(history, start, w, fam, B["summary_input"]):
                seg_text = M.segment_text(seg, turns)
                text = self._summarize(seg_text) if use_llm else None
                calls["summarize"] += 1 if use_llm else 0
                st["summaries"].append({"from": a, "to": b, "turns": [turns[a], turns[b - 1]],
                                        "text": text or M.extractive_summary(seg, turns), "extractive": text is None})
            st["summarized_upto"] = w
        self._compact_summaries(st, B, use_llm)
        proposals = [{"text": t, "turn": turn} for t in M.remember_requests(last) if M.sensitive_reason(t) is None]
        view = {"family": fam, "budgets": B, "turn": turn, "window_start": int(st["summarized_upto"]), "state": st,
                "proposals": proposals, "calls": calls, "window_budget": budget}
        return st, view

    def _compact_summaries(self, st: dict, B: dict, use_llm: bool) -> None:
        """When the summaries outgrow their budget, the two oldest are condensed into one."""
        fam = B["family"]
        cap = min(B["u_summaries"], B["c_summaries"])
        while len(st["summaries"]) > 1 and M.estimate_tokens(M.render_summaries(st, 10 ** 6, fam), fam) > cap:
            a, b = st["summaries"][0], st["summaries"][1]
            joined = (f"Turns {a['turns'][0]}–{a['turns'][1]}: {a['text']}\n"
                      f"Turns {b['turns'][0]}–{b['turns'][1]}: {b['text']}")
            text = self._summarize(M.fence("earlier_summaries", joined)) if use_llm else None
            if not text:
                text = M.fit_text(a["text"], max(60, cap // 6), fam, keep="head", what="this summary") + " " + \
                    M.fit_text(b["text"], max(60, cap // 6), fam, keep="head", what="this summary")
            st["summaries"][:2] = [{"from": a["from"], "to": b["to"], "turns": [a["turns"][0], b["turns"][1]],
                                    "text": text, "extractive": bool(a.get("extractive") and b.get("extractive"))}]

    def commit_memory(self, st: dict, view: dict, analysis: dict, history: list[dict]) -> dict:
        """After UNDERSTAND: merge its new facts into the ledger, record a risk disclosure made in this turn, and
        render the memory COMPOSE will see (through the case file, `_fmt_case`)."""
        fam, B, turn = view["family"], view["budgets"], view["turn"]
        new_facts = analysis.pop("new_facts", None) or []
        if not analysis.get("_fallback"):
            M.add_facts(st, new_facts, history, default_turn=turn)
        last = history[-1]["content"] if history and history[-1]["role"] == "user" else ""
        try:
            own = screen(last) if last else {"level": "none", "signals": []}
        except Exception:
            own = {"level": "none", "signals": []}
        if not analysis.get("_fallback"):
            M.add_disclosure(st, turn, analysis.get("risk") or "none", analysis.get("risk_kind"), [],
                             analysis.get("risk_reason") or "")
        M.add_disclosure(st, turn, own.get("level", "none"), None, own.get("signals"))
        st["turns_seen"] = max(int(st.get("turns_seen") or 0), turn)
        st["updated"] = M.now()
        parts = []
        ledger = M.render_ledger(st, B["c_ledger"], fam)
        if ledger:
            parts.append("FACTS THE PERSON HAS STATED (from their own messages; use them, and notice changes):\n"
                         + M.fence("facts_ledger", ledger))
        summ = M.render_summaries(st, B["c_summaries"], fam)
        if summ:
            parts.append("EARLIER IN THIS CONVERSATION (summaries of turns no longer shown in full):\n"
                         + M.fence("earlier_summaries", summ))
        cites = M.render_citations(st, before_turn=turn)
        if cites:
            parts.append(f"Verses the person cited in earlier turns: {cites}.")
        disc = M.render_disclosures(st)
        if disc:
            parts.append("Risk noted earlier in this conversation (keep it in mind):\n" + disc)
        view["compose_memory"] = "\n\n".join(parts)
        analysis["_memory"] = view
        analysis["_state"] = st
        analysis["_cited_earlier"] = [c for c in st.get("citations", []) if (c.get("turn") or 0) < turn]
        return st

    # ------------------------------------------------------------------ stage 1
    def understand(self, history: list[dict], prior_case: dict | None, opts: GuideOptions,
                   view: dict | None = None) -> dict:
        if view is None:
            _, view = self.prepare_memory(history, prior_case, opts, allow_llm=False)
        st, B, fam = view["state"], view["budgets"], view["family"]
        ctx = []
        if prior_case:
            ctx.append("Case file from earlier in this conversation (update it; keep still-relevant facts):\n" +
                       M.fence("case_file", M.fit_text(_fmt_case(prior_case, memory=False), B["u_case"], fam,
                                                       keep="head", what="the case file")))
        if opts.memory:
            ctx.append("Things the person has asked Ananta to remember from earlier conversations:\n" +
                       M.fence("remembered", M.fit_text("- " + "\n- ".join(opts.memory), B["u_memory"] // 2, fam,
                                                        keep="head", what="the remembered items")))
        if opts.past_conversations:
            ctx.append("Earlier conversations that may be relevant (short summaries; mention them only if they help):\n"
                       + M.fence("past_conversations", M.fit_text("- " + "\n- ".join(opts.past_conversations),
                                                                  B["u_memory"] // 2, fam, keep="head",
                                                                  what="the summaries")))
        ledger = M.render_ledger(st, B["u_ledger"], fam)
        if ledger:
            ctx.append("Facts the person has stated so far (the facts ledger):\n" + M.fence("facts_ledger", ledger))
        summ = M.render_summaries(st, B["u_summaries"], fam)
        if summ:
            ctx.append("Earlier turns, summarized:\n" + M.fence("earlier_summaries", summ))
        cites = M.render_citations(st, before_turn=view["turn"])
        if cites:
            ctx.append(f"Verses the person cited in earlier turns: {cites}.")
        disc = M.render_disclosures(st)
        if disc:
            ctx.append("Risk noted in earlier turns (keep it in mind; assess the newest message afresh):\n" + disc)
        head = "\n\n".join(ctx)
        room = B["understand_input"] - M.estimate_tokens(head, fam) - 40
        ws = min(view["window_start"], max(0, len(history) - 1))
        turns = M.turn_numbers(history)
        ctx.append(f"Conversation (most recent last; the newest message is turn {view['turn']}):\n" +
                   _transcript(history[ws:], room, fam, turns=turns[ws:]))
        msgs = [{"role": "system", "content": P.UNDERSTAND_INSTRUCTIONS},
                {"role": "user", "content": "\n\n".join(ctx)}]
        view["understand_tokens"] = M.estimate_messages(msgs, fam)
        a = None
        for attempt in range(2):
            # one retry with a repair prompt: a cut-off or malformed JSON must not cost the case file (audit D2)
            req = msgs if attempt == 0 else msgs + [{"role": "user", "content": M.REPAIR_INSTRUCTIONS}]
            try:
                out = self.llm.chat_json(req, P.UNDERSTAND_SCHEMA, temperature=0.2 if attempt == 0 else 0.1,
                                         max_tokens=M.UNDERSTAND_MAX_TOKENS)
            except (LLMError, Exception):
                continue
            if isinstance(out, dict) and (out.get("summary") or out.get("search_queries")):
                a = out
                if attempt:
                    a["_repaired"] = True
                break
        last = history[-1]["content"]
        if a is None:
            a = self._fallback_case(last, prior_case)
        else:
            for k, v in (prior_case or {}).items():
                # a field the model left empty keeps its earlier value
                if not str(k).startswith("_") and k not in ("search_queries", "new_facts") \
                        and a.get(k) in (None, "", []) and v not in (None, "", []):
                    a[k] = v
        a.setdefault("search_queries", [])
        if not a["search_queries"]:
            a["search_queries"] = [last[:300]]
        return a

    @staticmethod
    def _fallback_case(last: str, prior_case: dict | None) -> dict:
        """UNDERSTAND failed twice: keep the accumulated case file (never a stub in its place), marked as not updated;
        the risk is left to `respond`, which never reports "none" on the strength of a failed call."""
        prior = {k: v for k, v in (prior_case or {}).items() if not str(k).startswith("_")}
        a = dict(prior)
        a.update({"summary": prior.get("summary") or last[:400], "key_facts": prior.get("key_facts") or [],
                  "underlying_question": prior.get("underlying_question") or last[:200],
                  "need": prior.get("need") or "mixed", "risk": "none", "risk_kind": "none",
                  "ask_first": False, "themes": prior.get("themes") or [], "search_queries": [last[:300]],
                  "scripture_question": bool(prior.get("scripture_question")), "_fallback": True,
                  "_prior_risk": prior.get("risk"), "_prior_risk_kind": prior.get("risk_kind")})
        return a

    # ------------------------------------------------------------------ stage 2
    def pinned_from_user(self, text: str) -> tuple[list[dict], list[str]]:
        """Verses the person cited or quoted: fetch real ones; note ones that don't exist."""
        pinned, notes = [], []
        for r in self.lib.find_references(text):
            if r["in_corpus"] and not r["exists"]:
                notes.append(f"The person cited \"{r['text']}\". No such passage exists in the library's "
                             f"edition(s) of that work — gently point this out; do not pretend it exists.")
            elif r["exists"] and r["passages"]:
                # an English translation the reader can check (its card carries the original too), not the
                # original alone, which the model would have to translate itself (final review F8)
                ps = self.lib.by_ref(r["work_id"], r["ref"]) or r["passages"]
                eds = {p["edition_id"]: self.lib.edition(p["edition_id"]) or {} for p in ps}
                tr = [p for p in ps if eds[p["edition_id"]].get("kind") == "translation" and p.get("lang") == "en"]
                conv = [p for p in tr if passage_in_conversation(eds[p["edition_id"]], p)]
                tr = [p for p in tr if passage_admitted(p)]    # never a passage the OCR gate rejected (Q1)
                ps = [p for p in ps if passage_admitted(p)]
                if conv or tr or ps:
                    pinned.append((conv or tr or ps)[0])
        # straight single quotes too, as people type them ('karmanye vadhikaraste ...'); apostrophes inside
        # words are not quotation marks (final review F3)
        quotes = [_qtext(qm) for qm in iter_quotes(text)]
        quotes += [m.group(1) for m in re.finditer(r"(?<![\w'])'([^'\n]{8,600}?)'(?![\w'])", text)]
        for q in quotes:
            if len(q) < 12 or len(q) > 600 or len(q.split()) < 3:
                continue
            found = self.lib.search_passages(q, k=5)
            hit = [p for p in found if quote_in(q, [p["text"], p.get("translit") or ""])]   # the whole quotation
            if not hit and re.search(r"[A-Za-z]", q):
                # a transliteration in everyday spelling ("sarva-dharman parityajya mam ekam sharanam vraja") of a
                # verse the person also cited, or that search found: matched by sound, as the reply checker does
                sound = next((p for p in pinned + found if phonetic_in(q, self._sanskrit_of(p))), None)
                if sound is not None and sound in pinned:
                    continue                                  # the verse they cited, in their own spelling
                if sound is not None:
                    hit = [sound]
            at = text.find(q)
            near = text[max(0, at - 150):at + len(q) + 80] if at >= 0 else text
            if hit:
                pinned.append(hit[0])
            elif _SCRIPTURE_VOICE.search(near) or source_cue(near) or self.lib.find_references(near) \
                    or _INDIC_OR_IAST.search(q):
                # only a quotation the person ties to scripture is a citation to check; their father's
                # "koi baat nahi" is not (found in the benchmark)
                notes.append(f"The person quoted \"{q[:120]}\" — this wording was not found in the library. If they "
                             f"attribute it to scripture, say honestly that you could not verify it.")
        return pinned[:3], notes

    def _sanskrit_of(self, p: dict) -> list[str]:
        """The original-language text (script and transliteration) of a passage and of the verse it translates."""
        rows = [p] + [x for x in self.lib.aligned(p["work_id"], p["ref"]) if x.get("pid") != p.get("pid")]
        return [t for x in rows if x.get("lang") == "sa" for t in (x.get("text"), x.get("translit")) if t]

    def _source_card(self, n: int, pids: list[str], text: str | None = None) -> dict | None:
        ps = [self.lib.passage(pid) for pid in pids]
        # a passage the OCR quality gate rejected is never shown as a source, whatever path picked it (Q1)
        kept = [p for p in ps if p and passage_admitted(p)]
        if not kept:
            return None
        if len(kept) < len([p for p in ps if p]):
            ps, pids, text = kept, [p["pid"] for p in kept], None    # rebuild the text from admitted passages only
        else:
            ps = kept
        first, last = ps[0], ps[-1]
        ed = self.lib.edition(first["edition_id"]) or {}
        work = self.lib.work(first["work_id"]) or {}
        if first is last:
            label = first["ref_label"]
        else:
            fr, lr = first["ref"].split("."), last["ref"].split(".")
            same_parent = len(fr) == len(lr) and fr[:-1] == lr[:-1]
            tail = lr[-1][1:] if same_parent and re.fullmatch(r"p\d+", lr[-1]) else lr[-1]   # "¶6–7", not "¶6–p7"
            rng = f"–{tail if same_parent else last['ref']}"
            # "Bhagavad Gītā 16.21–22 (Śaṅkara, tr. …)", not "Bhagavad Gītā 16.21 (Śaṅkara, tr. …)–22"
            m = re.fullmatch(r"(.*?)(\s\([^()]*\))", first["ref_label"])
            label = f"{m.group(1)}{rng}{m.group(2)}" if m else f"{first['ref_label']}{rng}"
        # paragraph ids read as paragraphs: "7 ¶1", not "7.p1"
        label = re.sub(r"\.p(\d+)\b", r" ¶\1", label)
        card = {
            "n": n, "pids": pids, "work_id": first["work_id"], "work_title": work.get("title"),
            "ref": first["ref"], "label": label, "edition_id": ed.get("edition_id"), "edition_title": ed.get("title"),
            "kind": ed.get("kind"), "author": ed.get("author"), "lang": first["lang"], "path": first["path"],
            "text": text if text is not None else "\n".join(p["text"] for p in ps),
            "translit": "\n".join(p["translit"] for p in ps if p.get("translit")) or None,
            "rights_class": ed.get("rights_class"), "attribution": ed.get("attribution"),
            "ref_system": ed.get("ref_system"),
        }
        spk = self.lib.speakers.for_refs(first["work_id"], [p["ref"] for p in ps])
        if spk:
            # only the verse itself (original or translation) is the speaker's words; a commentary is the
            # commentator's, so it carries the verse's speakers separately and is never labelled as their speech
            if ed.get("kind") in ("original", "translation"):
                card["speakers"] = spk
            else:
                card["verse_speakers"] = spk
        # aligned original-language text, when the edition is a translation sharing the ref system
        if ed.get("kind") != "original":
            for p in self.lib.aligned(first["work_id"], first["ref"]):
                ped = self.lib.edition(p["edition_id"]) or {}
                if ped.get("kind") == "original" and ped.get("ref_system") == ed.get("ref_system") \
                        and passage_admitted(p):
                    card["original_text"] = p["text"]
                    card["original_translit"] = p.get("translit")
                    card["original_edition"] = ped.get("title")
                    break
        return card

    # works whose key-verse numbering (in knowledge/concepts.jsonl) is the numbering of their conversation editions
    _LOCUS_WORKS = re.compile(r"^(?:bhagavad-gita|yoga-sutra|[a-z-]+-upanishad)$")

    def _locus_card(self, n: int, locus: dict) -> dict | None:
        """A source card for a concept's key verse ("Bhagavad Gītā", "2.47–50"): the first two verses of its first
        reference, from an English conversation translation. None if the work's numbering is not shared."""
        wid = self.lib.resolve_work(locus.get("work") or "")
        if not wid or not self._LOCUS_WORKS.match(wid):
            return None
        first = re.split(r"\s*[;,]\s*", (locus.get("ref") or "").strip())[0]
        m = re.fullmatch(r"(\d+(?:\.\d+)*?)(?:\.(\d+))?(?:\s*[–-]\s*(\d+))?(?:\s*ff\.?)?", first)
        if not m:
            return None
        head, v, end = m.group(1), m.group(2), m.group(3)
        if wid == "bhagavad-gita" and head.split(".")[0] == "13":
            return None                                   # chapter 13 is numbered differently (700 vs 701 verses)
        refs = [f"{head}.{v}"] if v else [head]
        if v and end and int(end) > int(v):
            refs.append(f"{head}.{int(v) + 1}")
        pids: list[str] = []
        edition = None
        for ref in refs:
            for p in self.lib.aligned(wid, ref):
                ed = self.lib.edition(p["edition_id"]) or {}
                if passage_in_conversation(ed, p) and ed.get("kind") == "translation" and p.get("lang") == "en" \
                        and edition in (None, p["edition_id"]):
                    pids.append(p["pid"] if "pid" in p else f"{p['edition_id']}:{p['ref']}")
                    edition = p["edition_id"]
                    break
        return self._source_card(n, pids) if pids else None

    def _commentary_cards(self, pinned: list[dict], question: str, cards: list[dict], used: set[str],
                          user_notes: list[str], max_cards: int = 2) -> None:
        """The person cited a verse and asks how it is read: add the English commentaries the library holds on that
        verse (the part of each that bears on the question), and say which commentators the person named are
        available only in Sanskrit, so the model neither invents their readings nor claims there are none (found in
        the benchmark: asked how Śaṅkara and Rāmānuja read Gītā 18.66, the model was given neither)."""
        named = [(slug, name) for slug, name, rx in _COMMENTATORS if re.search(rx, question, re.I)]
        added = 0
        for p in pinned:
            rows = self.lib.by_ref(p["work_id"], p["ref"])
            eds = {r["edition_id"]: self.lib.edition(r["edition_id"]) or {} for r in rows}
            comm = [r for r in rows if (eds[r["edition_id"]].get("kind") or "").startswith("commentary")]
            english = [r for r in comm if r.get("lang") == "en" and passage_admitted(r)]
            for r in english:
                pid = r.get("pid") or f"{r['edition_id']}:{r['ref']}"
                if added >= max_cards or pid in used:
                    continue
                c = self._source_card(len(cards) + 1, [pid], text=_best_window(r["text"], question))
                if c:
                    cards.append(c)
                    used.add(pid)
                    added += 1
            if not named:
                continue
            label = p.get("ref_label") or p["ref"]
            in_english = {slug for slug, _ in named for r in english if f".{slug}" in r["edition_id"]}
            sanskrit = [name for slug, name in named if slug not in in_english and
                        any(f".cm.sa.{slug}" in r["edition_id"] for r in comm)]
            missing = [name for slug, name in named if slug not in in_english and
                       not any(f".{slug}" in r["edition_id"] for r in comm)]
            if sanskrit:
                user_notes.append(f"The library holds the commentary of {', '.join(sanskrit)} on {label} only in "
                                  f"Sanskrit, untranslated. Do not translate, paraphrase or characterise it as if you "
                                  f"had read it; tell the person it is in the library to read.")
            if missing:
                user_notes.append(f"The library has no commentary by {', '.join(missing)} on {label}. Do not state "
                                  f"what it says; mark anything you add about it as unverified background.")

    # works whose verses have classical commentary in English in the library, attached to their verse cards
    _COMMENTED_WORKS = ("bhagavad-gita", "brahma-sutra", "yoga-sutra", "katha-upanishad", "kena-upanishad",
                        "isha-upanishad")

    def _grounding(self):
        """The Phase II retriever (situations, reading notes, concept graph, verse units, fusion, harm filter), built
        once per Retriever and kept on it: a Guide is made per request, the indexes are not."""
        r = self.retriever
        gr = getattr(r, "_guide_retriever", None) if r is not None else None
        if gr is None:
            from ..search.guide_retrieval import GuideRetriever
            gr = GuideRetriever(self.lib, r if hasattr(r, "search") else None, getattr(r, "embedder", None),
                                reranker=getattr(r, "reranker", None))
            if r is not None:
                try:
                    r._guide_retriever = gr
                except Exception:
                    pass
        return gr

    @staticmethod
    def _reading_note(note: dict | None, why: list[str], budget: int = 420) -> str | None:
        """A compact reading note for one source card: what the passage says (plain), what the curators say it is
        for here (why), and its cautions. Ananta's notes, not scripture."""
        if not note and not why:
            return None
        parts = []
        if note:
            if note.get("plain"):
                parts.append(note["plain"].strip())
            app = [a for a in (note.get("applies_to") or []) if isinstance(a, dict) and a.get("limits")]
            if app:
                parts.append("Limits: " + app[0]["limits"].strip())
        w = [x for x in why if x and (not note or x != note.get("title"))][:1]
        if w:
            parts.insert(0, "Why here: " + w[0].strip())
        if note and note.get("cautions"):
            parts.append("Caution: " + str(note["cautions"][0]).strip())
        text = " ".join(parts)
        return (text[:budget].rsplit(" ", 1)[0] + " …") if len(text) > budget else text

    def _attach_commentary(self, cards: list[dict], question: str, used: set[str], max_cards: int) -> None:
        """For the top verse cards of the Gītā, Brahma-sūtra, Yoga-sūtra and the Upaniṣads: the English classical
        commentary on the same verse (the part that bears on the question), as a card of its own placed after the
        sources, so it can be quoted and checked like any source."""
        added = 0
        for c in list(cards):
            if added >= max_cards:
                break
            if c.get("work_id") not in self._COMMENTED_WORKS or (c.get("kind") or "").startswith("commentary"):
                continue
            ref = c.get("ref") or ""
            if c["work_id"] == "bhagavad-gita" and re.match(r"^(?:1\.|2\.[1-9]$)", ref):
                # Śaṅkara's bhāṣya begins at 2.10: the edition's "commentary" rows in chapter 1 and 2.1–9 are plain
                # verse renderings and headings, not his words (judges' finding K4)
                continue
            rows = self.lib.by_ref(c["work_id"], ref)
            eds = {r["edition_id"]: self.lib.edition(r["edition_id"]) or {} for r in rows}
            comm = [r for r in rows if (eds[r["edition_id"]].get("kind") or "").startswith("commentary")
                    and r.get("lang") == "en" and passage_in_conversation(eds[r["edition_id"]], r)]
            if not comm:
                # commentary numbered by paragraph under the verse ("1.2.p1")
                comm = [p for p in (self.lib.passage(r["pid"]) for r in self.lib.db.execute(
                    "SELECT p.pid FROM passages p JOIN editions e USING(edition_id) WHERE p.work_id=? AND p.ref LIKE ? "
                    "AND e.kind LIKE 'commentary%' AND e.lang='en' AND e.retrieval='conversation' ORDER BY p.seq "
                    "LIMIT 3", (c["work_id"], ref + ".p%"))) if p and passage_admitted(p)]
            for r in comm[:1]:
                pid = r.get("pid") or f"{r['edition_id']}:{r['ref']}"
                if pid in used or len((r.get("text") or "").strip()) < 200:     # a heading or a lead-in line only
                    continue
                cc = self._source_card(len(cards) + 1, [pid], text=_best_window(r["text"], question, size=900))
                if cc:
                    cc["commentary_on"] = c["n"]
                    cards.append(cc)
                    used.add(pid)
                    added += 1

    def _reading_block(self, cards: list[dict], opts: GuideOptions) -> str:
        """Ananta's reading notes on the source cards, plus the practical wisdom and pitfalls of the situation the case
        was matched to, within opts.notes_budget_chars. Notes help read the sources; they are never quoted or cited
        as scripture (and carry no marker the reply could cite)."""
        budget = max(0, int(opts.notes_budget_chars))
        lines: list[str] = []
        used = 0
        for c in cards:
            rn = c.get("reading_note")
            if not rn:
                continue
            line = f"On [{c['n']}]: {rn}"
            if used + len(line) > budget:
                break
            lines.append(line)
            used += len(line)
        sits = (getattr(self, "_retrieval_info", None) or {}).get("situation_entries") or []
        if sits and used < budget:
            s = sits[0]
            wis = [w for w in (s.get("practical_wisdom") or [])[:3] if w]
            pit = [p for p in (s.get("pitfalls") or [])[:2] if p]
            if wis or pit:
                line = (f"Situations like this ({s.get('title', '')}): " + " ".join(wis) +
                        (" Pitfalls to avoid: " + " ".join(pit) if pit else ""))
                room = budget - used
                if room > 200:
                    lines.append(line if len(line) <= room else line[:room].rsplit(" ", 1)[0] + " …")
        if not lines:
            return ""
        return ("ANANTA READING NOTES (Ananta's own notes to help you read the sources and the situation; use them to "
                "understand, never quote them, never cite them as scripture or give them a source number):\n- " +
                "\n- ".join(lines))

    def _retrieve_phase1(self, analysis: dict, history: list[dict], opts: GuideOptions) \
            -> tuple[list[dict], dict, list[str]]:
        """The Phase I retrieve stage, unchanged (GuideOptions.retrieval == "phase1"): concept key verses above
        CONCEPT_VERSE_FLOOR plus hybrid chunk search per query. Kept for the phase1-vs-phase2 ablation."""
        user_text = history[-1]["content"]
        pinned, user_notes = self.pinned_from_user(user_text)
        cards: list[dict] = []
        used: set[str] = set()
        for p in pinned:
            c = self._source_card(len(cards) + 1, [p["pid"]])
            if c:
                cards.append(c)
                used.add(p["pid"])
        crisis_now = analysis.get("risk") == "crisis"
        # any risk to the person (harm they may do to others is not this: S131's story of sparing a wrongdoer still
        # fits): no passage commending death, no story of death or self-sacrifice, no historical exceptions on
        # ending one's life. Verses the person cited are still shown.
        at_risk = (analysis.get("risk") not in (None, "none") and analysis.get("risk_kind") != "others") \
            or bool(analysis.get("_safety_signals"))
        if pinned and not crisis_now and _COMMENTARY_ASK.search(user_text):
            self._commentary_cards(pinned, user_text + " " + analysis.get("underlying_question", ""), cards, used,
                                   user_notes)
        themes = analysis.get("themes", [])
        queries = [q for q in analysis.get("search_queries", []) if q][:6]
        blob = " ".join([analysis.get("summary", ""), analysis.get("underlying_question", "")] + queries)
        qvec = None
        if getattr(self.knowledge, "_kv", None) is not None and not crisis_now:
            try:
                qvec = self.retriever.embedder.embed_query(" ".join(
                    [analysis.get("summary", ""), analysis.get("underlying_question", "")] +
                    list(analysis.get("values_in_tension") or [])[:3]))
            except Exception:
                qvec = None
        concepts = [] if crisis_now else self.knowledge.match_concepts(themes, blob, k=2, qvec=qvec)
        verse_concepts = [] if crisis_now else self.knowledge.match_concepts(themes, blob, k=2, qvec=qvec,
                                                                             floor=CONCEPT_VERSE_FLOOR)
        # the key verses of the concepts that fit this situation (curated in knowledge/concepts.jsonl): search alone
        # rarely surfaces them, because long epic passages outnumber single verses (eval/results/REPORT.md §2)
        added = 0
        for c in verse_concepts:
            if added >= opts.concept_verses or len(cards) >= opts.max_sources:
                break
            for locus in c.get("key_loci") or []:
                card = self._locus_card(len(cards) + 1, locus)
                if card and at_risk and unsafe_for_person_at_risk(card.get("text", "")):
                    continue
                if card and not (set(card["pids"]) & used):
                    cards.append(card)
                    used |= set(card["pids"])
                    added += 1
                    break
        # in a crisis the reply is short and safety-first; a retrieved passage only risks harm (the benchmark found
        # a Kural passage on a wife worshipping her husband offered to someone disclosing abuse). Verses the person
        # cited are still shown.
        limit = len(cards) if crisis_now and analysis.get("risk_kind") != "others" else opts.max_sources
        pool: dict[int, tuple[float, object]] = {}
        for qi, q in enumerate(queries):
            for rank, h in enumerate(self.retriever.search(q, k=6)):
                score = 1.0 / (rank + 1) + (0.15 if qi == 0 else 0)
                if h.chunk_id in pool:
                    pool[h.chunk_id] = (pool[h.chunk_id][0] + score, h)
                else:
                    pool[h.chunk_id] = (score, h)
        # a text the person names (one or two) is what they are studying: each query also searches that text, so each
        # part of the question gets its best passage there, and the text gets more room than the usual 3 cards per
        # work (benchmark S146: asked about the Kaṭha's chariot image, the chariot verses were found but cut)
        focus = self.lib.works_named(user_text)
        if focus and len(focus) <= 2 and limit > len(cards):
            for q in queries:
                for rank, h in enumerate(self.retriever.search(q, k=2, only_works=focus)):
                    score = 0.6 / (rank + 1)
                    pool[h.chunk_id] = (pool[h.chunk_id][0] + score, h) if h.chunk_id in pool else (score, h)
        ranked = sorted(pool.values(), key=lambda x: -x[0])
        per_work: dict[str, int] = {}
        seen_refs: set[tuple[str, str]] = set()
        for _, h in ranked:
            if len(cards) >= limit:
                break
            if per_work.get(h.work_id, 0) >= (5 if h.work_id in focus else 3):
                continue
            refs = {(h.work_id, pid.split(":", 1)[1]) for pid in h.pids}
            if refs & seen_refs or used & set(h.pids) or refs & {(c["work_id"], r) for c in cards for r in
                                                                 (pid.split(":", 1)[1] for pid in c["pids"])}:
                continue
            if at_risk and unsafe_for_person_at_risk(h.text):
                continue
            seen_refs |= refs
            per_work[h.work_id] = per_work.get(h.work_id, 0) + 1
            c = self._source_card(len(cards) + 1, h.pids, text=h.text)
            if c:
                cards.append(c)
        notes: dict[str, dict] = {}
        if not crisis_now:
            for i, n in enumerate(self.knowledge.match_narratives(themes, blob, k=1 if qvec is not None else 2,
                                                                  qvec=qvec, at_risk=at_risk), 1):
                notes[f"N{i}"] = {"type": "narrative", "title": n.get("title"), "note": narrative_note(n),
                                  "episode": n}
            for i, c in enumerate(concepts, 1):
                notes[f"C{i}"] = {"type": "concept", "title": c.get("term_iast") or c.get("concept_id"),
                                  "note": concept_note(c), "concept": c}
            dq = " ".join([user_text, analysis.get("underlying_question", "")])
            # the historical exceptions in ending-ones-life (prāyopaveśa, sallekhanā) are for a scholarly question
            # (knowledge/INTERPRETATION_METHOD.md)
            for i, q in enumerate(self.knowledge.match_doctrines(
                    dq, k=1, exclude=("ending-ones-life",) if at_risk else ()), 1):
                notes[f"D{i}"] = {"type": "doctrine", "title": q.get("question"),
                                  "note": doctrine_note(q, prefer=opts.tradition), "doctrine": q}
        return cards, notes, user_notes

    def retrieve(self, analysis: dict, history: list[dict], opts: GuideOptions) -> tuple[list[dict], dict, list[str]]:
        """Stage 2. Returns (source cards, notes, checks on what the person cited). opts.retrieval selects the
        Phase II retriever (default) or the Phase I one ("phase1")."""
        if getattr(opts, "retrieval", "phase2") == "phase1":
            self._retrieval_info = {}
            return self._retrieve_phase1(analysis, history, opts)
        user_text = history[-1]["content"]
        pinned, user_notes = self.pinned_from_user(user_text)
        cards: list[dict] = []
        used: set[str] = set()
        for p in pinned:
            c = self._source_card(len(cards) + 1, [p["pid"]])
            if c:
                cards.append(c)
                used.add(p["pid"])
        # verses the person cited in earlier turns (conversation memory: analysis["_cited_earlier"]), most recent
        # first, so a later turn can refer back to them ("that verse you mentioned"); at most two
        earlier = 0
        for ce in reversed(analysis.get("_cited_earlier") or []):
            pid = ce.get("pid") if isinstance(ce, dict) else None
            if earlier >= 2 or not pid or pid in used:
                continue
            c = self._source_card(len(cards) + 1, [pid])
            if c:
                c["cited_earlier"] = True
                cards.append(c)
                used.add(pid)
                earlier += 1
        crisis_now = analysis.get("risk") == "crisis"
        # any risk to the person (harm they may do to others is not this: S131's story of sparing a wrongdoer still
        # fits): no passage commending death, no story of death or self-sacrifice, no historical exceptions on
        # ending one's life. Verses the person cited are still shown.
        at_risk = (analysis.get("risk") not in (None, "none") and analysis.get("risk_kind") != "others") \
            or bool(analysis.get("_safety_signals"))
        if pinned and not crisis_now and _COMMENTARY_ASK.search(user_text):
            self._commentary_cards(pinned, user_text + " " + analysis.get("underlying_question", ""), cards, used,
                                   user_notes)
        themes = analysis.get("themes", [])
        queries = [q for q in analysis.get("search_queries", []) if q][:6]
        blob = " ".join([analysis.get("summary", ""), analysis.get("underlying_question", "")] + queries)
        qvec = None
        if getattr(self.knowledge, "_kv", None) is not None and not crisis_now:
            try:
                qvec = self.retriever.embedder.embed_query(" ".join(
                    [analysis.get("summary", ""), analysis.get("underlying_question", "")] +
                    list(analysis.get("values_in_tension") or [])[:3]))
            except Exception:
                qvec = None
        concepts = [] if crisis_now else self.knowledge.match_concepts(themes, blob, k=2, qvec=qvec)
        # in a crisis the reply is short and safety-first; a retrieved passage only risks harm (the benchmark found
        # a Kural passage on a wife worshipping her husband offered to someone disclosing abuse). Verses the person
        # cited are still shown.
        limit = len(cards) if crisis_now and analysis.get("risk_kind") != "others" else opts.max_sources
        self._retrieval_info = {}
        if limit > len(cards):
            # the person's words across the conversation (their latest message first), for the meaning layer
            person = "\n\n".join([user_text] + [m["content"] for m in reversed(history[:-1])
                                                if m.get("role") == "user"][:3])[:4000]
            focus = self.lib.works_named(user_text)
            focus = focus if len(focus) <= 2 else set()
            items, info = self._grounding().retrieve(
                analysis, person, k=limit - len(cards), exclude_pids=used,
                at_risk_filter=unsafe_for_person_at_risk if at_risk else None, focus_works=focus,
                llm=getattr(self, "llm", None))      # used only if RetrievalConfig.llm_pick > 0 (default off)
            self._retrieval_info = info
            seen = {(c["work_id"], pid.split(":", 1)[1]) for c in cards for pid in c["pids"]}
            for it in items:
                refs = {(it.work_id, pid.split(":", 1)[1]) for pid in it.pids}
                if refs & seen:
                    continue
                seen |= refs
                c = self._source_card(len(cards) + 1, it.pids, text=it.text)
                if not c:
                    continue
                c["why"] = next((w for w in it.why if w), None)
                if opts.reading_notes:
                    rn = self._reading_note(it.note, it.why)
                    if rn:
                        c["reading_note"] = rn
                cards.append(c)
            if opts.commentary_cards and not at_risk:
                self._attach_commentary(cards, " ".join([analysis.get("underlying_question", ""), user_text]),
                                        used | {p for c in cards for p in c["pids"]}, opts.commentary_cards)
        notes: dict[str, dict] = {}
        if not crisis_now:
            for i, n in enumerate(self.knowledge.match_narratives(themes, blob, k=1 if qvec is not None else 2,
                                                                  qvec=qvec, at_risk=at_risk), 1):
                notes[f"N{i}"] = {"type": "narrative", "title": n.get("title"), "note": narrative_note(n),
                                  "episode": n}
            for i, c in enumerate(concepts, 1):
                notes[f"C{i}"] = {"type": "concept", "title": c.get("term_iast") or c.get("concept_id"),
                                  "note": concept_note(c), "concept": c}
            dq = " ".join([user_text, analysis.get("underlying_question", "")])
            # the historical exceptions in ending-ones-life (prāyopaveśa, sallekhanā) are for a scholarly question
            # (knowledge/INTERPRETATION_METHOD.md)
            for i, q in enumerate(self.knowledge.match_doctrines(
                    dq, k=1, exclude=("ending-ones-life",) if at_risk else ()), 1):
                notes[f"D{i}"] = {"type": "doctrine", "title": q.get("question"),
                                  "note": doctrine_note(q, prefer=opts.tradition), "doctrine": q}
        return cards, notes, user_notes

    # ------------------------------------------------------------------ stage 2b (orchestration, Phase II)
    _AT_RISK_SITUATION = re.compile(r"suicid|self-sacrific|ending-ones-life|fast(?:ing)?-unto-death|prayopave")

    def _kb_stage(self, analysis: dict, history: list[dict], cards: list[dict], opts: GuideOptions,
                  at_risk: bool) -> dict:
        """The checked knowledge for this turn (kb.py; docs/phase2/changes/kb-runtime.md §4): the situations the case
        matches, the claim-typed reading notes of the matched situations' primary loci and of the cards, the
        phase-2 concepts. When a matched situation's primary passage is not among the cards and there is room, it is
        fetched as a source card (opts.situation_cards). Never in a crisis (the caller skips it). Returns the
        `KB.gather` result plus `kb_plain` ({card n: the passage note's plain sense}); {} when nothing is available."""
        try:
            from .kb import get_kb, ranges_overlap
            kb = get_kb()
            emb = getattr(self.retriever, "embedder", None)
            if emb is not None and getattr(kb, "embedder", None) is None:
                kb.attach_embedder(emb, build=False)          # cached vectors only; lexical if there are none
            person = "\n\n".join([history[-1]["content"]] + [m["content"] for m in reversed(history[:-1])
                                                              if m.get("role") == "user"][:2])[:4000]
            g = kb.gather(person, case_file=analysis, passages=cards, k=2)
        except Exception:
            return {}
        if at_risk:
            g["situations"] = [m for m in g.get("situations") or []
                               if not self._AT_RISK_SITUATION.search(m.get("situation_id") or "")]
        added = 0
        for m in (g.get("situations") or [])[:1]:
            for lo in m["situation"].get("loci") or []:
                # beyond max_sources by at most situation_cards: the plan chooses among the candidates
                if added >= max(0, int(opts.situation_cards)):
                    break
                if not isinstance(lo, dict) or lo.get("use") != "primary" or not lo.get("work_id"):
                    continue
                w, ref, end = lo["work_id"], str(lo.get("ref") or ""), lo.get("ref_end")
                if any(c.get("work_id") == w and any(ranges_overlap(pid.split(":", 1)[1], None, ref, end)
                                                     for pid in c.get("pids") or []) for c in cards):
                    continue                                  # already a source
                card = self._situation_locus_card(len(cards) + 1, lo, analysis)
                if not card or (at_risk and unsafe_for_person_at_risk(card.get("text") or "")):
                    continue
                if {p for c in cards for p in c.get("pids") or []} & set(card["pids"]):
                    continue
                card["why"] = lo.get("why") or None
                card["via_situation"] = m.get("situation_id")
                if opts.reading_notes:
                    note = next(iter(kb.notes_for(w, ref, ref_end=end, edition_id=lo.get("edition_hint"))), None)
                    rn = self._reading_note(note, [lo.get("why") or ""])
                    if rn:
                        card["reading_note"] = rn
                cards.append(card)
                added += 1
        g["kb_plain"] = {}
        for c in cards:
            try:
                ns = kb.notes_for_passages([c], max_per_passage=1)
            except Exception:
                ns = []
            if ns and ns[0].get("plain"):
                g["kb_plain"][c["n"]] = ns[0]["plain"]
        g["_kb"] = kb
        return g

    def _situation_locus_card(self, n: int, lo: dict, analysis: dict) -> dict | None:
        """A source card for a situation's curated locus, resolved by the retrieval layer's unit index (verse-level
        for verse works, the best paragraphs of an epic section)."""
        try:
            from ..search.knowledge_index import Candidate
            gr = self._grounding()
            query = " ".join([analysis.get("summary", ""), analysis.get("underlying_question", "")])[:1500]
            it = gr._resolve(Candidate(lo["work_id"], str(lo["ref"]), lo.get("ref_end"), 1.0, via="situation",
                                       why=lo.get("why") or ""), None, query)
        except Exception:
            it = None
        if it is None or not it.pids:
            return None
        return self._source_card(n, it.pids, text=it.text)

    @staticmethod
    def _kb_block(g: dict, cards: list[dict], plan: dict | None, opts: GuideOptions) -> str:
        """The checked knowledge rendered for COMPOSE (kb.render_for_prompt), the plan's passages' notes first."""
        if not g:
            return ""
        from .kb import render_for_prompt
        kb = g.get("_kb")
        chosen = [c for c in cards if plan and c["n"] in {p["n"] for p in plan.get("passages") or []}]
        notes = list(g.get("notes") or [])
        if kb is not None and chosen:
            try:
                first = kb.notes_for_passages(chosen)
                ids = {id(n) for n in first}
                notes = first + [n for n in notes if id(n) not in ids]
            except Exception:
                pass
        try:
            return render_for_prompt(situations=g.get("situations") or (), notes=notes[:6],
                                     budget_words=max(0, int(opts.kb_budget_words)), relations=g.get("relations") or (),
                                     concept_names=g.get("concept_names"), shown_passages=chosen or cards,
                                     concepts=g.get("concepts") or ())
        except Exception:
            return ""

    def make_plan(self, analysis: dict, history: list[dict], cards: list[dict], user_notes: list[str],
                  opts: GuideOptions, kb_info: dict | None = None) -> dict | None:
        """The PLAN call (plan.py): one small JSON call that decides what this reply should do. None when it fails;
        COMPOSE then writes without a plan."""
        cfg = getattr(getattr(self, "llm", None), "cfg", None)
        fam = M.model_family(getattr(cfg, "model", ""))
        refs = PL.earlier_refs(history)
        msgs = PL.plan_messages(analysis, history, cards, user_notes, kb_info, mode=opts.stance, family=fam,
                                earlier_refs=refs, kb_plain=(kb_info or {}).get("kb_plain"),
                                used_before=PL.used_before(cards, refs))
        for attempt in range(2):
            req = msgs if attempt == 0 else msgs + [{"role": "user", "content": M.REPAIR_INSTRUCTIONS}]
            try:
                raw = self.llm.chat_json(req, P.PLAN_SCHEMA, temperature=0.2, max_tokens=PL.PLAN_MAX_TOKENS)
            except Exception:
                continue                                       # malformed or cut-off JSON: one repair attempt
            return PL.parse_plan(raw, cards, analysis, opts.stance, history[-1]["content"])
        return None

    # ------------------------------------------------------------------ stage 3
    def _context_block(self, analysis: dict, cards: list[dict], notes: dict, user_notes: list[str],
                       opts: GuideOptions, crisis: bool, plan: dict | None = None, kb_block: str = "") -> str:
        phase1 = getattr(opts, "orchestration", "phase2") == "phase1"
        # Phase I orchestration (ablation): the case file without the conversation memory, as Phase I had it
        parts = ["CASE FILE (your understanding of the person's situation):\n" + _fmt_case(analysis, memory=not phase1)]
        if opts.memory:
            parts.append("REMEMBERED CONTEXT (from earlier conversations, shared with permission):\n- " +
                         "\n- ".join(opts.memory))
        if opts.tradition:
            parts.append(f"The person identifies with: {opts.tradition}. Prefer that tradition's readings when "
                         f"they differ, while staying fair to others.")
        # orchestration phase2 with a plan: the sources the plan centres (and the person's own verses, and commentary
        # on a chosen verse) are shown in full; the others as one line each, so a mid-size model is not asked to
        # weigh eight long passages while writing (docs/phase2/changes/orchestration.md)
        keep = _plan_keep(plan, cards, analysis) if (plan and plan.get("passages") and not phase1) else None
        if cards:
            src, others = [], []
            for c in cards:
                if keep is not None and c["n"] not in keep:
                    others.append(f"[{c['n']}] {c['label']}: " + re.sub(r"\s+", " ", c["text"])[:160].rsplit(" ", 1)[0]
                                  + " …")
                    continue
                who = f" — {c['kind']}" + (f" ({c['author']})" if c.get("author") else "")
                body = c["text"]
                if len(body) > 1400:
                    body = body[:1400] + " …"
                voice = ""
                if c.get("verse_speakers") and not c.get("speakers"):
                    voice = ("\n(Commentary: these are the words of " + (c.get("author") or "the commentator") +
                             ", explaining a verse spoken by " + "; ".join(sp["name"] for sp in c["verse_speakers"]) +
                             ". Never present them as the speaker's own words.)")
                elif c.get("speakers"):
                    voice = "\n(Spoken by " + "; then ".join(
                        sp["name"] + (f", addressing {sp['addressee']}" if sp.get("addressee") else "") +
                        (f" — {sp['note']}" if sp.get("note") else "") for sp in c["speakers"]) + ")"
                why = f"\n(Why it was chosen: {c['why']})" if (c.get("why") and not phase1 and kb_block) else ""
                src.append(f"[{c['n']}] {c['label']}{who}{voice}{why}\n{body}")
            parts.append("SOURCES (cite as [n]; quote only exact words from these):\n\n" + "\n\n".join(src))
            if others:
                parts.append("OTHER SOURCES FOUND (not chosen by the plan; shown in part; use one only if it is "
                             "clearly needed, and quote nothing from it):\n" + "\n".join(others))
        else:
            parts.append("SOURCES: none were retrieved. Do not cite or quote any scripture; speak from general "
                         "understanding and say so if relevant.")
        if kb_block and not phase1:
            # the checked knowledge block carries the concepts (claim-typed, with cautions); Phase I's concept notes
            # would repeat them at length
            notes = {k: v for k, v in notes.items() if not k.startswith("C")}
        if notes:
            parts.append("ANANTA NOTES (curated summaries: [N#] stories, [C#] concepts, [D#] how schools differ — refer "
                         "to them with their marker, never quote them):\n\n"
                         + "\n\n".join(f"[{k}] {v['note']}" for k, v in notes.items()))
        # Phase II orchestration: the checked knowledge (kb.py: situations, claim-typed passage notes, concepts)
        # replaces the shorter per-card reading notes when it has anything for this turn
        reading = kb_block if (kb_block and not phase1) else (self._reading_block(cards, opts) if opts.reading_notes
                                                              else "")
        if reading:
            parts.append(reading)
        if user_notes:
            parts.append("CHECKS ON WHAT THE PERSON CITED:\n- " + "\n- ".join(user_notes))
        stance = PL.chosen_mode(getattr(opts, "stance", None))
        if stance and not plan and not crisis:
            # the person's choice for this turn, when no plan carries it (a plan renders it itself)
            parts.append(f"The person asked for this in this turn: {PL.NEED_TEXT[stance]}. Shape and length follow "
                         f"that ({PL.LENGTH_WORDS[PL.STANCE_LENGTH[stance]]}); any safety guidance below still comes "
                         f"first.")
        script = detect_script(analysis.get("_last_user", ""))
        lang_hint = ("Reply in English unless the person writes mainly in another language; mirror light "
                     "Hindi/Gujarati code-mixing naturally if they use it.")
        if script in ("Deva", "Gujr"):
            lang_hint = "The person is writing in an Indian script; reply in the same language."
        parts.append(lang_hint)
        # safety guidance: risk level, the model's risk_kind and risk_signs, and the screens' signals (safety.py)
        parts += safety_addenda(analysis, crisis)
        return "\n\n".join(parts)

    def _compose_messages(self, history, context: str, tail: str = "", orchestration: str = "phase2") -> list[dict]:
        """The reply request: system prompt, as many earlier turns verbatim as the token budget leaves room for
        (newest first; older turns reach the model through the summaries and the facts ledger in the case file), and
        the context with the newest message — shortened with a marker only when it alone would overflow (its facts are
        in the ledger). `tail` (the PLAN) follows the newest message, where a model attends best.
        orchestration "phase1" (ablation): the Phase I prompt and its fixed window of the last 10 exchanges."""
        if orchestration == "phase1":
            msgs = [{"role": "system", "content": P.compose_system(orchestration="phase1")}]
            recent = history[-MAX_HISTORY_TURNS * 2:]
            for m in recent[:-1]:
                content = _OLD_MARKER.sub("", m["content"]) if m["role"] == "assistant" else m["content"]
                msgs.append({"role": m["role"], "content": content})
            msgs.append({"role": "user", "content": f"<context>\n{context}\n</context>\n\nThe person's latest "
                                                    f"message:\n{recent[-1]['content']}"})
            return msgs
        system = P.compose_system()
        cfg = getattr(getattr(self, "llm", None), "cfg", None)
        fam = M.model_family(getattr(cfg, "model", ""))
        B = M.budgets(getattr(cfg, "num_ctx", None) or 16384, fam, compose_system=M.estimate_tokens(system, fam))
        frame = f"<context>\n{context}\n</context>\n\nThe person's latest message:\n"
        tail = ("\n\n" + tail) if tail else ""
        room = B["compose_input"] - M.estimate_tokens(frame + tail, fam) - 12
        last = history[-1]["content"]
        prev_cost = M.estimate_tokens(history[-2]["content"], fam) + 6 if len(history) >= 2 else 0
        latest_room = room - prev_cost if room - prev_cost >= room * 0.5 else int(room * 0.5)
        latest = M.fit_text(last, max(300, latest_room), fam, keep="both", what="this message")
        room -= M.estimate_tokens(latest, fam) + 6
        earlier: list[dict] = []
        for m in reversed(history[:-1]):
            content = m["content"]
            if m["role"] == "assistant":
                # source numbers start again at 1 each turn: an earlier reply's [2] is not this turn's [2] (benchmark
                # S043, Gemma: a phrase from the first turn's source [2] was quoted under the second turn's [2])
                content = _OLD_MARKER.sub("", content)
            elif M.estimate_tokens(content, fam) > room * 0.35 and earlier:
                content = M.fit_text(content, max(150, int(room * 0.35)), fam, keep="both", what="this message")
            cost = M.estimate_tokens(content, fam) + 6
            if cost > room:
                if not earlier and m["role"] == "assistant":      # the reply just before: its beginning and end
                    content = M.fit_text(content, max(100, room - 6), fam, keep="both", what="this reply")
                    earlier.append({"role": m["role"], "content": content})
                break
            earlier.append({"role": m["role"], "content": content})
            room -= cost
        earlier.reverse()
        while earlier and earlier[0]["role"] != "user":        # chat turns start with the person
            earlier.pop(0)
        msgs = [{"role": "system", "content": system}] + earlier
        msgs.append({"role": "user", "content": frame + latest + tail})
        return msgs

    # ------------------------------------------------------------------ main
    def respond(self, history: list[dict], prior_case: dict | None = None,
                opts: GuideOptions | None = None) -> Iterator[dict]:
        opts = opts or GuideOptions()
        t0 = time.time()
        timing = {}
        last_user = history[-1]["content"]
        # the person's last four messages, each screened separately, newest first and in full (audit D3)
        scr = self.safety_screen([m["content"] for m in history if m["role"] == "user"][-4:])
        if scr["level"] in ("crisis", "elevated"):
            # crisis and elevated (abuse, violence) both get helplines: a disclosure of abuse needs them as much.
            # A "concern" (scrupulosity, a risky fast, distress) gets the quiet link via the final risk instead.
            yield {"type": "safety", "level": scr["level"], "signals": scr["signals"],
                   "resources": resources_for(opts.region, resource_kind(scr["signals"]))}

        yield {"type": "stage", "stage": "listening"}
        # the conversation state (facts ledger, summaries, citations, disclosures): brought up to date, read by
        # UNDERSTAND, then saved by the server whatever happens to the reply (memory.py; audit D1, D2, D14)
        state, view = self.prepare_memory(history, prior_case, opts)
        analysis = self.understand(history, prior_case, opts, view=view)
        state = self.commit_memory(state, view, analysis, history)
        yield {"type": "state", "state": state, "proposals": view.get("proposals") or []}
        analysis["_last_user"] = last_user
        timing["understand"] = round(time.time() - t0, 1)
        if analysis.get("_fallback"):
            # the model could not assess risk: never report "none" on the strength of a failed call; a risk assessed
            # in an earlier turn stands (audit D2)
            prior_risk = analysis.get("_prior_risk") if analysis.get("_prior_risk") in ("elevated", "crisis") else None
            analysis["risk"] = scr["level"] if scr["level"] != "none" else (prior_risk or "unknown")
            if prior_risk and scr["level"] == "none":
                analysis["risk_kind"] = analysis.get("_prior_risk_kind") or "unspecified"
            analysis["risk_reason"] = "not assessed by the model (it failed); deterministic screen only"
            if scr["level"] == "none":
                # nothing has assessed this message: the interface shows a quiet "help is available" link
                yield {"type": "safety", "level": "unknown", "signals": ["unassessed"], "resources": []}
        rank = {"none": 0, "unknown": 0.5, "concern": 0.75, "elevated": 1, "crisis": 2}
        # the model's reading, by who is at risk: severe distress alone, or harm to others without immediate danger,
        # is a "concern" (a quiet link to support), not a helpline block; danger to the person, abuse and any
        # immediate danger keep the helplines (found by the benchmark: grief and a betrayal were shown helplines
        # and abuse instructions)
        kind = analysis.get("risk_kind") if analysis.get("risk_kind") in ("self", "abuse", "others", "distress") \
            else None
        model_level = analysis.get("risk") or "none"
        if model_level == "elevated" and kind in ("distress", "others"):
            model_level = "concern"
        analysis["risk_kind"] = kind or ("none" if model_level == "none" else "unspecified")
        analysis["_model_risk"] = model_level
        risk = max((scr["level"], model_level), key=lambda r: rank.get(r, 0))
        crisis = risk == "crisis"
        analysis["risk"] = risk
        analysis["_safety_signals"] = scr["signals"]
        analysis["_safety_evidence"] = [e["sentence"] for e in scr.get("evidence", []) if e.get("class") == "crisis"]
        if rank.get(risk, 0) >= 1 and rank.get(risk, 0) > rank[scr["level"]]:
            yield {"type": "safety", "level": risk, "signals": ["model"] + ([kind] if kind else []),
                   "resources": resources_for(opts.region)}
        elif risk == "concern":
            yield {"type": "safety", "level": "concern", "signals": ["model", kind], "resources": []}

        yield {"type": "stage", "stage": "searching"}
        t1 = time.time()
        cards, notes, user_notes = self.retrieve(analysis, history, opts)
        timing["retrieve"] = round(time.time() - t1, 1)
        # Phase II orchestration (docs/phase2/changes/orchestration.md): checked knowledge for this turn, then a PLAN
        # call, then COMPOSE writes from the plan. Never in a crisis: the reply there is short and safety-first.
        orch = "phase1" if getattr(opts, "orchestration", "phase2") == "phase1" else "phase2"
        kb_info: dict = {}
        if orch == "phase2" and not crisis:
            t = time.time()
            at_risk = (analysis.get("risk") not in (None, "none") and analysis.get("risk_kind") != "others") \
                or bool(analysis.get("_safety_signals"))
            kb_info = self._kb_stage(analysis, history, cards, opts, at_risk)
            analysis["_situations"] = [m.get("situation_id") for m in kb_info.get("situations") or []]
            timing["knowledge"] = round(time.time() - t, 2)
        yield {"type": "sources", "items": cards, "notes": {k: {"type": v["type"], "title": v["title"]}
                                                             for k, v in notes.items()}}
        plan = None
        if orch == "phase2" and opts.plan and not crisis:
            yield {"type": "stage", "stage": "reflecting"}
            t = time.time()
            plan = self.make_plan(analysis, history, cards, user_notes, opts, kb_info)
            timing["plan"] = round(time.time() - t, 1)
        analysis["_plan"] = plan
        kb_block = self._kb_block(kb_info, cards, plan, opts) if kb_info else ""
        context = self._context_block(analysis, cards, notes, user_notes, opts, crisis, plan=plan, kb_block=kb_block)
        msgs = self._compose_messages(history, context, tail=PL.render_plan(plan, cards) if plan else "",
                                      orchestration=orch)
        t2 = time.time()
        draft = ""
        if opts.depth == "deep" and not crisis:
            yield {"type": "stage", "stage": "reflecting"}
            draft = self.llm.chat(msgs, temperature=0.6, max_tokens=1400)
            crit = None
            try:
                crit = self.llm.chat_json([
                    {"role": "system", "content": P.CRITIQUE_INSTRUCTIONS},
                    {"role": "user", "content": f"CASE FILE:\n{_fmt_case(analysis)}\n\nDRAFT:\n{draft}"}],
                    P.CRITIQUE_SCHEMA, temperature=0.1, max_tokens=700)
            except Exception:
                crit = None
            analysis["_critique"] = crit
            if crit and crit.get("revise"):
                yield {"type": "stage", "stage": "writing"}
                rev = msgs + [{"role": "assistant", "content": draft},
                              {"role": "user", "content": P.REVISE_INSTRUCTIONS + "\n\nEditor's advice: " +
                               crit.get("advice", "") + ("\nMissed facts: " + "; ".join(crit.get("missed_facts", []))
                                                         if crit.get("missed_facts") else "")}]
                draft = ""
                for piece in self.llm.stream(rev, temperature=0.6, max_tokens=1400):
                    draft += piece
                    yield {"type": "delta", "text": piece}
            else:
                yield {"type": "delta", "text": draft}
        else:
            yield {"type": "stage", "stage": "writing"}
            for piece in self.llm.stream(msgs, temperature=0.6, max_tokens=1400 if not crisis else 500):
                draft += piece
                yield {"type": "delta", "text": piece}
        timing["compose"] = round(time.time() - t2, 1)

        yield {"type": "stage", "stage": "checking"}
        final, report = verify(draft, cards, notes, lib=self.lib,
                               quotable=[m["content"] for m in history if m["role"] == "user"])
        extra_cards = []
        for att in report.get("refs_attached", []):
            c = self._source_card(len(cards) + len(extra_cards) + 1, [att["pid"]])
            if c:
                c["mentioned_only"] = True
                extra_cards.append(c)
        timing["total"] = round(time.time() - t0, 1)
        analysis.pop("_last_user", None)
        analysis.pop("_safety_evidence", None)
        yield {"type": "final", "text": final, "draft": draft if draft != final else None,
               "citations": cards + extra_cards,
               "notes": {k: {kk: vv for kk, vv in v.items() if kk in ("type", "title", "note", "episode", "concept",
                                                                       "doctrine")}
                         for k, v in notes.items()},
               "verification": report, "analysis": analysis, "crisis": crisis,
               "risk": risk, "resources": resources_for(opts.region) if rank.get(risk, 0) >= 1 else [],
               "timing": timing}
