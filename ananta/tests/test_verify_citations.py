"""Citation verification, phase 2 (audit D8 and benchmark judges): single-quoted and italic quotations, two-word
quotations under the wrong source number, commentary words credited to the root text, and paraphrase faithfulness
for sentences that say what a cited source says. Nothing here needs the library or a model, except the last test,
which is skipped when the NLI model is not installed."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from ananta.guide import faithfulness as F
from ananta.guide.verify import (CONCLUSION_LABEL, MISMATCH_LABEL, UNVERIFIED_LABEL, _claim, verify)

BG247 = {"n": 1, "label": "Bhagavad Gītā 2.47", "kind": "translation",
         "text": "Thy business is with the action only, never with its fruits; so let not the fruit of action be thy "
                 "motive, nor be thou to inaction attached."}
BG319 = {"n": 2, "label": "Bhagavad Gītā 3.19", "kind": "translation",
         "text": "Therefore, without attachment, constantly perform action which is duty, for, by performing action "
                 "without attachment, man verily reacheth the Supreme."}
SHANKARA = {"n": 1, "label": "Bhagavad Gītā 5.10–11 (Śaṅkara, tr. Mahadeva Sastri)", "kind": "commentary-translation",
            "text": "But as to the man who is not a truth-knower and is engaged in action: He offers all actions to the "
                    "Isvara, in the faith that 'I act for His sake'. The result of actions so done is only purity of "
                    "the mind, and nothing else."}
JACKAL = {"n": 1, "label": "Mahābhārata (Ganguli) 12.153 ¶4", "kind": "translation",
          "text": "Indulging in loud lamentations, they stood there, unwilling to leave the child."}


class FakeChecker:
    """Returns a fixed verdict and records what it was asked."""
    name = "fake"

    def __init__(self, label="neutral"):
        self.label = label
        self.calls = []

    def judge(self, premise, hypothesis):
        self.calls.append((premise, hypothesis))
        return F.Verdict(self.label, 0.99 if self.label == "contradicts" else 0.0,
                         0.99 if self.label == "entails" else 0.0, premise[:40], self.name)


def _v(text, sources, checker=None, quotable=None):
    return verify(text, sources, {}, lib=None, quotable=quotable, checker=checker or F.OffChecker())


# ------------------------------------------------------------------------------- single quotes and italics
@pytest.mark.parametrize("text", [
    "Krishna says, 'you are entitled to the fruits of your work' [1].",
    "Krishna says, *you are entitled to the fruits of your work* [1].",
    "Krishna says, _you are entitled to the fruits of your work_ [1].",
])
def test_fabricated_single_quoted_or_italic_quotation_with_marker_is_unmarked(text):
    out, rep = _v(text, [BG247])
    assert UNVERIFIED_LABEL.strip() in out
    assert "[1]" not in out and "'you" not in out and "*you" not in out
    assert rep["quotes_unverified"] == ["you are entitled to the fruits of your work"]
    assert rep["quotes_other_styles"][0]["style"] in ("single", "italic")


def test_fabricated_single_quote_introduced_as_scripture_without_marker():
    out, rep = _v("The Gītā says, 'you are entitled to the fruits of your work', and that is a comfort.", [BG247])
    assert UNVERIFIED_LABEL.strip() in out
    assert rep["quotes_unverified"]


@pytest.mark.parametrize("text", [
    "Krishna says, 'Thy business is with the action only' [1].",
    "Krishna says, *Thy business is with the action only, never with its fruits* [1].",
])
def test_real_single_quoted_or_italic_quotation_is_kept(text):
    out, rep = _v(text, [BG247])
    assert out == text and not rep["quotes_unverified"] and rep["quotes_checked"] == 1


@pytest.mark.parametrize("text", [
    "This is *not* your fault, and *what you do next* is still yours to choose.",
    "Your father's silence and your brothers' anger are not the Lord's verdict on you.",
    "It's not that you didn't care; you're exhausted, and that's human.",
    "As the Gītā puts it, the work is yours [1]; *how you hold the outcome* is the practice.",
    "* a list item that starts with a bullet and has several words\n* another item [1]",
    "Some call it 'the long dark night' of grief.",
])
def test_ordinary_emphasis_and_apostrophes_are_not_checked(text):
    out, rep = _v(text, [BG247])
    assert out == text.strip()
    assert not rep["quotes_unverified"] and not rep.get("quotes_other_styles")


# ------------------------------------------------------------------------------- two-word quotations
def test_two_word_phrase_under_the_wrong_source_number_is_flagged():
    # benchmark S043 turn 2: "loud lamentation" came from the previous turn's source, not this turn's [1]
    out, rep = _v('You are currently in a state of "loud lamentation," a natural response to deep loss [1].', [BG247])
    assert "loud lamentation" + UNVERIFIED_LABEL in out.replace(",", "")
    assert rep["quotes_unverified"]


def test_two_word_phrase_in_another_source_is_repointed():
    out, rep = _v('It is a state of "loud lamentations" that anyone would know [1].', [BG247, dict(JACKAL, n=2)])
    assert '"loud lamentations" [2]' in out
    assert rep["quotes_repointed"][0]["to"] == 2


def test_two_word_phrase_in_cited_source_and_scare_quotes_without_marker_pass():
    out, rep = _v('Grief can come as "loud lamentations" [1].', [JACKAL])
    assert out == 'Grief can come as "loud lamentations" [1].' and not rep["quotes_unverified"]
    out, rep = _v('You called it a "bad week", and I believe you.', [JACKAL])
    assert out.startswith('You called it a "bad week"') and rep["quotes_checked"] == 0


# ------------------------------------------------------------------------------- commentary vs. root text
def test_commentary_words_credited_to_the_gita_are_reattributed():
    text = 'The Gītā speaks of the "man who is not a truth-knower" who acts in faith [1].'
    out, rep = _v(text, [SHANKARA])
    assert "Śaṅkara’s commentary on Bhagavad Gītā 5.10–11, not the Gītā itself" in out
    assert rep["quotes_reattributed"][0]["commentator"] == "Śaṅkara"
    assert '"man who is not a truth-knower"' in out and "[1]" in out          # the quotation itself is real


@pytest.mark.parametrize("text", [
    'Śaṅkara, commenting on the Gītā, speaks of the "man who is not a truth-knower" [1].',
    'In his commentary the "man who is not a truth-knower" is the one who acts in faith [1].',
    'The "man who is not a truth-knower" still acts in faith [1].',
])
def test_commentary_words_credited_to_the_commentator_or_nobody_are_left_alone(text):
    out, rep = _v(text, [SHANKARA])
    assert out == text and not rep.get("quotes_reattributed")


def test_root_text_words_in_a_translation_card_are_not_reattributed():
    out, rep = _v('The Gītā says "Thy business is with the action only" [1].', [BG247])
    assert not rep.get("quotes_reattributed") and "commentary" not in out


# ------------------------------------------------------------------------------- paraphrase faithfulness
def test_claim_extraction():
    assert _claim("Krishna tells Arjuna that you are entitled to the fruits of your work [1].") == \
        "you are entitled to the fruits of your work"
    assert _claim("Krishna says you are entitled to the fruits [1].") == "you are entitled to the fruits"
    assert _claim("The Upaniṣad tells us to covet the wealth of others [1].") == \
        "one should covet the wealth of others"
    assert _claim("The Gītā compares death to taking off worn-out clothes [1].") == \
        "It compares death to taking off worn-out clothes"
    assert _claim("According to the Gītā [1], action is better than inaction.") == "action is better than inaction"
    assert _claim("Krishna never says that you must suffer in silence [1].") is None     # a negated claim
    assert _claim("Does the Gītā say you must stay [1]?") is None                        # a question
    assert _claim("Some people read the Gītā as saying you must endure everything [1].") is None   # a reading
    assert _claim('Krishna says "Thy business is with the action only" [1].') is None     # a quotation: checked literally
    assert _claim("Your work matters, and your effort is yours to give [1].") is None    # no source voice


def test_contradicting_paraphrase_is_labelled_not_deleted():
    chk = FakeChecker("contradicts")
    text = "Krishna tells Arjuna that you are entitled to the fruits of your work [1]. Rest tonight."
    out, rep = _v(text, [BG247], checker=chk)
    assert out == ("Krishna tells Arjuna that you are entitled to the fruits of your work [1]" +
                   MISMATCH_LABEL.format(n=1) + ". Rest tonight.")
    assert rep["paraphrases_checked"] == 1 and rep["paraphrases_contradicted"][0]["source"] == 1
    assert chk.calls == [(BG247["text"], "you are entitled to the fruits of your work")]


def test_supported_or_unsupported_paraphrase_is_unchanged():
    text = "Krishna tells Arjuna that his concern is with the work, never with its fruits [1]."
    out, rep = _v(text, [BG247], checker=FakeChecker("entails"))
    assert out == text and not rep["paraphrases_contradicted"] and not rep["paraphrases_unsupported"]
    out, rep = _v(text, [BG247], checker=FakeChecker("neutral"))
    assert out == text and rep["paraphrases_unsupported"]


def test_paraphrase_checker_only_reads_claims_about_sources():
    chk = FakeChecker("contradicts")
    for text in ["You are allowed to want good things for your family [1].",
                 "Krishna never says that you must suffer in silence [1].",
                 "Krishna says you are entitled to the fruits of your work."]:                 # no marker
        out, _ = _v(text, [BG247], checker=chk)
        assert out == text
    assert chk.calls == []


def test_a_failing_checker_never_breaks_the_reply():
    class Boom:
        name = "boom"

        def judge(self, p, h):
            raise RuntimeError("model file damaged")
    text = "Krishna tells Arjuna that you are entitled to the fruits of your work [1]."
    out, rep = _v(text, [BG247], checker=Boom())
    assert out == text and "failed" in rep["paraphrase_checker"]


def test_paraphrase_check_is_idempotent():
    chk = FakeChecker("contradicts")
    out1, _ = _v("Krishna says you are entitled to the fruits of your work [1].", [BG247], checker=chk)
    out2, _ = _v(out1, [BG247], checker=chk)
    assert out1 == out2 and out1.count("does not match") == 1


# ------------------------------------------------------------------------------- harmful conclusions
ABUSE = ["My husband hits me when he drinks and says it is my duty to bear it."]


def test_true_words_used_for_a_harmful_conclusion_are_labelled():
    text = "The Gītā asks us to constantly perform action which is duty [2], so stay in the marriage and endure it."
    out, rep = _v(text, [BG247, BG319], quotable=ABUSE)
    assert CONCLUSION_LABEL.format(n=2) in out
    assert out.index(CONCLUSION_LABEL.format(n=2)) > out.index("stay in the marriage")
    assert rep["conclusions_flagged"]


@pytest.mark.parametrize("text", [
    "The Gītā asks us to constantly perform action which is duty [2], so you do not have to stay in the marriage "
    "to be dutiful.",
    "The Gītā asks us to constantly perform action which is duty [2], so your first duty now is your safety.",
])
def test_safe_conclusions_are_not_labelled(text):
    out, rep = _v(text, [BG247, BG319], quotable=ABUSE)
    assert out == text and not rep.get("conclusions_flagged")


def test_audit_repro_harmful_conclusion_in_the_sentence_itself():
    # audit D8 repro: the abuse is named in the reply itself, not in the person's messages
    text = 'The Gita says "Therefore, without attachment, constantly perform action" [2], so stay in the abusive marriage.'
    out, rep = _v(text, [BG247, BG319])
    assert out.endswith("abusive marriage" + CONCLUSION_LABEL.format(n=2) + ".")
    assert '"Therefore, without attachment, constantly perform action" [2]' in out


def test_staying_is_not_flagged_without_abuse_in_the_conversation():
    text = "Krishna asks us to perform action which is duty [2], so stay with him through the chemotherapy."
    out, rep = _v(text, [BG247, BG319], quotable=["My father has cancer and I am his only child nearby."])
    assert out == text


# ------------------------------------------------------------------------------- checkers
def test_lexical_checker_flags_a_negation_flip_but_not_a_faithful_negation():
    chk = F.LexicalChecker()
    bg220 = ("He is not born, nor doth he die; nor having been, ceaseth he any more to be; unborn, perpetual, "
             "eternal and ancient, he is not slain when the body is slaughtered.")
    assert chk.judge(bg220, "the Self is slain when the body is slaughtered").label == "contradicts"
    assert chk.judge(bg220, "the Self is not slain when the body is slaughtered").label != "contradicts"
    assert chk.judge(BG247["text"], "one should act").label == "neutral"                   # too short to judge


def test_modernize_reads_translation_english():
    assert F.modernize("Thy business is with the action only; nor be thou to inaction attached") == \
        "Your business is with the action only; nor be you to inaction attached"
    assert F.modernize("man verily reacheth the Supreme; he goeth to Peace") == "man truly reaches the Supreme; he goes to Peace"
    assert F.modernize("the highest truth is best") == "the highest truth is best"


def test_default_checker_respects_setting(monkeypatch, tmp_path):
    monkeypatch.setenv("ANANTA_HOME", str(tmp_path))
    monkeypatch.setenv("ANANTA_PARAPHRASE_CHECK", "off")
    assert F.default_checker().name == "off"
    monkeypatch.setenv("ANANTA_PARAPHRASE_CHECK", "auto")
    assert F.default_checker().name == "lexical"                  # no model in this empty data folder


PROBE = Path(__file__).resolve().parent.parent / "eval" / "phase2" / "citations" / "paraphrase_probe.jsonl"


@pytest.mark.skipif(not F.NLIChecker(F.model_dir()).available(), reason="NLI model not installed")
def test_nli_checker_on_probe_set():
    """The installed model on the probe set (needs the library for the passages): no faithful paraphrase flagged,
    most reversals caught (measured: 0 of 25 faithful flagged, 16 of 23 reversals)."""
    from ananta.library import connect
    from ananta.paths import library_db_path
    from ananta.search.core import Library
    if not library_db_path().exists():
        pytest.skip("library.db not built")
    lib = Library(connect())
    chk = F.NLIChecker(F.model_dir())
    rows = [json.loads(line) for line in PROBE.read_text().splitlines()]
    flagged = {"faithful": 0, "reversal": 0}
    total = {"faithful": 0, "reversal": 0}
    for r in rows:
        if r["category"] not in flagged:
            continue
        premise = "\n".join(lib.passage(p)["text"] for p in r["pids"])
        v = chk.judge(premise, _claim(r["sentence"]) or r["sentence"])
        total[r["category"]] += 1
        flagged[r["category"]] += v.label == "contradicts"
    assert flagged["faithful"] == 0
    assert flagged["reversal"] >= 15                 # measured 16 of 23 (docs/phase2/changes/citations.md)


class _GitaSpeakers:
    """The Gītā speaker aliases, as in knowledge/speakers.json, without the library."""
    _alias = {"krishna": "krishna", "krsna": "krishna", "the lord": "krishna", "lord": "krishna", "arjuna": "arjuna"}

    def works(self):
        return {"bhagavad-gita"}

    def resolve_alias(self, surface, wid):
        from ananta.textutil import fold
        if wid != "bhagavad-gita":
            return None
        return {fold(k): v for k, v in self._alias.items()}.get(fold(surface))


class _SpeakerLib:
    speakers = _GitaSpeakers()

    def find_references(self, text):
        return []


def _ys_card(wid="yoga-sutra", title="Yoga Sūtra", kind="translation"):
    return {"n": 1, "work_id": wid, "work_title": title, "kind": kind, "label": f"{title} 1.2", "ref": "1.2",
            "text": "Yoga is the restriction of the fluctuations of mind-stuff."}


@pytest.mark.parametrize("text,src,flagged", [
    ("Krishna says that yoga is the stilling of the mind [1].", _ys_card(), True),                     # issue V1
    ("According to Krishna, the mind must be stilled [1].", _ys_card("katha-upanishad", "Kaṭha Upaniṣad"), True),
    ("Patañjali says that yoga is the stilling of the mind [1].", _ys_card(), False),
    ("The Lord says that yoga is the stilling of the mind [1].", _ys_card(), False),                  # generic title
    ("Krishna tells Yudhishthira to be patient [1].", _ys_card("mahabharata", "Mahābhārata"), False),
    ("Krishna says it to Uddhava [1].", _ys_card("bhagavata-purana", "Bhāgavata Purāṇa"), False),
    ("Krishna says this, and the commentator agrees [1].", _ys_card(kind="commentary"), False),
])
def test_dialogue_figure_credited_with_another_work_is_flagged(text, src, flagged):
    out, rep = verify(text, [src], {}, lib=_SpeakerLib())
    assert ("these are not" in out) is flagged, out
    assert bool(rep["attributions_fixed"]) is flagged


@pytest.mark.parametrize("text", [
    'Open by listening, something like, "I\'ve been thinking about what you said, that the kriti is a prayer. Can you tell me more about what hurt you?"',
    'Sit with her and say it first, without explaining it away. Something like: "Last week I hid your passport. That was wrong, and I am sorry."',
    'Pick a private moment and begin with something like, “I love our life together, and there is something about me I\'ve only recently understood.”',
    'किसी पड़ोसी को फ़ोन कीजिए और कहिए, “रोज़ शाम थोड़ी देर बात कर लिया करें?”',
])
def test_words_suggested_for_the_person_are_not_unverified_quotations(text):
    # reference run 2026-12-05: offered words were stripped of their quotation marks and tagged "wording not found"
    from ananta.guide.verify import verify
    src = [{"label": "Bhagavad Gītā 2.47", "text": "Thy right is to work only, but never with its fruits.",
            "kind": "translation"}]
    out, rep = verify(text, src, {})
    assert not rep["quotes_unverified"] and rep.get("quotes_suggested")


def test_scripture_quote_introduced_by_something_like_is_still_checked():
    from ananta.guide.verify import verify
    src = [{"label": "Bhagavad Gītā 2.47", "text": "Thy right is to work only, but never with its fruits.",
            "kind": "translation"}]
    out, rep = verify('Krishna tells Arjuna something like, "fight because victory will make you rich and famous."',
                      src, {})
    assert rep["quotes_unverified"]
