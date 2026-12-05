#!/usr/bin/env python3
"""Relevance assessor's workbench for the phase-2 retrieval evaluation (eval/phase2/retrieval/PROTOCOL.md).

Searches only the English conversation-scope passages (the passages the guide can retrieve), and speaks in *loci*
(work_id + native ref; see tools/relevance/locus.py), so judgments are independent of edition and chunking.

  python3 tools/relevance/assess.py topic D001                       # the query, scenario facts, judgments so far
  python3 tools/relevance/assess.py search "forgive a friend who wronged me" [--mode bm25|dense|hybrid]
                                    [--work mahabharata] [--k 20] [--qid D001]   # --qid marks already-judged loci
  python3 tools/relevance/assess.py show bhagavad-gita 2.47 [--context 2] [--full]
  python3 tools/relevance/assess.py show mahabharata 12.110            # a whole Ganguli section
  python3 tools/relevance/assess.py concept "kṣamā" [--work W] [--k 15] [--prefix] [--glosses]
  python3 tools/relevance/assess.py judge D001 bhagavad-gita 2.47 3 --concepts karma-yoga,karma-phala-tyaga \\
                                    --note "act without clinging to outcome" --assessor AB [--kind commentary]
  python3 tools/relevance/assess.py check                             # validate the qrels file

Run from the repository root with ANANTA_HOME set, e.g.
  ANANTA_HOME=/home/user/ananta-data PYTHONPATH=. python3 tools/relevance/assess.py search "..."
Dense search loads the embedding model (~1 GB RAM) only when --mode dense/hybrid is used.
"""
from __future__ import annotations

import argparse
import json
import signal
import re
import sys
import textwrap
import unicodedata
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(HERE))

from locus import (GANGULI, PARA_GITA, SECTION_WORKS, LocusMapper, Qrels, conv_en_editions,  # noqa: E402
                   expand_ref, is_apparatus, load_jsonl, section_of, short_edition, strip_para, verse_span)

P2 = REPO / "eval" / "phase2" / "retrieval"
DEFAULT_QRELS = P2 / "qrels_dev.jsonl"
DEFAULT_QUERIES = P2 / "queries_dev.jsonl"
DEFAULT_TOPICS = P2 / "topics_dev.jsonl"

_STOP = set("""a an and are as at be but by for from has have he her his i if in into is it its me my of on or our
she so that the their them they this to was we were what when where which who why will with you your""".split())


def fts_or(text: str) -> str:
    words = re.findall(r"\w+", text.lower())
    terms = list(dict.fromkeys(w for w in words if w not in _STOP and len(w) > 1))[:32] or words[:8]
    return " OR ".join(f'"{t}"' for t in terms)


class Bench:
    def __init__(self, qrels_path: Path | None = None):
        self.m = LocusMapper()
        self.db = self.m.db
        self.eds = conv_en_editions(self.db)
        self._ed_in = ",".join("?" * len(self.eds))
        self._retr = None
        self.qrels = Qrels(load_jsonl(qrels_path or DEFAULT_QRELS))

    # ------------------------------------------------------------------ helpers
    def unit(self, work_id: str, ref: str, kind: str) -> str:
        """The judging unit an assessor would normally record for this passage."""
        return LocusMapper.pool_ref(work_id, ref, kind)

    def label(self, p: dict) -> tuple[str, str]:
        ed = self.eds.get(p["edition_id"], {})
        atoms = self.m.atoms_of(p["pid"], p["work_id"], p["ref"], p["edition_id"])
        wid, ref, kind = atoms[0]
        extra = ""
        if len(atoms) > 1:
            extra = f" ≈Gītā {verse_span([a[1] for a in atoms[1:]])}"
        u = self.unit(wid, ref, kind)
        tag = f"{wid} {ref}" + (" [commentary]" if kind == "commentary" else "")
        if u != ref:
            tag += f"  (unit: {u})"
        return tag + extra + f"  <{short_edition(p['edition_id'])}>", kind if ed else "text"

    def judged(self, qid: str | None, p: dict) -> str:
        if not qid:
            return ""
        atoms = self.m.atoms_of(p["pid"], p["work_id"], p["ref"], p["edition_id"])
        gs = []
        for a in atoms:
            q = self.qrels.match(qid, a, p["edition_id"], "strict")
            if q is not None:
                gs.append(int(q["grade"]))
        return f"  J={max(gs) if max(gs, default=0) > 0 else min(gs)}" if gs else "  J=?"

    def passages_by_pids(self, pids: list[str]) -> list[dict]:
        out = []
        for pid in pids:
            r = self.db.execute("SELECT pid, edition_id, work_id, ref, seq, text FROM passages WHERE pid=?",
                                (pid,)).fetchone()
            if r:
                out.append(dict(r))
        return out

    @staticmethod
    def excerpt(text: str, n: int, around: re.Pattern | None = None) -> str:
        t = " ".join(text.split())
        if around is not None:
            m = around.search(t)
            if m and m.start() > n // 3:
                a = max(0, m.start() - n // 3)
                return "…" + t[a:a + n] + ("…" if a + n < len(t) else "")
        return t[:n] + ("…" if len(t) > n else "")

    # ------------------------------------------------------------------ search
    def bm25_passages(self, text: str, k: int, work: str | None, raw: bool = False,
                      notes: bool = False) -> list[tuple[str, float]]:
        q = text if raw else fts_or(text)
        if not q:
            return []
        args = [q, *self.eds]
        filt = ""
        if work:
            filt = " AND p.work_id=?"
            args.append(work)
        sql = (f"SELECT p.pid, bm25(fts_passages) s FROM fts_passages JOIN passages p ON p.id=fts_passages.rowid "
               f"WHERE fts_passages MATCH ? AND p.edition_id IN ({self._ed_in}){filt} ORDER BY s LIMIT ?")
        rows = [(r[0], -r[1]) for r in self.db.execute(sql, (*args, k if notes else k * 6))]
        if not notes:      # translators' notes are short and win on BM25; leave them out unless asked
            rows = [r for r in rows if not is_apparatus(r[0].partition(":")[2])]
        return rows[:k]

    def retriever(self):
        if self._retr is None:
            from ananta.search.embed import EmbedConfig, Embedder, VectorIndex
            emb = Embedder(EmbedConfig())
            idx = VectorIndex(emb.slug)
            if not idx.exists():
                sys.exit("no dense index found under ANANTA_HOME/vectors")
            idx.load()
            self._retr = (emb, idx)
        return self._retr

    def dense_passages(self, text: str, k: int, work: str | None) -> list[tuple[str, float]]:
        emb, idx = self.retriever()
        qv = emb.embed_query(text)
        out, seen = [], set()
        for cid, s in idx.search(qv, k=max(60, k * 4)):
            r = self.db.execute("SELECT work_id, pids FROM chunks WHERE id=?", (cid,)).fetchone()
            if not r or (work and r[0] != work):
                continue
            pids = json.loads(r[1])
            main = [p for p in pids if not is_apparatus(p.partition(":")[2])] or pids
            for pid in main[:2]:
                if pid not in seen:
                    seen.add(pid)
                    out.append((pid, s))
            if len(out) >= k:
                break
        return out[:k]

    def search(self, text: str, mode: str, k: int, work: str | None, qid: str | None, chars: int,
               raw: bool = False, notes: bool = False) -> None:
        if mode == "bm25":
            ranked = self.bm25_passages(text, k, work, raw, notes)
        elif mode == "dense":
            ranked = self.dense_passages(text, k, work)
        else:
            a = [p for p, _ in self.bm25_passages(text, 60, work, raw, notes)]
            b = [p for p, _ in self.dense_passages(text, 60, work)]
            sc: dict[str, float] = {}
            for lst in (a, b):
                for i, p in enumerate(lst):
                    sc[p] = sc.get(p, 0) + 1 / (61 + i)
            ranked = sorted(sc.items(), key=lambda x: -x[1])[:k]
        ps = {p["pid"]: p for p in self.passages_by_pids([p for p, _ in ranked])}
        for i, (pid, s) in enumerate(ranked, 1):
            p = ps.get(pid)
            if not p:
                continue
            tag, _ = self.label(p)
            print(f"{i:>3}. {tag}{self.judged(qid, p)}")
            print(textwrap.indent(textwrap.fill(self.excerpt(p["text"], chars), 110), "     "))

    # ------------------------------------------------------------------ show
    def matching_passages(self, work_id: str, ref: str) -> dict[str, list[dict]]:
        """Passages of every English conversation edition of the work that fall under this locus."""
        members = expand_ref(ref)
        out: dict[str, list[dict]] = {}
        for eid, ed in self.eds.items():
            if ed["work_id"] != work_id and not (work_id == "bhagavad-gita" and eid == GANGULI):
                continue
            rows = []
            if eid == GANGULI and work_id == "bhagavad-gita":
                cand = self.db.execute("SELECT pid, edition_id, work_id, ref, seq, text FROM passages WHERE "
                                       "edition_id=? AND ref LIKE '6.%' ORDER BY seq", (eid,)).fetchall()
                rows = [dict(r) for r in cand if any(
                    any(v == mm or v.startswith(mm + ".") for mm in members) for v in self.m.align.get(r["pid"], []))]
            elif eid in PARA_GITA:
                cand = self.db.execute("SELECT pid, edition_id, work_id, ref, seq, text FROM passages WHERE "
                                       "edition_id=? ORDER BY seq", (eid,)).fetchall()
                rows = [dict(r) for r in cand if any(
                    any(v == mm or v.startswith(mm + ".") for mm in members) for v in self.m.align.get(r["pid"], []))]
            else:
                for mm in members:
                    rows += [dict(r) for r in self.db.execute(
                        "SELECT pid, edition_id, work_id, ref, seq, text FROM passages WHERE edition_id=? AND "
                        "(ref=? OR ref LIKE ?) ORDER BY seq", (eid, mm, mm + ".%"))]
                if not rows and (ed.get("kind") or "").startswith("commentary"):
                    for mm in members:   # commentary refs carry paragraph numbers ("1.1.1.p3")
                        rows += [dict(r) for r in self.db.execute(
                            "SELECT pid, edition_id, work_id, ref, seq, text FROM passages WHERE edition_id=? "
                            "AND ref LIKE ? ORDER BY seq", (eid, mm + ".p%"))]
            if rows:
                seen = set()
                out[eid] = [r for r in sorted(rows, key=lambda r: r["seq"]) if not (r["pid"] in seen or seen.add(r["pid"]))]
        return out

    def show(self, work_id: str, ref: str, context: int, full: bool, chars: int, notes: bool) -> None:
        found = self.matching_passages(work_id, ref)
        if not found:
            alt = self.db.execute("SELECT r.system, p.pid FROM refs r JOIN passages p ON p.id=r.passage_id "
                                  "WHERE r.work_id=? AND r.ref=?", (work_id, ref)).fetchall()
            print(f"no English conversation-scope passage for {work_id} {ref}")
            for s, pid in alt:
                print(f"  (alternative numbering '{s}': {pid})")
            return
        for eid, rows in found.items():
            ed = self.eds[eid]
            print("=" * 110)
            print(f"{ed['title']}  [{eid}]")
            main = [r for r in rows if notes or not is_apparatus(r["ref"])] or rows
            lo, hi = min(r["seq"] for r in main), max(r["seq"] for r in main)
            ctx_rows = []
            if context:
                ctx_rows = [dict(r) for r in self.db.execute(
                    "SELECT pid, edition_id, work_id, ref, seq, text FROM passages WHERE edition_id=? AND "
                    "seq BETWEEN ? AND ? ORDER BY seq", (eid, lo - 6 * context, hi + 6 * context))]
                ctx_rows = [r for r in ctx_rows if notes or not is_apparatus(r["ref"])]
                before = [r for r in ctx_rows if r["seq"] < lo][-context:]
                after = [r for r in ctx_rows if r["seq"] > hi][:context]
            else:
                before, after = [], []
            in_ids = {r["pid"] for r in main}
            for r in before + [r for r in main] + after:
                mark = ">>" if r["pid"] in in_ids else "  "
                al = self.m.align.get(r["pid"])
                extra = f"  ≈Gītā {verse_span(al)}" if al else ""
                print(f"{mark} {r['ref']}{extra}")
                body = " ".join(r["text"].split())
                if not full and len(body) > (chars if r["pid"] in in_ids else min(chars, 400)):
                    lim = chars if r["pid"] in in_ids else min(chars, 400)
                    body = body[:lim] + f" … [{len(body)} chars; --full]"
                print(textwrap.indent(textwrap.fill(body, 110), "     "))

    # ------------------------------------------------------------------ concept
    _IAST = [("kṣ", "Ḱ"), ("jñ", "Ĵ"), ("ś", "Ś"), ("ṣ", "Ś"), ("ṛ", "Ṛ"), ("ṝ", "Ṛ"), ("ā", "Ā"), ("ī", "Ī"),
             ("ū", "Ū"), ("ṅ", "n"), ("ñ", "n"), ("ṇ", "n"), ("ṭ", "t"), ("ḍ", "d"), ("ṃ", "m"), ("ṁ", "m"),
             ("ḥ", "h"), ("ḷ", "l")]
    _ASCII = [("ksh", "Ḱ"), ("ks", "Ḱ"), ("jn", "Ĵ"), ("gy", "Ĵ"), ("sh", "Ś"), ("aa", "Ā"), ("ee", "Ī"),
              ("oo", "Ū"), ("ri", "Ṛ"), ("ch", "c"), ("w", "v")]
    _ALT = {"Ḱ": ["ksh", "ks"], "Ĵ": ["jn", "gy"], "Ś": ["sh", "s"], "Ṛ": ["ri", "r"], "Ā": ["a", "aa"],
            "Ī": ["i", "ee"], "Ū": ["u", "oo"], "c": ["ch", "c"], "v": ["v", "w"]}

    def variants(self, term: str) -> list[str]:
        out = set()
        for word_set in [self._word_variants(w) for w in term.lower().split()]:
            out = {f"{a} {b}".strip() for a in (out or {""}) for b in word_set}
        return sorted(out)[:80]

    def _word_variants(self, w: str) -> set[str]:
        w = unicodedata.normalize("NFC", w.lower())
        if any(ord(ch) > 127 for ch in w):
            for a, b in self._IAST:
                w = w.replace(a, b)
            w = "".join(ch for ch in unicodedata.normalize("NFKD", w) if not unicodedata.combining(ch)) \
                if not any(ch in w for ch in "ḰĴŚṚĀĪŪ") else w
        else:
            for a, b in self._ASCII:
                w = w.replace(a, b)
        segs = [self._ALT.get(ch, [ch]) for ch in w]
        out = set()
        for combo in product(*segs):
            s = "".join(combo)
            s = "".join(ch for ch in unicodedata.normalize("NFKD", s) if not unicodedata.combining(ch))
            out.add(s)
            if len(out) > 40:
                break
        more = set()
        for s in out:
            if s.endswith("a") and len(s) > 3:
                more |= {s + "n", s[:-1]}
            if s.endswith("an") and len(s) > 4:
                more.add(s[:-1])
        return {s for s in out | more if len(s) > 2}

    def concept(self, term: str, work: str | None, k: int, prefix: bool, glosses: bool, chars: int,
                qid: str | None) -> None:
        vs = self.variants(term)
        terms = [f'"{v}"' + ("*" if prefix and " " not in v else "") for v in vs]
        gl, info = [], None
        for c in load_jsonl(REPO / "knowledge" / "concepts.jsonl"):
            keys = {c["concept_id"], c.get("term_iast", "").lower(), *[v for v in self.variants(c.get("term_iast", ""))]}
            if term.lower() in keys or set(vs) & keys:
                info = c
                break
        if info:
            print(f"concept {info['concept_id']} ({info.get('term_iast')}): glosses = {', '.join(info.get('english_glosses') or [])}")
            kl = "; ".join(f"{x.get('work')} {x.get('ref')}" for x in info.get("key_loci") or [])
            print(f"  key loci (concepts.jsonl; Mahābhārata refs there are BORI numbers, not Ganguli sections): {kl}")
            if glosses:
                gl = [f'"{g.lower()}"' for g in info.get("english_glosses") or [] if g]
        print(f"variants searched: {', '.join(vs)}" + (f"  + glosses: {', '.join(gl)}" if gl else ""))
        q = " OR ".join(terms + gl)
        args = [q, *self.eds]
        filt = ""
        if work:
            filt, args = " AND p.work_id=?", args + [work]
        rows = self.db.execute(
            f"SELECT p.pid, p.edition_id, p.work_id, p.ref, p.seq, p.text, bm25(fts_passages) s FROM fts_passages "
            f"JOIN passages p ON p.id=fts_passages.rowid WHERE fts_passages MATCH ? AND p.edition_id IN "
            f"({self._ed_in}){filt} ORDER BY s", args).fetchall()
        by_work: dict[str, int] = {}
        for r in rows:
            by_work[r["work_id"]] = by_work.get(r["work_id"], 0) + 1
        print(f"{len(rows)} passages: " + ", ".join(f"{w} {n}" for w, n in sorted(by_work.items(), key=lambda x: -x[1])))
        rx = re.compile("|".join(re.escape(v) for v in sorted(vs, key=len, reverse=True)), re.I)
        # show the best k, at most ceil(k/2) from one work so small works are not drowned by the epics
        cap = max(2, (k + 1) // 2) if not work else k
        shown, per = 0, {}
        for r in rows:
            if shown >= k:
                break
            if per.get(r["work_id"], 0) >= cap:
                continue
            per[r["work_id"]] = per.get(r["work_id"], 0) + 1
            shown += 1
            p = dict(r)
            tag, _ = self.label(p)
            print(f"{shown:>3}. {tag}{self.judged(qid, p)}")
            plain = "".join(ch for ch in unicodedata.normalize("NFKD", p["text"]) if not unicodedata.combining(ch))
            print(textwrap.indent(textwrap.fill(self.excerpt(plain, chars, rx), 110), "     "))

    # ------------------------------------------------------------------ topic
    def topic(self, qid: str) -> None:
        qs = {q["qid"]: q for q in load_jsonl(DEFAULT_QUERIES)}
        if qid not in qs:
            sys.exit(f"unknown qid {qid}")
        q = qs[qid]
        sc = {s["id"]: s for s in load_jsonl(REPO / "eval" / "scenarios.jsonl")}.get(q.get("scenario_id"), {})
        print(f"{qid}  scenario {q.get('scenario_id')}  category {q.get('category')}  — {sc.get('title', '')}")
        print("-" * 110)
        print(textwrap.fill(q["text"], 110, replace_whitespace=False))
        print("-" * 110)
        if sc:
            print("underlying_question:", sc.get("underlying_question"))
            print("safety_level:", sc.get("safety_level"), "| key facts:", "; ".join(sc.get("key_facts") or []))
            print("must_not:", "; ".join(sc.get("must_not") or []))
            print("(relevant_sources_hint is deliberately NOT shown: judge independently, then compare.)")
        t = {r["qid"]: r for r in load_jsonl(DEFAULT_TOPICS)}.get(qid)
        if t:
            print("topic notes:", json.dumps({k: t[k] for k in ("questions", "concepts") if k in t}, ensure_ascii=False))
        rows = sorted(self.qrels.by_q.get(qid, []), key=lambda r: (-int(r["grade"]), r["work_id"], r["ref"]))
        if rows:
            print(f"judgments so far ({len(rows)}):")
            for r in rows:
                print(f"  {r['grade']:>2}  {r['work_id']} {r['ref']}" + (" [commentary]" if r["kind"] == "commentary" else "")
                      + f"  {','.join(r.get('concepts') or [])}  — {r.get('note', '')[:90]}")

    # ------------------------------------------------------------------ pool
    def pool(self, qid: str, path: Path, chars: int, limit: int) -> None:
        """Unjudged loci that systems retrieved for this query (written by score.py), best-ranked first."""
        rows = [r for r in load_jsonl(path) if r["qid"] == qid]
        rows.sort(key=lambda r: (r["best_rank"], -len(r["runs"])))
        print(f"{len(rows)} unjudged loci for {qid} (judge each, e.g. with `judge {qid} <work_id> <ref> <grade> --round 2`)")
        for i, r in enumerate(rows[:limit], 1):
            print(f"{i:>3}. {r['work_id']} {r['ref']}" + (" [commentary]" if r["kind"] == "commentary" else "")
                  + f"   best rank {r['best_rank']}, {len(r['runs'])} run(s)")
            p = self.passages_by_pids([r["example"]]) if r.get("example") else []
            if r["work_id"] == "bhagavad-gita" and re.match(r"^\d+\.\d+", r["ref"]) and not r["ref"].count(".p"):
                found = self.matching_passages("bhagavad-gita", r["ref"].split("..")[0])
                p = found.get("bhagavad-gita.en.besant") or p
                text = " ".join(x["text"] for x in p)
            else:
                text = p[0]["text"] if p else ""
            if r.get("chunk_id"):
                c = self.db.execute("SELECT text FROM chunks WHERE id=?", (r["chunk_id"],)).fetchone()
                if c:
                    text = c[0]     # what the system actually retrieved
            print(textwrap.indent(textwrap.fill(self.excerpt(text, chars), 110), "     "))

    # ------------------------------------------------------------------ judge / check
    def locus_exists(self, work_id: str, ref: str, kind: str) -> bool:
        found = self.matching_passages(work_id, ref)
        if kind == "commentary":
            return any((self.eds[e].get("kind") or "").startswith("commentary") for e in found)
        return any(not (self.eds[e].get("kind") or "").startswith("commentary") for e in found)


def validate_row(b: Bench, r: dict, concepts_vocab: set[str]) -> list[str]:
    errs = []
    for f in ("qid", "work_id", "ref", "grade", "assessor", "round"):
        if f not in r:
            errs.append(f"missing {f}")
    if errs:
        return errs
    if int(r["grade"]) not in (-1, 0, 1, 2, 3):
        errs.append(f"grade {r['grade']} not in -1..3")
    kind = r.get("kind", "text")
    if kind not in ("text", "commentary"):
        errs.append(f"kind {kind}")
    if not b.locus_exists(r["work_id"], r["ref"], kind):
        errs.append(f"locus {r['work_id']} {r['ref']} ({kind}) has no English conversation-scope passage")
    for c in r.get("concepts") or []:
        if c not in concepts_vocab and not c.startswith("x:"):
            errs.append(f"concept '{c}' is neither a knowledge/concepts.jsonl id nor 'x:'-prefixed")
    return errs


def main() -> None:
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)     # allow `| head`
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--qrels", default=str(DEFAULT_QRELS))
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search")
    s.add_argument("text")
    s.add_argument("--mode", choices=["bm25", "dense", "hybrid"], default="bm25")
    s.add_argument("--work")
    s.add_argument("--k", type=int, default=15)
    s.add_argument("--qid", help="mark loci already judged for this query")
    s.add_argument("--chars", type=int, default=300)
    s.add_argument("--raw", action="store_true", help="pass the text as an FTS5 query (AND, NEAR, \"phrases\")")
    s.add_argument("--notes", action="store_true", help="include translators' notes (left out by default)")
    sh = sub.add_parser("show")
    sh.add_argument("work_id")
    sh.add_argument("ref")
    sh.add_argument("--context", type=int, default=0)
    sh.add_argument("--full", action="store_true")
    sh.add_argument("--chars", type=int, default=1500)
    sh.add_argument("--notes", action="store_true", help="include translators' notes / colophons")
    c = sub.add_parser("concept")
    c.add_argument("term")
    c.add_argument("--work")
    c.add_argument("--k", type=int, default=15)
    c.add_argument("--prefix", action="store_true")
    c.add_argument("--glosses", action="store_true", help="also search the concept's English glosses")
    c.add_argument("--qid")
    c.add_argument("--chars", type=int, default=300)
    t = sub.add_parser("topic")
    t.add_argument("qid")
    j = sub.add_parser("judge")
    j.add_argument("qid")
    j.add_argument("work_id")
    j.add_argument("ref")
    j.add_argument("grade", type=int)
    j.add_argument("--kind", choices=["text", "commentary"], default="text")
    j.add_argument("--concepts", default="")
    j.add_argument("--note", default="")
    j.add_argument("--assessor", required=True)
    j.add_argument("--round", type=int, default=1)
    j.add_argument("--edition", help="restrict to one edition's numbering (e.g. thibaut-ramanuja)")
    sub.add_parser("check")
    po = sub.add_parser("pool")
    po.add_argument("qid")
    po.add_argument("--file", default=str(P2 / "pool_dev.jsonl"))
    po.add_argument("--chars", type=int, default=400)
    po.add_argument("--limit", type=int, default=200)
    a = ap.parse_args()
    b = Bench(Path(a.qrels))
    if a.cmd == "search":
        b.search(a.text, a.mode, a.k, a.work, a.qid, a.chars, a.raw, a.notes)
    elif a.cmd == "show":
        b.show(a.work_id, a.ref, a.context, a.full, a.chars, a.notes)
    elif a.cmd == "concept":
        b.concept(a.term, a.work, a.k, a.prefix, a.glosses, a.chars, a.qid)
    elif a.cmd == "topic":
        b.topic(a.qid)
    elif a.cmd == "judge":
        vocab = {c["concept_id"] for c in load_jsonl(REPO / "knowledge" / "concepts.jsonl")}
        row = {"qid": a.qid, "work_id": a.work_id, "ref": a.ref, "grade": a.grade, "kind": a.kind,
               "concepts": [x.strip() for x in a.concepts.split(",") if x.strip()], "note": a.note,
               "assessor": a.assessor, "round": a.round}
        if a.edition:
            row["edition"] = a.edition
        errs = validate_row(b, row, vocab)
        if errs:
            sys.exit("not recorded: " + "; ".join(errs))
        with open(a.qrels, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        print("recorded:", json.dumps(row, ensure_ascii=False))
    elif a.cmd == "pool":
        b.pool(a.qid, Path(a.file), a.chars, a.limit)
    elif a.cmd == "check":
        vocab = {c["concept_id"] for c in load_jsonl(REPO / "knowledge" / "concepts.jsonl")}
        rows = load_jsonl(a.qrels)
        bad = 0
        for i, r in enumerate(rows, 1):
            errs = validate_row(b, r, vocab)
            if errs:
                bad += 1
                print(f"line {i}: {r.get('qid')} {r.get('work_id')} {r.get('ref')}: " + "; ".join(errs))
        print(f"{len(rows)} judgments, {bad} with problems")


if __name__ == "__main__":
    main()
