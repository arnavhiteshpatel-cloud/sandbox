"""Locus model for relevance judging (shared by tools/relevance/assess.py and eval/phase2/retrieval/score.py).

A *locus* is (work_id, ref) in the corpus's native numbering, independent of edition and chunking:
  bhagavad-gita 2.47            one verse (Besant, Śaṅkara/Mahadeva Sastri use verse refs)
  bhagavad-gita 2.47-50         a verse range (same as 2.47-2.50)
  mahabharata 12.110            a whole Ganguli section;  mahabharata 12.110.p3  one paragraph of it
  ramayana-valmiki 2.64         a canto/section (Griffith and Dutt share the vulgate numbering)
  brahma-sutra 2.1.14           a sūtra (+ `kind: commentary` for Śaṅkara's / Rāmānuja's bhāṣya on it)

Every retrievable passage is mapped to one or more *atoms* (work_id, ref, kind):
  * kind = "commentary" for commentary editions (Śaṅkara Gītā-bhāṣya, Thibaut's bhāṣyas, Johnston's and
    Paramananda's comments), "text" otherwise; commentary paragraph refs lose their ".pN" (1.1.1.p7 -> 1.1.1).
  * the paragraph-numbered Gītā editions (Arnold, Telang, Judge: "2.p5") and Ganguli's Gītā inside the
    Bhīṣmaparvan (mahabharata 6.25-6.42) are aligned to verse refs (Besant numbering) by a monotone lexical
    alignment (see `gita_alignment`); their passages yield the aligned verse atoms as well.
  * apparatus (translator's notes ".nN", colophons, ".cN"/".eN"/".hN") keep their own ref; hierarchical
    matching places them under their section/verse.

Matching (qrel ref Q vs atom ref A of the same work): A == Q, or A starts with Q + "." (Q is an ancestor:
section/chapter), or A falls inside Q's range. The most specific matching qrel wins.
"""
from __future__ import annotations

import json
import math
import re
import sqlite3
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CACHE_DIR = REPO / "eval" / "phase2" / "retrieval" / "cache"

PARA_GITA = ("bhagavad-gita.en.arnold", "bhagavad-gita.en.telang", "bhagavad-gita.en.judge")
GANGULI = "mahabharata.en.ganguli"
GANGULI_GITA_SECTIONS = range(25, 43)          # Bhīṣmaparvan sections 25..42 = Gītā chapters 1..18
GITA_VERSE_EDITION = "bhagavad-gita.en.besant"
# works whose natural judging unit is a prose section (pool entries are made at section level)
SECTION_WORKS = {"mahabharata", "ramayana-valmiki", "harivamsha", "vishnu-purana", "markandeya-purana"}
_APPARATUS = re.compile(r"^(?:n\d+|colophon|c\d+|e\d+|h\d+)$")


def db_path() -> Path:
    from ananta.paths import library_db_path
    return library_db_path()


def connect() -> sqlite3.Connection:
    db = sqlite3.connect(f"file:{db_path()}?mode=ro", uri=True, check_same_thread=False)
    db.row_factory = sqlite3.Row
    return db


def build_id(db) -> str:
    r = db.execute("SELECT value FROM meta WHERE key='build_id'").fetchone()
    return r[0] if r else "unknown"


def conv_en_editions(db) -> dict[str, dict]:
    return {r["edition_id"]: dict(r) for r in db.execute(
        "SELECT edition_id, work_id, title, kind, lang, author FROM editions "
        "WHERE retrieval='conversation' AND lang='en' ORDER BY edition_id")}


def is_commentary_edition(ed: dict) -> bool:
    return (ed.get("kind") or "").startswith("commentary")


def short_edition(eid: str) -> str:
    """bhagavad-gita.cm.en.shankara-mahadeva-sastri -> cm.shankara-mahadeva-sastri; ...en.besant -> besant"""
    parts = eid.split(".")
    if ".cm." in eid:
        return "cm." + parts[-1]
    return parts[-1]


def is_apparatus(ref: str) -> bool:
    return any(_APPARATUS.match(seg) for seg in ref.split("."))


# ------------------------------------------------------------------ ref parsing / matching
def _numkey(seg: str):
    return (0, int(seg), "") if seg.isdigit() else (1, 0, seg)


def expand_ref(ref: str) -> tuple[str, ...]:
    """'2.47-50' / '2.47-2.50' -> ('2.47','2.48','2.49','2.50'); '12.110-112' -> sections; else (ref,)."""
    ref = ref.strip().replace("–", "-").replace(":", ".")
    m = re.match(r"^(.*?)(\d+)\s*-\s*(?:(.*)\.)?(\d+)$", ref)
    if not m or "-" not in ref:
        return (ref,)
    head, a, head2, b = m.group(1), int(m.group(2)), m.group(3), int(m.group(4))
    if head2 is not None and head2 + "." != head:
        # a cross-chapter range like 2.70-3.2 is not supported: keep both ends literally
        return (ref,)
    if b < a or b - a > 400:
        return (ref,)
    return tuple(f"{head}{v}" for v in range(a, b + 1))


def ref_covers(q: str, atom: str) -> bool:
    """True if qrel ref q (one expanded element) covers atom ref."""
    return atom == q or atom.startswith(q + ".")


def strip_para(ref: str) -> str:
    """Commentary paragraph refs: '1.1.1.p7' -> '1.1.1'; '1.30.p1' -> '1.30'; Īśā '1.p1' -> '1'."""
    m = re.match(r"^(\d+(?:\.\d+)*)\.p\d+(?:~\d+)?$", ref)
    return m.group(1) if m else ref


def section_of(ref: str) -> str:
    """'12.110.p3' -> '12.110'; '12.110.n4' -> '12.110'; other refs unchanged."""
    m = re.match(r"^(.*?)\.(?:p\d+(?:~\d+)?|n\d+|c\d+|e\d+|h\d+)(?:\.n\d+)?$", ref)
    return m.group(1) if m else ref


# ------------------------------------------------------------------ Gītā paragraph alignment
_STOP = set("""a an and are as at be but by for from has have he her his i if in into is it its me my of on or our
she so that the their them they this to was we were what when where which who why will with you your thou thee thy
thine ye o not no all who whom which unto upon these those there then than also even shall should would may might
him himself itself one being doth hath art said says say like such""".split())


def _toks(text: str) -> set[str]:
    out = set()
    for w in re.findall(r"[a-z]+", text.lower()):
        if len(w) < 3 or w in _STOP:
            continue
        for suf in ("eth", "est", "ing", "ed", "es", "s"):
            if len(w) > len(suf) + 3 and w.endswith(suf):
                w = w[: -len(suf)]
                break
        out.add(w)
    return out


def _tf(text: str) -> Counter:
    c = Counter()
    for w in re.findall(r"[a-z]+", text.lower()):
        if len(w) < 3 or w in _STOP:
            continue
        for suf in ("eth", "est", "ing", "ed", "es", "s"):
            if len(w) > len(suf) + 3 and w.endswith(suf):
                w = w[: -len(suf)]
                break
        c[w] += 1
    return c


def _align_chapter(verses: list[tuple[str, str]], paras: list[tuple[str, str]]) -> dict[str, list[str]]:
    """Split the chapter's verses into len(paras) consecutive, non-empty segments maximising the summed TF-IDF
    cosine between each paragraph and the concatenation of its segment's verses (segment DP; cosine penalises
    both missing and surplus text, so long paragraphs do not swallow their neighbours' verses)."""
    n, m = len(verses), len(paras)
    if not n or not m:
        return {}
    if m > n:
        return {pid: [v for v, _ in verses] for pid, _ in paras}   # cannot align: chapter-wide
    vtf = [_tf(t) for _, t in verses]
    ptf = [_tf(t) for _, t in paras]
    docs = vtf + ptf
    df = Counter(w for d in docs for w in d)
    N = len(docs)
    idf = {w: math.log(1 + N / c) for w, c in df.items()}
    pvec = [{w: c * idf[w] for w, c in d.items()} for d in ptf]
    pnorm = [math.sqrt(sum(x * x for x in v.values())) or 1.0 for v in pvec]
    # cos[i][a][b]: paragraph i vs verses a..b
    cos = [[[0.0] * n for _ in range(n)] for _ in range(m)]
    for a in range(n):
        seg: dict[str, float] = defaultdict(float)
        sq = 0.0
        for b in range(a, n):
            for w, c in vtf[b].items():
                old = seg[w]
                seg[w] = old + c * idf[w]
                sq += seg[w] ** 2 - old ** 2
            sn = math.sqrt(sq) or 1.0
            for i in range(m):
                pv = pvec[i]
                dot = sum(x * pv[w] for w, x in seg.items() if w in pv) if len(seg) < len(pv) else \
                    sum(x * seg[w] for w, x in pv.items() if w in seg)
                cos[i][a][b] = dot / (sn * pnorm[i])
    NEG = -1e18
    dp = [[NEG] * n for _ in range(m)]       # dp[i][b]: paragraphs 0..i cover verses 0..b
    bk = [[0] * n for _ in range(m)]
    for b in range(n):
        dp[0][b] = cos[0][0][b]
    for i in range(1, m):
        for b in range(i, n):
            best, arg = NEG, i
            for a in range(i, b + 1):
                v = dp[i - 1][a - 1] + cos[i][a][b]
                if v > best:
                    best, arg = v, a
            dp[i][b], bk[i][b] = best, arg
    out: dict[str, list[str]] = {}
    b = n - 1
    for i in range(m - 1, -1, -1):
        a = bk[i][b] if i > 0 else 0
        out[paras[i][0]] = [verses[j][0] for j in range(a, b + 1)]
        b = a - 1
    return out


def gita_alignment(db) -> dict[str, list[str]]:
    """{pid of an Arnold/Telang/Judge/Ganguli-Gītā paragraph: [Gītā verse refs]}; cached per library build."""
    bid = build_id(db)
    cp = CACHE_DIR / f"gita_alignment.{bid}.json"
    if cp.exists():
        return json.loads(cp.read_text())
    verses_by_ch: dict[int, list[tuple[str, str]]] = defaultdict(list)
    for r in db.execute("SELECT ref, text FROM passages WHERE edition_id=? ORDER BY seq", (GITA_VERSE_EDITION,)):
        if re.match(r"^\d+\.\d+$", r["ref"]):
            verses_by_ch[int(r["ref"].split(".")[0])].append((r["ref"], r["text"]))
    out: dict[str, list[str]] = {}
    for eid in PARA_GITA:
        paras: dict[int, list[tuple[str, str]]] = defaultdict(list)
        for r in db.execute("SELECT pid, ref, text FROM passages WHERE edition_id=? ORDER BY seq", (eid,)):
            m = re.match(r"^(\d+)\.p\d+$", r["ref"])
            if m:
                paras[int(m.group(1))].append((r["pid"], r["text"]))
        for ch, ps in paras.items():
            out.update(_align_chapter(verses_by_ch.get(ch, []), ps))
    for sec in GANGULI_GITA_SECTIONS:
        ch = sec - 24
        ps = [(r["pid"], r["text"]) for r in db.execute(
            "SELECT pid, ref, text FROM passages WHERE edition_id=? AND ref LIKE ? ORDER BY seq",
            (GANGULI, f"6.{sec}.p%")) if re.match(r"^6\.\d+\.p\d+$", r["ref"])]
        out.update(_align_chapter(verses_by_ch.get(ch, []), ps))
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cp.write_text(json.dumps(out, indent=0, sort_keys=True))
    return out


def chunk_alignment(db) -> dict[str, dict[str, list[str]]]:
    """Long aligned paragraphs (Telang 2.p5 = 2.11-55) are cut into several retrieval chunks; each chunk carries
    only the verses at its position: the chunk's character span within the paragraph is mapped proportionally
    onto the aligned verses (weighted by the length of each verse in Besant). {chunk_id: {pid: [verse refs]}},
    cached per library build. (Lexical matching between different translators proved too weak for this.)"""
    bid = build_id(db)
    cp = CACHE_DIR / f"gita_chunk_alignment.{bid}.json"
    if cp.exists():
        return json.loads(cp.read_text())
    al = gita_alignment(db)
    vlen = {r["ref"]: max(20, len(r["text"])) for r in db.execute(
        "SELECT ref, text FROM passages WHERE edition_id=?", (GITA_VERSE_EDITION,))}
    ptext: dict[str, str] = {}
    out: dict[str, dict[str, list[str]]] = {}
    eds = list(PARA_GITA) + [GANGULI]
    for r in db.execute(f"SELECT id, pids, text FROM chunks WHERE edition_id IN ({','.join('?' * len(eds))})", eds):
        for pid in json.loads(r["pids"]):
            vs = al.get(pid)
            if not vs or len(vs) < 2:
                continue
            if pid not in ptext:
                ptext[pid] = db.execute("SELECT text FROM passages WHERE pid=?", (pid,)).fetchone()[0]
            pt, ct = ptext[pid], r["text"]
            if len(pt) <= len(ct) * 1.15:
                continue                       # the chunk holds the whole paragraph
            a = pt.find(ct[:80])
            if a < 0:
                a = pt.find(" ".join(ct.split()[:8]))
            if a < 0:
                continue
            s0, s1 = a / len(pt), min(1.0, (a + len(ct)) / len(pt))
            tot = sum(vlen.get(v, 100) for v in vs)
            sel, c = [], 0.0
            for v in vs:
                lo, hi = c / tot, (c + vlen.get(v, 100)) / tot
                c += vlen.get(v, 100)
                ov = min(hi, s1) - max(lo, s0)
                if ov > 0.25 * (hi - lo):
                    sel.append(v)
            if not sel:
                mid = (s0 + s1) / 2
                c = 0.0
                for v in vs:
                    c += vlen.get(v, 100)
                    if c / tot >= mid:
                        sel = [v]
                        break
            out.setdefault(str(r["id"]), {})[pid] = sel
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cp.write_text(json.dumps(out, indent=0, sort_keys=True))
    return out


def verse_span(verses: list[str]) -> str:
    """['2.11','2.12',...,'2.38'] -> '2.11-38'"""
    if not verses:
        return ""
    if len(verses) == 1:
        return verses[0]
    ch = verses[0].split(".")[0]
    return f"{verses[0]}-{verses[-1].split('.')[-1]}" if all(v.startswith(ch + ".") for v in verses) else \
        f"{verses[0]}..{verses[-1]}"


# ------------------------------------------------------------------ passage -> atoms
class LocusMapper:
    def __init__(self, db=None):
        self.db = db or connect()
        self.editions = conv_en_editions(self.db)
        self.align = gita_alignment(self.db)
        self._chunk_align = None

    def passage(self, pid: str) -> dict | None:
        r = self.db.execute("SELECT pid, edition_id, work_id, ref, seq, text FROM passages WHERE pid=?",
                            (pid,)).fetchone()
        return dict(r) if r else None

    def atoms_of(self, pid: str, work_id: str | None = None, ref: str | None = None,
                 edition_id: str | None = None) -> list[tuple[str, str, str]]:
        """Atoms (work_id, ref, kind) of one passage."""
        if pid and (work_id is None or ref is None or edition_id is None):
            edition_id, _, ref = pid.partition(":")
            ed = self.editions.get(edition_id)
            work_id = ed["work_id"] if ed else (self.passage(pid) or {}).get("work_id")
        ed = self.editions.get(edition_id or "", {})
        kind = "commentary" if is_commentary_edition(ed) else "text"
        r = strip_para(ref) if kind == "commentary" else ref
        out = [(work_id, r, kind)]
        if pid in self.align:
            out += [("bhagavad-gita", v, "text") for v in self.align[pid]]
        return out

    def atoms_of_pids(self, pids: list[str]) -> list[tuple[str, str, str]]:
        main = [p for p in pids if not is_apparatus(p.partition(":")[2])]
        use = main or pids
        seen, out = set(), []
        for p in use:
            for a in self.atoms_of(p):
                if a not in seen:
                    seen.add(a)
                    out.append(a)
        return out

    def atoms_of_chunk(self, chunk_id: int, pids: list[str] | None = None) -> list[tuple[str, str, str]]:
        """Atoms of a retrieval chunk: those of its passages, with long aligned Gītā paragraphs narrowed to the
        verses this chunk actually contains."""
        if self._chunk_align is None:
            self._chunk_align = chunk_alignment(self.db)
        pids = pids if pids is not None else self.chunk_pids(chunk_id)
        narrow = self._chunk_align.get(str(chunk_id), {})
        main = [p for p in pids if not is_apparatus(p.partition(":")[2])] or pids
        seen, out = set(), []
        for p in main:
            atoms = self.atoms_of(p)
            if p in narrow:
                atoms = [atoms[0]] + [("bhagavad-gita", v, "text") for v in narrow[p]]
            for a in atoms:
                if a not in seen:
                    seen.add(a)
                    out.append(a)
        return out

    def chunk_pids(self, chunk_id: int) -> list[str]:
        r = self.db.execute("SELECT pids FROM chunks WHERE id=?", (chunk_id,)).fetchone()
        return json.loads(r[0]) if r else []

    @staticmethod
    def pool_ref(work_id: str, ref: str, kind: str) -> str:
        """Granularity at which an unjudged atom is offered to assessors."""
        if work_id in SECTION_WORKS:
            return section_of(ref)
        if is_apparatus(ref):
            return section_of(ref)
        return ref


# ------------------------------------------------------------------ qrels
def load_jsonl(path) -> list[dict]:
    p = Path(path)
    if not p.exists():
        return []
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("//")]


class Qrels:
    """Judgments for one query set. Latest round wins for a duplicate (qid, work_id, ref, kind)."""

    def __init__(self, rows: list[dict]):
        best: dict[tuple, dict] = {}
        for r in rows:
            key = (r["qid"], r["work_id"], r["ref"].replace("–", "-"), r.get("kind", "text"))
            if key not in best or int(r.get("round", 1)) >= int(best[key].get("round", 1)):
                best[key] = r
        self.by_q: dict[str, list[dict]] = defaultdict(list)
        for (qid, wid, ref, kind), r in best.items():
            rr = dict(r, ref=ref, kind=kind, _members=expand_ref(ref))
            self.by_q[qid].append(rr)

    def qids(self):
        return sorted(self.by_q)

    def match(self, qid: str, atom: tuple[str, str, str], edition_id: str | None = None,
              commentary_policy: str = "inherit") -> dict | None:
        """Most specific qrel covering the atom. Commentary atoms match commentary qrels first and, under the
        'inherit' policy, fall back to the text qrel of the same locus."""
        wid, ref, kind = atom
        best, best_spec = None, -1
        for want in ([kind] if kind == "text" or commentary_policy == "strict" else ["commentary", "text"]):
            for q in self.by_q.get(qid, []):
                if q["work_id"] != wid or q["kind"] != want:
                    continue
                if q.get("edition") and edition_id and q["edition"] not in edition_id:
                    continue
                for mref in q["_members"]:
                    if ref_covers(mref, ref):
                        spec = mref.count(".") * 10 - (len(q["_members"]) > 1)
                        if spec > best_spec:
                            best, best_spec = q, spec
            if best is not None:
                return best
        return None
