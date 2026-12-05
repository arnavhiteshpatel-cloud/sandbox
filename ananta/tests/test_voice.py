"""Voice: what is spoken, how it is paced, and when it may start.

Text-side tests (pronunciation lexicon, verse references, speech planning, pauses, early-speech gate) need no
model. Kokoro is never loaded here: synthesis is exercised through a fake backend.

    PYTHONPATH=. python -m pytest -q tests/test_voice.py
"""
from __future__ import annotations

import io
import wave

import pytest

from ananta.voice import tts as T


# ----------------------------------------------------------------------------------------------- references
@pytest.mark.parametrize("src, want", [
    ("BG 2.47", "Bhagavad Gita, chapter two, verse forty-seven"),
    ("Bhagavad Gītā 18:66", "Bhagavad Gita, chapter eighteen, verse sixty-six"),
    ("Gita 2.47-48", "Gita, chapter two, verse forty-seven to forty-eight"),
    ("Kaṭha Upaniṣad 1.2.20", "Kaṭha Upaniṣad, chapter one, section two, verse twenty"),
    ("RV 10.129.1", "Rig Veda, mandala ten, hymn one hundred and twenty-nine, verse one"),
    ("verse 2.47", "verse forty-seven of chapter two"),
    ("In 2.47, Krishna", "In chapter two, verse forty-seven, Krishna"),
    ("(see 18.66)", "(see chapter eighteen, verse sixty-six)"),
])
def test_verse_references_are_spoken_as_chapter_and_verse(src, want):
    assert T.expand_references(src) == want


@pytest.mark.parametrize("src", ["It took 2.5 hours.", "in 3.5 years", "about 2.47 percent", "version 1.2 of it"])
def test_decimals_are_not_taken_for_verse_references(src):
    assert T.expand_references(src) == src


def test_number_words():
    assert [T.number_words(n) for n in (0, 7, 18, 40, 47, 100, 129, 700)] == [
        "zero", "seven", "eighteen", "forty", "forty-seven", "one hundred", "one hundred and twenty-nine",
        "seven hundred"]


def test_brackets_markers_and_markdown_are_not_read_aloud():
    s = T.speech_text("**Kṛṣṇa** tells Arjuna (BG 2.47) that *dharma* matters [1][N2]. See [this](http://x.y).")
    assert s == ("Krishna tells Arjuna, Bhagavad Gita, chapter two, verse forty-seven, that dharma matters. "
                 "See this.")
    for ch in "*[]()#_":
        assert ch not in s


# ----------------------------------------------------------------------------------------------- lexicon
@pytest.mark.parametrize("src, want", [
    ("Kṛṣṇa", "Krishna"), ("Bhagavad Gītā", "Bhagavad Geeta"), ("Upaniṣad", "Upanishad"), ("ātman", "Atman"),
    ("Ātman", "Atman"), ("Yudhiṣṭhira", "Yudhishthira"), ("Droṇa", "Drona"), ("śraddhā", "shraddha"),
    ("rājadharma", "raja dharma"), ("karmayoga", "karma yoga"), ("phaleṣu", "paleshu"),
    ("sthitaprajña", "sthitapragya"),
])
def test_iast_and_compounds_become_speakable(src, want):
    assert T.apply_lexicon(src) == want


def test_lexicon_is_idempotent_and_leaves_english_alone():
    s = "Kṛṣṇa’s rājadharma, the ātman and karmayoga; though the adhesive held."
    once = T.apply_lexicon(s)
    assert T.apply_lexicon(once) == once
    assert "adhesive" in once and "though" in once           # no respelling of ordinary English words
    assert not any(ch in once for ch in T._IAST_CHARS)


def test_every_phoneme_override_uses_known_ipa_symbols():
    # Kokoro's vocabulary: an unknown symbol would be dropped silently.
    kokoro_onnx = pytest.importorskip("kokoro_onnx")
    import json
    from pathlib import Path
    cfg = Path(kokoro_onnx.__file__).with_name("config.json")
    if not cfg.is_file():
        pytest.skip("kokoro_onnx ships no config.json")
    allowed = set(json.loads(cfg.read_text(encoding="utf-8"))["vocab"]) | {" "}
    bad = {w: [c for c in ipa if c not in allowed] for w, ipa in T.KOKORO_IPA.items()}
    assert not {w: b for w, b in bad.items() if b}


def test_iast_sanskrit_verse_is_recited_in_devanagari():
    assert T.is_iast_sanskrit("karmaṇy evādhikāras te mā phaleṣu kadācana")
    assert not T.is_iast_sanskrit("You have a right to your actions alone, says Kṛṣṇa to Arjuna")
    assert not T.is_iast_sanskrit("Om")
    pytest.importorskip("indic_transliteration")
    assert T.iast_to_devanagari("mā phaleṣu kadācana") == "मा फलेषु कदाचन"


# ----------------------------------------------------------------------------------------------- planning
REPLY = """I can hear how heavy this has been for you. Caring for your father while holding down your work, and \
feeling that nothing you do is enough, is exhausting.

In the Gita, Krishna tells Arjuna, "You have a right to your actions alone, never to their fruits" [1]. This is \
not a call to stop caring (see 2.47); it is an invitation to put down what you cannot control.

> karmaṇy evādhikāras te mā phaleṣu kadācana

What would it look like, this week, to do one small thing for him without asking whether it is enough? \
You said "I am tired of everything" (these are your words, not the scripture's)."""


def test_plan_marks_quoted_scripture_and_paces_it():
    plan = T.plan_speech(REPLY)
    texts = [c["text"] for c in plan]
    kinds = {c["text"]: c["kind"] for c in plan}
    assert kinds["You have a right to your actions alone, never to their fruits"] == "verse"
    assert kinds["karmaṇy evādhikāras te mā phaleṣu kadācana"] == "verse"     # blockquote
    lead = texts.index("In the Gita, Krishna tells Arjuna")
    assert plan[lead]["pause_ms"] >= T.PAUSE_MS["before_verse"]              # a breath before the quotation
    assert plan[lead + 1]["pause_ms"] >= T.PAUSE_MS["after_verse"]           # and space after it
    # the person's own words, quoted back, are not read as scripture
    assert all(c["kind"] == "speech" for c in plan if "tired of everything" in c["text"])
    # a paragraph break is a longer pause than a sentence break
    first_para_end = next(c for c in plan if c["text"].endswith("is exhausting."))
    assert first_para_end["pause_ms"] == T.PAUSE_MS["paragraph"] > T.PAUSE_MS["sentence"]
    assert plan[-1]["pause_ms"] == 0
    assert not any("[" in t or ">" in t for t in texts)
    assert not any('"' in c["text"] for c in plan if c["kind"] == "verse")


def test_only_plain_sentences_may_be_spoken_before_verification():
    early = {c["text"]: c["early_ok"] for c in T.plan_speech(REPLY)}
    assert early["I can hear how heavy this has been for you."]
    assert not early["In the Gita, Krishna tells Arjuna"]                     # names scripture
    assert not early["You have a right to your actions alone, never to their fruits"]
    assert not any(ok for t, ok in early.items() if "2.47" in t)              # a reference
    assert not any(ok for t, ok in early.items() if "tired of everything" in t)   # a quotation


def test_a_long_first_sentence_is_split_so_speech_starts_sooner():
    plan = T.plan_speech("Caring for your father while holding down your work, and feeling that nothing you do "
                         "is ever enough, is exhausting in a way few people around you can see. Rest.")
    assert len(plan[0]["text"]) <= T._FIRST_CHUNK_MAX
    assert plan[0]["pause_ms"] == T.PAUSE_MS["clause"]


def test_partial_plans_are_prefix_stable():
    """Chunks released from a growing draft never change as more text arrives, and match the final plan."""
    final = T.plan_speech(REPLY)
    seen: list[str] = []
    for n in range(10, len(REPLY) + 1, 7):
        part = T.plan_speech(REPLY[:n], partial=True)
        texts = [c["text"] for c in part]
        assert texts[:len(seen)] == seen, n
        seen = texts
        assert [c["text"] for c in final[:len(texts)]] == texts, n
    assert seen and len(seen) < len(final)                     # the last sentence is always withheld


def test_partial_withholds_the_unfinished_sentence():
    assert T.plan_speech("I can hear how heavy this has been", partial=True) == []
    out = T.plan_speech("I can hear how heavy this has been for you. And it", partial=True)
    assert [c["text"] for c in out] == ["I can hear how heavy this has been for you."]


def test_resume_index_skips_what_the_draft_already_said():
    plan = T.plan_speech(REPLY)
    spoken = [plan[0]["text"], plan[1]["text"]]
    assert T.resume_index(spoken, plan) == 2
    assert T.resume_index([plan[0]["text"].upper().rstrip(".")], plan) == 1          # loose comparison
    # verification changed the second sentence: speak its verified wording again
    assert T.resume_index([plan[0]["text"], "Something else entirely."], plan) == 1
    assert T.resume_index([], plan) == 0


def test_split_for_speech_is_the_plan_texts():
    assert T.split_for_speech(REPLY) == [c["text"] for c in T.plan_speech(REPLY)]
    assert T.split_for_speech("") == []
    assert T.split_for_speech("Dr. Rao met Mr. Shah. They talked.") == ["Dr. Rao met Mr. Shah. They talked."]


def test_quoted_verse_spanning_sentences_stays_whole():
    plan = T.plan_speech('Krishna says, "Do your work. Let go of the fruit." [2] Then he is silent.')
    assert [c["kind"] for c in plan].count("verse") == 1
    assert next(c for c in plan if c["kind"] == "verse")["text"] == "Do your work. Let go of the fruit."


# ----------------------------------------------------------------------------------------------- synthesis
def _wav(seconds: float, sr: int = 24000) -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(b"\x01\x00" * int(sr * seconds))
    return buf.getvalue()


def _seconds(wav_bytes: bytes) -> float:
    with wave.open(io.BytesIO(wav_bytes)) as w:
        return w.getnframes() / w.getframerate()


def test_append_silence():
    out = T.append_silence(_wav(1.0), 500)
    assert abs(_seconds(out) - 1.5) < 1e-3
    assert T.append_silence(_wav(1.0), 0) == _wav(1.0)
    assert T.append_silence(b"not a wav", 300) == b"not a wav"


class _FakeBackend(T._Backend):
    name = "fake"

    def __init__(self):
        self.calls = []

    def check(self):
        return None

    def synth(self, text, voice, speed):
        self.calls.append((text, voice, round(speed, 3)))
        return _wav(1.0), "audio/wav"


def _fake_tts():
    t = T.TTS("none")
    t._impl = _FakeBackend()
    t.backend = "fake"
    return t


def test_verse_style_is_slower_and_sanskrit_goes_to_devanagari():
    pytest.importorskip("indic_transliteration")
    t = _fake_tts()
    t.synthesize("Do your work.", None, 1.0)
    t.synthesize("Do your work.", None, 1.0, style="verse")
    t.synthesize("mā phaleṣu kadācana", None, 1.0, style="verse")
    (_, _, s1), (_, _, s2), (txt3, _, _) = t._impl.calls
    assert s2 == pytest.approx(s1 * T.VERSE_SPEED, abs=1e-3)
    assert txt3 == "मा फलेषु कदाचन"


def test_pause_ms_sets_the_trailing_silence():
    t = _fake_tts()
    audio, mime = t.synthesize("Hello there.", None, 1.0, pause_ms=760)
    assert mime == "audio/wav" and abs(_seconds(audio) - 1.76) < 1e-3
    audio, _ = t.synthesize("Hello there.", None, 1.0, pause_ms=99999)        # clamped
    assert _seconds(audio) <= 4.0 + 1e-3


def test_recommended_voices_exist_in_the_catalogue():
    assert set(T.RECOMMENDED_VOICES) <= set(T._KOKORO_VOICE_NOTES)
    assert T.DEFAULT_KOKORO_VOICE in T.RECOMMENDED_VOICES


# ----------------------------------------------------------------------------------------------- HTTP
@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("ANANTA_HOME", str(tmp_path))
    from fastapi.testclient import TestClient
    from ananta.server.app import create_app
    from ananta.userdata import UserData
    UserData().set_settings({"embed_backend": "none"})
    return TestClient(create_app())


def test_split_endpoint_returns_plan_and_resume_point(client):
    r = client.post("/api/tts/split", json={"text": REPLY}).json()
    assert r["chunks"] == [c["text"] for c in r["plan"]]
    assert {"text", "kind", "pause_ms", "early_ok"} <= set(r["plan"][0])
    first = r["plan"][0]["text"]
    r2 = client.post("/api/tts/split", json={"text": REPLY, "spoken": [first]}).json()
    assert r2["resume_at"] == 1
    p = client.post("/api/tts/split", json={"text": REPLY[:60], "partial": True}).json()
    assert p["chunks"] == [first]


def test_tts_endpoint_passes_style_and_pause(client):
    seen = []

    class FakeTTS:
        def synthesize(self, text, voice=None, speed=1.0, **kw):
            seen.append(kw)
            return b"RIFF....", "audio/wav"

    client.app.state.ananta.tts = FakeTTS()
    assert client.post("/api/tts", json={"text": "Hello."}).status_code == 200
    client.post("/api/tts", json={"text": "Hello.", "style": "verse", "pause_ms": 520})
    client.post("/api/tts", json={"text": "Hello.", "style": "shout", "pause_ms": "x"})
    assert seen == [{}, {"style": "verse", "pause_ms": 520}, {}]


def test_a_devanagari_verse_in_an_english_reply_is_a_quotation_but_a_hindi_reply_is_not():
    plan = T.plan_speech("Hear this.\n\nकर्मण्येवाधिकारस्ते मा फलेषु कदाचन ॥ ४७ ॥\n\nRest now, and breathe.")
    assert [c["kind"] for c in plan] == ["speech", "verse", "speech"]
    assert "४७" not in plan[1]["text"]                                         # verse number dropped
    hindi = T.plan_speech("मैं समझता हूँ। यह कठिन है।\n\nकर्म करो।")
    assert all(c["kind"] == "speech" for c in hindi)
