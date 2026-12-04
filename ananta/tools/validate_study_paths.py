"""Validate knowledge/study_paths.json against the scripture library.

For every reading it checks that the work exists, that ref_from and ref_to both exist in at least one edition of
that work with ref_from <= ref_to by passage order (seq), and that the edition named in edition_hint belongs to the
work and contains the whole range. Where the work has English editions it also reports whether the range is found in
one of them. Alongside the references it checks the file's structure and a few editorial rules (orientation length,
no quotation in orientation, questions phrased as questions, no gamification wording, known narrative ids and
edition ids in hints).

The database is opened read-only. Nothing is written.

Usage:
  python3 tools/validate_study_paths.py [--db PATH] [--file PATH] [--quiet]

Without --db the database is looked up as $ANANTA_HOME/library.db, falling back to the platform default used by
ananta.paths (without creating any directory). Exit status is 1 if any check fails, 0 otherwise.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import re
import sqlite3
import sys
import unicodedata
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
LEVELS = {"beginner", "intermediate", "advanced"}
PATH_KEYS = ["path_id", "title", "summary", "level", "tradition_note", "steps"]
STEP_KEYS = ["step", "title", "readings", "orientation", "reflection_questions", "commentary_hint"]
READING_KEYS = ["work_id", "ref_from", "ref_to", "edition_hint"]
N_PATHS = (8, 10)
N_STEPS = (6, 12)
ORIENTATION_SENTENCES = (2, 4)
QUOTE_CHARS = "“”‘«»\""
OVERLAP_WORDS = 8  # a run of this many words shared with the passage counts as quotation
GAMIFY = re.compile(r"\b(badges?|streaks?|leaderboards?|level[- ]up|unlock(?:ed|s)?|xp|achievement unlocked|"
                    r"scores?|quiz(?:zes)?|points? (?:for|earned)|earn (?:points|a badge)|congratulations)\b", re.I)
NARR_REF = re.compile(r"knowledge/narratives\.jsonl:\s*([a-z0-9][a-z0-9, -]*)")
EDITION_TOKEN = re.compile(r"\b[a-z][a-z0-9-]*(?:\.[a-z0-9][a-z0-9-]*)+")


def default_db() -> Path:
    env = os.environ.get("ANANTA_HOME")
    if env:
        home = Path(env).expanduser()
    elif platform.system() == "Darwin":
        home = Path.home() / "Library" / "Application Support" / "Ananta"
    else:
        home = Path.home() / ".local" / "share" / "ananta"
    return home / "library.db"


def fold_words(text: str) -> list[str]:
    t = unicodedata.normalize("NFKD", text.lower())
    t = "".join(ch for ch in t if not unicodedata.combining(ch))
    return re.findall(r"[a-z0-9]+", t)


def sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+(?=[A-ZĀ-ɏḀ-ỿ])", text.strip())
    return [p for p in parts if p]


class Report:
    def __init__(self, quiet: bool):
        self.quiet = quiet
        self.failures = 0
        self.warnings = 0

    def ok(self, msg: str):
        if not self.quiet:
            print("  ok    " + msg)

    def info(self, msg: str):
        if not self.quiet:
            print("  info  " + msg)

    def warn(self, msg: str):
        self.warnings += 1
        print("  WARN  " + msg)

    def fail(self, msg: str):
        self.failures += 1
        print("  FAIL  " + msg)


class Library:
    def __init__(self, db: Path):
        self.c = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
        self.editions = {r[0]: {"work_id": r[1], "lang": r[2], "ref_system": r[3]}
                         for r in self.c.execute("select edition_id, work_id, lang, ref_system from editions")}
        self.works = {r[0] for r in self.c.execute("select work_id from works")}
        self.works |= {e["work_id"] for e in self.editions.values()}
        self.langs = {e["lang"] for e in self.editions.values() if e["lang"]}

    def ref_seqs(self, work_id: str, ref: str) -> dict[str, int]:
        return {ed: seq for ed, seq in self.c.execute(
            "select edition_id, seq from passages where work_id=? and ref=?", (work_id, ref))}

    def range_stats(self, edition_id: str, a: int, b: int) -> tuple[int, int, str]:
        n, chars, text = 0, 0, []
        for kind, t in self.c.execute(
                "select kind, text from passages where edition_id=? and seq between ? and ? order by seq",
                (edition_id, a, b)):
            if kind == "note":
                continue
            n += 1
            chars += len(t or "")
            text.append(t or "")
        return n, chars, "\n".join(text)


def check_reading(lib: Library, rep: Report, where: str, rd: dict) -> list[str]:
    """Validate one reading; return the passage texts used for the quotation check."""
    texts: list[str] = []
    missing = [k for k in READING_KEYS if k not in rd]
    if missing:
        rep.fail(f"{where}: reading lacks {', '.join(missing)}")
        return texts
    w, a, b, hint = rd["work_id"], str(rd["ref_from"]), str(rd["ref_to"]), rd["edition_hint"]
    label = f"{where}  {w} {a}" + ("" if a == b else f"-{b}")
    if w not in lib.works:
        rep.fail(f"{label}: unknown work_id")
        return texts
    sa, sb = lib.ref_seqs(w, a), lib.ref_seqs(w, b)
    if not sa:
        rep.fail(f"{label}: ref_from {a!r} not found in any edition of {w}")
    if not sb:
        rep.fail(f"{label}: ref_to {b!r} not found in any edition of {w}")
    if not sa or not sb:
        return texts
    both = sorted(set(sa) & set(sb))
    ordered = [ed for ed in both if sa[ed] <= sb[ed]]
    if not both:
        rep.fail(f"{label}: no single edition contains both refs")
        return texts
    if not ordered:
        rep.fail(f"{label}: ref_from comes after ref_to in every edition that has both")
        return texts
    reversed_eds = [ed for ed in both if ed not in ordered]
    if reversed_eds:
        rep.warn(f"{label}: refs are out of order in {', '.join(reversed_eds)}")

    hint_ok = False
    if hint:
        e = lib.editions.get(hint)
        if e is None:
            rep.fail(f"{label}: edition_hint {hint!r} is not an edition in the library")
        elif e["work_id"] != w:
            rep.fail(f"{label}: edition_hint {hint!r} belongs to work {e['work_id']!r}")
        elif hint not in ordered:
            rep.fail(f"{label}: range not found (in order) in edition_hint {hint!r}")
        else:
            hint_ok = True

    english_all = [ed for ed, e in lib.editions.items() if e["work_id"] == w and e["lang"] == "en"]
    english_hit = [ed for ed in ordered if lib.editions[ed]["lang"] == "en"]
    show_ed = hint if hint_ok else ordered[0]
    n, chars, txt = lib.range_stats(show_ed, sa[show_ed], sb[show_ed])
    texts.append(txt)
    for ed in english_hit:
        if ed != show_ed:
            texts.append(lib.range_stats(ed, sa[ed], sb[ed])[2])
    if english_all and not english_hit:
        rep.warn(f"{label}: work has English editions ({', '.join(english_all)}) but none contains this range")
    elif not english_all:
        lang = lib.editions[show_ed]["lang"]
        rep.info(f"{label}: no English edition of this work in the library; checked in {show_ed} ({lang})")
    rs = lib.editions[show_ed]["ref_system"] or "?"
    rep.ok(f"{label}  @{show_ed} [{rs}]: {n} passages, {chars / 1000:.1f}k chars; "
           f"found in {len(ordered)} edition(s), {len(english_hit)} English")
    return texts


def check_text_refs(lib: Library, rep: Report, narratives: set[str], where: str, text: str):
    for m in NARR_REF.finditer(text):
        for nid in [x.strip(" .") for x in m.group(1).split(",")]:
            if nid and nid not in narratives:
                rep.fail(f"{where}: narrative id {nid!r} not in knowledge/narratives.jsonl")
    for tok in EDITION_TOKEN.findall(text):
        parts = tok.split(".")
        if len(parts) >= 3 and any(p in lib.langs for p in parts[1:3]):
            if tok not in lib.editions:
                rep.fail(f"{where}: mentions edition {tok!r}, which is not in the library")


def check_orientation(rep: Report, where: str, text: str, passage_texts: list[str]):
    n = len(sentences(text))
    lo, hi = ORIENTATION_SENTENCES
    if not lo <= n <= hi:
        rep.fail(f"{where}: orientation has {n} sentences (expected {lo}-{hi})")
    bad = sorted({ch for ch in text if ch in QUOTE_CHARS})
    if bad:
        rep.fail(f"{where}: orientation contains quotation marks {''.join(bad)!r}")
    ow = fold_words(text)
    grams = {tuple(ow[i:i + OVERLAP_WORDS]) for i in range(len(ow) - OVERLAP_WORDS + 1)}
    if grams:
        for t in passage_texts:
            pw = fold_words(t)
            pg = {tuple(pw[i:i + OVERLAP_WORDS]) for i in range(len(pw) - OVERLAP_WORDS + 1)}
            hit = grams & pg
            if hit:
                rep.fail(f"{where}: orientation repeats passage wording: {' '.join(sorted(hit)[0])!r}")
                break


def validate(data: dict, lib: Library, narratives: set[str], rep: Report) -> tuple[int, int, int]:
    if data.get("version") != 1:
        rep.fail("top level: version must be 1")
    paths = data.get("paths")
    if not isinstance(paths, list):
        rep.fail("top level: 'paths' must be a list")
        return 0, 0, 0
    if not N_PATHS[0] <= len(paths) <= N_PATHS[1]:
        rep.fail(f"top level: {len(paths)} paths (expected {N_PATHS[0]}-{N_PATHS[1]})")
    seen, n_steps, n_readings = set(), 0, 0
    for p in paths:
        pid = p.get("path_id", "?")
        steps = p.get("steps") or []
        print(f"\n[{pid}] {p.get('level', '?')}, {len(steps)} steps, "
              f"{sum(len(s.get('readings') or []) for s in steps)} readings: {p.get('title', '')}")
        if pid in seen:
            rep.fail(f"{pid}: duplicate path_id")
        seen.add(pid)
        if list(p.keys()) != PATH_KEYS:
            rep.fail(f"{pid}: keys {list(p.keys())} (expected {PATH_KEYS})")
        if p.get("level") not in LEVELS:
            rep.fail(f"{pid}: level {p.get('level')!r} not one of {sorted(LEVELS)}")
        for k in ("title", "summary", "tradition_note"):
            if not isinstance(p.get(k), str) or not p.get(k, "").strip():
                rep.fail(f"{pid}: {k} must be a non-empty string")
        for k in ("title", "summary", "tradition_note"):
            if isinstance(p.get(k), str):
                if GAMIFY.search(p[k]):
                    rep.fail(f"{pid}: {k} uses gamification wording ({GAMIFY.search(p[k]).group(0)!r})")
                check_text_refs(lib, rep, narratives, f"{pid} {k}", p[k])
        if not N_STEPS[0] <= len(steps) <= N_STEPS[1]:
            rep.fail(f"{pid}: {len(steps)} steps (expected {N_STEPS[0]}-{N_STEPS[1]})")
        for i, s in enumerate(steps, 1):
            n_steps += 1
            where = f"{pid} step {s.get('step', '?')}"
            if s.get("step") != i:
                rep.fail(f"{where}: step number should be {i}")
            if list(s.keys()) != STEP_KEYS:
                rep.fail(f"{where}: keys {list(s.keys())} (expected {STEP_KEYS})")
            readings = s.get("readings") or []
            if not readings:
                rep.fail(f"{where}: no readings")
            texts: list[str] = []
            for rd in readings:
                n_readings += 1
                texts += check_reading(lib, rep, f"step {i:>2}", rd)
            check_orientation(rep, where, s.get("orientation") or "", texts)
            qs = s.get("reflection_questions") or []
            if not 2 <= len(qs) <= 5:
                rep.fail(f"{where}: {len(qs)} reflection questions (expected 2-5)")
            for q in qs:
                if "?" not in q:
                    rep.fail(f"{where}: reflection question is not phrased as a question: {q[:60]!r}")
            for k, v in [("title", s.get("title") or ""), ("orientation", s.get("orientation") or ""),
                         ("commentary_hint", s.get("commentary_hint") or "")] + [("question", q) for q in qs]:
                m = GAMIFY.search(v)
                if m:
                    rep.fail(f"{where}: {k} uses gamification wording ({m.group(0)!r})")
            hint = s.get("commentary_hint")
            if not isinstance(hint, str):
                rep.fail(f"{where}: commentary_hint must be a string")
            else:
                check_text_refs(lib, rep, narratives, f"{where} commentary_hint", hint)
    return len(paths), n_steps, n_readings


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--db", type=Path, help="library.db (default: $ANANTA_HOME/library.db or platform default)")
    ap.add_argument("--file", type=Path, default=REPO_ROOT / "knowledge" / "study_paths.json")
    ap.add_argument("--narratives", type=Path, default=REPO_ROOT / "knowledge" / "narratives.jsonl")
    ap.add_argument("--quiet", action="store_true", help="print only warnings, failures and the summary")
    args = ap.parse_args()

    db = args.db or default_db()
    if not db.is_file():
        print(f"library database not found: {db} (pass --db or set ANANTA_HOME)", file=sys.stderr)
        return 2
    data = json.loads(args.file.read_text(encoding="utf-8"))
    narratives = set()
    if args.narratives.is_file():
        for line in args.narratives.read_text(encoding="utf-8").splitlines():
            if line.strip():
                narratives.add(json.loads(line).get("episode_id"))
    lib = Library(db)
    rep = Report(args.quiet)
    print(f"Study paths: {args.file}\nLibrary:     {db} (read-only)")
    n_paths, n_steps, n_readings = validate(data, lib, narratives, rep)
    print(f"\nSummary: {n_paths} paths, {n_steps} steps, {n_readings} readings; "
          f"{rep.failures} failures, {rep.warnings} warnings")
    return 1 if rep.failures else 0


if __name__ == "__main__":
    sys.exit(main())
