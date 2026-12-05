"""What the conversation UI shows and lets the person correct (docs/phase2/changes/ui.md).

* `view(case, state)`: the case file (UNDERSTAND's notes) and the facts ledger in plain words, for the
  "What I understood" panel. Only the parts a person would recognise as their own situation; never risk fields,
  search terms or the model's private notes ("blind spots").
* `apply(case, state, change)`: a person's correction or removal. The case file is changed in place, and the change is
  written into the facts ledger (guide/memory.py) as a fact the person stated, so UNDERSTAND and COMPOSE read it at
  the next turn (the ledger reaches both stages) and it outlives later case-file updates.
* `card_setting(card)`: a one-line setting for a source card: who speaks to whom (knowledge/speakers.json, already on
  the card) and, from Ananta's checked reading notes (guide/kb.py), where the passage sits. Nothing is invented: with
  neither, there is no line.
* `STANCES`: what the person may ask of a turn ("just listen", …), and `stance_kwargs` for GuideOptions.
"""
from __future__ import annotations

import dataclasses
import hashlib
import json
import re

from ..guide import memory as M

# (field, heading, shape). Order is the order shown.
SECTIONS = [
    ("summary", "What is happening", "text"),
    ("people", "The people involved", "people"),
    ("key_facts", "What you have told me", "list"),
    ("feelings", "What you seem to be feeling", "list"),
    ("underlying_question", "The question underneath, as I hear it", "text"),
    ("values_in_tension", "What is pulling in different directions", "list"),
    ("options", "Paths you are weighing", "list"),
]
FIELDS = {f: (head, shape) for f, head, shape in SECTIONS}
MAX_ITEM_CHARS = 600
CORRECTION_SOURCE = "the person's own correction"

STANCES = {
    "listen": "Just listen",
    "think": "Help me think it through",
    "scripture": "What does scripture say?",
    "practical": "Something practical",
}


def stance_kwargs(options_cls, stance: str | None) -> dict:
    """GuideOptions keyword for the person's chosen stance, only if GuideOptions has such a field. Today it does not
    (a hand-off to the conversation-engine team, see ui.md); the choice is still stored with the message."""
    if stance not in STANCES:
        return {}
    names = {f.name for f in dataclasses.fields(options_cls)} if dataclasses.is_dataclass(options_cls) else set()
    for name in ("stance", "turn_stance", "hint"):
        if name in names:
            return {name: stance}
    return {}


def _person_text(p) -> str:
    if isinstance(p, str):
        return p
    if not isinstance(p, dict):
        return ""
    name = str(p.get("name") or "").strip()
    rest = ", ".join(str(p.get(k)).strip() for k in ("relation", "role") if str(p.get(k) or "").strip())
    return f"{name} — {rest}" if name and rest else (name or rest)


def _items(case: dict, field: str) -> list[str]:
    head, shape = FIELDS[field]
    v = case.get(field)
    if shape == "text":
        return [str(v).strip()] if isinstance(v, str) and v.strip() else []
    if not isinstance(v, list):
        return []
    out = [_person_text(x) if shape == "people" else (x if isinstance(x, str) else "") for x in v]
    return [x.strip() for x in out]


def revision(case: dict | None, state: dict | None) -> str:
    """Changes whenever the case file or the ledger changes: a correction made against an older view is refused."""
    blob = json.dumps([case or {}, (state or {}).get("facts", [])], sort_keys=True, ensure_ascii=False, default=str)
    return hashlib.sha1(blob.encode("utf-8")).hexdigest()[:12]


def view(case: dict | None, state_raw, private: bool = False) -> dict:
    case = {k: v for k, v in (case or {}).items() if not str(k).startswith("_")}
    st = M.load_state(state_raw) if state_raw else M.new_state()
    sections = []
    for field, head, shape in SECTIONS:
        items = [{"index": i, "text": t} for i, t in enumerate(_items(case, field)) if t]
        if items:
            sections.append({"field": field, "heading": head, "shape": shape, "items": items})
    facts = [{"id": f["id"], "text": f["text"], "kind": f.get("kind") or "other", "turn": f.get("turn"),
              "corrected": f.get("source") == CORRECTION_SOURCE or bool(f.get("was"))}
             for f in st.get("facts", []) if f.get("status") == "current"]
    return {"available": bool(sections or facts), "sections": sections, "facts": facts,
            "stale": bool(case.get("last_update_failed")), "private": private,
            "rev": revision(case, st if state_raw else None)}


class CorrectionError(ValueError):
    pass


def _note(st: dict, text: str, was: dict | None = None) -> dict:
    rec = {"text": text[:M.MAX_FACT_CHARS], "kind": "correction", "turn": None, "quote": "",
           "source": CORRECTION_SOURCE}
    if was:
        rec["was"] = [was]
    return M._append_fact(st, rec)


def _clip(s: str, n: int = 160) -> str:
    s = " ".join(str(s).split())
    return s if len(s) <= n else s[: n - 1].rsplit(" ", 1)[0] + "…"


def apply(case: dict | None, state_raw, change: dict) -> tuple[dict, dict]:
    """Apply one correction. change: {action: "edit"|"remove", field + index | fact, text?, reason?: "wrong"|"forget"}.

    edit   — the item now reads as the person wrote it; the ledger records "the person corrected this: …" (with what
             Ananta had understood, so the model sees the change, as for any changed fact).
    remove — the item is taken out. reason "wrong" (default) leaves a ledger note that it is not right, so it is not
             assumed again; "forget" leaves no trace of the text (for something the person would rather not keep)."""
    case = {k: v for k, v in (case or {}).items() if not str(k).startswith("_")}
    st = M.load_state(state_raw) if state_raw else M.new_state()
    action = change.get("action")
    if action not in ("edit", "remove"):
        raise CorrectionError("action must be edit or remove")
    reason = change.get("reason") if change.get("reason") in ("wrong", "forget") else "wrong"
    text = " ".join(str(change.get("text") or "").split())
    if action == "edit":
        if not text:
            raise CorrectionError("empty correction")
        if len(text) > MAX_ITEM_CHARS:
            raise CorrectionError(f"a correction can be at most {MAX_ITEM_CHARS} characters")

    if change.get("fact"):
        fid = str(change["fact"])
        f = next((x for x in st.get("facts", []) if x.get("id") == fid and x.get("status") == "current"), None)
        if f is None:
            raise CorrectionError("that detail is no longer in the notes")
        old = f["text"]
        if action == "edit":
            new = _note(st, text, {"id": f["id"], "text": old, "turn": f.get("turn")})
            new["kind"] = f.get("kind") or "other"
            f["status"], f["changed_by"] = "changed", new["id"]
        else:
            f["status"] = "removed"
            if reason == "forget":
                f["text"], f["quote"] = "", ""
                f.pop("was", None)
            else:
                _note(st, f"Not right, the person says — do not assume it: \"{_clip(old)}\"")
        return case, st

    field = change.get("field")
    if field not in FIELDS:
        raise CorrectionError("unknown part of the notes")
    head, shape = FIELDS[field]
    items = _items(case, field)
    try:
        idx = int(change.get("index", 0))
    except (TypeError, ValueError):
        raise CorrectionError("unknown item") from None
    if not 0 <= idx < len(items):
        raise CorrectionError("that item is no longer in the notes")
    old = items[idx]
    label = head.lower()
    if shape == "text":
        case[field] = text if action == "edit" else ""
    else:
        lst = list(case.get(field) or [])
        if action == "edit":
            lst[idx] = ({"name": text, "relation": "", "role": ""} if shape == "people" else text)
        else:
            lst.pop(idx)
        case[field] = lst
    if action == "edit":
        _note(st, f"The person corrected Ananta's understanding ({label}): \"{_clip(text, 200)}\"",
              {"id": "case", "text": _clip(old, 120), "turn": None})
    elif reason == "wrong":
        _note(st, f"Not right, the person says ({label}) — do not assume it: \"{_clip(old)}\"")
    return case, st


def clear(state_raw) -> dict:
    """Empty notes: no case file, no ledger, no summaries of older turns (they are read again from the messages)."""
    return M.new_state()


# ------------------------------------------------------------------------------------------------- source settings
_SENT = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"“‘(])")


def _first_sentence(s: str, limit: int = 180) -> str:
    s = " ".join(str(s or "").split())
    first = _SENT.split(s, 1)[0] if s else ""
    return _clip(first, limit)


def _who(card: dict) -> str | None:
    def one(sp: dict) -> str:
        if sp.get("note"):
            return str(sp["note"])
        name, to = sp.get("name"), sp.get("addressee")
        return f"{name} to {to}" if name and to else (name or "")
    if card.get("speakers"):
        return "; ".join(x for x in (one(s) for s in card["speakers"] if isinstance(s, dict)) if x) or None
    if card.get("verse_speakers"):
        names = "; ".join(x for x in (one(s) for s in card["verse_speakers"] if isinstance(s, dict)) if x)
        return f"A commentary on words of {names}" if names else None
    return None


_KB = None


def _kb():
    global _KB
    if _KB is None:
        try:
            from ..guide.kb import get_kb
            _KB = get_kb
        except Exception:          # the knowledge runtime is optional
            _KB = False
    return _KB() if _KB else None


def card_setting(card: dict) -> dict | None:
    """{who, moment, context, locus} or None. `who` comes from the speaker data on the card; `moment` is the first
    sentence of the checked reading note's `context` for the narrowest note covering the passage, `context` the whole
    of it (shown on request, labelled as Ananta's note, not scripture)."""
    if not isinstance(card, dict) or not card.get("work_id"):
        return None
    who = _who(card)
    moment = context = locus = None
    try:
        kb = _kb()
        notes = kb.notes_for_passages([card], max_per_passage=3) if kb else []
        note = next((n for n in notes if n.get("context")), None)
        if note:
            from ..guide.kb import locus_label
            context = " ".join(str(note["context"]).split())
            moment = _first_sentence(context)
            locus = locus_label(note["work_id"], str(note["ref"]), note.get("ref_end"))
    except Exception:
        pass
    if not (who or moment):
        return None
    return {"who": who, "moment": moment, "context": context, "locus": locus}


def add_setting(card: dict) -> dict:
    """Attach `setting` to a source card in place (idempotent; never raises)."""
    if isinstance(card, dict) and "setting" not in card and not card.get("_note"):
        try:
            s = card_setting(card)
        except Exception:
            s = None
        if s:
            card["setting"] = s
    return card
