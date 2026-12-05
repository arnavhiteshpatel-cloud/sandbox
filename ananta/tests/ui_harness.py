"""A local Ananta server for browser tests of the PWA: the real FastAPI app and the real web/ files, a throw-away
ANANTA_HOME, and a scripted guide instead of a language model (no Ollama, no LLM, nothing leaves the machine).

    PYTHONPATH=. python3 tests/ui_harness.py --port 8799          # serves until killed; prints "READY <url>"

Used by tests/test_ui.py (which drives it with headless Chromium through Node + Playwright) and by
tests/ui_check.mjs for the screenshots in docs/phase2/ui-shots/. The scripted guide yields the same event types
as `Guide.respond` (stage, state, sources, delta, final with an analysis) so the server's real message path saves
the reply, the case file and the facts ledger exactly as it does for a real conversation. Each call is recorded in
`RECORD` (the options and the prior case file the guide was given), readable at GET /__test/record.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

RECORD: list[dict] = []

BESANT = {
    "edition_id": "bhagavad-gita.en.besant",
    "edition_title": "The Bhagavad-Gita, or The Lord's Song — tr. Annie Besant (4th ed., 1922)",
    "kind": "translation", "author": "Annie Besant", "lang": "en", "rights_class": "redistributable",
    "attribution": "Annie Besant (tr.), The Bhagavad-Gita, 4th ed., G. A. Natesan & Co., Madras, 1922; "
                   "transcription: English Wikisource (proofread)",
}
KRISHNA = [{"id": "krishna", "name": "Kṛṣṇa", "addressee": "Arjuna", "also": [], "note": None}]

# Public-domain texts only (Besant 1922; Śaṅkara tr. Mahadeva Sastri 1901), as in web/assets/mock.js.
CITATIONS = [
    {"n": 1, "pids": ["bhagavad-gita.en.besant:2.47"], "work_id": "bhagavad-gita", "work_title": "Bhagavadgītā",
     "ref": "2.47", "label": "Bhagavad Gītā 2.47", **BESANT, "path": ["Chapter 2", "Verse 47"],
     "text": "Thy business is with the action only, never with its fruits; so let not the fruit of action be thy "
             "motive, nor be thou to inaction attached.", "translit": None, "speakers": KRISHNA},
    {"n": 2, "pids": ["bhagavad-gita.cm.en.shankara-mahadeva-sastri:2.47"], "work_id": "bhagavad-gita",
     "work_title": "Bhagavadgītā", "ref": "2.47", "label": "Bhagavad Gītā 2.47 (Śaṅkara, tr. Mahadeva Sastri)",
     "edition_id": "bhagavad-gita.cm.en.shankara-mahadeva-sastri",
     "edition_title": "Śaṅkara's Gītā-bhāṣya — English translation by A. Mahadeva Sastri (2nd ed., 1901)",
     "kind": "commentary-translation", "author": "Śaṅkarācārya; tr. A. Mahadeva Sastri", "lang": "en",
     "path": ["Chapter 2", "Verse 47"], "rights_class": "redistributable",
     "attribution": "A. Mahadeva Sastri (tr.), The Bhagavad-Gita with the commentary of Sri Sankaracharya, 1901",
     "text": "You are qualified for works alone, not for the path of knowledge. And then, while doing works, let "
             "there be no desire for the results of works under any circumstances whatever.",
     "translit": None, "verse_speakers": KRISHNA},
]

REPLY = (
    "It sounds as if the waiting has become heavier than the work itself. You have put real care into this, and "
    "now so much seems to hang on a result you cannot fully control.\n\n"
    "Krishna tells Arjuna, “Thy business is with the action only, never with its fruits” [1]. Śaṅkara "
    "reads this as a matter of motive: “let there be no desire for the results of works” [2]. This is "
    "not an instruction to stop caring; the care goes into the work, and the outcome is released.\n\n"
    "One small practice for this week: each morning before you begin, write down the one thing that is in your "
    "hands today, and do that one thing with full attention.\n\n"
    "What part of this feels most out of your hands right now?"
)

# a reply carrying the verifier's inline notes (guide/verify.py), to check how they are shown
LABELLED = (
    "Krishna tells Arjuna that results do not matter at all [1] (this does not match source [1]). It is sometimes "
    "said that the fruit binds us to anxiety (wording not found in the sources). Śaṅkara speaks of \u201cno desire "
    "for the results of works\u201d [2].\n\nWhat feels heaviest?"
)

CRISIS_WORDS = ("kill myself", "end my life", "suicide")


class ScriptedGuide:
    """Stands in for `Guide`: no model. Builds a case file from the message and remembers the prior case file it was
    given, so a test can see that a person's correction reached the next turn."""

    lib = None

    def __init__(self, pace: float = 0.0):
        self.pace = pace

    def respond(self, history, prior_case=None, opts=None):
        from ananta.guide import memory as M
        last = history[-1]["content"]
        n_turn = sum(1 for m in history if m["role"] == "user")
        RECORD.append({"prior_case": prior_case, "stance": getattr(opts, "stance", None),
                       "ledger": M.render_ledger(M.load_state(getattr(opts, "state", None)), 4000),
                       "message": last})
        crisis = any(w in last.lower() for w in CRISIS_WORDS)
        if crisis:
            from ananta.guide.safety import resources_for
            yield {"type": "safety", "level": "crisis", "signals": ["suicide"], "resources": resources_for(None)}
        yield {"type": "stage", "stage": "listening"}
        time.sleep(self.pace)
        state = M.load_state(getattr(opts, "state", None), prior_case)
        if n_turn == 1:
            for text, kind, quote in (("Has worked for two years on a project at work", "event", last[:80]),
                                      ("Is waiting to hear whether the project is approved", "event", last[:80]),
                                      ("Their sister Meera has been supportive", "person", last[:80])):
                M._append_fact(state, {"text": text, "kind": kind, "turn": 1, "quote": quote})
        state["turns_seen"] = n_turn
        proposals = M.remember_requests(last) if "remember" in last.lower() else []
        yield {"type": "state", "state": state, "proposals": [{"text": t, "turn": n_turn} for t in proposals]}
        prior = prior_case or {}
        analysis = {
            "summary": prior.get("summary") or "You have worked on a project for two years and are now waiting "
                                               "to hear whether it is approved; the waiting is wearing you down.",
            "key_facts": prior.get("key_facts") or ["Two years of work on one project",
                                                    "The decision is expected next month"],
            "people": prior.get("people") or [{"name": "Meera", "relation": "sister", "role": "supportive"}],
            "feelings": prior.get("feelings") or ["anxious", "tired", "hopeful"],
            "underlying_question": prior.get("underlying_question") or "How do I keep working well without "
                                                                       "being consumed by the outcome?",
            "values_in_tension": prior.get("values_in_tension") or ["caring about the work",
                                                                    "peace of mind"],
            "need": "understanding", "risk": "crisis" if crisis else "none", "risk_kind": "none",
            "ask_first": False, "themes": ["anxiety"], "search_queries": [], "scripture_question": False,
        }
        yield {"type": "stage", "stage": "searching"}
        time.sleep(self.pace)
        cards = [] if crisis else [dict(c) for c in CITATIONS]
        yield {"type": "sources", "items": cards, "notes": {}}
        yield {"type": "stage", "stage": "writing"}
        text = ("I am really glad you told me. Please reach out to one of the people listed above now; you do not "
                "need the right words. Are you safe at this moment?") if crisis else (LABELLED if "labels" in last else REPLY)
        for word in text.split(" "):
            yield {"type": "delta", "text": word + " "}
            if self.pace:
                time.sleep(self.pace / 40)
        yield {"type": "stage", "stage": "checking"}
        verification = {"markers_removed": [], "quotes_checked": 0 if crisis else 2, "quotes_unverified": [],
                        "quotes_repointed": [], "refs_checked": 0, "refs_not_found": [], "refs_unchecked": [],
                        "refs_attached": [], "used": [] if crisis else ["1", "2"],
                        "paraphrases_checked": 0 if crisis else 1, "paraphrases_contradicted": [],
                        "paraphrase_checker": "nli"}
        yield {"type": "final", "text": text, "draft": None, "citations": cards, "notes": {},
               "verification": verification, "crisis": crisis, "risk": "crisis" if crisis else "none",
               "timing": {"understand": 1.0, "retrieve": 0.2, "compose": 2.0, "total": 3.2},
               "analysis": analysis}


def build_app(home: Path, pace: float = 0.0, memory: bool = False):
    os.environ["ANANTA_HOME"] = str(home)
    os.environ.pop("ANANTA_LLM_MODEL", None)
    lib = Path(os.environ.get("ANANTA_TEST_LIBRARY") or "/home/user/ananta-data/library.db")
    if lib.exists() and not (home / "library.db").exists():
        (home / "library.db").symlink_to(lib)
    from ananta.userdata import UserData
    UserData().set_settings({"embed_backend": "none", "onboarded": True, "memory_enabled": memory})
    from ananta.server.app import create_app
    app = create_app()
    guide = ScriptedGuide(pace)
    app.state.ananta.guide = lambda: guide

    @app.get("/__test/record")
    def record():
        return RECORD

    @app.get("/__test/launch")
    def launch():
        """A fresh one-time launch link (what `ananta open` makes), so each browser context can sign in the way the
        Ananta app does (audit PS1). Test harness only."""
        from ananta import owner
        return {"path": owner.launch_url(8765).split("8765", 1)[1]}

    # the catch-all page route was registered first: move the test routes ahead of it
    app.router.routes.insert(0, app.router.routes.pop())
    app.router.routes.insert(0, app.router.routes.pop())
    return app


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8799)
    ap.add_argument("--pace", type=float, default=0.0)
    ap.add_argument("--memory", action="store_true")
    ap.add_argument("--home", default="")
    a = ap.parse_args()
    home = Path(a.home) if a.home else Path(tempfile.mkdtemp(prefix="ananta-ui-"))
    home.mkdir(parents=True, exist_ok=True)
    app = build_app(home, a.pace, a.memory)
    import uvicorn
    print(f"READY http://127.0.0.1:{a.port}", flush=True)
    uvicorn.run(app, host="127.0.0.1", port=a.port, log_level="warning", proxy_headers=False)


if __name__ == "__main__":
    main()
