"""Bhagavad Gītā from the open `gita/gita` dataset (https://github.com/gita/gita).

The repository is released under the Unlicense, but much of its content is third-party:
  * Sanskrit mūla text and the classical Sanskrit commentaries (Śaṅkara, Rāmānuja, Madhva,
    Śrīdhara, Abhinavagupta, Madhusūdana, Vedānta Deśika, Jayatīrtha, etc.) are ancient works in
    the public domain; their digital transcription originates from the IIT Kanpur Gita Supersite.
  * Modern English/Hindi translations and commentaries (Gambhirananda, Adidevananda, Sivananda,
    Sankaranarayan, Purohit Swami, Ramsukhdas, Tejomayananda, Chinmayananda) are copyrighted by
    their publishers -> rights_class "personal-use". Not for redistribution.
  * The English word meanings follow a modern transliteration style and are of uncertain
    provenance -> personal-use.

Verse numbering: 701-verse system (13.1 = Arjuna's question "prakṛtiṃ puruṣaṃ caiva").
In the common 700-verse numbering, chapter 13 verse N here is 13.(N-1). We record alt refs.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
from pathlib import Path

from ..corpus import Edition, EditionWriter, Passage
from ..paths import raw_dir

REPO = "https://github.com/gita/gita.git"
SOURCE_ID = "github-gita-gita"
WORK = "bhagavad-gita"

# Rights policy (see catalog/sources.json: "gita-json-gita-gita"). The repository's Unlicense can only release the
# maintainers' own work; the modern translations and commentaries it bundles belong to their publishers.
#   * Tier A (mūla, transliteration, pre-modern Sanskrit commentaries): public domain → redistributable.
#   * Modern works whose authors died long enough ago to be public domain in India (country of origin):
#       Sivananda (d. 1963 → PD in India from 2024), Purohit Swami (d. 1941) → personal-use, with that caveat.
#   * Everything else (in copyright) is NOT ingested unless the owner of this library explicitly opts in with
#     ANANTA_INCLUDE_RESTRICTED=1 (e.g. because they own the printed books). Default: skipped.
PD_IN_ORIGIN = {"Swami Sivananda": "public domain in India since 2024 (author d. 1963); may still be protected "
                                   "in some other countries",
                "Shri Purohit Swami": "public domain in India and the UK (author d. 1941); US status unclear"}
INCLUDE_RESTRICTED = os.environ.get("ANANTA_INCLUDE_RESTRICTED") == "1"
# The project's source registry (catalog/sources.json, "gita-json-gita-gita") says to exclude all modern translations
# and commentaries from this dataset, and the site it was scraped from grants no permission. So even the works that
# may be public domain in India (Sivananda, Purohit Swami) and the chapter summaries of uncertain provenance are
# skipped unless the owner opts in (ANANTA_INCLUDE_MODERN=1, or `ananta fetch-texts --include-modern`).
INCLUDE_MODERN = INCLUDE_RESTRICTED or os.environ.get("ANANTA_INCLUDE_MODERN") == "1"

TRANSLATIONS = {
    # authorName: (slug, lang, rights_note, year)
    "Swami Sivananda": ("sivananda", "en", "© The Divine Life Society", "1942"),
    "Swami Gambirananda": ("gambhirananda", "en", "© Advaita Ashrama", "1984"),
    "Swami Adidevananda": ("adidevananda", "en", "© Sri Ramakrishna Math (tr. of Rāmānuja's reading)", "1991"),
    "Dr. S. Sankaranarayan": ("sankaranarayan", "en", "© Adyar Library and Research Centre (tr. of Abhinavagupta's reading)", "1985"),
    "Shri Purohit Swami": ("purohit", "en", "Faber & Faber 1935; copyright status unclear", "1935"),
    "Swami Ramsukhdas": ("ramsukhdas", "hi", "© Gita Press, Gorakhpur", None),
    "Swami Tejomayananda": ("tejomayananda", "hi", "© Central Chinmaya Mission Trust", None),
}

COMMENTARIES = {
    # authorName: (slug, lang, title, school, modern?)
    "Sri Shankaracharya": ("shankara", "sa", "Gītā-bhāṣya of Śaṅkarācārya", "advaita", False),
    "Sri Anandgiri": ("anandagiri", "sa", "Ānandagiri's ṭīkā on Śaṅkara's Gītā-bhāṣya", "advaita", False),
    "Sri Madhusudan Saraswati": ("madhusudana", "sa", "Gūḍhārtha-dīpikā of Madhusūdana Sarasvatī", "advaita", False),
    "Sri Sridhara Swami": ("sridhara", "sa", "Subodhinī of Śrīdhara Svāmin", "advaita-bhakti", False),
    "Sri Dhanpati": ("dhanapati", "sa", "Bhāṣyotkarṣa-dīpikā of Dhanapati Sūri", "advaita", False),
    "Sri Neelkanth": ("nilakantha", "sa", "Bhāvadīpa of Nīlakaṇṭha Caturdhara", "advaita", False),
    "Sri Ramanujacharya": ("ramanuja", "sa", "Gītā-bhāṣya of Rāmānujācārya", "vishishtadvaita", False),
    "Sri Vedantadeshikacharya Venkatanatha": ("vedanta-desika", "sa", "Tātparya-candrikā of Vedānta Deśika", "vishishtadvaita", False),
    "Sri Madhavacharya": ("madhva", "sa", "Gītā-bhāṣya of Madhvācārya", "dvaita", False),
    "Sri Jayatritha": ("jayatirtha", "sa", "Prameya-dīpikā of Jayatīrtha", "dvaita", False),
    "Sri Abhinavgupta": ("abhinavagupta", "sa", "Gītārtha-saṅgraha of Abhinavagupta", "kashmir-shaiva", False),
    "Sri Vallabhacharya": ("vallabha", "sa", "Commentary attributed (by the source) to Vallabhācārya", "shuddhadvaita", False),
    "Sri Purushottamji": ("purushottama", "sa", "Amṛta-taraṅgiṇī of Puruṣottama", "shuddhadvaita", False),
    "Swami Sivananda": ("sivananda", "en", "Commentary of Swami Sivananda", "modern", True),
    "Swami Ramsukhdas": ("ramsukhdas", "hi", "Sādhaka-sañjīvanī of Swami Ramsukhdas", "modern", True),
    "Swami Chinmayananda": ("chinmayananda", "hi", "Commentary of Swami Chinmayananda (Hindi)", "modern", True),
}


def ensure_repo() -> Path:
    d = raw_dir() / "gita"
    if not (d / "data" / "verse.json").exists():
        d.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "clone", "--depth", "1", REPO, str(d)], check=True)
    return d


class _Null:
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def _clean_sa(text: str) -> str:
    # The source embeds the verse number like "।।2.47।।" — keep the verse, drop the number marker.
    text = re.sub(r"।।\s*\d+\.\d+\s*।।", "॥", text)
    # Some chapters in the source run the speaker label and half-verses together ("अर्जुन उवाचएवं…।ये…"):
    # restore the line breaks the other chapters have. Only whitespace is inserted; no characters change.
    text = re.sub(r"(उवाच)(?=\S)", r"\1\n", text)
    text = re.sub(r"।(?=[^\s।॥])", "।\n", text)
    return text.replace("\n\n", "\n").strip()


def _clean_tr(text: str) -> str:
    text = re.sub(r"^\s*।।\s*\d+\.\d+\s*।।\s*", "", text)
    return text.replace("\xa0", " ").strip()


def _alt_refs(ch: int, v: int) -> dict:
    if ch == 13:
        return {"700-verse": f"13.{v - 1}"} if v >= 2 else {"700-verse": None}
    return {}


def run() -> list[str]:
    d = ensure_repo() / "data"
    verses = json.loads((d / "verse.json").read_text(encoding="utf-8"))
    chapters = {c["chapter_number"]: c for c in json.loads((d / "chapters.json").read_text(encoding="utf-8"))}
    by_id = {v["id"]: v for v in verses}
    made = []

    def path_for(ch: int, vn: int) -> list[str]:
        c = chapters[ch]
        return [f"Chapter {ch} — {c['name_translation']} ({c['name_meaning']})", f"Verse {vn}"]

    def label(ch: int, vn: int) -> str:
        return f"Bhagavad Gītā {ch}.{vn}"

    common = dict(work_id=WORK, source_id=SOURCE_ID, source_url="https://github.com/gita/gita",
                  ref_system="chapter.verse (701-verse numbering; ch.13 offset +1 vs 700-verse)",
                  ingester="ananta.ingest.gita_dataset", completeness="complete")

    # 1. Sanskrit mūla
    e = Edition(edition_id="bhagavad-gita.sa.supersite", title="Bhagavad Gītā — Sanskrit text",
                lang="sa", kind="original", script="Deva",
                license="Ancient text, public domain; digital text via gita/gita (Unlicense), originally from IIT Kanpur Gita Supersite",
                rights_class="redistributable",
                attribution="Sanskrit text: Gita Supersite, IIT Kanpur, via the gita/gita open dataset",
                notes="Speaker labels (e.g. 'श्रीभगवानुवाच') are kept as part of the verse text as in the source.",
                **common)
    with EditionWriter(e) as w:
        for v in sorted(verses, key=lambda x: x["id"]):
            ch, vn = v["chapter_number"], v["verse_number"]
            m = re.match(r"^\s*(\S+\s+उवाच|श्रीभगवानुवाच|श्री भगवानुवाच)", v["text"])
            extra = {"alt_refs": _alt_refs(ch, vn)} if ch == 13 else {}
            if m:
                extra["speaker"] = m.group(1)
            w.add(Passage(ref=f"{ch}.{vn}", text=_clean_sa(v["text"]), path=path_for(ch, vn),
                          ref_label=label(ch, vn), kind="verse", extra=extra))
    made.append(e.edition_id)

    # 2. word meanings — provenance uncertain (appears to follow a copyrighted site) → opt-in only
    e = None if not INCLUDE_RESTRICTED else Edition(edition_id="bhagavad-gita.en.word-meanings", title="Bhagavad Gītā — word-by-word meanings",
                lang="en", kind="word-meanings",
                license="Provenance uncertain (modern; appears to follow holy-bhagavad-gita.org style); treat as copyrighted",
                rights_class="restricted", attribution="Word meanings via the gita/gita dataset",
                **common)
    with (EditionWriter(e) if e else _Null()) as w:
        for v in sorted(verses, key=lambda x: x["id"]):
            if e and v.get("word_meanings"):
                ch, vn = v["chapter_number"], v["verse_number"]
                w.add(Passage(ref=f"{ch}.{vn}", text=v["word_meanings"].strip(), path=path_for(ch, vn),
                              ref_label=label(ch, vn) + " (word meanings)", kind="note",
                              extra={"pronunciation": v.get("transliteration", "").strip()}))
    if e:
        made.append(e.edition_id)

    # 3. translations
    trs = json.loads((d / "translation.json").read_text(encoding="utf-8"))
    for author, (slug, lang, rights_note, year) in TRANSLATIONS.items():
        if (author not in PD_IN_ORIGIN and not INCLUDE_RESTRICTED) or not INCLUDE_MODERN:
            continue
        rc = "personal-use" if author in PD_IN_ORIGIN else "restricted"
        if author in PD_IN_ORIGIN:
            rights_note = f"{rights_note}; {PD_IN_ORIGIN[author]}"
        rows = [t for t in trs if t["authorName"] == author and t["lang"] == {"en": "english", "hi": "hindi"}[lang]]
        e = Edition(edition_id=f"bhagavad-gita.{lang}.{slug}", title=f"Bhagavad Gītā — translation by {author}",
                    lang=lang, kind="translation", author=author, year=year,
                    license=f"Modern translation; {rights_note}", rights_class=rc,
                    attribution=f"Translation: {author} (via Gita Supersite / gita/gita dataset)", **common)
        with EditionWriter(e) as w:
            for t in sorted(rows, key=lambda x: x["verse_id"]):
                v = by_id[t["verse_id"]]
                ch, vn = v["chapter_number"], v["verse_number"]
                w.add(Passage(ref=f"{ch}.{vn}", text=_clean_tr(t["description"]), path=path_for(ch, vn),
                              ref_label=label(ch, vn), kind="verse",
                              extra={"alt_refs": _alt_refs(ch, vn)} if ch == 13 else {}))
        made.append(e.edition_id)

    # 4. commentaries
    cms = json.loads((d / "commentary.json").read_text(encoding="utf-8"))
    for author, (slug, lang, title, school, modern) in COMMENTARIES.items():
        langname = {"en": "english", "hi": "hindi", "sa": "sanskrit"}[lang]
        rows = [c for c in cms if c["authorName"] == author and c["lang"] == langname]
        if not rows:
            continue
        if modern and ((author not in PD_IN_ORIGIN and not INCLUDE_RESTRICTED) or not INCLUDE_MODERN):
            continue
        if modern and author in PD_IN_ORIGIN:
            lic, rc = f"Modern commentary; {PD_IN_ORIGIN[author]}", "personal-use"
        elif modern:
            lic, rc = "Modern commentary; copyrighted by its publisher (included by owner opt-in)", "restricted"
        else:
            lic, rc = ("Classical commentary, public domain; digital text via IIT Kanpur Gita Supersite "
                       "(gita/gita dataset)"), "redistributable"
        e = Edition(edition_id=f"bhagavad-gita.cm.{lang}.{slug}", title=title, lang=lang,
                    kind="commentary", author=author.replace("Sri ", ""), commentary_on=WORK,
                    license=lic, rights_class=rc,
                    attribution=f"{title} — text via Gita Supersite, IIT Kanpur / gita/gita dataset",
                    notes=f"school: {school}", **common)
        with EditionWriter(e) as w:
            for c in sorted(rows, key=lambda x: x["verse_id"]):
                v = by_id[c["verse_id"]]
                ch, vn = v["chapter_number"], v["verse_number"]
                txt = _clean_tr(c["description"])
                if len(txt) < 3:
                    continue
                w.add(Passage(ref=f"{ch}.{vn}", text=txt, path=path_for(ch, vn),
                              ref_label=f"{title}, on Gītā {ch}.{vn}", kind="commentary",
                              extra={"school": school}))
        made.append(e.edition_id)

    # 5. chapter summaries (modern, provenance uncertain) — opt-in only; used for orientation, never quoted
    if not INCLUDE_MODERN:
        return made
    e = Edition(edition_id="bhagavad-gita.en.chapter-summaries", title="Bhagavad Gītā — chapter summaries (modern)",
                lang="en", kind="summary", license="Modern summaries in gita/gita dataset; provenance uncertain",
                rights_class="personal-use", attribution="Chapter summaries via the gita/gita dataset", **common)
    with EditionWriter(e) as w:
        for ch, c in sorted(chapters.items()):
            w.add(Passage(ref=f"{ch}", text=c["chapter_summary"], path=[f"Chapter {ch} — {c['name_translation']}"],
                          ref_label=f"Bhagavad Gītā ch. {ch} (summary)", kind="summary"))
    made.append(e.edition_id)
    return made


if __name__ == "__main__":
    for x in run():
        print(x)
