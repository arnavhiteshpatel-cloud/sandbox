"""Browser-side voice logic, run in Node with stubbed browser APIs (skipped when `node` is not installed).

Covers web/assets/audio.js: voice-activity / end-of-speech / barge-in detection, and the streamed speech player
(plain sentences spoken from the draft, the gate closing at scripture, the verified reply resuming without
repeating). Plans come from the real ananta.voice.tts.plan_speech, so the client is tested against the server's
actual chunking.

    PYTHONPATH=. python -m pytest -q tests/test_voice_js.py
"""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

from ananta.voice import tts as T

NODE = shutil.which("node")
pytestmark = pytest.mark.skipif(NODE is None, reason="node is not installed")
ASSETS = Path(__file__).resolve().parent.parent / "web" / "assets"

STUBS = {
    "api.js": """
export const calls = [];
export let table = {};
export function setTable(t) { table = t; }
export async function post(url, body) {
  calls.push({ url, body });
  if (url !== '/api/tts/split') throw new Error('unexpected ' + url);
  const plan = table[JSON.stringify([body.text, !!body.partial])];
  if (!plan) throw new Error('no plan for ' + JSON.stringify(body.text).slice(0, 80));
  let at = 0;
  for (const s of body.spoken || []) { if (plan[at] && plan[at].text === s) at++; else break; }
  return { chunks: plan.map((c) => c.text), plan, resume_at: at };
}
export async function apiRaw(url, opts) {
  calls.push({ url, body: opts.body });
  return { blob: async () => ({ text: opts.body.text }) };
}
""",
    "store.js": """
export const state = { settings: { tts_speed: 1, tts_voice: 'af_heart' } };
export const prefsValue = {};
export function prefs() { return prefsValue; }
export async function voiceStatus() { return {}; }
""",
    "ui.js": "export function h() { return {}; }\n",
    "names.js": "export const STT_LANGUAGES = [];\n",
}

HARNESS = r"""
import { VoiceActivity, EndOfSpeech, BargeIn, SpeechPlayer } from './audio.js';
import { calls, setTable } from './api.js';

const played = [];
globalThis.URL.createObjectURL = (b) => 'u:' + b.text;
globalThis.URL.revokeObjectURL = () => {};
globalThis.Audio = class {
  constructor() { this.handlers = {}; this.playbackRate = 1; }
  addEventListener(n, f) { this.handlers[n] = f; }
  play() {
    if (String(this.src).startsWith('u:')) {
      played.push(this.src.slice(2));
      setTimeout(() => this.handlers.ended && this.handlers.ended(), 5);
    }
    return Promise.resolve();
  }
  pause() {}
};
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const out = {};

// ---- voice activity + end of speech: 1 s of room noise, 0.6 s of speech, then quiet
{
  const vad = new VoiceActivity(); const eos = new EndOfSpeech({ silenceSec: 1.5 });
  let t = 0, ended = null;
  const feed = (rms, ms) => { for (let i = 0; i < ms; i += 50) { t += 50; const r = eos.frame(vad.frame(rms, 50), 50); if (r && ended === null) ended = [r, t]; } };
  feed(0.005, 1000); feed(0.08, 600); feed(0.006, 2000);
  out.eos = ended;
}
// a cough (100 ms) is not a turn; nobody speaking for idleSec gives up
{
  const vad = new VoiceActivity(); const eos = new EndOfSpeech({ silenceSec: 1, idleSec: 3 });
  let t = 0, ended = null;
  const feed = (rms, ms) => { for (let i = 0; i < ms; i += 50) { t += 50; const r = eos.frame(vad.frame(rms, 50), 50); if (r && ended === null) ended = [r, t]; } };
  feed(0.005, 1000); feed(0.09, 100); feed(0.005, 2500);
  out.cough = ended;
}
// barge-in needs sustained speech; echo is held to a higher bar while Ananta speaks
{
  const b = new BargeIn();
  const seq = (frames) => frames.map((s) => b.frame(s, 50)).filter(Boolean);
  out.bargeShort = seq([true, true, false, false, false, false, false, false, false, false]);
  out.bargeLong = seq([true, true, true, false, true, true, true, true]);
  const vad = new VoiceActivity();
  for (let i = 0; i < 20; i++) vad.frame(0.006, 50);
  out.echoPlain = vad.frame(0.03, 50, 1);
  out.echoBoosted = vad.frame(0.03, 50, 2);
}

// ---- streamed speech
setTable(TABLE);
async function stream(drafts, final) {
  played.length = 0; calls.length = 0;
  const p = new SpeechPlayer();
  const states = [];
  p.on((e) => states.push(e.state));
  p.startStream({ owner: 'voice' });
  for (const d of drafts) { p.streamDraft(d); await sleep(380); }
  const earlyPlayed = played.length;
  await p.streamFinal(final);
  for (let i = 0; i < 200 && p.state !== 'ended'; i++) await sleep(10);
  const ttsBodies = calls.filter((c) => c.url === '/api/tts').map((c) => c.body);
  return { played: [...played], earlyPlayed, states, ttsBodies, endState: p.state };
}
out.stream = await stream(DRAFTS, FINAL);
out.changed = await stream(DRAFTS.slice(0, 2), FINAL_CHANGED);
console.log(JSON.stringify(out));
"""

REPLY = """I can hear how heavy this has been for you. Caring for your father while holding down your work, and \
feeling that nothing you do is enough, is exhausting.

In the Gita, Krishna tells Arjuna, "You have a right to your actions alone, never to their fruits" [1]. Rest \
in that for a moment.

What would it look like, this week, to do one small thing for him?"""


def _run(tmp_path: Path) -> dict:
    d = tmp_path / "js"
    d.mkdir()
    shutil.copy(ASSETS / "audio.js", d / "audio.js")
    for name, src in STUBS.items():
        (d / name).write_text(src, encoding="utf-8")
    cut1 = REPLY.index("Caring") + 6
    cut2 = REPLY.index('"You have') + 9
    cut3 = REPLY.index("Rest") + 4
    drafts = [REPLY[:cut1], REPLY[:cut2], REPLY[:cut3]]
    changed = REPLY.replace("Caring for your father", "Looking after your father")
    table = {}
    for text, partial in [(x, True) for x in drafts] + [(REPLY, False), (changed, False)]:
        key = json.dumps([text, partial], ensure_ascii=False, separators=(",", ":"))     # as JSON.stringify
        table[key] = T.plan_speech(text, partial=partial)
    js = (HARNESS.replace("TABLE", json.dumps(table, ensure_ascii=False))
          .replace("DRAFTS", json.dumps(drafts, ensure_ascii=False))
          .replace("FINAL_CHANGED", json.dumps(changed, ensure_ascii=False))
          .replace("FINAL", json.dumps(REPLY, ensure_ascii=False)))
    (d / "harness.mjs").write_text(js, encoding="utf-8")
    r = subprocess.run([NODE, str(d / "harness.mjs")], capture_output=True, text=True, timeout=60, cwd=d)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout.strip().splitlines()[-1])


@pytest.fixture(scope="module")
def res(tmp_path_factory):
    return _run(tmp_path_factory.mktemp("voicejs"))


def test_end_of_speech_after_the_chosen_silence(res):
    kind, t = res["eos"]
    assert kind == "end" and 1600 + 1500 <= t <= 1600 + 1500 + 100


def test_a_cough_is_not_a_turn_and_silence_gives_up(res):
    assert res["cough"] == ["idle", 3000]


def test_barge_in_needs_sustained_speech(res):
    assert res["bargeShort"] == ["onset", "cancel"]
    assert res["bargeLong"] == ["onset", "confirm"]
    assert res["echoPlain"] is True and res["echoBoosted"] is False


def test_plain_sentences_speak_from_the_draft_and_the_rest_follows_once(res):
    s = res["stream"]
    final = [c["text"] for c in T.plan_speech(REPLY)]
    assert s["played"] == final                       # every chunk exactly once, in order
    assert s["earlyPlayed"] >= 2                      # the opening sentences were spoken before the final reply
    assert final[s["earlyPlayed"]] == "In the Gita, Krishna tells Arjuna"    # the gate closed at scripture
    assert "waiting" in s["states"] and s["endState"] == "ended"
    verse = next(b for b in s["ttsBodies"] if b["text"].startswith("You have a right"))
    assert verse["style"] == "verse" and verse["pause_ms"] == T.PAUSE_MS["after_verse"]


def test_a_sentence_changed_by_verification_is_spoken_in_its_verified_form(res):
    s = res["changed"]
    assert s["played"][0] == "I can hear how heavy this has been for you."
    assert any(p.startswith("Looking after your father") for p in s["played"])
    assert s["played"][-1] == "What would it look like, this week, to do one small thing for him?"
