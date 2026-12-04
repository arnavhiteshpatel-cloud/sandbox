"""Master bibliographic catalog: catalog/works/*.jsonl (researched entries) merged with corpus acquisition state.

Acquisition statuses (computed, never hand-asserted):
  acquired-validated        all editions present; at least one original or translation complete AND validated
  acquired-unvalidated      present (complete or unknown completeness) but not validated
  partial                   present but known to be partial
  cataloged-not-acquired    extant work, no text in the library yet
  restricted-only           only restricted/personal-use material exists and is not ingested
  attested-unavailable      historically attested; text not available (preservation 'lost' or 'fragmentary' w/o text)
  uncertain                 preservation uncertain

Counting rules: one entry per distinct original work; editions/translations/chapters are never counted as works.
Embedded works (e.g. the Bhagavad Gītā within the Mahābhārata) are counted as works only when the catalog lists
them as traditionally distinct, and their parent link is kept.

Identity: entries sharing a work_id are merged (first file wins). catalog/same_as.json maps a work catalogued twice
under different ids (duplicate -> canonical); the duplicate is folded into the canonical entry and counted once.
catalog/crosswalk.json maps corpus work_ids to catalog ids; resolve() follows the crosswalk, then same_as.
"""
from __future__ import annotations

import json
import sqlite3
from collections import Counter
from pathlib import Path

from .paths import REPO_ROOT, library_db_path


class Catalog:
    def __init__(self, directory: Path | None = None):
        self.dir = directory or (REPO_ROOT / "catalog" / "works")
        self.works: dict[str, dict] = {}
        self.dupes: list[str] = []
        self.crosswalk: dict[str, str] = {}
        self.same_as: dict[str, str] = {}      # duplicate id -> canonical id, as listed in same_as.json
        self.folded: dict[str, str] = {}       # duplicate id -> canonical id, for folds actually applied
        self.corpus: dict[str, list[dict]] = {}
        self._load()

    def _load(self):
        for f in sorted(self.dir.glob("*.jsonl")):
            for line in f.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if not line:
                    continue
                try:
                    w = json.loads(line)
                except json.JSONDecodeError:
                    continue
                wid = w.get("work_id")
                if not wid:
                    continue
                w["_file"] = f.name
                if wid in self.works:
                    self.dupes.append(wid)
                    # merge sources/references from the duplicate entry
                    base = self.works[wid]
                    for k in ("references", "known_digital_sources", "alt_titles"):
                        if isinstance(w.get(k), list):
                            base.setdefault(k, [])
                            base[k] += [x for x in w[k] if x not in base[k]]
                    continue
                self.works[wid] = w
        self._fold_same_as()
        from .library import load_crosswalk
        self.crosswalk = load_crosswalk()
        self._attach_corpus()

    def _fold_same_as(self):
        """Fold works catalogued under two ids (catalog/same_as.json) into their canonical entry."""
        p = self.dir.parent / "same_as.json"
        if not p.exists():
            return
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return
        self.same_as = {k: v for k, v in (d.get("map") or {}).items()
                        if isinstance(k, str) and isinstance(v, str) and k and v and k != v}
        for dup in self.same_as:
            canon = self._chain_end(dup, self.same_as)
            if canon is None or dup not in self.works or canon not in self.works:
                continue   # loop, or one side missing: leave both entries as they are
            w, base = self.works.pop(dup), self.works[canon]
            for k in ("references", "known_digital_sources", "alt_titles"):
                if isinstance(w.get(k), list):
                    if not isinstance(base.get(k), list):
                        base[k] = []
                    base[k] += [x for x in w[k] if x not in base[k]]
            t = w.get("title")
            if t and t != base.get("title"):
                base.setdefault("alt_titles", [])
                if t not in base["alt_titles"]:
                    base["alt_titles"].append(t)
            base.setdefault("_folded_from", []).append(dup)
            self.folded[dup] = canon

    @staticmethod
    def _chain_end(wid: str, mapping: dict[str, str]) -> str | None:
        """Last id of the chain wid -> mapping[wid] -> …; None if the chain loops."""
        seen = {wid}
        while wid in mapping:
            wid = mapping[wid]
            if wid in seen:
                return None
            seen.add(wid)
        return wid

    def _attach_corpus(self):
        p = library_db_path()
        self.corpus = {}
        if not p.exists():
            return
        db = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
        db.row_factory = sqlite3.Row
        for r in db.execute("SELECT edition_id, work_id, kind, lang, completeness, validated, rights_class, "
                            "n_passages, title FROM editions"):
            d = dict(r)
            d["corpus_work_id"] = d["work_id"]
            self.corpus.setdefault(self.resolve(d["work_id"]), []).append(d)
        db.close()
        # works present in corpus but missing from the researched catalog get a minimal entry
        for wid, eds in self.corpus.items():
            if wid not in self.works:
                main = sorted(eds, key=lambda e: {"original": 0, "translation": 1}.get(e["kind"], 2))
                self.works[wid] = {"work_id": wid, "title": (main[0]["title"] or wid).split(" — ")[0],
                                   "category": None, "preservation": "extant", "_file": "corpus-only",
                                   "described": False, "notes": ""}

    def resolve(self, wid: str) -> str:
        """Catalog work_id for a corpus or catalog work_id: follows catalog/crosswalk.json, then the folds applied
        from same_as.json (chains allowed, loops ignored). Returns the last id on the path that is a catalog entry,
        else wid."""
        found, cur, seen = wid if wid in self.works else None, wid, {wid}
        while True:
            nxt = self.crosswalk.get(cur) or self.folded.get(cur)
            if not nxt or nxt in seen:
                break
            seen.add(nxt)
            cur = nxt
            if cur in self.works:
                found = cur
        return found or wid

    def status(self, wid: str) -> str:
        wid = self.resolve(wid)
        w = self.works.get(wid, {})
        eds = self.corpus.get(wid, [])
        pres = (w.get("preservation") or "").lower()
        if eds:
            main = [e for e in eds if e["kind"] in ("original", "translation")]
            if any(e["completeness"] == "partial" for e in main) and not any(
                    e["completeness"] == "complete" for e in main):
                return "partial"
            if any(e["validated"] and e["completeness"] == "complete" for e in main):
                return "acquired-validated"
            return "acquired-unvalidated"
        if pres == "lost":
            return "attested-unavailable"
        if pres in ("uncertain",):
            return "uncertain"
        if pres == "fragmentary":
            return "attested-unavailable"
        return "cataloged-not-acquired"

    def get(self, wid: str) -> dict | None:
        wid = self.resolve(wid)
        w = self.works.get(wid)
        if not w:
            return None
        out = {k: v for k, v in w.items() if not k.startswith("_")}
        if w.get("_folded_from"):
            out["also_catalogued_as"] = list(w["_folded_from"])
        out["acquisition_status"] = self.status(wid)
        out["editions_in_library"] = self.corpus.get(wid, [])
        return out

    def summary(self) -> dict:
        statuses = Counter(self.status(w) for w in self.works)
        cats = Counter((w.get("category") or "uncategorized") for w in self.works.values())
        langs = Counter((w.get("original_language") or "?") for w in self.works.values())
        trads = Counter((w.get("tradition") or "?") for w in self.works.values())
        researched = sum(1 for w in self.works.values() if w.get("_file") != "corpus-only")
        return {"works": len(self.works), "researched_entries": researched, "corpus_only_entries":
                len(self.works) - researched, "by_status": dict(statuses), "by_category": dict(cats.most_common()),
                "by_language": dict(langs.most_common()), "by_tradition": dict(trads.most_common()),
                "duplicate_ids_merged": len(self.dupes), "duplicates_folded": len(self.folded)}

    def query(self, q: str = "", category: str = "", status: str = "", limit: int = 200, offset: int = 0) -> dict:
        ql = q.lower().strip()
        rows = []
        for wid, w in self.works.items():
            if category and (w.get("category") or "") != category:
                continue
            s = self.status(wid)
            if status and s != status:
                continue
            if ql:
                blob = " ".join(str(w.get(k, "")) for k in ("title", "alt_titles", "work_id", "tradition", "notes",
                                                           "author_traditional", "title_native", "title_deva",
                                                           "_folded_from")).lower()
                if ql not in blob:
                    continue
            eds = sorted(self.corpus.get(wid, []), key=lambda e: {"original": 0, "translation": 1}.get(e["kind"], 2))
            rows.append({"work_id": wid, "title": w.get("title"), "category": w.get("category"),
                         "tradition": w.get("tradition"), "language": w.get("original_language"),
                         "parent": w.get("parent_work_id"), "preservation": w.get("preservation"),
                         "status": s, "editions": len(eds),
                         # the library keys works by corpus work_id, which differs for crosswalked/folded works
                         "library_work_id": eds[0].get("corpus_work_id", wid) if eds else None})
        rows.sort(key=lambda r: (r["status"] not in ("acquired-validated", "acquired-unvalidated", "partial"),
                                 (r["title"] or "").lower()))
        return {"total": len(rows), "items": rows[offset:offset + limit]}

    def export(self, path: Path) -> None:
        with open(path, "w", encoding="utf-8") as fh:
            for wid in sorted(self.works):
                fh.write(json.dumps(self.get(wid), ensure_ascii=False) + "\n")
