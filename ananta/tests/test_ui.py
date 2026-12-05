"""The conversation UI's server side and browser logic (docs/phase2/changes/ui.md).

* "What I understood": the case file and facts ledger shown in plain words; a person's correction or removal is
  saved and reaches UNDERSTAND and COMPOSE at the next turn (real pipeline, fake model: tests/longconv_data.py).
* The per-turn stance ("just listen" …) is stored with the message, and passed to GuideOptions when it has a field.
* Source-card settings from speaker data and checked reading notes; never invented.
* Pure browser logic (web/assets/wellbeing.js) run in Node: practice detection, the long-session note, starters.
* The whole PWA in headless Chromium (tests/ui_check.mjs against tests/ui_harness.py) when Playwright is installed.

    PYTHONPATH=. python3 -m pytest -q tests/test_ui.py
"""
from __future__ import annotations

import json
import os
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from ananta.guide import memory as M
from ananta.server import understanding as U
from tests.longconv_data import RecordingLLM, make_guide

ROOT = Path(__file__).resolve().parent.parent
NODE = shutil.which("node")


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("ANANTA_HOME", str(tmp_path))
    monkeypatch.delenv("ANANTA_LLM_MODEL", raising=False)
    from ananta.userdata import UserData
    UserData().set_settings({"embed_backend": "none"})
    from ananta.server.app import create_app
    return TestClient(create_app())


def _use(client, llm):
    client.app.state.ananta.guide = lambda: make_guide(llm)


def _send(client, cid, text, **kw):
    r = client.post(f"/api/conversations/{cid}/messages", json={"content": text, **kw})
    assert r.status_code == 200, r.text
    return [json.loads(line[6:]) for line in r.text.splitlines() if line.startswith("data: ")]


OPENING = ("KF1: My wife Asha and I have argued for months about moving to Pune for my new job. "
           "KF2: Her mother lives alone in Surat and is unwell.")


# ----------------------------------------------------------------------------------------------- understanding
def test_understanding_shows_the_case_in_plain_words_without_risk_or_internal_fields(client):
    _use(client, RecordingLLM())
    cid = client.post("/api/conversations", json={}).json()["id"]
    assert client.get(f"/api/conversations/{cid}/understanding").json()["available"] is False
    _send(client, cid, OPENING)
    v = client.get(f"/api/conversations/{cid}/understanding").json()
    assert v["available"] and v["rev"]
    fields = [s["field"] for s in v["sections"]]
    assert fields[0] == "summary" and "underlying_question" in fields
    blob = json.dumps(v)
    assert not {"risk", "risk_kind", "search_queries", "blind_spots", "themes", "need"} & set(fields)
    assert "duty to parents" not in blob and "duty-conflict" not in blob     # search terms and themes stay internal
    assert any("KF1" in f["text"] for f in v["facts"])          # the facts ledger, as stated by the person


def test_a_correction_reaches_understand_and_compose_at_the_next_turn(client):
    llm = RecordingLLM()
    _use(client, llm)
    cid = client.post("/api/conversations", json={}).json()["id"]
    _send(client, cid, OPENING)
    v = client.get(f"/api/conversations/{cid}/understanding").json()
    fact = next(f for f in v["facts"] if "KF1" in f["text"])
    # the person corrects a stated detail, and the summary of the case
    v = client.post(f"/api/conversations/{cid}/understanding",
                    json={"action": "edit", "fact": fact["id"], "rev": v["rev"],
                          "text": "It is my sister Asha, not my wife, who argues about the move to Pune."}).json()
    assert not any(f["id"] == fact["id"] for f in v["facts"])
    assert any(f["corrected"] and "sister Asha" in f["text"] for f in v["facts"])
    v = client.post(f"/api/conversations/{cid}/understanding",
                    json={"action": "edit", "field": "underlying_question", "index": 0, "rev": v["rev"],
                          "text": "Whether I can take the job without abandoning my mother-in-law."}).json()
    q = next(s for s in v["sections"] if s["field"] == "underlying_question")
    assert q["items"][0]["text"].startswith("Whether I can take the job")
    _send(client, cid, "What should I do this week?")
    und = "\n".join(m["content"] for m in llm.last("understand"))
    comp = "\n".join(m["content"] for m in llm.last("compose"))
    for text in (und, comp):
        assert "sister Asha, not my wife" in text                          # the corrected fact, in the ledger
        assert "CHANGED: earlier said" in text                              # shown as a change, as the ledger does
        assert "corrected Ananta's understanding" in text
    assert "Whether I can take the job without abandoning" in und           # the corrected case file (prior case)


def test_removing_an_item_as_wrong_leaves_a_note_and_forget_leaves_no_trace(client):
    llm = RecordingLLM()
    _use(client, llm)
    cid = client.post("/api/conversations", json={}).json()["id"]
    _send(client, cid, OPENING)
    v = client.get(f"/api/conversations/{cid}/understanding").json()
    kf2 = next(f for f in v["facts"] if "KF2" in f["text"])
    v = client.post(f"/api/conversations/{cid}/understanding",
                    json={"action": "remove", "fact": kf2["id"], "reason": "forget"}).json()
    from ananta.userdata import UserData
    state = UserData().conversation(cid)["memory_state"]
    assert "Surat" not in json.dumps(state) and not any("KF2" in f["text"] for f in v["facts"])
    summary = next(s for s in v["sections"] if s["field"] == "summary")
    client.post(f"/api/conversations/{cid}/understanding",
                json={"action": "remove", "field": "summary", "index": summary["items"][0]["index"]})
    _send(client, cid, "Are you still there?")
    und = "\n".join(m["content"] for m in llm.last("understand"))
    assert "Not right, the person says (what is happening)" in und and "Surat" not in M.render_ledger(
        M.load_state(UserData().conversation(cid)["memory_state"]), 4000)


def test_corrections_are_refused_mid_turn_or_against_stale_notes(client):
    _use(client, RecordingLLM())
    cid = client.post("/api/conversations", json={}).json()["id"]
    _send(client, cid, OPENING)
    v = client.get(f"/api/conversations/{cid}/understanding").json()
    st = client.app.state.ananta
    assert st.begin_turn(cid)
    r = client.post(f"/api/conversations/{cid}/understanding", json={"action": "remove", "field": "summary"})
    assert r.status_code == 409
    st.end_turn(cid)
    client.post(f"/api/conversations/{cid}/understanding", json={"action": "remove", "field": "summary"})
    r = client.post(f"/api/conversations/{cid}/understanding",
                    json={"action": "edit", "field": "underlying_question", "text": "x", "rev": v["rev"]})
    assert r.status_code == 409                                             # the notes changed meanwhile
    for bad in ({"action": "edit", "field": "summary", "text": ""}, {"action": "nope"},
                {"action": "edit", "field": "risk", "text": "none"}, {"action": "remove", "fact": "F999"},
                {"action": "edit", "field": "key_facts", "index": 99, "text": "y"}):
        assert client.post(f"/api/conversations/{cid}/understanding", json=bad).status_code == 400, bad
    assert client.get("/api/conversations/nope/understanding").status_code == 404


def test_clear_empties_the_notes_but_keeps_the_messages(client):
    _use(client, RecordingLLM())
    cid = client.post("/api/conversations", json={}).json()["id"]
    _send(client, cid, OPENING)
    v = client.post(f"/api/conversations/{cid}/understanding", json={"action": "clear"}).json()
    assert v["available"] is False
    c = client.get(f"/api/conversations/{cid}").json()
    assert len(c["messages"]) == 2


def test_private_conversations_can_be_corrected_in_memory(client):
    _use(client, RecordingLLM())
    cid = client.post("/api/conversations", json={"private": True}).json()["id"]
    _send(client, cid, OPENING)
    v = client.get(f"/api/conversations/{cid}/understanding").json()
    assert v["private"] and v["available"]
    v = client.post(f"/api/conversations/{cid}/understanding",
                    json={"action": "edit", "field": "summary", "index": 0, "text": "We are deciding together."}).json()
    assert v["sections"][0]["items"][0]["text"] == "We are deciding together."


def test_apply_edits_people_and_lists():
    case = {"people": [{"name": "Asha", "relation": "wife", "role": "opposes the move"}], "feelings": ["torn", "tired"]}
    v = U.view(case, None)
    assert v["sections"][0]["items"][0]["text"] == "Asha — wife, opposes the move"
    case2, st = U.apply(case, None, {"action": "edit", "field": "people", "index": 0, "text": "Asha — my sister"})
    assert case2["people"][0]["name"] == "Asha — my sister"
    case3, st = U.apply(case2, st, {"action": "remove", "field": "feelings", "index": 1})
    assert case3["feelings"] == ["torn"]
    led = M.render_ledger(st, 2000)
    assert "my sister" in led and "tired" in led and "Not right" in led


# ----------------------------------------------------------------------------------------------- stance
def test_stance_is_stored_with_the_message_and_handed_to_guide_options_when_supported(client):
    _use(client, RecordingLLM())
    cid = client.post("/api/conversations", json={}).json()["id"]
    _send(client, cid, OPENING, stance="listen")
    _send(client, cid, "Thank you.", stance="shout")                      # unknown: ignored
    msgs = client.get(f"/api/conversations/{cid}").json()["messages"]
    assert msgs[0]["meta"].get("stance") == "listen" and "stance" not in msgs[2]["meta"]
    from dataclasses import dataclass
    from ananta.guide.pipeline import GuideOptions

    @dataclass
    class WithStance:
        stance: str | None = None
    assert U.stance_kwargs(WithStance, "think") == {"stance": "think"}
    assert U.stance_kwargs(WithStance, "bogus") == {}
    expected = {"stance": "think"} if "stance" in GuideOptions.__dataclass_fields__ else {}
    assert U.stance_kwargs(GuideOptions, "think") == expected


# ----------------------------------------------------------------------------------------------- source settings
def test_source_card_setting_comes_from_speakers_and_reading_notes():
    kr = [{"id": "krishna", "name": "Kṛṣṇa", "addressee": "Arjuna"}]
    s = U.card_setting({"work_id": "bhagavad-gita", "pids": ["bhagavad-gita.en.besant:2.47"], "speakers": kr})
    assert s["who"] == "Kṛṣṇa to Arjuna"
    from ananta.guide.kb import get_kb
    notes = get_kb().notes_for("bhagavad-gita", "2.47")
    if any(n.get("context") for n in notes):
        ctx = next(n["context"] for n in notes if n.get("context"))
        assert s["context"] == " ".join(ctx.split()) and ctx.startswith(s["moment"].rstrip("…").strip()[:40])
    c = U.card_setting({"work_id": "bhagavad-gita", "pids": ["bhagavad-gita.cm.en.shankara-mahadeva-sastri:2.47"],
                        "verse_speakers": kr})
    assert c["who"].startswith("A commentary on words of Kṛṣṇa")
    # an override note from speakers.json is used as written
    o = U.card_setting({"work_id": "x-unknown", "pids": ["x:1"], "speakers": [
        {"name": "Duryodhana", "addressee": "Droṇa", "note": "Duryodhana's words to Droṇa, as reported by Sañjaya"}]})
    assert o["who"] == "Duryodhana's words to Droṇa, as reported by Sañjaya" and o["moment"] is None
    # nothing known: no line at all (never invented)
    assert U.card_setting({"work_id": "x-unknown", "pids": ["x:1"]}) is None
    card = {"work_id": "x-unknown", "pids": ["x:1"]}
    assert "setting" not in U.add_setting(card)


# ----------------------------------------------------------------------------------------------- browser logic
@pytest.mark.skipif(NODE is None, reason="node is not installed")
def test_wellbeing_logic_in_node():
    script = """
import * as W from '%s';
const out = {};
out.practice = W.findPractice('It sounds hard.\\n\\nOne small practice for this week: each morning, write down the one thing in your hands today. Then do it.\\n\\nWhat feels heaviest?');
out.none = W.findPractice('Krishna tells Arjuna to act [1]. What part feels heaviest?');
out.tryThis = W.findPractice('Tonight, before you sleep, try writing a letter to your father that you will not send [2].');
out.question = W.findPractice('Would you like to try a practice for this week?');
out.crisisSkip = W.findPractice('One small practice: breathe slowly.', { crisis: true });
const t0 = Date.UTC(2026, 11, 5, 10, 0);
out.short = W.restNote({ startedAt: t0, now: t0 + 20 * 60e3, turns: 4, hour: 14 });
out.long = W.restNote({ startedAt: t0, now: t0 + 95 * 60e3, turns: 9, hour: 14 });
out.many = W.restNote({ startedAt: t0, now: t0 + 30 * 60e3, turns: 26, hour: 14 });
out.late = W.restNote({ startedAt: t0, now: t0 + 35 * 60e3, turns: 5, hour: 2 });
out.lateShort = W.restNote({ startedAt: t0, now: t0 + 5 * 60e3, turns: 1, hour: 2 });
out.starters = W.STARTERS;
out.stances = W.STANCES;
console.log(JSON.stringify(out));
""" % (ROOT / "web" / "assets" / "wellbeing.js").as_uri()
    r = subprocess.run([NODE, "--input-type=module", "-e", script], capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr
    o = json.loads(r.stdout)
    assert o["practice"] == "One small practice for this week: each morning, write down the one thing in your hands today."
    assert o["none"] is None and o["question"] is None and o["crisisSkip"] is None
    assert o["tryThis"].startswith("Tonight, before you sleep, try writing") and "[2]" not in o["tryThis"]
    assert o["short"] is None and o["lateShort"] is None
    for k in ("long", "many", "late"):
        assert o[k] and "streak" not in o[k].lower()
    assert "late" in o["late"].lower()
    # starting points are situations, not quizzes or topics; they never contain a verse
    assert 4 <= len(o["starters"]) <= 8 and all(not s["text"].endswith("?") for s in o["starters"])
    assert [s["id"] for s in o["stances"]] == list(U.STANCES)


# ----------------------------------------------------------------------------------------------- the PWA in Chromium
def _playwright_ok() -> bool:
    if NODE is None:
        return False
    r = subprocess.run([NODE, "-e", "require('playwright')"], capture_output=True, cwd=ROOT)
    return r.returncode == 0


@pytest.mark.skipif(not _playwright_ok(), reason="node + playwright not installed")
def test_pwa_in_headless_chromium(tmp_path):
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    env = {**os.environ, "PYTHONPATH": str(ROOT)}
    srv = subprocess.Popen([sys.executable, str(ROOT / "tests" / "ui_harness.py"), "--port", str(port),
                            "--home", str(tmp_path / "home"), "--memory"], env=env,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    try:
        deadline = time.time() + 60
        while time.time() < deadline:
            try:
                socket.create_connection(("127.0.0.1", port), timeout=1).close()
                break
            except OSError:
                time.sleep(0.3)
        r = subprocess.run([NODE, str(ROOT / "tests" / "ui_check.mjs"), f"http://127.0.0.1:{port}"],
                           capture_output=True, text=True, timeout=300, cwd=ROOT)
        assert r.returncode == 0, r.stdout[-4000:] + r.stderr[-2000:]
        assert "ALL OK" in r.stdout
    finally:
        srv.terminate()
        srv.wait(10)
