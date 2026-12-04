"""Public-domain English (and one Sanskrit) Vedic, Upaniṣadic, Vedānta, dharma, yoga and bhakti texts
from the Internet Sacred Text Archive (https://sacred-texts.com/hin/).

All downloads go through `ananta.ingest.fetch.get` (robots.txt, ≥1 s per host, raw/ cache), via
`sacred_vedic_html.fetch_html`, which turns HTTP refusals and bot-challenge pages into `Blocked`.
Nothing is written for a text whose pages could not all be read and parsed.

Design (see docs/ingest/SACRED_VEDIC.md):
  * VOLUMES lists the books (one sacred-texts index page each) with translator, year and default
    URL; the URL is confirmed (or discovered) on https://sacred-texts.com/hin/index.htm.
  * SPECS lists the editions to make. A spec selects a range of a volume's table of contents
    (`start`/`stop` regexes on the link text) and names an engine:
      - "structured": verse/sūtra-numbered text; headings such as "SIXTH PRAPÂTHAKA." /
        "EIGHTH KHANDA." set the upper levels of the ref (levels + keyword regexes); numbered
        paragraphs ("7. ...") give the last component. Unnumbered paragraphs are appended to the
        current verse (they are part of the translation of that verse in SBE style), or become
        prose passages "<section>.p<n>" before the first verse of a section.
      - "hymns": one page per hymn (Griffith); book/hymn from the file name, verse numbers at
        line starts.
      - "sutra": sūtra + commentary (Thibaut/Śaṅkara, Thibaut/Rāmānuja, Johnston). Numbered
        paragraphs that continue the sūtra sequence are sūtras (one edition); all other
        paragraphs are commentary "<sūtra ref>.p<n>" (a second, commentary edition).
      - "prose": unnumbered text, one passage per paragraph "<section>.p<n>".
      - "auto": "structured" if most paragraphs are numbered, otherwise "prose".
      - "rvsan": Devanagari Ṛgveda pages split on "॥ n ॥" verse markers.
  * Translator footnotes become kind "note" passages "<anchor ref>.n<k>" (in the commentary
    edition for sūtra texts). Printed-page numbers go to extra.page, never into the text.
  * Validation per edition: pages parsed vs. the site's table of contents, numbering continuity,
    known verse counts, DCS per-section counts where the ref systems agree, 10 seeded random spot
    checks of passage text against the raw HTML, and a navigation-only-passage check. An edition
    that fails the quality gate is not written (reported instead).
"""
from __future__ import annotations

import json
import random
import re
import sys
import urllib.parse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import Callable

import httpx

from ..corpus import Edition, EditionWriter, Passage, corpus_dir, iter_passages
from ..paths import logs_dir
from ..textutil import detect_script, quote_key
from .sacred_vedic_html import (NAV_WORDS, Blocked, NotClassicPage, Page, TocEntry, fetch_html,
                                heading_tokens, index_metadata, number_value, page_plain_text,
                                parse_index, parse_page, plain)

SOURCE_ID = "sacred-texts"
INGESTER = "ananta.ingest.sacred_vedic"
BASES = ("https://sacred-texts.com", "https://archive.sacred-texts.com")
HIN_INDEX = "/hin/index.htm"
PD_CUTOFF = 1929

# TOC entries that are never part of a work's text range
EXCLUDE_PAGE = re.compile(r"^(introduction|introductory|preface|contents|table of contents|index|general index|"
                          r"title page|front ?matter|abbreviations|transliteration|errata|corrigenda|addenda|"
                          r"bibliograph|list of|plan of|note on|translator|editor|dedication)", re.I)
STOP_DEFAULT = re.compile(r"^(index|general index|transliteration|errata|corrigenda|addenda|bibliograph)", re.I)


# ================================================================================================
# catalog

@dataclass
class Volume:
    path: str            # default index path on sacred-texts
    find: str            # regex on plain() link text of /hin/index.htm (discovery fallback)
    title: str           # bibliographic title
    translator: str | None
    year: str | None     # year(s) of publication of the translation (verified on the index page)
    series: str = ""


VOLUMES: dict[str, Volume] = {
    "rigveda": Volume("/hin/rigveda/index.htm", r"rig ?veda", "The Hymns of the Rigveda", "Ralph T. H. Griffith", "1896"),
    "rvsan": Volume("/hin/rvsan/index.htm", r"rig ?veda.*sanskrit|sanskrit.*rig ?veda", "Rig Veda — Sanskrit text", None, None),
    "av": Volume("/hin/av/index.htm", r"atharva", "The Hymns of the Atharvaveda", "Ralph T. H. Griffith", "1895–1896"),
    "sbe42": Volume("/hin/sbe42/index.htm", r"hymns of the atharva.?veda|bloomfield", "Hymns of the Atharva-Veda", "Maurice Bloomfield", "1897", "SBE 42"),
    "sv": Volume("/hin/sv.htm", r"sama ?veda", "The Hymns of the Samaveda", "Ralph T. H. Griffith", "1895"),
    "wyv": Volume("/hin/wyv/index.htm", r"white yajur|texts of the white", "The Texts of the White Yajurveda", "Ralph T. H. Griffith", "1899"),
    "yv": Volume("/hin/yv/index.htm", r"taittiriya sa[mn]hita|black yajus|yajur ?veda", "The Veda of the Black Yajus School entitled Taittiriya Sanhita", "Arthur Berriedale Keith", "1914"),
    "sbe01": Volume("/hin/sbe01/index.htm", r"upanishads?,? (part|vol\.?) (1|i)\b", "The Upanishads, Part I", "F. Max Müller", "1879", "SBE 1"),
    "sbe15": Volume("/hin/sbe15/index.htm", r"upanishads?,? (part|vol\.?) (2|ii)\b", "The Upanishads, Part II", "F. Max Müller", "1884", "SBE 15"),
    "upan-mc": Volume("/hin/upan/index.htm", r"mead|chattopadhyaya", "The Upanishads", "G. R. S. Mead and Jagadisha Chandra Chattopadhyaya", "1896"),
    "tmu": Volume("/hin/tmu/index.htm", r"thirty minor upanishads", "Thirty Minor Upanishads", "K. Narayanasvami Aiyar", "1914"),
    "sbe12": Volume("/hin/sbr/sbe12/index.htm", r"satapatha.*(part|vol\.?) (1|i)\b", "The Satapatha-Brahmana, Part I", "Julius Eggeling", "1882", "SBE 12"),
    "sbe26": Volume("/hin/sbr/sbe26/index.htm", r"satapatha.*(part|vol\.?) (2|ii)\b", "The Satapatha-Brahmana, Part II", "Julius Eggeling", "1885", "SBE 26"),
    "sbe41": Volume("/hin/sbr/sbe41/index.htm", r"satapatha.*(part|vol\.?) (3|iii)\b", "The Satapatha-Brahmana, Part III", "Julius Eggeling", "1894", "SBE 41"),
    "sbe43": Volume("/hin/sbr/sbe43/index.htm", r"satapatha.*(part|vol\.?) (4|iv)\b", "The Satapatha-Brahmana, Part IV", "Julius Eggeling", "1897", "SBE 43"),
    "sbe44": Volume("/hin/sbr/sbe44/index.htm", r"satapatha.*(part|vol\.?) (5|v)\b", "The Satapatha-Brahmana, Part V", "Julius Eggeling", "1900", "SBE 44"),
    "sbe34": Volume("/hin/sbe34/index.htm", r"vedanta.?sutras?.*(part|vol\.?) (1|i)\b.*sankara|vedanta.*sbe ?34", "The Vedânta-Sûtras with the Commentary by Sankarâkârya, Part I", "George Thibaut", "1890", "SBE 34"),
    "sbe38": Volume("/hin/sbe38/index.htm", r"vedanta.?sutras?.*(part|vol\.?) (2|ii)\b.*sankara|vedanta.*sbe ?38", "The Vedânta-Sûtras with the Commentary by Sankarâkârya, Part II", "George Thibaut", "1896", "SBE 38"),
    "sbe48": Volume("/hin/sbe48/index.htm", r"ramanuja", "The Vedânta-Sûtras with the Commentary by Râmânuja", "George Thibaut", "1904", "SBE 48"),
    "sbe08": Volume("/hin/sbe08/index.htm", r"bhagavadgita.*sanatsugatiya|telang|sbe ?0?8\b", "The Bhagavadgîtâ with the Sanatsugâtîya and the Anugîtâ", "Kâshinâth Trimbak Telang", "1882", "SBE 8"),
    "arnold": Volume("/hin/gita/index.htm", r"song celestial|arnold", "The Song Celestial, or Bhagavad-Gîtâ", "Sir Edwin Arnold", "1885"),
    "manu": Volume("/hin/manu.htm", r"laws of manu", "The Laws of Manu", "Georg Bühler", "1886", "SBE 25"),
    "sbe02": Volume("/hin/sbe02/index.htm", r"sacred laws of the aryas.*(part|vol\.?) (1|i)\b|apastamba.*gautama", "The Sacred Laws of the Âryas, Part I: Âpastamba and Gautama", "Georg Bühler", "1879", "SBE 2"),
    "sbe14": Volume("/hin/sbe14/index.htm", r"sacred laws of the aryas.*(part|vol\.?) (2|ii)\b|vasishtha.*baudhayana", "The Sacred Laws of the Âryas, Part II: Vâsishtha and Baudhâyana", "Georg Bühler", "1882", "SBE 14"),
    "sbe29": Volume("/hin/sbe29/index.htm", r"grihya.?sutras?.*(part|vol\.?) (1|i)\b", "The Grihya-Sûtras, Part I", "Hermann Oldenberg", "1886", "SBE 29"),
    "sbe30": Volume("/hin/sbe30/index.htm", r"grihya.?sutras?.*(part|vol\.?) (2|ii)\b", "The Grihya-Sûtras, Part II", "Hermann Oldenberg", "1892", "SBE 30"),
    "sbe07": Volume("/hin/sbe07/index.htm", r"institutes of vishnu", "The Institutes of Vishnu", "Julius Jolly", "1880", "SBE 7"),
    "sbe33": Volume("/hin/sbe33/index.htm", r"minor law.?books", "The Minor Law-Books: Nârada, Brihaspati", "Julius Jolly", "1889", "SBE 33"),
    "yogasutra": Volume("/hin/yogasutr.htm", r"yoga sutras", "The Yoga Sutras of Patanjali: The Book of the Spiritual Man", "Charles Johnston", "1912"),
    "nbs": Volume("/hin/nbs/index.htm", r"narada sutra|narada bhakti", "Narada Sutra: An Inquiry into Love (Bhakti-Jijnasa)", "E. T. Sturdy", "1896"),
    "tiru": Volume("/hin/tiru/index.htm", r"tiruvacagam|tiruvachakam|tiruvasagam", "The Tiruvaçagam or 'Sacred Utterances' of the Tamil Poet, Saint and Sage Mâṇikka-Vâçagar", "G. U. Pope", "1900"),
    "kural": Volume("/hin/kural/index.htm", r"\bkural\b", "The Sacred Kurral of Tiruvalluva-Nayanar", "W. H. Drew, John Lazarus, F. W. Ellis, G. U. Pope", "1886"),
    "kabir": Volume("/hin/sok/index.htm", r"kabir", "Songs of Kabîr", "Rabindranath Tagore (with Evelyn Underhill)", "1915"),
}

# titles that are surveyed on /hin/index.htm but have no ingestion spec (reported with the reason)
SURVEY_ONLY = {
    r"vivekananda": "Vivekananda's works: none expected on sacred-texts/hin; would need a spec once located and dated",
    r"ramakrishna": "Gospel of Sri Ramakrishna (1942) — in copyright; skipped by policy",
    r"yoga.?vas[ih]?[sh]?tha": "Yoga Vāsiṣṭha (Vihari-Lala Mitra 1891) — would need a spec if present",
    r"ashtavakra": "Aṣṭāvakra Gītā — the translation on sacred-texts (if present) post-dates 1929; skipped unless shown PD",
    r"sankhya|samkhya": "Sāṅkhya-kārikā — would need a spec if a pre-1929 translation is present",
}

_L = lambda *pairs: list(pairs)  # noqa: E731  (levels helper)


@dataclass
class Spec:
    edition_id: str
    work_id: str
    title: str
    label: str                       # ref_label prefix, e.g. "Chāndogya Upaniṣad (Müller)"
    volumes: list[str]
    engine: str                      # structured | hymns | sutra | prose | auto | rvsan
    ref_system: str
    start: str | None = None         # regex on plain(TOC text): first entry of the work in each volume
    stop: str | None = None          # regex on plain(TOC text): first entry after the work
    levels: list = field(default_factory=list)   # [(level name, keyword regex on plain text)]
    bare_level: str | None = None    # a heading that is only "IV." sets this level
    explicit_heading: str | None = None  # regex with groups for all levels, e.g. r"^([ivxl]+), (\d+)\."
    verse_re: str = r"^(\d+)\.\s+"
    lines: bool = False              # verse numbers at line starts inside paragraphs
    max_gap: int = 2
    poetry: bool = False
    skip_preamble: bool = False      # ignore text before the first structural heading
    ref_fn: Callable | None = None   # (values, n) -> (ref, alt_refs) | None (= skip)
    unit_re: str | None = None       # hymns engine: regex on the page file name, groups = ref levels
    ref_system_prose: str | None = None   # auto engine: ref_system when the text is unnumbered
    commentary: dict | None = None   # sutra engine: second edition
    expected: dict | None = None     # section -> expected verse count
    dcs: bool = False                # compare per-section counts with <work>.sa.dcs
    selection: bool = False          # an anthology/selection: never "complete"
    kind: str = "translation"
    lang: str = "en"
    author: str | None = None
    commentary_on: str | None = None
    notes: str = ""
    priority: int = 5


def _katha(vals, n):
    a, v = (vals + [None, None])[:2]
    if a is None or v is None:
        return f"{a or 0}.{v or 0}.{n}", {}
    local, consecutive = (v - 3, v) if (a == 2 and v > 3) else (v, v + 3 if a == 2 else v)
    return f"{a}.{local}.{n}", {"dcs": f"{consecutive}.{n}"}


def _aitareya_up(vals, n):
    ar, ad, kh = (vals + [None] * 3)[:3]
    if ar == 2 and ad in (4, 5, 6):
        return f"{ad - 3}.{kh or 1}.{n}", {"aitareya-aranyaka": f"2.{ad}.{kh or 1}.{n}"}
    return None


def _aitareya_ar(vals, n):
    ar, ad, kh = (vals + [None] * 3)[:3]
    if ar == 2 and ad in (4, 5, 6):
        return None  # = Aitareya Upaniṣad, ingested as aitareya-upanishad.en.muller
    return ".".join(str(x or 0) for x in (ar, ad, kh)) + f".{n}", {}


def _narada(vals, n):
    title, ch = (vals + [None, None])[:2]
    if title is None:
        return f"intro.{ch or 0}.{n}", {}
    return f"{title}.{n}", {}


def _gita_alt(vals, n):
    ch = vals[0] if vals else 0
    alt = {"701-verse": f"13.{n + 1}"} if ch == 13 else {}
    return f"{ch}.{n}", alt


MULLER = "Müller's numbering as printed (conventional)"
_UP = "upanishad"


def _up(eid, work, label, vol, start, levels, ref_system, **kw):
    return Spec(edition_id=eid, work_id=work, title=f"{label} — tr. F. Max Müller ({VOLUMES[vol].series}, "
                f"{VOLUMES[vol].year})", label=f"{label} (Müller)", volumes=[vol], engine="structured",
                ref_system=ref_system, start=start, levels=levels, dcs=kw.pop("dcs", True), priority=1, **kw)


SPECS: list[Spec] = [
    # ---------------------------------------------------------------- Upaniṣads (Müller, SBE 1 & 15)
    _up("chandogya-upanishad.en.muller", "chandogya-upanishad", "Chāndogya Upaniṣad", "sbe01", r"khandogya|chandogya|chhandogya",
        _L(("prapathaka", "prapathaka"), ("khanda", "khanda")), "prapāṭhaka.khaṇḍa.verse (" + MULLER + ")"),
    _up("kena-upanishad.en.muller", "kena-upanishad", "Kena (Talavakāra) Upaniṣad", "sbe01", r"talavakara|\bkena\b",
        _L(("khanda", "khanda")), "khaṇḍa.verse (" + MULLER + ")"),
    _up("aitareya-upanishad.en.muller", "aitareya-upanishad", "Aitareya Upaniṣad", "sbe01", r"aitareya",
        _L(("aranyaka", "aranyaka"), ("adhyaya", "adhyaya"), ("khanda", "khanda")),
        "adhyāya.khaṇḍa.verse (= Aitareya Āraṇyaka II.4–6; alt_refs give the Āraṇyaka ref)", ref_fn=_aitareya_up),
    _up("aitareya-aranyaka.en.muller", "aitareya-aranyaka", "Aitareya Āraṇyaka", "sbe01", r"aitareya",
        _L(("aranyaka", "aranyaka"), ("adhyaya", "adhyaya"), ("khanda", "khanda")),
        "āraṇyaka.adhyāya.khaṇḍa.verse (II.4–6 = Aitareya Upaniṣad, stored under aitareya-upanishad.en.muller)",
        ref_fn=_aitareya_ar, dcs=False),
    _up("kaushitaki-upanishad.en.muller", "kaushitaki-upanishad", "Kauṣītaki Upaniṣad", "sbe01", r"kaushitaki|kausitaki",
        _L(("adhyaya", "adhyaya")), "adhyāya.verse (" + MULLER + ")"),
    _up("isha-upanishad.en.muller", "isha-upanishad", "Īśā (Vājasaneyi-saṃhitā) Upaniṣad", "sbe01",
        r"vagasaneyi|\bisa\b|isha|isavasya", [], "verse (1–18)", dcs=False),
    _up("katha-upanishad.en.muller", "katha-upanishad", "Kaṭha Upaniṣad", "sbe15", r"\bkatha\b|kathopanishad",
        _L(("adhyaya", "adhyaya"), ("valli", "valli")),
        "adhyāya.vallī.verse (vallīs renumbered within each adhyāya; alt_refs.dcs = consecutive vallī 1–6)", ref_fn=_katha,
        dcs=False),
    _up("mundaka-upanishad.en.muller", "mundaka-upanishad", "Muṇḍaka Upaniṣad", "sbe15", r"mundaka",
        _L(("mundaka", "mundaka"), ("khanda", "khanda")), "muṇḍaka.khaṇḍa.verse (" + MULLER + ")"),
    _up("taittiriya-upanishad.en.muller", "taittiriya-upanishad", "Taittirīya Upaniṣad", "sbe15", r"taittiriya",
        _L(("valli", "valli"), ("anuvaka", "anuvaka")), "vallī.anuvāka.verse (" + MULLER + ")"),
    _up("brihadaranyaka-upanishad.en.muller", "brihadaranyaka-upanishad", "Bṛhadāraṇyaka Upaniṣad", "sbe15",
        r"brihadaranyaka|brhadaranyaka", _L(("adhyaya", "adhyaya"), ("brahmana", "brahmana")),
        "adhyāya.brāhmaṇa.verse (Kāṇva recension, " + MULLER + ")"),
    _up("shvetashvatara-upanishad.en.muller", "shvetashvatara-upanishad", "Śvetāśvatara Upaniṣad", "sbe15",
        r"svetasvatara|shvetashvatara", _L(("adhyaya", "adhyaya")), "adhyāya.verse (" + MULLER + ")"),
    _up("prashna-upanishad.en.muller", "prashna-upanishad", "Praśna Upaniṣad", "sbe15", r"prasna|prashna",
        _L(("prasna", r"question|prasna")), "praśna.verse (" + MULLER + ")", dcs=False),
    _up("maitrayaniya-upanishad.en.muller", "maitrayaniya-upanishad", "Maitrāyaṇīya (Maitri) Upaniṣad", "sbe15",
        r"maitrayana|maitrayaniya|maitri", _L(("prapathaka", "prapathaka")), "prapāṭhaka.verse (" + MULLER + ")", dcs=False),

    # ---------------------------------------------------------------- Brahma-sūtra (Thibaut)
    Spec("brahma-sutra.en.thibaut-shankara", "brahma-sutra", "Brahma-sūtra (Vedānta-sūtras) as read by Śaṅkara — tr. G. Thibaut (SBE 34, 38)",
         "Brahma-sūtra (Thibaut/Śaṅkara)", ["sbe34", "sbe38"], "sutra",
         "adhyāya.pāda.sūtra (Śaṅkara's sūtra division, 555 sūtras)", start=r"adhyaya|pada",
         levels=_L(("adhyaya", "adhyaya"), ("pada", "pada")), skip_preamble=True, priority=1,
         expected={"1.1": 31, "1.2": 32, "1.3": 43, "1.4": 28, "2.1": 37, "2.2": 45, "2.3": 53, "2.4": 22,
                   "3.1": 27, "3.2": 41, "3.3": 66, "3.4": 52, "4.1": 19, "4.2": 21, "4.3": 16, "4.4": 22},
         commentary=dict(edition_id="brahma-sutra.cm.en.thibaut-shankara", title="Śaṅkara's Brahmasūtra-bhāṣya — tr. G. Thibaut (SBE 34, 38)",
                         label="Śaṅkara, Brahmasūtra-bhāṣya (Thibaut)", author="Śaṅkara, tr. G. Thibaut",
                         ref_system="adhyāya.pāda.sūtra.p<n> (paragraphs of the commentary on each sūtra; .0.p<n> = before the first sūtra of a pāda; .n<k> = translator's notes)")),
    Spec("brahma-sutra.en.thibaut-ramanuja", "brahma-sutra", "Brahma-sūtra (Vedānta-sūtras) as read by Rāmānuja — tr. G. Thibaut (SBE 48)",
         "Brahma-sūtra (Thibaut/Rāmānuja)", ["sbe48"], "sutra",
         "adhyāya.pāda.sūtra (Rāmānuja's sūtra division — differs from Śaṅkara's)", start=r"adhyaya|pada",
         levels=_L(("adhyaya", "adhyaya"), ("pada", "pada")), skip_preamble=True, priority=1,
         commentary=dict(edition_id="brahma-sutra.cm.en.thibaut-ramanuja", title="Rāmānuja's Śrībhāṣya — tr. G. Thibaut (SBE 48)",
                         label="Rāmānuja, Śrībhāṣya (Thibaut)", author="Rāmānuja, tr. G. Thibaut",
                         ref_system="adhyāya.pāda.sūtra.p<n> in Rāmānuja's sūtra division (.n<k> = translator's notes)")),

    # ---------------------------------------------------------------- Gītā and Mahābhārata dialogues (Telang, Arnold)
    Spec("bhagavad-gita.en.telang", "bhagavad-gita", "Bhagavad Gītā — tr. K. T. Telang (SBE 8, 1882)", "Bhagavad Gītā (Telang)",
         ["sbe08"], "auto", "chapter.verse (700-verse vulgate numbering)", start=r"bhagavadgita|bhagavad",
         levels=_L(("chapter", "chapter")), bare_level="chapter", ref_fn=_gita_alt, priority=1,
         ref_system_prose="chapter.p<n> (Telang's prose paragraphs; verses are not numbered in the e-text)",
         expected={str(c): n for c, n in enumerate([47, 72, 43, 42, 29, 47, 30, 28, 34, 42, 55, 20, 34, 27, 20, 24, 28, 78], 1)}),
    Spec("sanatsujatiya.en.telang", "sanatsujatiya", "Sanatsujātīya (Mahābhārata, Udyoga-parvan) — tr. K. T. Telang (SBE 8)",
         "Sanatsujātīya (Telang)", ["sbe08"], "auto", "chapter.verse (Telang)", start=r"sanatsu[gj]atiya",
         levels=_L(("chapter", "chapter")), bare_level="chapter", priority=2,
         ref_system_prose="chapter.p<n> (Telang's prose paragraphs)",
         notes="Embedded in the Mahābhārata (Udyoga-parvan, ch. 41–46 of the vulgate); kept as its own work."),
    Spec("anugita.en.telang", "anugita", "Anugītā (Mahābhārata, Āśvamedhika-parvan) — tr. K. T. Telang (SBE 8)",
         "Anugītā (Telang)", ["sbe08"], "auto", "chapter.verse (Telang)", start=r"anugita",
         levels=_L(("chapter", "chapter")), bare_level="chapter", priority=2,
         ref_system_prose="chapter.p<n> (Telang's prose paragraphs)",
         notes="Embedded in the Mahābhārata (Āśvamedhika-parvan, ch. 16–51 of the vulgate); kept as its own work."),
    Spec("bhagavad-gita.en.arnold", "bhagavad-gita", "The Song Celestial (Bhagavad Gītā) — Sir Edwin Arnold (1885)",
         "Bhagavad Gītā (Arnold)", ["arnold"], "prose",
         "chapter.p<n> (Arnold's verse paragraphs; NOT aligned to śloka numbers)",
         levels=_L(("chapter", "chapter")), bare_level="chapter", poetry=True, priority=2,
         notes="A free poetic rendering in blank verse, not a close translation; do not quote it as the Gītā's wording."),

    # ---------------------------------------------------------------- Ṛgveda
    Spec("rigveda-shakala.en.griffith", "rigveda-shakala", "Ṛgveda — tr. R. T. H. Griffith (1896)", "Ṛgveda (Griffith)",
         ["rigveda"], "hymns", "mandala.sukta.rc", unit_re=r"rv(\d\d)(\d\d\d)\.html?$", verse_re=r"^(\d+)\.?\s+",
         lines=True, max_gap=1, dcs=True, priority=2),
    Spec("rigveda-shakala.sa.sacred-texts", "rigveda-shakala", "Ṛgveda Saṃhitā — Sanskrit text (sacred-texts.com)", "Ṛgveda (Sanskrit, ISTA)",
         ["rvsan"], "rvsan", "mandala.sukta.rc", unit_re=r"rv(\d\d)(\d\d\d)\.html?$", kind="original", lang="sa",
         dcs=True, priority=3),

    # ---------------------------------------------------------------- Dharma
    Spec("manusmriti.en.buhler", "manusmriti", "The Laws of Manu — tr. G. Bühler (SBE 25, 1886)", "Manusmṛti (Bühler)",
         ["manu"], "structured", "chapter.verse (Bühler)", levels=_L(("chapter", "chapter")), bare_level="chapter",
         dcs=True, priority=2,
         expected={str(c): n for c, n in enumerate([119, 249, 286, 260, 169, 97, 226, 420, 336, 131, 266, 126], 1)}),
    Spec("apastamba-dharmasutra.en.buhler", "apastamba-dharmasutra", "Āpastamba Dharmasūtra — tr. G. Bühler (SBE 2)",
         "Āpastamba Dharmasūtra (Bühler)", ["sbe02"], "structured", "praśna.paṭala.khaṇḍa.sūtra (Bühler)",
         start=r"apastamba", levels=_L(("prasna", "prasna"), ("patala", "patala"), ("khanda", "khanda")), priority=3),
    Spec("gautama-dharmasutra.en.buhler", "gautama-dharmasutra", "Gautama Dharmasūtra — tr. G. Bühler (SBE 2)",
         "Gautama Dharmasūtra (Bühler)", ["sbe02"], "structured", "chapter.sūtra (Bühler)",
         start=r"gautama", levels=_L(("chapter", "chapter")), bare_level="chapter", priority=3),
    Spec("vasishtha-dharmasutra.en.buhler", "vasishtha-dharmasutra", "Vasiṣṭha Dharmasūtra — tr. G. Bühler (SBE 14)",
         "Vasiṣṭha Dharmasūtra (Bühler)", ["sbe14"], "structured", "chapter.sūtra (Bühler)",
         start=r"vasishtha|vasistha", levels=_L(("chapter", "chapter")), bare_level="chapter", priority=3),
    Spec("baudhayana-dharmasutra.en.buhler", "baudhayana-dharmasutra", "Baudhāyana Dharmasūtra — tr. G. Bühler (SBE 14)",
         "Baudhāyana Dharmasūtra (Bühler)", ["sbe14"], "structured", "praśna.adhyāya.kaṇḍikā.sūtra (Bühler)",
         start=r"baudhayana", levels=_L(("prasna", "prasna"), ("adhyaya", "adhyaya"), ("kandika", "kandika")), priority=3),
    Spec("vishnu-smriti.en.jolly", "vishnu-smriti", "Institutes of Viṣṇu — tr. J. Jolly (SBE 7, 1880)", "Viṣṇu Smṛti (Jolly)",
         ["sbe07"], "structured", "chapter.verse (Jolly)", levels=_L(("chapter", "chapter")), bare_level="chapter",
         dcs=True, priority=4),
    Spec("narada-smriti.en.jolly", "narada-smriti", "Nārada Smṛti — tr. J. Jolly (SBE 33, 1889)", "Nārada Smṛti (Jolly)",
         ["sbe33"], "structured", "Jolly: intro.chapter.verse (Introduction) / title.verse (titles of law)",
         start=r"narada", stop=r"brihaspati", levels=_L(("title", "title"), ("chapter", "chapter")), ref_fn=_narada, priority=4),
    Spec("brihaspati-smriti.en.jolly", "brihaspati-smriti", "Bṛhaspati Smṛti (fragments) — tr. J. Jolly (SBE 33, 1889)",
         "Bṛhaspati Smṛti (Jolly)", ["sbe33"], "structured", "chapter.verse (Jolly's arrangement of the fragments)",
         start=r"brihaspati", levels=_L(("chapter", "chapter")), bare_level="chapter", priority=4),

    # ---------------------------------------------------------------- Yoga
    Spec("yoga-sutra.en.johnston", "yoga-sutra", "Yoga Sūtras of Patañjali — tr. Charles Johnston (1912)", "Yoga Sūtra (Johnston)",
         ["yogasutra"], "sutra", "pāda.sūtra (Johnston's numbering)", levels=_L(("pada", r"book|pada")),
         skip_preamble=True, dcs=True, priority=2,
         commentary=dict(edition_id="yoga-sutra.cm.en.johnston", title="Charles Johnston's commentary on the Yoga Sūtras (1912)",
                         label="Johnston, commentary on the Yoga Sūtra", author="Charles Johnston", kind="commentary",
                         ref_system="pāda.sūtra.p<n> (paragraphs of Johnston's comment on each sūtra)")),

    # ---------------------------------------------------------------- Śatapatha Brāhmaṇa
    Spec("shatapatha-brahmana.en.eggeling", "shatapatha-brahmana", "Śatapatha Brāhmaṇa — tr. J. Eggeling (SBE 12, 26, 41, 43, 44)",
         "Śatapatha Brāhmaṇa (Eggeling)", ["sbe12", "sbe26", "sbe41", "sbe43", "sbe44"], "structured",
         "kāṇḍa.adhyāya.brāhmaṇa.verse (Mādhyandina, as given by Eggeling)", start=r"kanda",
         levels=_L(("kanda", "kanda"), ("adhyaya", "adhyaya"), ("brahmana", "brahmana")),
         explicit_heading=r"^\s*([ivxl]+|\d+)\s*,\s*(\d+)\s*,\s*(\d+)\b", dcs=True, priority=3),

    # ---------------------------------------------------------------- other saṃhitās
    Spec("atharvaveda-shaunaka.en.griffith", "atharvaveda-shaunaka", "Atharvaveda — tr. R. T. H. Griffith (1895–96)", "Atharvaveda (Griffith)",
         ["av"], "hymns", "kanda.sukta.verse (Śaunaka)", unit_re=r"av(\d\d)(\d\d\d)\.html?$", verse_re=r"^(\d+)\.?\s+",
         lines=True, max_gap=1, dcs=True, priority=3),
    Spec("atharvaveda-shaunaka.en.bloomfield", "atharvaveda-shaunaka", "Hymns of the Atharva-Veda (selection) — tr. M. Bloomfield (SBE 42, 1897)",
         "Atharvaveda (Bloomfield)", ["sbe42"], "structured", "kanda.sukta.verse (Śaunaka)",
         stop=r"commentary|notes", levels=_L(("kanda", r"kanda|book"), ("hymn", "hymn")),
         explicit_heading=r"^\s*([ivxl]+)\s*,\s*(\d+)\b", selection=True, dcs=True, priority=4),
    Spec("samaveda-kauthuma.en.griffith", "samaveda-kauthuma", "Sāmaveda — tr. R. T. H. Griffith (1895)", "Sāmaveda (Griffith)",
         ["sv"], "structured", "part.book.chapter.decade.verse (Griffith)",
         levels=_L(("part", "part"), ("book", "book"), ("chapter", "chapter"), ("decade", "decade")),
         verse_re=r"^(\d+)\.?\s+", lines=True, priority=4),
    Spec("vajasaneyi-samhita-madhyandina.en.griffith", "vajasaneyi-samhita-madhyandina", "White Yajurveda (Vājasaneyi Saṃhitā) — tr. R. T. H. Griffith (1899)",
         "Vājasaneyi Saṃhitā (Griffith)", ["wyv"], "hymns", "adhyaya.verse", unit_re=r"(\d+)\.html?$",
         verse_re=r"^(\d+)\.?\s+", lines=True, max_gap=1, dcs=True, priority=4),
    Spec("taittiriya-samhita.en.keith", "taittiriya-samhita", "Taittirīya Saṃhitā — tr. A. B. Keith (HOS 18–19, 1914)",
         "Taittirīya Saṃhitā (Keith)", ["yv"], "structured", "kāṇḍa.prapāṭhaka.anuvāka (Keith); lettered sentences kept inside the anuvāka",
         levels=_L(("kanda", "kanda"), ("prapathaka", "prapathaka")), priority=5),

    # ---------------------------------------------------------------- bhakti & others
    Spec("narada-bhakti-sutra.en.sturdy", "narada-bhakti-sutra", "Nārada Bhakti Sūtra — tr. E. T. Sturdy (1896)", "Nārada Bhakti Sūtra (Sturdy)",
         ["nbs"], "structured", "sūtra (Sturdy's numbering)", priority=5),
    Spec("tiruvachakam.en.pope", "tiruvachakam", "Tiruvācakam of Māṇikkavācakar — tr. G. U. Pope (1900)", "Tiruvācakam (Pope)",
         ["tiru"], "structured", "hymn.verse (Pope)", levels=_L(("hymn", "hymn")), bare_level="hymn", lines=True, priority=5),
    Spec("tirukkural.en.pope", "tirukkural", "Tirukkuṟaḷ — tr. Drew, Lazarus, Ellis, Pope (1886)", "Tirukkuṟaḷ (Pope et al.)",
         ["kural"], "structured", "kural number (1–1330)", priority=5),
    Spec("songs-of-kabir.en.tagore", "songs-of-kabir", "Songs of Kabīr — tr. Rabindranath Tagore (1915)", "Songs of Kabīr (Tagore)",
         ["kabir"], "prose", "poem.p<n> (Tagore's poem numbers I–C)", levels=_L(("poem", "poem|song")), bare_level="poem",
         poetry=True, selection=True, priority=5, notes="Sant poetry (nirguṇa bhakti); an anthology of 100 poems."),
]


# ================================================================================================
# items, results

@dataclass
class Item:
    ref: str
    kind: str
    text: str
    path: list[str]
    label: str = ""
    extra: dict = field(default_factory=dict)


@dataclass
class Built:
    main: list[Item] = field(default_factory=list)
    cm: list[Item] = field(default_factory=list)
    issues: list[str] = field(default_factory=list)
    counts: dict = field(default_factory=lambda: defaultdict(int))  # section -> numbered units
    gaps: int = 0
    mode: str = ""


_TERMINAL = re.compile(r"[.?!:;\"'’”)\]—-]\s*$")


class _Builder:
    def __init__(self, spec: Spec, mode: str):
        self.spec, self.mode = spec, mode
        self.lv = [n for n, _ in spec.levels]
        self.kw = dict(spec.levels)
        self.state: dict[str, int | None] = {n: None for n in self.lv}
        self.labels: dict[str, str | None] = {n: None for n in self.lv}
        self.out = Built(mode=mode)
        self.vre = re.compile(spec.verse_re)
        self.expect: dict[str, int] = {}
        self.cur: Item | None = None           # current verse / sūtra
        self.last_anchor: str | None = None    # ref notes attach to
        self.last_prose: Item | None = None
        self.para = Counter()
        self.note_k = Counter()
        self.started = not spec.skip_preamble

    # -- structure
    def values(self) -> list[int]:
        vals = [self.state[n] for n in self.lv]
        while vals and vals[-1] is None:
            vals.pop()
        return [v if v is not None else 0 for v in vals]

    def section(self) -> str:
        return ".".join(str(v) for v in self.values())

    def heading(self, text: str) -> bool:
        toks = heading_tokens(text, self.kw) if self.kw else []
        if not toks and self.spec.explicit_heading:
            m = re.match(self.spec.explicit_heading, plain(text))
            if m:
                toks = [(self.lv[i], number_value(g)) for i, g in enumerate(m.groups()) if i < len(self.lv) and g]
        if not toks and self.spec.bare_level:
            m = re.fullmatch(r"\s*(?:[a-z]+\s+)?([ivxlc]+|\d+)\s*\.?\s*", plain(text).split("\n")[0])
            if m and number_value(m.group(1)):
                toks = [(self.spec.bare_level, number_value(m.group(1)))]
        toks = [(n, v) for n, v in toks if v]
        if not toks:
            return False
        for name, v in toks:
            i = self.lv.index(name)
            self.state[name] = v
            self.labels[name] = text.split("\n")[0].strip()[:160]
            for d in self.lv[i + 1:]:
                self.state[d] = None
                self.labels[d] = None
        self.cur = None
        self.last_prose = None
        self.last_anchor = self.section() or None
        self.started = True
        return True

    def path(self, tail: str) -> list[str]:
        return [self.spec.label] + [lab for n in self.lv if (lab := self.labels[n])] + [tail]

    def ref_for(self, n: int) -> tuple[str, dict] | None:
        vals = self.values()
        if self.spec.ref_fn:
            return self.spec.ref_fn(vals, n)
        return ".".join(str(v) for v in vals + [n]), {}

    # -- content
    def text(self, seg: str, page: Page, pageno: str | None, after_break: bool) -> None:
        if not self.started:
            return
        sec = self.section()
        m = self.vre.match(seg) if self.mode in ("verse", "sutra") else None
        n = int(m.group(1)) if m else None
        exp = self.expect.get(sec, 1)
        if n is not None and exp <= n <= exp + self.spec.max_gap:
            if n > exp:
                self.out.gaps += 1
                self.out.issues.append(f"gap: {sec or '-'} expected {exp}, found {n}")
            self.expect[sec] = n + 1
            r = self.ref_for(n)
            if r is None:
                self.cur = None
                self.last_anchor = None
                return
            ref, alt = r
            extra = {"source_url": page.url}
            if pageno:
                extra["page"] = pageno
            if alt:
                extra["alt_refs"] = alt
            unit = "Sūtra" if self.mode == "sutra" else "Verse"
            self.cur = Item(ref, "verse", seg[m.end():].strip(), self.path(f"{unit} {n}"),
                            f"{self.spec.label} {ref}", extra)
            self.out.main.append(self.cur)
            self.out.counts[sec] += 1
            self.last_anchor = ref
            return
        if self.mode == "verse" and self.cur is not None:
            self.cur.text += ("\n" if self.spec.lines else "\n\n") + seg
            return
        if self.mode == "verse" and self.spec.ref_fn and self.ref_for(1) is None:
            return  # outside the range this edition keeps (e.g. Aitareya Āraṇyaka vs Upaniṣad)
        # prose / commentary paragraph
        base = (self.cur.ref if (self.mode == "sutra" and self.cur) else
                (f"{sec}.0" if self.mode == "sutra" else sec)) or "0"
        target = self.out.cm if self.mode == "sutra" else self.out.main
        lp = self.last_prose
        if (after_break and lp is not None and lp.extra.get("_base") == base and not _TERMINAL.search(lp.text)
                and seg[:1].islower()):
            lp.text += " " + seg       # paragraph split by a printed-page break
            return
        self.para[base] += 1
        k = self.para[base]
        kind = "commentary" if self.mode == "sutra" else ("verse" if self.spec.poetry else "prose")
        extra = {"source_url": page.url, "_base": base}
        if pageno:
            extra["page"] = pageno
        label = (self.spec.commentary or {}).get("label", self.spec.label) if self.mode == "sutra" else self.spec.label
        it = Item(f"{base}.p{k}", kind, seg, self.path(f"¶{k}"), f"{label} {base} ¶{k}", extra)
        target.append(it)
        self.last_prose = it
        self.last_anchor = it.ref

    def notes(self, fnrefs: list[str], page: Page, used: set[str]) -> None:
        for fid in fnrefs:
            fn = page.footnotes.get(fid)
            if fn is None or fid in used or not fn.text:
                continue
            used.add(fid)
            self._note(fn, page, self.last_anchor or self.section() or "0", anchored=True)

    def _note(self, fn, page: Page, anchor: str, anchored: bool) -> None:
        self.note_k[anchor] += 1
        k = self.note_k[anchor]
        extra = {"source_url": page.url, "note_label": fn.label, "anchor_ref": anchor}
        if not anchored:
            extra["unanchored"] = True
        it = Item(f"{anchor}.n{k}", "note", fn.text, self.path(f"Note {fn.label or k}"),
                  f"{self.spec.label} {anchor}, note {fn.label or k}", extra)
        (self.out.cm if self.mode == "sutra" else self.out.main).append(it)

    def page(self, page: Page) -> None:
        used: set[str] = set()
        for b in page.blocks:
            if b.kind == "hr":
                continue
            if b.headingish and self.heading(b.text):
                self.notes(b.fnrefs, page, used)
                continue
            if b.headingish and b.kind == "h":
                continue  # an unnumbered title (e.g. a section name) — kept only via the path of later passages
            segs = [s for s in b.text.split("\n") if s.strip()] if self.spec.lines else [b.text]
            for i, seg in enumerate(segs):
                self.text(seg, page, b.page, b.after_pagebreak and i == 0)
            if self.started:
                self.notes(b.fnrefs, page, used)
        for fid, fn in page.footnotes.items():
            if fid not in used and fn.text and self.started and self.last_anchor:
                self._note(fn, page, self.last_anchor, anchored=False)


def build_structured(spec: Spec, pages: list[Page], mode: str) -> Built:
    b = _Builder(spec, mode)
    for p in pages:
        b.page(p)
    for it in b.out.main + b.out.cm:
        it.extra.pop("_base", None)
    return b.out


def build_hymns(spec: Spec, units: list[tuple[tuple[int, ...], Page]]) -> Built:
    out = Built(mode="hymns")
    vre = re.compile(spec.verse_re)
    for key, page in units:
        prefix = ".".join(str(k) for k in key)
        title = next((b.text.split("\n")[0] for b in page.blocks if b.headingish), "")
        pre: list[str] = []
        cur: Item | None = None
        exp = 1
        used: set[str] = set()
        anchor = None
        for b in page.blocks:
            if b.kind == "hr" or (b.headingish and cur is None and not vre.match(b.text)):
                continue
            for line in [s for s in b.text.split("\n") if s.strip()]:
                m = vre.match(line)
                n = int(m.group(1)) if m else None
                if n is not None and exp <= n <= exp + spec.max_gap:
                    if n > exp:
                        out.gaps += 1
                        out.issues.append(f"gap: {prefix} expected {exp}, found {n}")
                    exp = n + 1
                    ref = f"{prefix}.{n}"
                    extra = {"source_url": page.url}
                    if b.page:
                        extra["page"] = b.page
                    if title:
                        extra["hymn_title"] = title
                    path = [spec.label] + [f"Book {key[0]}"] + ([title or f"Hymn {key[1]}"] if len(key) > 1 else []) + [f"Verse {n}"]
                    cur = Item(ref, "verse", line[m.end():].strip(), path, f"{spec.label} {ref}", extra)
                    out.main.append(cur)
                    out.counts[prefix] += 1
                    anchor = ref
                elif cur is not None:
                    cur.text += "\n" + line
                else:
                    pre.append(line)
            for fid in b.fnrefs:
                fn = page.footnotes.get(fid)
                if fn and fn.text and fid not in used:
                    used.add(fid)
                    a = anchor or prefix
                    k = sum(1 for it in out.main if it.extra.get("anchor_ref") == a) + 1
                    out.main.append(Item(f"{a}.n{k}", "note", fn.text, [spec.label, f"Book {key[0]}", f"Note {fn.label}"],
                                         f"{spec.label} {a}, note {fn.label or k}",
                                         {"source_url": page.url, "note_label": fn.label, "anchor_ref": a}))
        intro = "\n".join(pre).strip()
        if intro and len(intro) > 300:
            out.main.append(Item(f"{prefix}.p1", "prose", intro, [spec.label, f"Book {key[0]}", title],
                                 f"{spec.label} {prefix} ¶1", {"source_url": page.url}))
        elif intro:
            for it in out.main:
                if it.ref.startswith(prefix + ".") and it.kind == "verse":
                    it.extra.setdefault("hymn_intro", intro)
        if cur is None:
            out.issues.append(f"no verses found: {prefix} ({page.url})")
    return out


_DEV_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")
_DEV_END = re.compile(r"[॥|]{1,2}\s*([०-९0-9]+)\s*[॥|]{1,2}")


def build_rvsan(spec: Spec, units: list[tuple[tuple[int, ...], Page]]) -> Built:
    out = Built(mode="rvsan")
    for key, page in units:
        prefix = ".".join(str(k) for k in key)
        deva = [b for b in page.blocks if b.kind == "p" and detect_script(b.text) == "Deva"]
        found = 0
        for b in deva:
            pos = 0
            for m in _DEV_END.finditer(b.text):
                n = int(m.group(1).translate(_DEV_DIGITS))
                verse = b.text[pos:m.end()].strip()
                pos = m.end()
                if not verse:
                    continue
                ref = f"{prefix}.{n}"
                out.main.append(Item(ref, "verse", verse, [spec.label, f"Maṇḍala {key[0]}", f"Sūkta {key[1]}", f"Ṛc {n}"],
                                     f"{spec.label} {ref}", {"source_url": page.url}))
                out.counts[prefix] += 1
                found += 1
            rest = b.text[pos:].strip()
            if rest and found:
                out.main[-1].text += "\n" + rest
        if not found:
            for i, b in enumerate(deva, 1):  # no number markers: one block per verse
                ref = f"{prefix}.{i}"
                out.main.append(Item(ref, "verse", b.text, [spec.label, f"Maṇḍala {key[0]}", f"Sūkta {key[1]}", f"Ṛc {i}"],
                                     f"{spec.label} {ref}", {"source_url": page.url, "numbering": "sequential"}))
                out.counts[prefix] += 1
            if not deva:
                out.issues.append(f"no Devanagari text: {prefix} ({page.url})")
    return out


# ================================================================================================
# site access

class Site:
    def __init__(self):
        self.base: str | None = None
        self.hin_links: list[TocEntry] = []
        self.raw: dict[str, str] = {}
        self.pages: dict[str, Page] = {}
        self.errors: list[str] = []

    def open(self) -> None:
        errs = []
        for base in BASES:
            try:
                html = fetch_html(base + HIN_INDEX)
            except (Blocked, NotClassicPage, httpx.HTTPError) as ex:
                errs.append(str(ex))
                continue
            self.base = base
            self.hin_links = parse_index(html, base + HIN_INDEX)
            self.raw[base + HIN_INDEX] = html
            return
        raise Blocked("; ".join(errs))

    def html(self, url: str) -> str:
        if url not in self.raw:
            self.raw[url] = fetch_html(url)
        return self.raw[url]

    def page(self, url: str) -> Page:
        if url not in self.pages:
            self.pages[url] = parse_page(self.html(url), url)
        return self.pages[url]

    def volume_url(self, vol: Volume) -> str | None:
        default = self.base + vol.path
        if any(e.url == default for e in self.hin_links):
            return default
        for e in self.hin_links:
            if re.search(vol.find, plain(e.text)):
                return e.url
        try:  # not linked from /hin/index.htm (e.g. SBE volumes under /hin/sbr/) — try the default path
            self.html(default)
            return default
        except Blocked:
            raise
        except Exception:
            return None


def _toc_range(toc: list[TocEntry], spec: Spec, all_starts: list[str]) -> list[TocEntry] | None:
    if spec.start is None:
        rng = toc
    else:
        cands = [i for i, e in enumerate(toc) if re.search(spec.start, plain(e.text)) and not EXCLUDE_PAGE.match(plain(e.text))]
        if not cands:
            return None
        mind = min(toc[i].depth for i in cands)
        i0 = next(i for i in cands if toc[i].depth == mind)
        d0 = toc[i0].depth
        rng = [toc[i0]]
        for e in toc[i0 + 1:]:
            t = plain(e.text)
            other = any(re.search(s, t) for s in all_starts if s != spec.start)
            if e.depth <= d0 and ((spec.stop and re.search(spec.stop, t)) or STOP_DEFAULT.match(t) or other):
                break
            rng.append(e)
    if spec.stop and spec.start is None:
        cut = next((i for i, e in enumerate(rng) if re.search(spec.stop, plain(e.text))), None)
        rng = rng[:cut] if cut is not None else rng
    return [e for e in rng if not EXCLUDE_PAGE.match(plain(e.text)) and not STOP_DEFAULT.match(plain(e.text))]


def _units(site: Site, index_url: str, toc: list[TocEntry], unit_re: str) -> tuple[list, int]:
    """Hymn pages from the index and (one level of) sub-indexes."""
    rx = re.compile(unit_re)
    found: dict[str, tuple[int, ...]] = {}
    sub = []
    for e in toc:
        m = rx.search(urllib.parse.urlsplit(e.url).path.rsplit("/", 1)[-1])
        if m:
            found.setdefault(e.url, tuple(int(g) for g in m.groups()))
        else:
            sub.append(e.url)
    if len(found) < 5:
        for u in sub[:80]:
            for e in parse_index(site.html(u), u):
                m = rx.search(urllib.parse.urlsplit(e.url).path.rsplit("/", 1)[-1])
                if m:
                    found.setdefault(e.url, tuple(int(g) for g in m.groups()))
    units = sorted(((k, u) for u, k in found.items()))
    return units, len(units)


# ================================================================================================
# validation

_NAV_PASSAGE = re.compile(r"^\s*(next|previous)\s*:|^\s*(sacred texts|hinduism|index|contents)\s*$", re.I)


def _independent_text(html: str) -> str:
    h = re.sub(r"(?is)<a[^>]+href=\"?[^\">]*#fn[^>]*>.*?</a>", " ", html)
    h = re.sub(r"(?is)<font[^>]*color=\"?green\"?[^>]*>.*?</font>", " ", h)
    return quote_key(page_plain_text(h))


def spot_check(items: list[Item], site: Site, seed: str, n: int = 10) -> tuple[int, int, list[str]]:
    pool = [it for it in items if it.kind != "note" and it.extra.get("source_url")]
    rnd = random.Random(seed)
    sample = rnd.sample(pool, min(n, len(pool)))
    ok, fails, cache = 0, [], {}
    for it in sample:
        url = it.extra["source_url"]
        if url not in cache:
            cache[url] = _independent_text(site.html(url))
        hay = cache[url]
        words = re.findall(r"\w+", it.text)
        chunks = [" ".join(words[i:i + 8]) for i in range(0, len(words), 8)] or [it.text]
        hit = sum(1 for c in chunks if quote_key(c) in hay)
        if hit / len(chunks) >= 0.9:
            ok += 1
        else:
            fails.append(f"{it.ref} ({hit}/{len(chunks)} chunks found)")
    return ok, len(sample), fails


def dcs_counts(work_id: str) -> Counter | None:
    p = corpus_dir() / f"{work_id}.sa.dcs.jsonl.gz"
    if not p.exists():
        return None
    c = Counter()
    for r in iter_passages(p):
        if "~" not in r["ref"]:
            c[r["ref"].rsplit(".", 1)[0]] += 1
    return c


def validate(spec: Spec, built: Built, items: list[Item], site: Site, pages_expected: int, pages_read: int,
             seed: str) -> tuple[str, bool, str, bool]:
    """-> (completeness, validated, notes, passes_quality_gate)"""
    notes = [f"pages read {pages_read}/{pages_expected} listed in the site's table of contents"]
    main = [it for it in items if it.kind in ("verse", "prose", "commentary")]
    nav = [it.ref for it in items if _NAV_PASSAGE.match(it.text) or plain(it.text.strip()) in NAV_WORDS]
    notes.append(f"navigation-only passages: {len(nav)}" + (f" {nav[:5]}" if nav else ""))
    sections = len(built.counts)
    notes.append(f"numbered units {sum(built.counts.values())} in {sections} sections; numbering gaps {built.gaps}"
                 + (f" e.g. {built.issues[:3]}" if built.issues else ""))
    exp_ok = True
    if spec.expected and built.mode in ("verse", "sutra"):
        bad = {k: (built.counts.get(k, 0), v) for k, v in spec.expected.items() if built.counts.get(k, 0) != v}
        exp_ok = not bad
        notes.append("verse counts match the standard counts for all sections" if not bad else
                     f"verse-count differences from standard (found, expected): {dict(list(bad.items())[:8])}")
    if spec.dcs and built.mode in ("verse", "sutra", "hymns", "rvsan"):
        dc = dcs_counts(spec.work_id)
        if dc:
            common = [k for k in built.counts if k in dc]
            same = sum(1 for k in common if dc[k] == built.counts[k])
            notes.append(f"DCS cross-check: {same}/{len(common)} shared sections have equal verse counts "
                         f"({len(built.counts)} sections here, {len(dc)} in DCS) — informational")
    ok, tried, fails = spot_check(items, site, seed)
    notes.append(f"spot checks vs raw HTML: {ok}/{tried} passed" + (f"; failed {fails}" if fails else ""))
    gap_rate = built.gaps / max(1, sum(built.counts.values()) or len(main))
    gate = (not nav and tried > 0 and ok >= tried - 1 and gap_rate <= 0.02 and len(main) > 0
            and (built.mode not in ("verse", "sutra", "hymns", "rvsan") or sum(built.counts.values()) > 0))
    complete = (pages_read == pages_expected and built.gaps == 0 and exp_ok and not spec.selection
                and not any(i.startswith("no ") for i in built.issues))
    validated = gate and ok == tried and built.gaps == 0 and exp_ok
    if spec.selection:
        notes.append("selection/anthology: complete with respect to the book, partial with respect to the work")
    return ("complete" if complete else "partial"), validated, "; ".join(notes), gate


# ================================================================================================
# writing

def _year_range(years: list[str]) -> str:
    ys = sorted({y for y in years if y})
    flat = sorted({int(x) for y in ys for x in re.findall(r"\d{4}", y)})
    if not flat:
        return "?"
    return str(flat[0]) if flat[0] == flat[-1] else f"{flat[0]}–{flat[-1]}"


def _edition(spec: Spec, vols: list[Volume], urls: list[str], ref_system: str, completeness: str, validated: bool,
             vnotes: str, extra_notes: str = "", *, cm: dict | None = None) -> Edition:
    year = _year_range([v.year for v in vols])
    translator = vols[0].translator or ""
    series = ", ".join(v.series for v in vols if v.series)
    book = vols[0].title if len(vols) == 1 else f"{vols[0].title.split(',')[0]} ({series})"
    if series and len(vols) == 1:
        book += f" ({series})"
    if spec.kind == "original":
        lic = "Ancient text, public domain; e-text from sacred-texts.com"
        attribution = f"{book}; e-text: Internet Sacred Text Archive"
    else:
        lic = f"Public domain in the US (published {year}); e-text from sacred-texts.com"
        attribution = f"{translator} (tr.), {book}, {year}; e-text: Internet Sacred Text Archive"
    notes = " ".join(x for x in [spec.notes, extra_notes, f"source pages: {', '.join(urls)}"] if x)
    if cm:
        return Edition(edition_id=cm["edition_id"], work_id=spec.work_id, title=cm["title"], lang=spec.lang,
                       kind=cm.get("kind", "commentary-translation"), source_id=SOURCE_ID, source_url=urls[0],
                       license=lic, rights_class="redistributable", attribution=attribution, ref_system=cm["ref_system"],
                       author=cm["author"], year=year, commentary_on=spec.work_id, script="Latn",
                       completeness=completeness, validated=validated, validation_notes=vnotes, notes=notes,
                       ingester=INGESTER)
    return Edition(edition_id=spec.edition_id, work_id=spec.work_id, title=spec.title, lang=spec.lang, kind=spec.kind,
                   source_id=SOURCE_ID, source_url=urls[0], license=lic, rights_class="redistributable",
                   attribution=attribution, ref_system=ref_system, author=spec.author or translator or None,
                   year=year if spec.kind != "original" else None, commentary_on=spec.commentary_on,
                   script="Deva" if spec.lang == "sa" else "Latn", completeness=completeness, validated=validated,
                   validation_notes=vnotes, notes=notes, ingester=INGESTER)


def _write(e: Edition, items: list[Item]) -> None:
    with EditionWriter(e) as w:
        for it in items:
            w.add(Passage(ref=it.ref, text=it.text, path=it.path, kind=it.kind, ref_label=it.label, extra=it.extra))


# ================================================================================================
# driver

def ingest_spec(site: Site, spec: Spec, report: dict) -> list[str]:
    rep = report.setdefault(spec.edition_id, {})
    vols = [VOLUMES[k] for k in spec.volumes]
    all_pages: list[Page] = []
    urls, expected_pages, read_pages = [], 0, 0
    units: list = []
    extra_notes = ""
    for vk, vol in zip(spec.volumes, vols):
        iu = site.volume_url(vol)
        if iu is None:
            rep["status"] = f"skipped: volume {vk} ({vol.title}) not found on sacred-texts"
            return []
        urls.append(iu)
        meta = index_metadata(site.html(iu))
        y = meta.get("year")
        if y and int(y) >= PD_CUTOFF:
            rep["status"] = f"skipped: {vol.title} dated {y} on the site (not PD by date)"
            return []
        if y and vol.year and y not in vol.year:
            extra_notes += f" Site gives {meta.get('year_text')} for {vol.title} (catalog: {vol.year})."
        rep.setdefault("index_meta", {})[vk] = meta
        toc = parse_index(site.html(iu), iu)
        if spec.engine in ("hymns", "rvsan"):
            us, n = _units(site, iu, toc, spec.unit_re)
            expected_pages += n
            for key, u in us:
                units.append((key, site.page(u)))
                read_pages += 1
            if spec.engine == "rvsan":
                idx_text = page_plain_text(site.html(iu))
                m = re.search(r"([^.]*\b(text|edition)\b[^.]*\b(from|courtesy|based|transcri|prepared)\b[^.]*\.)", idx_text, re.I)
                if m:
                    extra_notes += " Source edition as stated by the site: " + re.sub(r"\s+", " ", m.group(1)).strip()[:400]
            continue
        starts = [s.start for s in SPECS if vk in s.volumes and s.start]
        rng = _toc_range(toc, spec, starts)
        if rng is None:
            rep["status"] = f"skipped: start of the work not found in the table of contents of {iu}"
            return []
        if not rng:
            rng = [TocEntry(0, vol.title, iu)]  # single-page text: the index page is the text
        expected_pages += len(rng)
        for e in rng:
            all_pages.append(site.page(e.url))
            read_pages += 1
    if spec.engine == "hymns":
        built = build_hymns(spec, units)
    elif spec.engine == "rvsan":
        built = build_rvsan(spec, units)
    else:
        mode = {"structured": "verse", "sutra": "sutra", "prose": "prose"}.get(spec.engine)
        if spec.engine == "auto":
            body = [b for p in all_pages for b in p.blocks if b.kind == "p" and not b.headingish]
            numbered = sum(1 for b in body if re.match(spec.verse_re, b.text))
            mode = "verse" if body and numbered / len(body) >= 0.5 else "prose"
            rep["auto_mode"] = f"{mode} ({numbered}/{len(body)} paragraphs numbered)"
        built = build_structured(spec, all_pages, mode)
    ref_system = spec.ref_system if built.mode != "prose" or not spec.ref_system_prose else spec.ref_system_prose
    made = []
    main_items = built.main
    completeness, validated, vnotes, gate = validate(spec, built, main_items, site, expected_pages, read_pages,
                                                     spec.edition_id)
    rep.update(mode=built.mode, passages=len(main_items), issues=built.issues[:50], validation=vnotes)
    if not main_items or not gate:
        rep["status"] = "NOT WRITTEN: failed quality gate"
        return []
    _write(_edition(spec, vols, urls, ref_system, completeness, validated, vnotes, extra_notes), main_items)
    made.append(spec.edition_id)
    rep["status"] = "written"
    if spec.commentary and built.cm:
        cm = spec.commentary
        c2, v2, n2, g2 = validate(spec, Built(mode="prose", counts=built.counts, gaps=built.gaps, issues=built.issues),
                                  built.cm, site, expected_pages, read_pages, cm["edition_id"])
        rc = report.setdefault(cm["edition_id"], {})
        rc.update(passages=len(built.cm), validation=n2)
        if g2:
            _write(_edition(spec, vols, urls, cm["ref_system"], c2, v2, n2, extra_notes, cm=cm), built.cm)
            made.append(cm["edition_id"])
            rc["status"] = "written"
        else:
            rc["status"] = "NOT WRITTEN: failed quality gate"
    return made


def survey(site: Site) -> list[dict]:
    """Every entry of /hin/index.htm with the year shown next to it and the spec that covers it."""
    html = site.raw.get(site.base + HIN_INDEX) or site.html(site.base + HIN_INDEX)
    text = page_plain_text(html)
    out = []
    for e in site.hin_links:
        m = re.search(re.escape(e.text) + r"[^\[\n]{0,120}\[(\d{4})", text)
        covered = [k for k, v in VOLUMES.items() if e.url == site.base + v.path or re.search(v.find, plain(e.text))]
        so = [r for p, r in SURVEY_ONLY.items() if re.search(p, plain(e.text))]
        out.append({"text": e.text, "url": e.url, "year": m.group(1) if m else None, "volumes": covered,
                    "survey_note": so[0] if so else None})
    return out


def run(only: list[str] | None = None) -> list[str]:
    report: dict = {"site": None, "editions": {}}
    site = Site()
    made: list[str] = []
    try:
        site.open()
        report["site"] = site.base
        report["survey"] = survey(site)
        for spec in sorted(SPECS, key=lambda s: s.priority):
            if only and not any(o in (spec.edition_id, spec.work_id) for o in only):
                continue
            try:
                got = ingest_spec(site, spec, report["editions"])
                made.extend(got)
                print(("ok   " if got else "skip ") + spec.edition_id + " — " +
                      report["editions"].get(spec.edition_id, {}).get("status", ""), flush=True)
            except Blocked:
                raise
            except Exception as ex:  # keep going; report
                report["editions"].setdefault(spec.edition_id, {})["status"] = f"FAILED: {type(ex).__name__}: {ex}"
                print("FAIL " + spec.edition_id + f" — {type(ex).__name__}: {ex}", flush=True)
    except Blocked as ex:
        report["blocked"] = str(ex)
        print(f"BLOCKED: sacred-texts.com refused access ({ex}). Nothing written for the remaining texts.", flush=True)
    finally:
        (logs_dir() / "sacred_vedic_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1),
                                                            encoding="utf-8")
    return made


if __name__ == "__main__":
    for x in run(sys.argv[1:] or None):
        print(x)
