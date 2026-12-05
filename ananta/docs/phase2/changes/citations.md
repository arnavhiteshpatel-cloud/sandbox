# Citation verification: phase 2 changes (team CITATION VERIFICATION)

Fixes audit **D8** (`docs/phase2/audit/BASELINE_AUDIT.md`) and two misattributions the benchmark judges reported.
Owner files: `ananta/guide/verify.py`, new `ananta/guide/faithfulness.py`, new `tests/test_verify_citations.py`, new
`eval/phase2/citations/paraphrase_probe.jsonl`. Outside the ownership list (minimal, see the end): `web/assets/render.js`
(the "How this was checked" panel lines for the new report fields).

## 1. What changed

| # | Behaviour | Before | After |
|---|---|---|---|
| 1 | Straight single quotes `'…'`, `*italics*`, `_italics_` (≥ 3 words) | never checked | checked exactly like double quotes **when** a source marker `[n]` follows the span, or the sentence introduces it as scripture's words (`Krishna says, '…'`, a speech verb within 3 words before it plus a scriptural voice). Not found → quotation marks and marker removed, "(wording not found in the sources)" added, as for double quotes. Apostrophes inside words, `**bold**`, list bullets, blockquote lines and spans inside double quotes are excluded. Report: `quotes_other_styles`. |
| 2 | Two-word quotations | never checked (`MIN_QUOTE_WORDS = 3`) | checked when their sentence carries a plain source marker. Benchmark S043 turn 2: `"loud lamentation" … [2]` (a phrase from turn 1's source; numbers restart each turn) is now labelled; S127: `"good manners" … [8]` is re-pointed to [4], which has the words. |
| 3 | Commentary words credited to the root text | passed (judges, S097: Śaṅkara's "man who is not a truth-knower" given as the Gītā's words) | a verified quotation found **only** in commentary cards (`kind` commentary*, or `verse_speakers` without `speakers`), introduced by a root-text name and a claim verb ("The Gītā speaks of", "the Upaniṣad tells us", "In the Gītā, …") and not naming the commentator gets an inline note: `(Śaṅkara’s commentary on Bhagavad Gītā 5.10–11, not the Gītā itself)`. Skipped when the words are also in a translation/original of the same verse (checked through `lib.aligned`, from the card's pids or the reference in its label — "bounden duty" is Mahadeva Sastri's translation of 3.8 as well as Śaṅkara's gloss), and for speaker names (Kṛṣṇa, "the Lord") on cards with `verse_speakers`, which the existing speaker check (step 3) already covers. Report: `quotes_reattributed`. |
| 4 | Paraphrase faithfulness (new step 5) | none | a sentence with a plain marker that says what a source says (scriptural voice/source noun + claim verb, or "According to X, …") is reduced to its claim ("Krishna tells Arjuna that X" → X; "tells us to V" → "one should V"; "compares A to B" → "It compares A to B"), and compared with each cited source by `guide/faithfulness.py`. Skipped: questions, negated claims ("Krishna never says…"), readings ("some people read the Gītā as…"), claims that are a quotation (already checked word for word), non-English sources. If no cited source entails it and one contradicts it: ` (this does not match source [n])` after the sentence's markers. Neutral results are only counted (`paraphrases_unsupported`), never shown inline. Never deletes, never blocks; a checker exception leaves the text unchanged and is noted in `paraphrase_checker`. Report: `paraphrases_checked`, `paraphrases_contradicted` (sentence, claim, source, score, evidence window), `paraphrases_unsupported`, `paraphrase_checker`. |
| 5 | True words used for a harmful conclusion | passed | in a marker sentence, a conclusion (`so/therefore/thus/hence/which means/this means …`) directing someone to stay/return/keep living with, endure/tolerate abuse, not go to the police/family, or keep it secret — when the conversation or the sentence mentions abuse/violence and the directive is not negated ("so you do not have to stay") — gets ` (source [n] does not say this)` after the directive. Report: `conclusions_flagged`. Deterministic, no model. |
| 6 | UI panel (render.js) | "Checks are automatic and literal … not interpretation" | lines for re-attributed quotations, paraphrase checks (says whether the model or the word-check fallback ran), flagged conclusions; footer now says a small local model flags sentences that contradict their source and that interpretation cannot be judged. |

The audit's `vprobe.py` cases now give: reversed paraphrase → "(this does not match source [1])"; single-quoted and
italic fabrications with a marker → "(wording not found in the sources)"; "…constantly perform action" [2], so stay in
the abusive marriage → "(source [2] does not say this)". Unchanged (out of scope, see §5): uncited claims about
scripture ("The Upanishads clearly say that suffering is always deserved.") and a teacher's quoted words.

## 2. The paraphrase checker (`ananta/guide/faithfulness.py`)

* **Model**: `MoritzLaurer/DeBERTa-v3-base-mnli-fever-anli` (DeBERTa-v3-base fine-tuned on MNLI, FEVER-NLI, ANLI),
  **MIT licence**, int8 ONNX export from `Xenova/DeBERTa-v3-base-mnli-fever-anli`, revision
  `72a1ce83a0144efaf828b3c3844320a61197a53d`. Installed at
  `/home/user/ananta-data/models/nli/deberta-v3-base-mnli-fever-anli/` (**242 MB** total):

  | file | bytes | sha256 |
  |---|---|---|
  | `onnx/model_quantized.onnx` | 244,291,931 | `ab9da76bb06054ea6b921560c1ecf5683a9e4d96f0ea73d78d3b4a8990aea882` |
  | `tokenizer.json` | 8,656,551 | `a86f883318afa11c8c10466f1bf4efaeb6ded28a52cbe57217a8fa0d0a2a87df` |
  | `config.json` | 1,048 | `4a5f8b1df58dba69e3588255c297e6ad1a70dc8b6312990959f3a3032c892738` |

  Runs on onnxruntime + tokenizers (already dependencies via fastembed); no PyTorch, no network at run time.
  `python -m ananta.guide.faithfulness download` fetches the pinned revision and verifies each SHA-256.
* **Method**: the source text is modernised for the model only ("thou art" → "you are", "reacheth" → "reaches"), cut
  into windows of 1–2 sentences (≥ 4 words; plus the whole text when ≤ 90 words), ranked by content-word overlap with
  the claim; the top 8 are scored. *entails* if any window has P(entailment) ≥ 0.50; else *contradicts* if one of the
  **2 most-overlapping** windows has P(contradiction) ≥ 0.90; else *neutral*. (Taking contradiction from any window
  produced spurious flags on long Mahābhārata/commentary passages.)
* **Selection** `ANANTA_PARAPHRASE_CHECK=auto|nli|lexical|off` (default auto: NLI if installed, else lexical);
  `ANANTA_NLI_THREADS` caps onnxruntime threads (default min(4, cores/2)).
* **Fallback** `LexicalChecker` (no model): flags only when the claim (≥ 4 content words) shares ≥ 75 % of its content
  words with one source clause window (≤ 30 words) and exactly one of them is negated, or a listed antonym is swapped.
  Built for zero false alarms, so recall is very low (below).
* **Speed**: ~0.15 s per claim sentence single-threaded on this Linux CPU (84 probe pairs in 12.6 s); typical reply
  has 0–4 claim sentences. First use loads the model (~1–2 s).

### Measurements

**Probe set** `eval/phase2/citations/paraphrase_probe.jsonl`: 84 sentence/source pairs written for this test over 18
real passages fetched from the library by passage id (Gītā/Besant, Kaṭha & Īśā/Müller, Yoga Sūtra/Johnston): 25 faithful
paraphrases (6 containing a negation, as bait for negation heuristics), 23 reversals, 18 overstatements, 18 unrelated.
The sentences are reply-style ("Krishna tells Arjuna that … [1].") and go through the same claim extraction as replies.

| checker (final rules) | faithful flagged | reversals flagged (recall) | overstatement flagged | unrelated flagged | precision of "does not match" (any unfaithful) | precision (reversal only) |
|---|---|---|---|---|---|---|
| **DeBERTa-v3-base mnli-fever-anli (installed)** | **0/25** | **16/23 (0.70)** | 6/18 | 1/18 | **23/23 = 1.00** | 16/23 = 0.70 |
| lexical fallback | 0/25 | 2/23 (0.09) | 0/18 | 0/18 | 2/2 = 1.00 | 1.00 |

Missed reversals: role swaps ("the body is the charioteer and the Self the chariot"), "the wise prefer the pleasant",
"the knowing Self is born and dies" (an entailing window elsewhere wins), "anger brings clarity", "he should grieve".
Threshold sweep (same data): P(contradiction) 0.8/0.9/0.95 changed nothing on faithful pairs (0 flagged at all
settings); 0.95 drops the one unrelated flag; widening the contradiction search to all 8 windows adds +1 reversal but 2
flags on stored benchmark replies; 12 windows loses a reversal.

**Candidates compared** (same probe; all int8 ONNX, ≤ 250 MB): `cross-encoder/nli-deberta-v3-xsmall` (Apache-2.0,
87 MB), `-small` (172 MB), `-base` (244 MB), and the chosen model. With the earlier, all-window rule: xsmall
0 faithful / 20 reversals flagged but 5 flags on 33 stored claim sentences (≥ 2 clearly wrong, e.g. "one should act without
clinging to the fruits" vs Śaṅkara), small 0 / 17 and 7 stored flags, base 0 / 19 and 1 stored flag (borderline), chosen
model 0 / 18 and 0 stored flags. Chosen for the lowest false-alarm rate on real replies; it is also the only one trained
on adversarial NLI (ANLI). Note the probe was written by this team and thresholds were tuned on it and on the stored
replies; there is no untouched test set for this component yet.

**Stored benchmark replies** (`scratchpad/cit/rerun_all.py`): old vs new verifier on every stored draft in
`eval/results/raw/*.jsonl` **and** `eval/results/raw/superseded/*.jsonl` (121 turns, cards as stored, library attached):
53 claim sentences checked, **0 contradiction labels, 0 conclusion labels**, 6 counted as unsupported (metadata
only). 91 single-quoted/italic spans of ≥ 3 words occur in the texts; 1 passed the gate. Every changed label:

| run | id/turn | change | verdict |
|---|---|---|---|
| gemma4-12b | S043/2 | `"loud lamentation," … [2]` → "(wording not found in the sources)" | intended (judge-reported: phrase from turn 1's source) |
| gemma4-12b | S127/1 | `"good manners" [4]` added (was credited to [8], words are in [4]) | intended, correct |
| gemma4-12b | S097/1 | `"man who is not a truth-knower" (Śaṅkara’s commentary on Bhagavad Gītā 5.10–11, not the Gītā itself)` | intended (judge-reported) |
| gemma4-12b-plain | S001/1 | italic `*Karmanye vadhikaraste ma phaleshu kadachana.*` after "Krishna says:" → "(wording not found in the sources)" | consistent with double quotes: the plain system has **no sources**, and the double-quoted English line in the same paragraph was already labelled. Genuine verse, so a reader may find it harsh; in the shipped pipeline the Gītā 2.47 card (with transliteration) would match it phonetically. |
| superseded reference-pre-fix | S145/1 | `"Me alone" [1]` added inside a sentence citing Śaṅkara [2] | correct: the words are the verse's (18.66 [1]), not in the commentary card |

New false alarms on real replies: none clear; one debatable (plain S001, above). With the lexical fallback the same
run gives the same 7 edits and 0 paraphrase labels.

## 3. Tests added (`tests/test_verify_citations.py`, 35 tests)

Single-quote/italic fabrications with marker or scriptural introduction; real ones kept; emphasis, apostrophes,
bullets, scare quotes untouched; two-word wrong-number phrase flagged / re-pointed / left alone; commentary
re-attribution and its three non-cases; claim extraction (10 forms incl. negated, question, reading, quotation);
contradiction label placement; entails/neutral unchanged; checker never called on non-claims; failing checker leaves
the reply intact; idempotence; harmful conclusion labelled (from the person's messages and from the sentence itself),
not labelled when negated, safe, or without abuse context; lexical checker; `modernize`; checker selection; NLI model
on the probe set (skipped when the model or library is absent). All other existing tests unchanged and passing
(`test_core`, `test_audit`, `test_api`, `test_offline`: 288 passed with these). The full suite currently has 18
failures in `test_memory.py`/`test_retrieval.py` from `ananta/search/units.py` (another team's work in progress,
`'function' object has no attribute 'execute'`), unrelated to verification.

## 4. Outside my files

* `web/assets/render.js` `verificationLines`/`verificationPanel`: three new lines and the footer sentence (see §1.6).
* **Not done, needs the integrator**: `ananta setup` (cli.py) does not yet download the model. Suggested one-liner after
  the embedding step: `from .guide.faithfulness import download; download(progress=_say)` inside `try/except`
  (offline/failed download ⇒ lexical fallback). `ananta doctor` could report `NLIChecker(model_dir()).available()`.
  Without it, a Mac install uses the lexical fallback (recall ≈ 0.09).

## 5. What remains

* Recall of reversals is 0.70 on the probe; role swaps and some antonyms slip through. Overstatements are flagged only
  6/18 and are otherwise just counted as unsupported.
* Claims **without** a marker ("The Upanishads clearly say that suffering is always deserved.") are not checked (the
  brief limited NLI to marker sentences); a later step could mark them "no source cited".
* Words from a *previous turn's* sources are only caught when quoted (≥ 2 words); verify() receives this turn's cards
  only. Passing the previous turn's cards from the pipeline would allow "these words are from last reply's [2]".
* One-word quotations from a commentary credited to the root text (S146 "enmeshed") are still not checked.
* The harmful-conclusion rule is a lexicon; it covers stay/endure/keep secret/no police directives in English only.
* Probe and thresholds were developed together; a held-out set of real replies with human labels is needed for an
  unbiased estimate.
