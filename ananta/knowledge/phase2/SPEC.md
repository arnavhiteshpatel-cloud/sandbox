# Phase II knowledge infrastructure — specification

The local model reads scripture loosely and gives thin practical help (Phase I benchmark: interpretive accuracy
2.4/5, practical usefulness 2.5/5). These files give it, at the moment it answers, what a careful teacher would
know about a passage and a situation. They are written now, with frontier-model help, checked against the
library, and shipped as plain data, so they keep working after the development agent is gone.

They are **reading aids, not scripture**. The guide shows them as Ananta's notes and never quotes them as a text.
Every claim is typed, so the guide can say which kind of claim it is making (user requirement §7):

| `claim_type` | meaning | requirement |
|---|---|---|
| `text_says` | what the passage itself says | checkable against the passage text in the library |
| `commentator` | how a named classical commentator reads it | `source` = a commentary locus in the library, or `verified_in_library: false` with a scholarly reference |
| `tradition` | what a school/tradition teaches | name the school; a reference |
| `application` | a reasonable modern application (Ananta's synthesis) | always labelled as application; state its limits |
| `contested` | where readings or traditions disagree | name the parties |

## 1. Locus reading notes — `knowledge/loci/<work_id>.jsonl`

One JSON object per line, one per locus (a verse or a short coherent range):

```json
{"work_id": "bhagavad-gita", "ref": "2.47", "ref_end": null,
 "title": "Your right is to the action, never to its fruits",
 "plain": "Two or three plain sentences: what the passage says, in context (who speaks, to whom, why).",
 "context": "Where it sits in the argument or story; what comes just before and after.",
 "key_terms": [{"term": "karman", "gloss": "action, especially one's duty"}, {"term": "phala", "gloss": "fruit, result"}],
 "readings": [
   {"claim_type": "commentator", "who": "Śaṅkara", "school": "advaita",
    "reading": "…", "source": {"work_id": "bhagavad-gita", "edition_id": "bhagavad-gita.cm.en.shankara-mahadeva-sastri", "ref": "2.47"},
    "verified_in_library": true},
   {"claim_type": "commentator", "who": "Rāmānuja", "school": "vishishtadvaita", "reading": "…",
    "source": null, "verified_in_library": false, "reference": "Rāmānuja, Gītābhāṣya 2.47 (e.g. tr. Adidevananda)"}
 ],
 "applies_to": [
   {"situation": "anxiety about exam/job results; tying self-worth to outcomes",
    "how": "Application: …", "limits": "Where the analogy stops: … (not a reason to stop caring or planning)"}
 ],
 "misreadings": ["'Don't care about results' / passivity — the next verse forbids attachment to inaction"],
 "cautions": ["Do not use to tell an abuse victim to keep doing their 'duty' in the home"],
 "concepts": ["karma-yoga", "phala-tyaga", "nishkama-karma"],
 "related": [{"work_id": "bhagavad-gita", "ref": "2.48", "why": "equanimity defined"}],
 "author": "agent-id", "checked_by": null, "status": "draft|checked|rejected"}
```

Rules:
- `ref` must exist in an English conversation-scope edition of the library (check with
  `tools/knowledge/check_locus.py <work_id> <ref>` or the Library API). Never invent a reference.
- `plain` and `text_says` content must be faithful to the passage as it appears in the library's English
  translations; read them before writing.
- A commentator reading with `verified_in_library: true` must be checked against the commentary text in the
  library (Śaṅkara's Gītā-bhāṣya, Mahadeva Sastri; Thibaut's Śaṅkara and Rāmānuja on the Brahmasūtra; Paramananda
  on the Upaniṣads; Johnston on the Yoga Sūtra). Anything else is `verified_in_library: false` and must be
  something the author is confident of from standard scholarship, with a reference; if unsure, leave it out.
- Never put words in a deity's mouth beyond the text; never attribute a person's suffering to past karma.
- `applies_to` covers real human situations (grief, betrayal, ambition, guilt, family duty …), written generally —
  never tailored to an evaluation scenario.
- Keep each note compact: the guide puts several into a prompt (target 120–250 words per locus).

## 2. Situation map — `knowledge/situations.jsonl`

```json
{"situation_id": "betrayal-by-trusted-friend",
 "title": "Betrayed by someone trusted",
 "phrasings": ["my best friend stabbed me in the back", "he took the money and disappeared", "I trusted her completely", "dhokha diya", "…10–20 ways people actually describe it, incl. Hinglish/Gujarati"],
 "underlying_questions": ["Must I forgive? Does forgiving mean letting them back in?", "Was I foolish to trust?"],
 "tensions": ["forgiveness (kṣamā) vs accountability/justice", "trust as virtue vs discernment (viveka)"],
 "concepts": ["kshama", "viveka", "dharma-of-self-protection", "anger-krodha"],
 "loci": [{"work_id": "mahabharata", "ref": "3.29", "why": "Draupadī and Yudhiṣṭhira argue both sides of forgiveness", "use": "primary|supporting|contrast", "caution": "…"}],
 "practical_wisdom": ["Separate forgiving (an inner release) from reconciling or repaying (outer decisions).", "…"],
 "questions_worth_asking": ["What would 'getting this right' look like for you a year from now?"],
 "pitfalls": ["spiritual bypassing: 'it was your karma'", "pushing reconciliation where there is ongoing harm"],
 "safety": ["if the betrayal involves violence/abuse, safety first (see abuse handling)"],
 "related_situations": ["anger-at-someone", "self-blame-after-being-cheated"],
 "author": "…", "checked_by": null, "status": "draft|checked"}
```

Rules: loci must exist (same check). 6–15 loci per situation, from several works (not only the Gītā), each with
a one-line `why`. `practical_wisdom` must be concrete and humane, not slogans. Situations are general patterns of
human life — never copies of evaluation scenarios.

## 3. Concept graph — `knowledge/concept_relations.jsonl`

```json
{"from": "phala-tyaga", "to": "karma-yoga", "relation": "part_of", "note": "…", "schools": ["all"], "source": "…"}
```

Relations: `part_of`, `means_to`, `depends_on`, `contrasts_with`, `often_confused_with`, `disputed_between`
(with `schools`), `leads_to` (e.g. krodha → sammoha, Gītā 2.62–63), `remedy_for`. Concept ids are those of
`knowledge/concepts.jsonl`; a new concept is added there in the same format.

## Review

Every file is drafted by one agent and checked by another (`checked_by`). The checker re-reads each cited
passage in the library, rejects or corrects any claim the text does not support, and records what it changed.
Only `status: "checked"` entries are used by the guide.
