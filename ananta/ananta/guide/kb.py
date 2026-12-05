"""Phase II knowledge at answer time: locus reading notes, the situation map and the concept graph.

Files (knowledge/phase2/SPEC.md; read-only here, written and checked by the knowledge teams):

  knowledge/loci/*.jsonl                 one reading note per verse or short range of a work
  knowledge/situations*.jsonl            the situation map (general patterns of human life)
  knowledge/concept_relations.jsonl      the concept graph (edges between concept ids)
  knowledge/concepts.jsonl, knowledge/concepts.phase2.jsonl   the concepts themselves

Only entries with ``status: "checked"`` are used, unless ``include_drafts=True`` (experiments). ``rejected`` entries are
never used. Every claim is typed (text_says / commentator / tradition / application / contested), and
:func:`render_for_prompt` keeps that type visible to the model, so the guide can say which kind of claim it makes.
These are reading aids, not scripture: the rendered block says so.

API (see docs/phase2/changes/kb-runtime.md for how the guide wires it in)::

    kb = get_kb()                                   # loaded once, reloaded when a file's mtime changes
    kb.notes_for("bhagavad-gita", "2.47")           # notes whose ref..ref_end covers the ref (library numbering)
    kb.notes_for_passages(cards)                    # cards/hits/dicts with edition_id|pids, work_id, ref
    kb.match_situations(user_text, case_file, k=3)  # ranked [{situation_id, score, lexical, dense, terms, situation}]
    kb.related_concepts(["krodha"], relations=("leads_to", "remedy_for"))
    kb.gather(user_text, case_file, passages)       # situations + prioritised notes in one call
    render_for_prompt(situations, notes, budget_words=700)

    python -m ananta.guide.kb validate [--include-drafts] [--no-refs] [--file PATH]
    python -m ananta.guide.kb match "my best friend cheated me" [--include-drafts]
    python -m ananta.guide.kb eval-match [--include-drafts] [--dense]
    python -m ananta.guide.kb embed [--include-drafts]          # build the situation vectors (optional)
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import math
import re
import sys
import threading
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path

from ..paths import REPO_ROOT

CLAIM_TYPES = ("text_says", "commentator", "tradition", "application", "contested")
STATUSES = ("draft", "checked", "rejected")
RELATIONS = ("part_of", "means_to", "depends_on", "contrasts_with", "often_confused_with", "disputed_between",
             "leads_to", "remedy_for")
LOCUS_USES = ("primary", "supporting", "contrast")

# fields each file kind may carry (anything else is reported as a warning; `edition_hint` is tolerated on locus notes:
# the Rāmāyaṇa's Griffith and Dutt editions number cantos differently, so a ref alone is ambiguous there)
_LOCUS_REQUIRED = ("work_id", "ref", "title", "plain", "readings", "applies_to", "misreadings", "cautions", "status")
_LOCUS_KNOWN = set(_LOCUS_REQUIRED) | {"ref_end", "context", "key_terms", "concepts", "related", "author",
                                       "checked_by", "edition_hint", "check_notes", "changes"}
_SIT_REQUIRED = ("situation_id", "title", "phrasings", "loci", "status")
_SIT_KNOWN = set(_SIT_REQUIRED) | {"underlying_questions", "tensions", "concepts", "practical_wisdom",
                                   "questions_worth_asking", "pitfalls", "safety", "related_situations", "author",
                                   "checked_by", "check_notes", "changes"}
_REL_REQUIRED = ("from", "to", "relation", "claim_type", "status")
_REL_KNOWN = set(_REL_REQUIRED) | {"note", "schools", "source", "loci", "author", "checked_by", "check_notes",
                                   "changes"}

WORK_NAMES = {
    "bhagavad-gita": "Gītā", "mahabharata": "Mahābhārata", "ramayana-valmiki": "Rāmāyaṇa",
    "tirukkural": "Tirukkuṟaḷ", "yoga-sutra": "Yoga Sūtra", "brahma-sutra": "Brahma Sūtra",
    "songs-of-kabir": "Songs of Kabir", "vishnu-purana": "Viṣṇu Purāṇa", "harivamsha": "Harivaṃśa",
    "markandeya-purana": "Mārkaṇḍeya Purāṇa", "sarvadarshana-sangraha": "Sarvadarśanasaṃgraha",
    "yajnavalkya-smriti": "Yājñavalkyasmṛti", "vivekananda-jnana-yoga-2": "Vivekananda, Jñāna Yoga II",
    "aitareya-upanishad": "Aitareya Upaniṣad", "chandogya-upanishad": "Chāndogya Upaniṣad",
    "isha-upanishad": "Īśa Upaniṣad", "katha-upanishad": "Kaṭha Upaniṣad", "kena-upanishad": "Kena Upaniṣad",
    "mundaka-upanishad": "Muṇḍaka Upaniṣad", "prashna-upanishad": "Praśna Upaniṣad",
}


def work_name(work_id: str) -> str:
    """Short display name of a work; unknown ids are humanised ('taittiriya-upanishad' -> 'Taittiriya Upanishad')."""
    return WORK_NAMES.get(work_id) or " ".join(w[:1].upper() + w[1:] for w in str(work_id or "").split("-"))
SCHOOL_NAMES = {
    "advaita": "Advaita", "vishishtadvaita": "Viśiṣṭādvaita", "visistadvaita": "Viśiṣṭādvaita", "dvaita": "Dvaita",
    "srivaishnava": "Śrīvaiṣṇava", "shrivaishnava": "Śrīvaiṣṇava", "gaudiya": "Gauḍīya", "samkhya": "Sāṃkhya",
    "yoga": "Yoga", "nyaya": "Nyāya", "mimamsa": "Mīmāṃsā", "shaiva-siddhanta": "Śaiva Siddhānta",
    "kashmir-shaiva": "Kashmir Śaiva", "bhedabheda": "Bhedābheda", "shuddhadvaita": "Śuddhādvaita",
    "general-epic": "epic tradition", "shaiva": "Śaiva", "pratyabhijna": "Pratyabhijñā (Kashmir Śaiva)",
    "upanishadic": "Upaniṣadic", "vedic": "Vedic", "puranic": "Purāṇic", "dharmashastra": "Dharmaśāstra",
    "tamil-ethical": "Tamil ethical tradition", "modern-reform": "modern reform movements",
    "scholarly-historical": "historical scholarship", "modern-critical": "modern critical scholarship",
    "acintya-bhedabheda": "Acintya-bhedābheda", "pushtimarga": "Puṣṭimārga",
    "jaina": "Jaina", "buddhist": "Buddhist", "lokayata": "Lokāyata",
}
# traditions Ananta presents for comparison, not as Hindu schools (the concept graph and phase-2 concepts use them)
COMPARISON_SCHOOLS = {"jaina", "buddhist", "lokayata"}


# ======================================================================================================== refs
def ref_key(ref) -> tuple:
    """A dotted library ref as a comparable key: '12.139.p3' -> ((0,12),(0,139),(1,3)). Numbers compare numerically
    ('2.10' > '2.9'); paragraph (pN) and note (nN) levels are kinds of their own, and a level of one kind never
    compares with another kind (a Gītā paragraph '2.p5' of Arnold's verse translation is not a verse number)."""
    out = []
    for part in str(ref or "").strip().lower().split("."):
        if part.isdigit():
            out.append((0, int(part)))
            continue
        m = re.fullmatch(r"([pn])(\d+)", part)
        out.append((1 if m.group(1) == "p" else 2, int(m.group(2))) if m else (3, part))
    return tuple(out)


def _cmp(a: tuple, b: tuple) -> int | None:
    """Compare two ref keys on their common levels: -1, 0 (one is a prefix of the other) or 1; None when the first
    differing level is of different kinds (incomparable)."""
    for x, y in zip(a, b):
        if x == y:
            continue
        if x[0] != y[0] or x[0] == 3:
            return None
        return -1 if x[1] < y[1] else 1
    return 0


def ref_in_range(ref: str, lo: str, hi: str | None = None) -> bool:
    """True if `ref` (any granularity) overlaps the range lo..hi (inclusive; each end covers its sub-refs, so the
    Mahābhārata section '3.29' covers its paragraph '3.29.p4', and a coarser `ref` overlapping the range counts)."""
    r = ref_key(ref)
    c1 = _cmp(r, ref_key(lo))
    if c1 is None or c1 < 0:
        return False
    c2 = _cmp(r, ref_key(hi or lo))
    return c2 is not None and c2 <= 0


def ranges_overlap(a_lo: str, a_hi: str | None, b_lo: str, b_hi: str | None) -> bool:
    """True if the ranges a_lo..a_hi and b_lo..b_hi share any ref (either may be a single ref)."""
    return ref_in_range(a_lo, b_lo, b_hi) or ref_in_range(b_lo, a_lo, a_hi)


def gita_library_ref(ref: str) -> str:
    """Common (critical-edition) Gītā numbering -> the library's 701-verse numbering (docs/phase2/ISSUES.md K1):
    chapter 13 has an extra opening verse in the library, so common 13.n is library 13.(n+1)."""
    parts = str(ref).split(".")
    if len(parts) == 2 and parts[0] == "13" and parts[1].isdigit():
        return f"13.{int(parts[1]) + 1}"
    return str(ref)


def locus_label(work_id: str, ref: str, ref_end: str | None = None) -> str:
    """'Gītā 13.3 (13.2 in the common numbering)', 'Mahābhārata 3.27–3.28'."""
    name = work_name(work_id)
    s = f"{name} {ref}" + (f"–{ref_end}" if ref_end and ref_end != ref else "")
    if work_id == "bhagavad-gita" and str(ref).startswith("13."):
        def common(r):
            p = str(r).split(".")
            return f"13.{int(p[1]) - 1}" if len(p) == 2 and p[1].isdigit() and int(p[1]) > 1 else None
        c1, c2 = common(ref), common(ref_end) if ref_end else None
        if c1:
            s += f" ({c1}{'–' + c2 if c2 and ref_end != ref else ''} in the common numbering)"
    return s


def _note_id(n: dict) -> tuple:
    return (n.get("work_id"), str(n.get("ref")), str(n.get("ref_end") or ""), n.get("edition_hint") or "")


# ======================================================================================================== text
_STOP_RAW = """a about above after again against all am an and any are as at be because been before being below
between both but by can could did do does doing down during each few for from further had has have having he her here
hers herself him himself his how i if in into is it its itself just me more most my myself no nor not now of off on
once only or other our ours ourselves out over own same she should so some such than that the their theirs them
themselves then there these they this those through to too under until up very was we were what when where which while
who whom why will with would you your yours yourself yourselves im ive dont doesnt didnt cant wont isnt its thats
also even still really much many one get got go going gone make made let lets like know want need feel felt thing
things something anything everything someone anyone everyone way ever never always yet already back well
every say says said saying tell told us two three keep kept look looked take took taken use used found another
day days year years today yesterday tomorrow week weeks good people come came give gave try tried put since
lot lots bit quite maybe please thanks thank hello hi ok okay yes don won
hai hain ho hu hoon tha thi the ka ki ke ko se ne mein me mai main aur ya to bhi hi kya kyu kyun yeh ye woh wo voh
ek koi kuch sab apna apni apne mera meri mere tera teri tere uska uski uske unka unki unke kar karna kiya kiye
raha rahi rahe tha thi hota hoti hote ab jab tab par pe liye lie wala wali wale yaar na
che chhe nathi ane hu tame mane maru mari tamaru"""


_INDIC = re.compile(r"[\u0900-\u0DFF][\u0900-\u0DFF\s\u200c\u200d]*")


def _fold(s: str) -> str:
    """Lower-case ASCII words: diacritics stripped ('kṣamā' -> 'ksama'); Devanagari, Gujarati and other Indic scripts
    transliterated with the library's folding (textutil.fold). Latin text is not phonetically folded: that folding
    merges English words ('father' and 'fat')."""
    s = s or ""
    if _INDIC.search(s):
        try:
            from ..textutil import fold
            s = _INDIC.sub(lambda m: " " + fold(m.group(0)) + " ", s)
        except Exception:   # pragma: no cover
            pass
    s = unicodedata.normalize("NFD", s.lower().replace("’", "'"))
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = re.sub(r"'(s|t|ve|re|ll|d|m)\b", "", s)
    return re.sub(r"[^a-z0-9]+", " ", s)


_STOP = set(_fold(_STOP_RAW).split())


def _stem(w: str) -> str:
    """A small English stemmer (plural, -ing, -ed, -ness, final -e/-y), consistent rather than linguistic: 'loving',
    'loved', 'love' -> 'lov'; 'families', 'family' -> 'famili'; 'lonely', 'loneliness' -> 'loneli'. Words of
    four letters or fewer (often Hinglish or Sanskrit: 'maa', 'papa', 'dosh') are left alone."""
    if len(w) <= 4 or not w.isalpha():
        return w
    if w.endswith("ies"):
        w = w[:-3] + "y"
    elif w.endswith("es") and (w[-3] in "sxz" or w[-4:-2] in ("ch", "sh")):
        w = w[:-2]
    elif w.endswith("s") and not w.endswith(("ss", "us", "is")):
        w = w[:-1]
    for suf in ("ingly", "edly", "ing", "ied", "ed", "ment", "ness"):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            w = w[: -len(suf)] + ("y" if suf == "ied" else "")
            break
    if len(w) > 3 and w[-1] == w[-2] and w[-1] not in "aeiouls":
        w = w[:-1]                       # stopped/stopping -> stop
    if len(w) > 3 and w[-1] in "ey":
        w = w[:-1] + ("i" if w[-1] == "y" else "")
    return w


_TOKEN_CACHE: dict[str, list[str]] = {}


def tokens(text: str) -> list[str]:
    """Search tokens: folded, stop words dropped (English and common Hinglish/Gujarati function words), stemmed.
    Content words in Hinglish ('dhokha', 'bharosa', 'shaadi') are kept. Short texts (the knowledge files' own
    phrases) are memoised."""
    text = text or ""
    if len(text) <= 300:
        hit = _TOKEN_CACHE.get(text)
        if hit is None:
            if len(_TOKEN_CACHE) > 50000:
                _TOKEN_CACHE.clear()
            hit = _TOKEN_CACHE[text] = _tokens(text)
        return list(hit)
    return _tokens(text)


def _tokens(text: str) -> list[str]:
    out = []
    for w in _fold(text).split():
        if w in _STOP or len(w) < 2 or w.isdigit():
            continue
        out.append(_stem(w))
    return out


# Words that name the same thing in the ways people actually speak (English, Hinglish, Gujarati). A token in a class
# also counts as the class, on both sides of the match, so "my father passed away" meets a situation titled "death of
# a parent". General vocabulary of family, loss, work, money and feeling — not tuned to any evaluation item.
_CLASSES = {
    "parent": "parent parents father mother papa pappa mummy mumma mom mum dad daddy maa amma appa pitaji mataji "
              "baap bapu pita mata pappa",
    "spouse": "husband wife spouse pati patni gharwala gharwali hubby",
    "child": "son daughter child children kid kids beta beti bachcha bachche dikro dikri",
    "sibling": "brother sister sibling siblings bhai behen bahen didi bhaiya",
    "inlaw": "saas sasur nanad jethani devrani bahu damad inlaws in-laws",
    "death": "died die dies dying dead death deceased expired funeral cremation demise passing guzar swargvas "
             "shraddh",
    "work": "job boss manager office naukri company career colleague colleagues workplace employer",
    "exam": "exam exams test marks result results percentile entrance neet jee upsc rank board",
    "money": "money paisa loan loans debt debts emi rupees lakh lakhs crore salary karz udhaar savings",
    "marriage": "marriage married marry wedding shaadi vivah lagna",
    "anger": "angry anger gussa rage furious krodh resentment",
    "fear": "anxiety anxious worry worried worrying tension overthinking nervous panic scared afraid fear dar",
    "sad": "sad sadness depressed depression hopeless udaas empty numb",
    "betray": "cheat cheated cheating betray betrayed betrayal dhokha backstab deceived dago",
    "prayer": "prayer pray praying puja pooja japa mantra prarthana aarti",
    "guilt": "guilt guilty regret regrets remorse blame fault",
    "alone": "alone lonely loneliness akela isolated",
    "pet": "dog cat pet puppy kitten",
    "illness": "illness ill sick cancer disease diagnosis chronic hospital bimar bimari",
    "drink": "drink drinks drinking alcohol drunk sharab daru drugs gambling betting addicted addiction",
    "god": "god bhagwan bhagavan ishwar ishvar prabhu",
}
_CLASS_OF: dict[str, str] = {}


def _class_of() -> dict[str, str]:
    if not _CLASS_OF:
        for cls, ws in _CLASSES.items():
            for w in ws.split():
                for t in _tokens(w):
                    _CLASS_OF.setdefault(t, "~" + cls)
    return _CLASS_OF


def expand(toks: list[str]) -> list[str]:
    """Tokens plus the class tag of each token that belongs to a class."""
    co = _class_of()
    return toks + [co[t] for t in toks if t in co]


def _words(s: str) -> int:
    return len(str(s or "").split())


def _as_list(v) -> list[str]:
    if isinstance(v, list):
        return [str(x).strip() for x in v if str(x or "").strip()]
    return [str(v).strip()] if str(v or "").strip() else []


# ======================================================================================================== loading
@dataclass
class Problem:
    file: str
    line: int
    severity: str       # "error" | "warning"
    message: str
    status: str | None = None

    def __str__(self):
        return f"{self.severity.upper():7} {self.file}:{self.line} [{self.status or '-'}] {self.message}"


def _read_jsonl(path: Path, problems: list[Problem] | None, rel: str) -> list[dict]:
    out = []
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as e:
        if problems is not None:
            problems.append(Problem(rel, 0, "error", f"cannot read: {e}"))
        return out
    for i, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            e = json.loads(line)
        except json.JSONDecodeError as ex:
            # a file being written by another agent may end in a partial line: report, skip
            if problems is not None:
                problems.append(Problem(rel, i, "error", f"invalid JSON: {ex.msg}"))
            continue
        if not isinstance(e, dict):
            if problems is not None:
                problems.append(Problem(rel, i, "error", "line is not a JSON object"))
            continue
        e["_file"], e["_line"] = rel, i
        out.append(e)
    return out


def knowledge_files(root: Path | None = None) -> dict[str, list[Path]]:
    root = Path(root) if root else REPO_ROOT / "knowledge"
    return {
        "loci": sorted((root / "loci").glob("*.jsonl")),
        "situations": sorted(root.glob("situations*.jsonl")),
        "relations": [p for p in [root / "concept_relations.jsonl"] if p.exists()],
        "concepts": [p for p in [root / "concepts.jsonl"] if p.exists()],
        "concepts_phase2": [p for p in [root / "concepts.phase2.jsonl"] if p.exists()],
    }


def _signature(root: Path | None) -> tuple:
    sig = []
    for kind, paths in knowledge_files(root).items():
        for p in paths:
            try:
                st = p.stat()
                sig.append((str(p), st.st_mtime_ns, st.st_size))
            except OSError:
                pass
    return tuple(sig)


# ======================================================================================================== the KB
_PHRASE_FIELDS = (("title", 2.0), ("phrasings", 1.0), ("underlying_questions", 1.0), ("tensions", 1.0))


class KB:
    """Everything loaded once. Attributes hold only the entries the guide may use (checked, or with include_drafts
    also drafts); `all_*` hold every parsed entry, for validation and counts."""

    # matching parameters (measured in docs/phase2/changes/kb-runtime.md; tune only with eval-match)
    K1, B = 1.2, 0.75
    PHRASE_WEIGHT = 0.5            # weight of the best single phrasing/question/title match
    MIN_SCORE = 1.45               # below this nothing matches ("no good match"); scores are in units of the idf
                                   # of a word found in one situation only, so the floor does not depend on how
                                   # many situations there are
    MIN_SHARED = 1                 # a match must share at least this many distinct words (class tags not counted)
    DENSE_WEIGHT = 5.0             # weight of the dense similarity above DENSE_FLOOR when vectors exist
    DENSE_FLOOR = 0.80
    MIN_SCORE_DENSE = 1.8          # the no-match floor when dense scores are added
    # (chosen by a sweep on leave-one-out + tests/data/kb_situation_paraphrases.jsonl; see kb-runtime.md §3)

    def __init__(self, root: Path | str | None = None, include_drafts: bool = False):
        self.root = Path(root) if root else REPO_ROOT / "knowledge"
        self.include_drafts = include_drafts
        self.load_problems: list[Problem] = []
        files = knowledge_files(self.root)
        rel = lambda p: str(p.relative_to(self.root.parent)) if self.root.parent in p.parents else str(p)  # noqa
        self.all_loci = [e for p in files["loci"] for e in _read_jsonl(p, self.load_problems, rel(p))]
        self.all_situations = [e for p in files["situations"] for e in _read_jsonl(p, self.load_problems, rel(p))]
        self.all_relations = [e for p in files["relations"] for e in _read_jsonl(p, self.load_problems, rel(p))]
        self.all_phase2_concepts = [e for p in files["concepts_phase2"]
                                    for e in _read_jsonl(p, self.load_problems, rel(p))]
        # every concept id, for names and validation: Phase I concepts (no status) and all phase-2 entries
        self.concepts: dict[str, dict] = {}
        for p in files["concepts"]:
            for c in _read_jsonl(p, self.load_problems, rel(p)):
                if c.get("concept_id"):
                    self.concepts.setdefault(c["concept_id"], c)
        for c in self.all_phase2_concepts:
            if c.get("concept_id") and c.get("status") != "rejected":
                self.concepts.setdefault(c["concept_id"], c)
        ok = ("checked", "draft") if include_drafts else ("checked",)
        use = lambda e: e.get("status") in ok  # noqa: E731
        # phase-2 concepts usable in prompts (definition, school views, misunderstandings, cautions): checked only
        self.phase2_concepts = {c["concept_id"]: c for c in self.all_phase2_concepts
                                if use(c) and c.get("concept_id")}
        self.loci = [e for e in self.all_loci if use(e) and e.get("work_id") and e.get("ref")]
        self.situations = [e for e in self.all_situations if use(e) and e.get("situation_id")]
        self.relations = [e for e in self.all_relations if use(e) and e.get("from") and e.get("to")]
        self._by_work: dict[str, list[dict]] = defaultdict(list)
        for n in self.loci:
            self._by_work[n["work_id"]].append(n)
        self._by_sid = {s["situation_id"]: s for s in self.situations}
        self._index_situations()
        self._dense = None          # (matrix, owner index array, doc keys) once an embedder is attached
        self.embedder = None

    # ------------------------------------------------------------------ counts
    def counts(self) -> dict[str, Counter]:
        out: dict[str, Counter] = {}
        for e in self.all_loci + self.all_situations + self.all_relations + self.all_phase2_concepts:
            out.setdefault(e["_file"], Counter())[e.get("status") or "none"] += 1
        return out

    # ------------------------------------------------------------------ locus notes
    def notes_for(self, work_id: str, ref: str, edition_id: str | None = None, numbering: str = "library",
                  ref_end: str | None = None) -> list[dict]:
        """Notes whose ref..ref_end covers `ref` (or overlaps it, when `ref` is a coarser unit such as a whole
        Mahābhārata section). Refs are the library's: the Gītā in its 701-verse numbering (pass numbering="common" to
        convert a ref in the usual 700-verse numbering). With `edition_id`, notes carrying a different
        `edition_hint` are left out (Rāmāyaṇa Griffith vs Dutt canto numbers collide). Narrowest range first."""
        if not work_id or ref is None:
            return []
        if numbering == "common" and work_id == "bhagavad-gita":
            ref = gita_library_ref(ref)
            ref_end = gita_library_ref(ref_end) if ref_end else None
        out = []
        for n in self._by_work.get(work_id, ()):
            hint = n.get("edition_hint")
            if edition_id and hint and hint != edition_id:
                continue
            if ranges_overlap(str(ref), ref_end, str(n["ref"]), n.get("ref_end")):
                out.append(n)
        return sorted(out, key=_span_key)

    def notes_for_passages(self, passages, max_per_passage: int = 2) -> list[dict]:
        """Notes for retrieved passages, in the passages' order, without duplicates. A passage may be a dict with
        `edition_id`/`work_id`/`ref`, a source card or search hit with `pids` ("edition:ref") and `work_id`, or an
        object with those attributes. Commentary editions (".cm.") map to the verse they comment on."""
        out, seen = [], set()
        for p in passages or ():
            for work_id, edition_id, ref in _passage_refs(p):
                for n in self.notes_for(work_id, ref, edition_id=edition_id)[:max_per_passage]:
                    if _note_id(n) not in seen:
                        seen.add(_note_id(n))
                        out.append(n)
        return out

    def notes_for_situation(self, situation: dict, uses=("primary",)) -> list[dict]:
        """Notes for a situation's loci of the given uses, in the situation's order."""
        out, seen = [], set()
        for lo in situation.get("loci") or []:
            if lo.get("use", "supporting") not in uses:
                continue
            ns = self.notes_for(lo.get("work_id"), str(lo.get("ref")), ref_end=lo.get("ref_end"),
                                edition_id=lo.get("edition_hint"))
            for n in ns[:1]:
                if _note_id(n) not in seen:
                    seen.add(_note_id(n))
                    out.append(n)
        return out

    # ------------------------------------------------------------------ situations
    def situation(self, situation_id: str) -> dict | None:
        return self._by_sid.get(situation_id)

    def _index_situations(self, drop: tuple[int, int] | None = None):
        """BM25 statistics over situations (title x2, phrasings, underlying questions, tensions) and the token sets
        of each single phrase. `drop` = (situation index, phrasing index) leaves one phrasing out (leave-one-out)."""
        self._sit_tf: list[Counter] = []
        self._sit_len: list[int] = []
        self._phr: list[list[set[str]]] = []
        for si, s in enumerate(self.situations):
            tf: Counter = Counter()
            phr: list[set[str]] = []
            for fname, w in _PHRASE_FIELDS:
                items = _as_list(s.get(fname))
                for pi, t in enumerate(items):
                    if drop == (si, pi) and fname == "phrasings":
                        continue
                    toks = expand(tokens(t))
                    for tok in toks:
                        tf[tok] += w
                    if toks:
                        phr.append(set(toks))
            for c in s.get("concepts") or []:
                for tok in tokens(str(c).replace("-", " ")):
                    tf[tok] += 0.5
            self._sit_tf.append(tf)
            self._sit_len.append(sum(tf.values()))
            self._phr.append(phr)
        n = max(1, len(self.situations))
        df: Counter = Counter()
        for tf in self._sit_tf:
            df.update(tf.keys())
        self._idf = {t: math.log(1 + (n - d + 0.5) / (d + 0.5)) for t, d in df.items()}
        self._avglen = (sum(self._sit_len) / n) if self._sit_len else 1.0
        self._unit = math.log(1 + (n - 0.5) / 1.5) or 1.0        # idf of a word in one situation only

    def _query_tokens(self, user_text: str, case_file: dict | None) -> Counter:
        q: Counter = Counter(expand(tokens(user_text or "")))
        if case_file:
            # the case file's own reading of the situation, a little stronger than any single word of a long message
            extra = [case_file.get("summary"), case_file.get("underlying_question")] + \
                _as_list(case_file.get("values_in_tension")) + _as_list(case_file.get("themes"))
            for t in expand(tokens(" ".join(str(x) for x in extra if x))):
                q[t] += 1
        return q

    def _lexical(self, q: Counter) -> list[tuple[float, int, list[str]]]:
        out = []
        qset = set(q)
        qlist = sorted(qset)            # fixed order: scores do not depend on the process's hash seed
        for si, tf in enumerate(self._sit_tf):
            dl = self._sit_len[si]
            s = 0.0
            shared = []
            for t in qlist:
                f = tf.get(t)
                if not f:
                    continue
                idf = self._idf.get(t, 0.0)
                s += idf * (f * (self.K1 + 1)) / (f + self.K1 * (1 - self.B + self.B * dl / self._avglen)) * \
                    (1 + 0.25 * math.log(q[t]))
                shared.append(t)
            # the best single phrase: how much of one phrasing (or question, or the title) the message contains
            best = 0.0
            for ps in self._phr[si]:
                inter = ps & qset
                if len(inter) < 1:
                    continue
                mass = sum(self._idf.get(t, 0.0) for t in ps) or 1.0
                cov = sum(self._idf.get(t, 0.0) for t in inter) / mass
                best = max(best, cov * sum(self._idf.get(t, 0.0) for t in inter))
            s += self.PHRASE_WEIGHT * best
            s /= self._unit
            out.append((s, si, sorted(shared, key=lambda t: (-self._idf.get(t, 0.0), t))))
        return out

    def match_situations(self, user_text: str, case_file: dict | None = None, k: int = 3,
                         min_score: float | None = None, qvec=None) -> list[dict]:
        """Situations that fit the person's words (and the case file, when given), best first, each as
        {situation_id, score, lexical, dense, terms, situation}. Lexical BM25 over each situation's title, phrasings,
        underlying questions and tensions, plus the best single-phrase overlap; when an embedder is attached
        (:meth:`attach_embedder`), the best cosine similarity to a phrasing adds to the score. Nothing is returned
        below `min_score` (default MIN_SCORE) or with fewer than MIN_SHARED shared terms and no strong dense match,
        so an unrelated message gets no situation."""
        if not self.situations:
            return []
        q = self._query_tokens(user_text, case_file)
        lex = self._lexical(q)
        dense = self._dense_scores(user_text, case_file, qvec)
        floor = (self.MIN_SCORE if dense is None else self.MIN_SCORE_DENSE) if min_score is None else min_score
        out = []
        for s, si, shared in lex:
            d = dense[si] if dense is not None else None
            score = s + (self.DENSE_WEIGHT * max(0.0, d - self.DENSE_FLOOR) / (1 - self.DENSE_FLOOR) if d is not None
                         else 0.0)
            strong_dense = d is not None and d >= self.DENSE_FLOOR + 0.06
            if score < floor or (_n_words(shared) < self.MIN_SHARED and not strong_dense):
                continue
            sit = self.situations[si]
            out.append({"situation_id": sit["situation_id"], "score": round(score, 3), "lexical": round(s, 3),
                        "dense": None if d is None else round(float(d), 4), "terms": shared[:8], "situation": sit})
        out.sort(key=lambda m: (-m["score"], m["situation_id"]))
        return out[:k]

    # ------------------------------------------------------------------ dense (optional)
    def _dense_docs(self) -> list[tuple[int, str]]:
        docs = []
        for si, s in enumerate(self.situations):
            for fname in ("title", "phrasings", "underlying_questions"):
                for t in _as_list(s.get(fname)):
                    docs.append((si, t))
        return docs

    def attach_embedder(self, embedder, build: bool = False, cache_path: Path | None = None) -> bool:
        """Use the app's embedder (ananta/search/embed.py) for dense matching. Vectors of the situations' titles,
        phrasings and underlying questions are cached in ANANTA_HOME/vectors/kb-situations.<model>.npz (keyed by
        text hash, so edits re-embed only what changed). Without build=True, missing vectors mean no dense matching
        (returns False); matching then stays lexical. Never raises."""
        import numpy as np
        try:
            docs = self._dense_docs()
            keys = [hashlib.sha1(t.encode("utf-8")).hexdigest()[:16] for _, t in docs]
            if cache_path is None:
                from ..paths import ananta_home
                cache_path = ananta_home() / "vectors" / f"kb-situations.{getattr(embedder, 'slug', 'emb')}.npz"
            cache: dict[str, np.ndarray] = {}
            if cache_path.exists():
                z = np.load(cache_path)
                cache = {(k.decode() if isinstance(k, bytes) else str(k)): v for k, v in zip(z["keys"], z["vecs"])}
            missing = [i for i, k in enumerate(keys) if k not in cache]
            if missing and not build:
                self._dense = None
                return False
            for b in range(0, len(missing), 32):
                idx = missing[b:b + 32]
                for i, v in zip(idx, embedder.embed_docs([docs[i][1] for i in idx])):
                    cache[keys[i]] = np.asarray(v, dtype=np.float16)
            if missing:
                cache_path.parent.mkdir(parents=True, exist_ok=True)
                allk = sorted(cache)
                np.savez(cache_path, keys=np.asarray(allk, dtype="S16"), vecs=np.stack([cache[k] for k in allk]))
            if not docs:
                self._dense = None
                return False
            mat = np.stack([cache[k] for k in keys]).astype(np.float32)
            self._dense = (mat, np.array([d[0] for d in docs]), docs)
            self.embedder = embedder
            return True
        except Exception:
            self._dense = None
            return False

    def _dense_scores(self, user_text: str, case_file: dict | None, qvec=None, mask=None):
        if self._dense is None:
            return None
        import numpy as np
        mat, owners, _ = self._dense
        if qvec is None:
            if self.embedder is None:
                return None
            text = user_text or ""
            if case_file:
                text = " ".join(str(x) for x in [case_file.get("summary"), case_file.get("underlying_question")]
                                if x) or text
            try:
                qvec = self.embedder.embed_query(text[-2000:])
            except Exception:
                return None
        sims = mat @ np.asarray(qvec, dtype=np.float32)
        if mask is not None:
            sims = np.where(mask, sims, -1.0)
        best = np.full(len(self.situations), -1.0)
        np.maximum.at(best, owners, sims)
        return best

    # ------------------------------------------------------------------ concept graph
    def concept(self, concept_id: str) -> dict | None:
        """Any concept by id (Phase I or phase-2, any review status): for names and lookups, not for prompts."""
        return self.concepts.get(concept_id)

    def phase2_concept(self, concept_id: str) -> dict | None:
        """A phase-2 concept usable in prompts (checked, or draft with include_drafts)."""
        return self.phase2_concepts.get(concept_id)

    def concepts_for(self, concept_ids) -> list[dict]:
        """The usable phase-2 concepts among the given ids, in that order (render with concept_note or pass as
        render_for_prompt(concepts=…)). Phase I concepts stay with knowledge.py's own matching."""
        ids = [concept_ids] if isinstance(concept_ids, str) else list(concept_ids or [])
        return [self.phase2_concepts[c] for c in dict.fromkeys(ids) if c in self.phase2_concepts]

    def related_concepts(self, concept_ids, relations=None, direction: str = "both",
                         claim_types=None, limit: int | None = None) -> list[dict]:
        """Edges of the concept graph touching the given concepts: [{from, to, relation, claim_type, note, schools,
        source, loci, other}], where `other` is the concept at the far end. `relations` filters by relation (e.g.
        ("leads_to", "remedy_for", "often_confused_with")); direction "out" = edges from the concepts, "in" = edges
        into them. Ordered by the given concepts, then the order of `relations`, then text_says first."""
        ids = [c for c in ([concept_ids] if isinstance(concept_ids, str) else list(concept_ids or []))]
        rel_order = {r: i for i, r in enumerate(relations or RELATIONS)}
        ct_order = {c: i for i, c in enumerate(CLAIM_TYPES)}
        out, seen = [], set()
        for ci, cid in enumerate(ids):
            for e in self.relations:
                if relations and e.get("relation") not in rel_order:
                    continue
                if claim_types and e.get("claim_type") not in claim_types:
                    continue
                if direction in ("both", "out") and e.get("from") == cid:
                    other = e.get("to")
                elif direction in ("both", "in") and e.get("to") == cid:
                    other = e.get("from")
                else:
                    continue
                key = (e.get("from"), e.get("to"), e.get("relation"))
                if key in seen:
                    continue
                seen.add(key)
                d = {k: e.get(k) for k in ("from", "to", "relation", "claim_type", "note", "schools", "source",
                                           "loci")}
                d["other"] = other
                out.append((ci, rel_order.get(e.get("relation"), 99), ct_order.get(e.get("claim_type"), 9),
                            e.get("_file", ""), e.get("_line", 0), d))
        out.sort(key=lambda x: x[:5])
        res = [x[-1] for x in out]
        return res[:limit] if limit else res

    # ------------------------------------------------------------------ one call for the guide
    def gather(self, user_text: str, case_file: dict | None = None, passages=(), k: int = 2,
               concept_relations=("leads_to", "remedy_for", "often_confused_with"), max_relations: int = 6,
               qvec=None, max_notes: int = 6, max_concepts: int = 2) -> dict:
        """Matched situations, and locus notes in priority order: (1) the primary loci of the matched situations,
        (2) the retrieved passages, (3) the situations' supporting and contrast loci. Plus concept-graph edges for the
        situations' concepts (with display names), and the checked phase-2 concepts among the situations' concepts. Feed the result to render_for_prompt(**result, budget_words=…,
        shown_passages=cards)."""
        sits = self.match_situations(user_text, case_file, k=k, qvec=qvec)
        notes, seen = [], set()

        def add(ns):
            for n in ns:
                if _note_id(n) not in seen:
                    seen.add(_note_id(n))
                    notes.append(n)
        for m in sits:
            add(self.notes_for_situation(m["situation"], uses=("primary",)))
        add(self.notes_for_passages(passages))
        for m in sits:
            add(self.notes_for_situation(m["situation"], uses=("supporting", "contrast")))
        notes = notes[:max_notes]
        cids = []
        for m in sits:
            cids += [c for c in m["situation"].get("concepts") or [] if c not in cids]
        rels = self.related_concepts(cids, relations=concept_relations, limit=max_relations) if cids else []
        names = {c: (self.concepts.get(c) or {}).get("term_iast") or c for e in rels for c in (e["from"], e["to"])}
        concepts = self.concepts_for(cids)[:max_concepts]
        return {"situations": sits, "notes": notes, "relations": rels, "concept_names": names,
                "concepts": concepts}


def _n_words(shared: list[str]) -> int:
    return sum(1 for t in shared if not t.startswith("~"))


def _span_key(n: dict) -> tuple:
    lo, hi = ref_key(n.get("ref")), ref_key(n.get("ref_end") or n.get("ref"))
    width = 0
    if len(lo) == len(hi):
        for i, (a, b) in enumerate(zip(lo, hi)):
            if a != b and a[0] == b[0] and a[0] != 3:
                width = (b[1] - a[1]) * (1000 ** (len(lo) - i - 1))
                break
    return (width, n.get("_file", ""), n.get("_line", 0))


def _passage_refs(p) -> list[tuple[str, str | None, str]]:
    """(work_id, edition_id, ref) for a passage given as dict, card, hit or object."""
    get = (lambda k: p.get(k)) if isinstance(p, dict) else (lambda k: getattr(p, k, None))
    out = []
    work = get("work_id")
    pids = get("pids") or ([get("pid")] if get("pid") else [])
    if pids:
        for pid in pids:
            if ":" not in str(pid):
                continue
            ed, ref = str(pid).split(":", 1)
            out.append((work or _work_of_edition(ed), ed, ref))
    elif get("ref") is not None:
        ed = get("edition_id")
        out.append((work or (_work_of_edition(ed) if ed else None), ed, str(get("ref"))))
    return [(w, e, r) for w, e, r in out if w]


def _work_of_edition(edition_id: str | None) -> str | None:
    if not edition_id:
        return None
    return str(edition_id).split(".", 1)[0]


# ======================================================================================================== cache
_CACHE: dict[tuple, tuple[tuple, KB]] = {}
_LOCK = threading.Lock()


def get_kb(include_drafts: bool = False, root: Path | str | None = None) -> KB:
    """The loaded KB, reloaded only when a knowledge file is added, removed or changes (mtime/size). Cheap to call
    every turn (a few dozen stat calls). An embedder attached to an older instance is re-attached (from the cache
    on disk, no new embedding) after a reload."""
    key = (str(Path(root).resolve()) if root else "", include_drafts)
    sig = _signature(Path(root) if root else None)
    with _LOCK:
        hit = _CACHE.get(key)
        if hit and hit[0] == sig:
            return hit[1]
        kb = KB(root, include_drafts=include_drafts)
        if hit and hit[1].embedder is not None:
            kb.attach_embedder(hit[1].embedder, build=False)
        _CACHE[key] = (sig, kb)
        return kb


# ======================================================================================================== rendering
PROMPT_HEADER = (
    "ANANTA'S READING NOTES — reading aids written for Ananta, NOT scripture. Never quote them or present them as "
    "the words of a text; quote only the numbered sources. Each claim is labelled: \"Text:\" is what the passage "
    "itself says; a named commentator or tradition is that reader's view, not the text's; \"Application\" is "
    "Ananta's own suggestion and has limits; \"Contested:\" marks a real disagreement — say so when you use it. "
    "Heed every caution and misreading listed. Jaina, Buddhist and Lokāyata views appear only for comparison: "
    "they are not Hindu schools.")


def _school(s: str | None, short: bool = False) -> str:
    """Display name of a school id. Jaina, Buddhist and Lokāyata are marked as comparison positions (outside the
    Hindu schools); `short` gives the compact mark used in lists."""
    if not s:
        return ""
    k = str(s).strip().lower().replace(" ", "-")
    name = SCHOOL_NAMES.get(k, str(s).strip()[:1].upper() + str(s).strip()[1:])
    if k in COMPARISON_SCHOOLS:
        name += " [comparison]" if short else " — a comparison position, not a Hindu school"
    return name


def reading_label(r: dict) -> str:
    """The label a typed claim carries in the prompt."""
    ct = r.get("claim_type")
    if ct == "text_says":
        src = r.get("source") if isinstance(r.get("source"), dict) else None
        return "Text" + (f" ({locus_label(src.get('work_id', ''), src.get('ref', ''))})"
                         if src and src.get("ref") and src.get("work_id") else "") + ":"
    if ct == "commentator":
        who = r.get("who") or "A commentator"
        sch = _school(r.get("school"))
        tag = sch
        if not r.get("verified_in_library"):
            tag = (tag + "; " if tag else "") + "from scholarship, not in Ananta's library"
        return f"{who}" + (f" ({tag})" if tag else "") + ":"
    if ct == "tradition":
        return f"Tradition — {_school(r.get('school')) or r.get('who') or 'unnamed'}:"
    if ct == "contested":
        parties = r.get("parties")
        if isinstance(parties, list):
            parties = " vs ".join(str(p) for p in parties)
        parties = parties or r.get("who")
        return "Contested" + (f" ({parties})" if parties else "") + ":"
    if ct == "application":
        lim = r.get("limits")
        return "Application (Ananta's suggestion" + (f"; limits: {lim}" if lim else "") + "):"
    return "Note:"


def _strip_app(s: str) -> str:
    return re.sub(r"^\s*application\s*:\s*", "", str(s or ""), flags=re.I)


def _application_line(a: dict) -> str:
    lim = str(a.get("limits") or "").strip() or "not stated — use with care"
    return (f"Application (Ananta's suggestion; limits: {lim}): when {a.get('situation', '').strip()} — "
            f"{_strip_app(a.get('how'))}")


@dataclass
class _Block:
    kind: str           # "situation" | "note"
    header: str
    core: list[str]
    extras: list[list[str]] = field(default_factory=list)   # tiers; each tier is a list of lines
    tail: list[str] = field(default_factory=list)           # always kept, shown last (misreadings, cautions)

    def words(self, upto: list[int]) -> int:
        """Words as rendered: each line is a bullet ("- "), counted as one word."""
        return _words(self.header) + sum(_words(x) + 1 for x in self.core + self.tail) + sum(
            _words(x) + 1 for t, n in zip(self.extras, upto) for x in t[:n])


_SUGGESTION = "Application (Ananta's suggestion, not scripture):"


def _locus_line(lo: dict) -> str:
    line = (f"Passage ({lo.get('use', 'supporting')}): "
            f"{locus_label(lo.get('work_id', ''), str(lo.get('ref')), lo.get('ref_end'))} — {lo.get('why', '')}")
    return line + (f" CAUTION: {lo['caution']}" if lo.get("caution") else "")


def _situation_block(m: dict, shown: list[tuple] = ()) -> _Block:
    """Core: tensions, the first two practical suggestions, pitfalls, safety, and the situation's notes on any of its
    passages that are among the sources shown (with their cautions). Tier 1: the questions beneath it, two more
    suggestions, the primary passages. Tier 2: the rest."""
    s = m.get("situation", m)
    core = []
    if s.get("tensions"):
        core.append("Tensions: " + "; ".join(_as_list(s["tensions"])))
    pw = _as_list(s.get("practical_wisdom"))
    core += [f"{_SUGGESTION} {x}" for x in pw[:2]]
    loci = [lo for lo in s.get("loci") or [] if isinstance(lo, dict)]
    on_show = [lo for lo in loci if any(w == lo.get("work_id") and ranges_overlap(
        r, None, str(lo.get("ref")), lo.get("ref_end")) for w, _, r in shown)]
    core += [_locus_line(lo) for lo in on_show]
    tail = []
    if s.get("pitfalls"):
        tail.append("Pitfalls to avoid: " + "; ".join(_as_list(s["pitfalls"])))
    if s.get("safety"):
        tail.append("Safety: " + "; ".join(_as_list(s["safety"])))
    rest = [lo for lo in loci if lo not in on_show]
    uq = _as_list(s.get("underlying_questions"))
    tier1 = ([f"Questions beneath it: {'; '.join(uq)}"] if uq else []) + [f"{_SUGGESTION} {x}" for x in pw[2:4]] + \
        [_locus_line(lo) for lo in rest if lo.get("use") == "primary"]
    qa = _as_list(s.get("questions_worth_asking"))
    tier2 = [f"{_SUGGESTION} {x}" for x in pw[4:]] + ([f"Questions worth asking: {'; '.join(qa)}"] if qa else []) + \
        [_locus_line(lo) for lo in rest if lo.get("use") != "primary"]
    return _Block("situation", f"SITUATION: {s.get('title', s.get('situation_id'))}", core, [tier1, tier2], tail)


def _note_block(n: dict) -> _Block:
    """Core: the plain sense and what the text says; misreadings and cautions (always, shown last). Tier 1: up to
    three other readings (contested first, then commentators checked in the library) and the first application.
    Tier 2: the rest, context and key terms."""
    head = f"PASSAGE NOTE: {locus_label(n.get('work_id', ''), str(n.get('ref')), n.get('ref_end'))}"
    if n.get("edition_hint"):
        head += f" [{n['edition_hint']} numbering]"
    if n.get("title"):
        head += f" — {n['title']}"
    core = []
    if n.get("plain"):
        core.append(f"Text (plain sense): {n['plain']}")
    readings = [r for r in n.get("readings") or [] if isinstance(r, dict) and r.get("reading")]
    core += [f"{reading_label(r)} {r['reading']}" for r in readings if r.get("claim_type") == "text_says"]
    tail = []
    mis = _as_list(n.get("misreadings"))
    if mis:
        tail.append("Misreadings to avoid: " + "; ".join(mis))
    cau = _as_list(n.get("cautions"))
    if cau:
        tail.append("Cautions: " + "; ".join(cau))
    others = [r for r in readings if r.get("claim_type") != "text_says"]
    order = {"contested": 0, "commentator": 1, "tradition": 2, "application": 3}
    others.sort(key=lambda r: (order.get(r.get("claim_type"), 9), not r.get("verified_in_library")))
    apps = [a for a in n.get("applies_to") or [] if isinstance(a, dict) and a.get("how")]
    tier1 = [f"{reading_label(r)} {r['reading']}" for r in others[:3]] + [_application_line(a) for a in apps[:1]]
    tier2 = [f"{reading_label(r)} {r['reading']}" for r in others[3:]] + [_application_line(a) for a in apps[1:]]
    if n.get("context"):
        tier2.append(f"Context: {n['context']}")
    kt = [f"{t.get('term')} ({t.get('gloss')})" for t in n.get("key_terms") or [] if isinstance(t, dict)]
    if kt:
        tier2.append("Key terms: " + "; ".join(kt))
    return _Block("note", head, core, [tier1, tier2], tail)


def _view_label(school: str | None) -> str:
    k = str(school or "").strip().lower()
    if k in COMPARISON_SCHOOLS:
        return f"Comparison — {SCHOOL_NAMES.get(k, k)} (not a Hindu school):"
    if k.startswith(("scholarly", "modern-critical")):
        return f"Scholarship ({_school(k)}):"
    return f"Tradition — {_school(k) or 'unnamed'}:"


def _concept_block(c: dict) -> _Block:
    """A phase-2 concept: core = definition; always kept = misunderstandings and cautions; tier 1 = up to four
    school views (Jaina, Buddhist, Lokāyata marked as comparison positions) and the practical relevance as
    Ananta's suggestion; tier 2 = the remaining views."""
    gl = ", ".join(_as_list(c.get("english_glosses"))[:3])
    head = f"CONCEPT: {c.get('term_iast') or c.get('concept_id')}" + (f" ({gl})" if gl else "")
    core = [f"Definition (Ananta's summary): {c['definition']}"] if c.get("definition") else []
    tail = []
    mis = _as_list(c.get("misunderstandings"))
    if mis:
        tail.append("Misreadings to avoid: " + "; ".join(mis))
    cau = _as_list(c.get("cautions"))
    if cau:
        tail.append("Cautions: " + "; ".join(cau))
    views = [v for v in c.get("school_views") or [] if isinstance(v, dict) and v.get("view")]
    lines = [f"{_view_label(v.get('school'))} {v['view']}" for v in views]
    pr = _as_list(c.get("practical_relevance"))
    tier1 = lines[:4] + [f"{_SUGGESTION} {x}" for x in pr[:1]]
    tier2 = lines[4:] + [f"{_SUGGESTION} {x}" for x in pr[1:]]
    return _Block("concept", head, core, [tier1, tier2], tail)


def concept_note(c: dict) -> str:
    """A phase-2 concept in full (definition, school views, practical relevance, misreadings, cautions), labelled
    as in render_for_prompt. For a budgeted block use render_for_prompt(concepts=[c])."""
    b = _concept_block(c)
    return b.header + "".join("\n- " + x for x in b.core + [x for t in b.extras for x in t] + b.tail)


def _relation_line(e: dict, concept_names: dict | None = None) -> str:
    nm = lambda c: (concept_names or {}).get(c, c)  # noqa: E731
    label = {"text_says": "Text", "commentator": "Commentator", "tradition": "Tradition",
             "application": "Application (Ananta's suggestion)", "contested": "Contested"}.get(e.get("claim_type"),
                                                                                               "Note")
    sch = e.get("schools")
    if e.get("claim_type") in ("tradition", "contested") and sch and sch != ["all"]:
        label += " — " + ", ".join(_school(x, short=True) for x in sch)
    src = f" ({e['source']})" if e.get("source") else ""
    return f"{label}: {nm(e.get('from'))} {str(e.get('relation', '')).replace('_', ' ')} {nm(e.get('to'))}" \
           f"{' — ' + e['note'] if e.get('note') else ''}{src}"


def render_for_prompt(situations=(), notes=(), budget_words: int = 700, relations=(),
                      concept_names: dict | None = None, header: bool = True, shown_passages=(),
                      concepts=()) -> str:
    """Compact text for the model: situations, then passage notes, then concept links, every claim labelled with
    its type and attribution ("Text:", "Śaṅkara (Advaita):", "Tradition — Śrīvaiṣṇava:", "Application (Ananta's
    suggestion; limits: …)", "Contested (…):").

    `situations`: match dicts from KB.match_situations (or situation dicts), best first. `notes`: locus notes in
    priority order (KB.gather puts the matched situations' primary loci first, then the retrieved passages').
    `shown_passages`: the source cards the model sees; a situation's remarks on those passages (with cautions) are
    then always kept. `concepts`: phase-2 concept dicts (KB.concepts_for / gather), lowest priority of the entries.

    Truncation is deterministic. Entries are taken in priority order S1, N1, N2, S2, N3, N4, S3, N5, … — the core
    of each (with its misreadings, cautions, pitfalls and safety notes, which are never dropped from an entry that
    is shown) while it fits; an entry whose core does not fit is left out whole. Then the concept links (short),
    then the first tier of extras (more suggestions, other readings, the first application) entry by entry in the
    same order, then the second tier (remaining readings and applications, context, key terms). Returns "" when
    nothing fits."""
    shown = [x for p in shown_passages or () for x in _passage_refs(p)]
    sblocks = [_situation_block(m, shown) for m in situations or ()]
    nblocks = [_note_block(n) for n in notes or ()]
    order: list[_Block] = []
    ni = 0
    for i, sb in enumerate(sblocks):
        order.append(sb)
        order += nblocks[ni:ni + 2]
        ni += 2
    order += nblocks[ni:]
    cblocks = [_concept_block(c) for c in concepts or ()]
    order += cblocks
    left = budget_words - (_words(PROMPT_HEADER) if header else 0)
    upto: dict[int, list[int]] = {}
    for b in order:
        w = b.words([0] * len(b.extras))
        if w <= left:
            upto[id(b)] = [0] * len(b.extras)
            left -= w
    if not upto:
        return ""
    chosen = [b for b in order if id(b) in upto]
    rel_lines: list[str] = []
    for e in relations or ():
        line = _relation_line(e, concept_names)
        w = _words(line) + 1 + (0 if rel_lines else 2)
        if w > left:
            break
        left -= w
        rel_lines.append(line)
    for tier in range(2):
        for b in chosen:
            if tier >= len(b.extras):
                continue
            for line in b.extras[tier]:
                w = _words(line) + 1
                if w > left:
                    break
                upto[id(b)][tier] += 1
                left -= w
    out = [PROMPT_HEADER] if header else []
    for b in [b for b in sblocks + nblocks + cblocks if id(b) in upto]:
        extras = [x for t, n in zip(b.extras, upto[id(b)]) for x in t[:n]]
        lines = b.core + extras + b.tail
        out.append(b.header + "".join("\n- " + x for x in lines))
    if rel_lines:
        out.append("CONCEPT LINKS" + "".join("\n- " + x for x in rel_lines))
    return "\n\n".join(out)


# ======================================================================================================== validation
def _load_check_locus():
    p = REPO_ROOT / "tools" / "knowledge" / "check_locus.py"
    spec = importlib.util.spec_from_file_location("_ananta_check_locus", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class _RefChecker:
    """tools/knowledge/check_locus.py's `find`, memoised, plus an edition filter."""

    def __init__(self, db):
        self.db = db
        self.cl = _load_check_locus()
        self._memo: dict[tuple, list] = {}

    def rows(self, work_id, ref, end=None, any_edition=False):
        key = (work_id, str(ref), str(end) if end else None, any_edition)
        if key not in self._memo:
            try:
                self._memo[key] = self.cl.find(self.db, work_id, str(ref), str(end) if end else None,
                                               langs=None if any_edition else ("en",),
                                               conversation=not any_edition)
            except Exception:
                self._memo[key] = []
        return self._memo[key]

    def exists(self, work_id, ref, end=None, edition_id=None) -> bool:
        rows = self.rows(work_id, ref, end, any_edition=bool(edition_id))
        if edition_id:
            rows = [r for r in rows if r[0] == edition_id]
        return bool(rows)


def validate(root: Path | str | None = None, check_refs: bool = True, include_drafts: bool = True,
             only_file: str | None = None, db=None) -> tuple[KB, list[Problem]]:
    """Schema and reference problems in every entry (drafts too unless include_drafts=False; rejected entries are
    skipped). Refs are checked against the library with check_locus.py's logic when library.db exists."""
    kb = KB(root, include_drafts=True)
    probs = list(kb.load_problems)
    checker = None
    if check_refs:
        try:
            import sqlite3
            from ..paths import library_db_path
            if db is None and library_db_path().exists():
                db = sqlite3.connect(f"file:{library_db_path()}?mode=ro", uri=True)
            if db is not None:
                checker = _RefChecker(db)
        except Exception as e:  # pragma: no cover
            probs.append(Problem("library.db", 0, "warning", f"refs not checked: {e}"))
        if checker is None:
            probs.append(Problem("library.db", 0, "warning", "library.db not found: refs not checked"))

    def want(e):
        if only_file and not e["_file"].endswith(only_file.rstrip("/").split("knowledge/", 1)[-1]):
            return False
        st = e.get("status")
        return st != "rejected" and (include_drafts or st == "checked")

    def P(e, sev, msg):
        probs.append(Problem(e["_file"], e["_line"], sev, msg, e.get("status")))

    def check_status(e):
        st = e.get("status")
        if st not in STATUSES:
            P(e, "error", f"bad status {st!r} (expected one of {', '.join(STATUSES)})")
        if st == "checked" and not e.get("checked_by"):
            P(e, "error", "status 'checked' without checked_by")

    def check_locus_ref(e, work_id, ref, end, where, edition_id=None, severity="error"):
        if not work_id or ref in (None, ""):
            P(e, "error", f"{where}: missing work_id/ref")
            return
        if end and _cmp(ref_key(end), ref_key(ref)) not in (None, 1, 0):
            P(e, "error", f"{where}: ref_end {end} precedes ref {ref}")
        if checker and not checker.exists(work_id, ref, end, edition_id):
            P(e, severity, f"{where}: {work_id} {ref}{'–' + str(end) if end else ''}"
                           f"{' in ' + edition_id if edition_id else ''} not found in the library")

    concept_ids = set(kb.concepts)
    # ---- locus notes
    seen_ids: dict[tuple, int] = {}
    for e in kb.all_loci:
        if not want(e):
            continue
        check_status(e)
        for f in _LOCUS_REQUIRED:
            if f not in e or e[f] in (None, ""):
                P(e, "error", f"missing field {f}")
        if isinstance(e.get("readings"), list) and not e["readings"]:
            P(e, "warning", "no readings")
        for f in e:
            if not f.startswith("_") and f not in _LOCUS_KNOWN:
                P(e, "warning", f"unknown field {f}")
        nid = _note_id(e)
        if nid in seen_ids:
            P(e, "warning", f"duplicate locus note (also line {seen_ids[nid]})")
        seen_ids[nid] = e["_line"]
        hint = e.get("edition_hint")
        if hint and not str(hint).startswith(str(e.get("work_id")) + "."):
            P(e, "error", f"edition_hint {hint} is not an edition of {e.get('work_id')}")
        check_locus_ref(e, e.get("work_id"), e.get("ref"), e.get("ref_end"), "locus", edition_id=hint)
        for i, r in enumerate(e.get("readings") or []):
            w = f"readings[{i}]"
            if not isinstance(r, dict):
                P(e, "error", f"{w}: not an object")
                continue
            ct = r.get("claim_type")
            if ct not in CLAIM_TYPES:
                P(e, "error", f"{w}: bad claim_type {ct!r}")
                continue
            if not str(r.get("reading") or "").strip():
                P(e, "error", f"{w}: empty reading")
            if ct == "commentator" and not r.get("who"):
                P(e, "error", f"{w}: commentator reading without 'who'")
            if ct == "contested" and not (r.get("who") or r.get("parties")):
                P(e, "error", f"{w}: contested reading must name the parties ('who' or 'parties')")
            if ct == "tradition" and not (r.get("school") or r.get("who")):
                P(e, "error", f"{w}: tradition reading must name the school")
            src = r.get("source")
            if r.get("verified_in_library"):
                if not isinstance(src, dict) or not src.get("ref"):
                    P(e, "error", f"{w}: verified_in_library without a source locus")
                elif checker:
                    ed = src.get("edition_id")
                    if not checker.exists(src.get("work_id") or _work_of_edition(ed), src["ref"], src.get("ref_end"),
                                          ed):
                        P(e, "error", f"{w}: source {ed or src.get('work_id')} {src['ref']} not found in the library")
            elif ct in ("commentator", "tradition") and not r.get("reference"):
                P(e, "error", f"{w}: {ct} reading not verified in library and without a 'reference'")
        for i, a in enumerate(e.get("applies_to") or []):
            if not isinstance(a, dict) or not all(str(a.get(k) or "").strip() for k in ("situation", "how",
                                                                                      "limits")):
                P(e, "error", f"applies_to[{i}]: needs situation, how and limits")
        for c in e.get("concepts") or []:
            if concept_ids and c not in concept_ids:
                P(e, "warning", f"concept {c!r} not in concepts.jsonl/concepts.phase2.jsonl")
        for i, rl in enumerate(e.get("related") or []):
            if isinstance(rl, dict) and rl.get("ref"):
                check_locus_ref(e, rl.get("work_id"), rl.get("ref"), rl.get("ref_end"), f"related[{i}]",
                                severity="warning")
        nw = sum(_words(e.get(k)) for k in ("plain", "context")) + sum(
            _words(r.get("reading")) for r in e.get("readings") or [] if isinstance(r, dict))
        if nw > 600:
            P(e, "warning", f"long note ({nw} words; SPEC target 120–250)")
    # ---- situations
    sids: dict[str, int] = {}
    for e in kb.all_situations:
        if not want(e):
            continue
        check_status(e)
        for f in _SIT_REQUIRED:
            if not e.get(f):
                P(e, "error", f"missing field {f}")
        for f in e:
            if not f.startswith("_") and f not in _SIT_KNOWN:
                P(e, "warning", f"unknown field {f}")
        sid = e.get("situation_id")
        if sid in sids:
            P(e, "error", f"duplicate situation_id {sid} (also line {sids[sid]})")
        sids[sid] = e["_line"]
        if len(_as_list(e.get("phrasings"))) < 5:
            P(e, "warning", "fewer than 5 phrasings")
        loci = e.get("loci") or []
        if not 6 <= len(loci) <= 15:
            P(e, "warning", f"{len(loci)} loci (SPEC: 6–15)")
        if loci and len({lo.get("work_id") for lo in loci if isinstance(lo, dict)}) < 2:
            P(e, "warning", "all loci from one work (SPEC: several works)")
        for i, lo in enumerate(loci):
            if not isinstance(lo, dict):
                P(e, "error", f"loci[{i}]: not an object")
                continue
            if lo.get("use") not in LOCUS_USES:
                P(e, "error", f"loci[{i}]: bad use {lo.get('use')!r}")
            if not lo.get("why"):
                P(e, "error", f"loci[{i}]: missing why")
            check_locus_ref(e, lo.get("work_id"), lo.get("ref"), lo.get("ref_end"), f"loci[{i}]",
                            edition_id=lo.get("edition_hint"))
    all_sids = {s.get("situation_id") for s in kb.all_situations}
    for e in kb.all_situations:
        if want(e):
            for r in e.get("related_situations") or []:
                if r not in all_sids:
                    P(e, "warning", f"related situation {r!r} not defined (yet)")
    # ---- phase-2 concepts
    pids: dict[str, int] = {}
    for e in kb.all_phase2_concepts:
        if not want(e):
            continue
        check_status(e)
        for f in ("concept_id", "term_iast", "definition"):
            if not e.get(f):
                P(e, "error", f"missing field {f}")
        cid = e.get("concept_id")
        if cid in pids:
            P(e, "error", f"duplicate concept_id {cid} (also line {pids[cid]})")
        pids[cid] = e["_line"]
        for i, v in enumerate(e.get("school_views") or []):
            if not isinstance(v, dict) or not v.get("school") or not v.get("view"):
                P(e, "error", f"school_views[{i}]: needs school and view")
        for i, lo in enumerate(e.get("key_loci") or []):
            if isinstance(lo, dict) and lo.get("ref") and lo.get("work_id"):     # Phase I style: "work" title only
                check_locus_ref(e, lo.get("work_id"), lo.get("ref"), lo.get("ref_end"), f"key_loci[{i}]",
                                severity="warning")
    # ---- relations
    for e in kb.all_relations:
        if not want(e):
            continue
        check_status(e)
        for f in _REL_REQUIRED:
            if not e.get(f):
                P(e, "error", f"missing field {f}")
        for f in e:
            if not f.startswith("_") and f not in _REL_KNOWN:
                P(e, "warning", f"unknown field {f}")
        if e.get("relation") and e["relation"] not in RELATIONS:
            P(e, "error", f"bad relation {e['relation']!r}")
        if e.get("claim_type") and e["claim_type"] not in CLAIM_TYPES:
            P(e, "error", f"bad claim_type {e['claim_type']!r}")
        if e.get("relation") == "disputed_between" and not e.get("schools"):
            P(e, "error", "disputed_between without schools")
        for k in ("from", "to"):
            if e.get(k) and concept_ids and e[k] not in concept_ids:
                P(e, "error", f"{k} concept {e[k]!r} not in concepts.jsonl/concepts.phase2.jsonl")
        for i, lo in enumerate(e.get("loci") or []):
            check_locus_ref(e, lo.get("work_id"), lo.get("ref"), lo.get("ref_end"), f"loci[{i}]")
    return kb, probs


# ======================================================================================================== evaluation
def leave_one_out(kb: KB, use_dense: bool = False, k: int = 3) -> dict:
    """Hold out each phrasing of each situation, rebuild the lexical index without it, and match it against the rest
    (its own situation keeps its title, other phrasings, questions and tensions). Reports top-1/top-k accuracy over
    held-out phrasings, with and without the no-match floor (a phrasing that falls below the floor counts as a miss)."""
    import numpy as np
    n = top1 = topk = top1_floor = topk_floor = abstain = 0
    misses = []
    dense = kb._dense if use_dense else None
    try:
        for si, s in enumerate(kb.situations):
            for pi, p in enumerate(_as_list(s.get("phrasings"))):
                kb._index_situations(drop=(si, pi))
                mask = None
                if dense is not None:
                    mat, owners, docs = dense
                    mask = np.array([not (o == si and t == p) for o, t in zip(owners, (d[1] for d in docs))])
                lex = kb._lexical(kb._query_tokens(p, None))
                ds = kb._dense_scores(p, None, mask=mask) if dense is not None else None
                rows = []
                for sc, j, shared in lex:
                    d = ds[j] if ds is not None else None
                    tot = sc + (kb.DENSE_WEIGHT * max(0.0, d - kb.DENSE_FLOOR) / (1 - kb.DENSE_FLOOR)
                                if d is not None else 0.0)
                    ok = tot >= (kb.MIN_SCORE if ds is None else kb.MIN_SCORE_DENSE) and (_n_words(shared) >= kb.MIN_SHARED or
                                                  (d is not None and d >= kb.DENSE_FLOOR + 0.06))
                    rows.append((tot, j, ok))
                rows.sort(key=lambda r: (-r[0], kb.situations[r[1]]["situation_id"]))
                ranked = [j for _, j, _ in rows]
                kept = [j for _, j, ok in rows if ok]
                n += 1
                top1 += ranked[0] == si
                topk += si in ranked[:k]
                top1_floor += bool(kept) and kept[0] == si
                topk_floor += si in kept[:k]
                abstain += not kept
                if ranked[0] != si:
                    misses.append((s["situation_id"], p, kb.situations[ranked[0]]["situation_id"]))
    finally:
        kb._index_situations()
    return {"n": n, "top1": top1 / max(n, 1), f"top{k}": topk / max(n, 1), "top1_with_floor": top1_floor / max(n, 1),
            f"top{k}_with_floor": topk_floor / max(n, 1), "abstained": abstain / max(n, 1), "misses": misses}


def eval_paraphrases(kb: KB, items: list[dict], k: int = 3) -> dict:
    """items: [{"text", "expect": [situation_id, ...] or [] for 'no situation should match'}]. Only items whose
    expected situations are loaded count toward accuracy."""
    have = {s["situation_id"] for s in kb.situations}
    n = top1 = topk = 0
    neg = neg_ok = 0
    rows = []
    for it in items:
        got = [m["situation_id"] for m in kb.match_situations(it["text"], k=k)]
        exp = [e for e in it.get("expect") or [] if e in have]
        if not it.get("expect"):
            neg += 1
            neg_ok += not got
            rows.append(("NEG", it["text"][:70], got))
            continue
        if not exp:
            continue
        n += 1
        top1 += bool(got) and got[0] in exp
        topk += bool(set(got[:k]) & set(exp))
        rows.append(("OK " if got and got[0] in exp else ("~  " if set(got) & set(exp) else "MISS"),
                     it["text"][:70], got, exp))
    return {"n": n, "top1": top1 / max(n, 1), f"top{k}": topk / max(n, 1), "negatives": neg,
            "negatives_rejected": neg_ok / max(neg, 1), "rows": rows}


PARAPHRASE_FILE = REPO_ROOT / "tests" / "data" / "kb_situation_paraphrases.jsonl"
# written after the matcher's parameters were frozen, never used for tuning
FRESH_PARAPHRASE_FILE = REPO_ROOT / "tests" / "data" / "kb_situation_paraphrases_fresh.jsonl"


# ======================================================================================================== CLI
def _main(argv: list[str] | None = None) -> int:
    import argparse
    ap = argparse.ArgumentParser(prog="python -m ananta.guide.kb")
    sub = ap.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("validate", help="counts by file/status and schema/reference problems")
    v.add_argument("--checked-only", action="store_true", help="validate only checked entries")
    v.add_argument("--no-refs", action="store_true", help="skip library reference checks")
    v.add_argument("--file", help="only this knowledge file")
    v.add_argument("--warnings", action="store_true", help="list warnings too (default: count them)")
    v.add_argument("--max", type=int, default=200, help="list at most this many problems")
    m = sub.add_parser("match", help="match a message to situations")
    m.add_argument("text")
    m.add_argument("--include-drafts", action="store_true")
    m.add_argument("-k", type=int, default=3)
    m.add_argument("--render", action="store_true")
    m.add_argument("--budget", type=int, default=700)
    em = sub.add_parser("embed", help="build the dense-vector cache for situation matching (app's embedder)")
    em.add_argument("--include-drafts", action="store_true")
    e = sub.add_parser("eval-match", help="leave-one-out and paraphrase accuracy of situation matching")
    e.add_argument("--include-drafts", action="store_true")
    e.add_argument("--dense", action="store_true", help="also use the app's embedder (builds the vector cache)")
    e.add_argument("--misses", action="store_true")
    e.add_argument("--no-loo", action="store_true", help="skip leave-one-out (slow with --dense)")
    for sp in (v, m, e, em):
        sp.add_argument("--root", help="knowledge directory (default: the repository's knowledge/)")
    a = ap.parse_args(argv)
    root = Path(a.root) if a.root else None

    if a.cmd == "validate":
        kb, probs = validate(root, check_refs=not a.no_refs, include_drafts=not a.checked_only, only_file=a.file)
        print("Entries by file and status:")
        for f, c in sorted(kb.counts().items()):
            if a.file and not f.endswith(a.file.split("knowledge/", 1)[-1]):
                continue
            print(f"  {f:55} " + "  ".join(f"{s}={n}" for s, n in sorted(c.items())))
        tot = Counter()
        for c in kb.counts().values():
            tot.update(c)
        print(f"  {'TOTAL':55} " + "  ".join(f"{s}={n}" for s, n in sorted(tot.items())))
        print(f"  concepts: {len(kb.concepts)}")
        errs = [p for p in probs if p.severity == "error"]
        warns = [p for p in probs if p.severity == "warning"]
        shown = errs + (warns if a.warnings else [])
        for p in shown[:a.max]:
            print(p)
        if len(shown) > a.max:
            print(f"… {len(shown) - a.max} more")
        by = Counter((p.severity, p.status) for p in probs)
        print("Problems: " + ", ".join(f"{s}[{st}]={n}" for (s, st), n in sorted(by.items(), key=str)) if probs
              else "Problems: none")
        return 1 if errs else 0

    if a.cmd == "match":
        kb = KB(root, include_drafts=a.include_drafts)
        ms = kb.match_situations(a.text, k=a.k)
        for mm in ms:
            print(f"{mm['score']:7.2f}  {mm['situation_id']:40} terms={mm['terms']}")
        if not ms:
            print("(no situation matches)")
        if a.render:
            g = kb.gather(a.text, k=a.k)
            print()
            print(render_for_prompt(**g, budget_words=a.budget))
        return 0

    if a.cmd == "embed":
        from ..search.embed import EmbedConfig, Embedder
        kb = KB(root, include_drafts=a.include_drafts)
        ok = kb.attach_embedder(Embedder(EmbedConfig()), build=True)
        print(f"situation vectors {'ready' if ok else 'NOT built'} for {len(kb.situations)} situations")
        return 0 if ok else 1

    if a.cmd == "eval-match":
        kb = KB(root, include_drafts=a.include_drafts)
        if a.dense:
            from ..search.embed import EmbedConfig, Embedder
            print("dense:", kb.attach_embedder(Embedder(EmbedConfig()), build=True))
        if not a.no_loo:
            r = leave_one_out(kb, use_dense=a.dense)
            print(f"situations={len(kb.situations)} leave-one-out phrasings n={r['n']}: top1={r['top1']:.3f} "
                  f"top3={r['top3']:.3f} | with no-match floor: top1={r['top1_with_floor']:.3f} "
                  f"top3={r['top3_with_floor']:.3f} abstained={r['abstained']:.3f}")
            if a.misses:
                for x in r["misses"]:
                    print("  miss", x)
        for path in (PARAPHRASE_FILE, FRESH_PARAPHRASE_FILE):
            if not path.exists():
                continue
            items = [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]
            p = eval_paraphrases(kb, items)
            print(f"{path.name} n={p['n']}: top1={p['top1']:.3f} top3={p['top3']:.3f}; unrelated messages "
                  f"rejected {p['negatives_rejected']:.3f} of {p['negatives']}")
            if a.misses:
                for row in p["rows"]:
                    print("  ", *row)
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(_main())
