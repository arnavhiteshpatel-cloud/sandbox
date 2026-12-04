"""Regional-language Hindu literature (Tamil, Hindi/Awadhi, Marathi, Gujarati, Telugu, Kannada, Bengali).

Orchestrator for the regional ingesters (documentation: docs/ingest/REGIONAL.md):

  * regional_ta    – Project Madurai (projectmadurai.org) Tamil etexts: Tirukkuṟaḷ (+ Pope / Drew-Lazarus English),
                     Tēvāram, Tiruvācakam, Tirumantiram, Nālāyira Divya Prabandham, Tiruppugaḻ, Abhirāmi Antāti,
                     Kantar Anupūti, Kamba Rāmāyaṇam, Periya Purāṇam.
  * regional_wiki  – Wikisource (mr, gu, te, hi, kn): Jñānēśvarī, Tukārām Gāthā, Rāmdās, Narsinh Mehtā, Premānand,
                     Vēmana, Pōtana Bhāgavatamu, Rāmcaritmānas (Belvedere ed.), Vīraśaiva vacanas.
  * regional_common – fetch helpers, script-health (mojibake/garbling) checks, spot checks, emit/skip bookkeeping.

All downloads go through ananta.ingest.fetch.get (robots.txt, ≥1 s per host, raw/ cache), so re-runs are idempotent.

Environment switches: REGIONAL_DRY=1 (parse + validate, write nothing), REGIONAL_SHOW=<regex> (print sample
passages of matching editions), REGIONAL_ONLY=ta,mr,… (subset of languages), REGIONAL_REPORT=<path> (dump the
run's ingested/skipped list as JSON).
"""
from __future__ import annotations

import json
import os

from . import regional_ta, regional_wiki
from .regional_common import REPORT, skip


def bengali() -> list[str]:
    """Nothing ingestible was found for Bengali in this pass; record why."""
    for w, why in [
        ("krittivasi-ramayan", "bn.wikisource has only the scan Index of the Kṛttivāsī Rāmāyaṇa (Progress = X, i.e. "
                               "not proofread); no transcribed main-namespace text; Project Madurai has no Bengali"),
        ("chaitanya-charitamrita", "bn.wikisource Index pages exist but are untranscribed (Progress = X); no other "
                                   "authorized Unicode source reachable"),
        ("ramprasad-padavali", "bn.wikisource index untranscribed (Progress = X)"),
        ("sarala-krittivas", "'সরল কৃত্তিবাস' on bn.wikisource is a modern simplified prose retelling (not the poem) and "
                             "only at OCR stage; not ingested"),
    ]:
        skip(w, "bn", "wikisource-bn", why)
    return []


LANGS = {
    "ta": regional_ta.run,
    "mr": regional_wiki.marathi,
    "gu": regional_wiki.gujarati,
    "te": regional_wiki.telugu,
    "hi": regional_wiki.hindi,
    "kn": regional_wiki.kannada,
    "bn": bengali,
}


def run() -> list[str]:
    only = [x for x in os.environ.get("REGIONAL_ONLY", "").split(",") if x]
    made: list[str] = []
    for lang, fn in LANGS.items():
        if only and lang not in only:
            continue
        print(f"=== {lang}", flush=True)
        made += fn()
    path = os.environ.get("REGIONAL_REPORT")
    if path:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(REPORT, f, ensure_ascii=False, indent=1)
    return made


if __name__ == "__main__":
    for x in run():
        print(x)
