"""Deterministic citation verification and repair.

Runs on every generated reply before it is shown as final:
  1. Citation markers [n] / [Nn] / [Cn] must refer to a provided source; unknown markers are removed.
  2. Every quotation ("…" or “…”) of four or more words must appear verbatim (modulo punctuation/case/whitespace,
     ellipses allowed) in a provided source — preferably the one it cites. Otherwise the quotation marks are
     removed and the span is marked as a paraphrase, so a generated sentence is never presented as scripture.
  3. Speaker attributions ("Krishna says …", "Arjuna's words …") are checked against the speaker data of the
     cited passage (knowledge/speakers.json): words spoken by Arjuna are never left presented as Kṛṣṇa's.
     A single-speaker passage gets the name corrected; otherwise a short clarification is added.
  4. Scripture references written in prose ("Gita 2.47", "Katha Upanishad 1.2.20") are resolved against the
     corpus. Non-existent references are flagged in the text; existing ones not among the sources are attached as
     extra source cards so the reader can check them.
The report is stored with the message, so failures are auditable.
"""
from __future__ import annotations

import re

from ..textutil import quote_key

_MARK = re.compile(r"\[(N|C|D)?(\d{1,2})\]")
_SPEECH = re.compile(r"\b(?:says|said|say|tells|told|teaches|taught|declares|declared|replies|replied|asks|asked|"
                     r"explains|explained|reminds|reminded|answers|answered|speaks|spoke|urges|urged|counsels|"
                     r"counsell?ed|assures|assured|promises|promised|warns|warned|instructs|instructed|advises|"
                     r"advised|cries|cried|confesses|confessed|pleads|pleaded|prays|prayed|admits|admitted|"
                     r"exclaims|exclaimed|insists|insisted|responds|responded|proclaims|proclaimed|states|stated)\b")
_POSS_NOUN = re.compile(r"^\s*(?:own\s+)?(?:words?|teachings?|reply|answer|counsel|response|question|plea|prayer|"
                        r"advice|instructions?|promise|confession|statement|declaration|assurance|lament|vow)\b",
                        re.I)
_TOKEN = re.compile(r"[^\W\d_]+(?:['’]s)?")
_QUOTE = re.compile(r"[\"“]([^\"“”]{3,600}?)[\"”]")


def _source_keys(src: dict) -> list[str]:
    keys = [quote_key(src.get("text", ""))]
    for k in ("translit", "original_text", "original_translit"):
        if src.get(k):
            keys.append(quote_key(src[k]))
    return keys


def _matches(quote: str, keys: list[str]) -> bool:
    frags = [quote_key(f) for f in re.split(r"\s*(?:\.\.\.|…)\s*", quote) if f.strip()]
    frags = [f for f in frags if len(f) >= 6]
    if not frags:
        return True
    return all(any(f in k for k in keys) for f in frags)


def verify(text: str, sources: list[dict], notes: dict[str, dict], lib=None) -> tuple[str, dict]:
    """sources: list in marker order ([1] = sources[0]); notes: {'N1': {...}, 'C1': {...}}."""
    report = {"markers_removed": [], "quotes_checked": 0, "quotes_unverified": [], "refs_checked": 0,
              "refs_not_found": [], "refs_attached": [], "attributions_checked": 0, "attributions_fixed": [],
              "used": []}
    n_src = len(sources)

    # 1. markers
    def fix_marker(m):
        prefix, num = m.group(1), int(m.group(2))
        tag = f"{prefix or ''}{num}"
        if prefix is None and 1 <= num <= n_src:
            report["used"].append(tag)
            return m.group(0)
        if prefix and tag in notes:
            report["used"].append(tag)
            return m.group(0)
        report["markers_removed"].append(tag)
        return ""
    text = _MARK.sub(fix_marker, text)

    # 2. quotations
    all_keys = [k for s in sources for k in _source_keys(s)]
    out, last = [], 0
    for m in _QUOTE.finditer(text):
        q = m.group(1)
        if len(re.findall(r"\w+", q)) < 4:
            continue
        report["quotes_checked"] += 1
        after = text[m.end():m.end() + 12]
        cited = _MARK.search(after)
        keys = all_keys
        if cited and cited.group(1) is None:
            idx = int(cited.group(2)) - 1
            if 0 <= idx < n_src:
                keys = _source_keys(sources[idx]) + all_keys
        if _matches(q, keys):
            continue
        report["quotes_unverified"].append(q)
        out.append(text[last:m.start()])
        out.append(q.strip() + " (paraphrase)")
        last = m.end()
    out.append(text[last:])
    text = "".join(out)

    # 3. speaker attributions
    if lib is not None and getattr(lib, "speakers", None) is not None and any(c.get("speakers") for c in sources):
        text = _check_attributions(text, sources, lib.speakers, report)

    # 4. prose references
    if lib is not None:
        cited_refs = {(s.get("work_id"), s.get("ref")) for s in sources}
        shift = 0
        for r in lib.find_references(text):
            report["refs_checked"] += 1
            if not r["in_corpus"]:
                continue  # a work we do not hold: cannot verify either way; left as is
            if not r["exists"]:
                report["refs_not_found"].append(r["text"])
                a, b = r["span"]
                insert = " (this reference could not be verified in the library)"
                text = text[:b + shift] + insert + text[b + shift:]
                shift += len(insert)
            elif (r["work_id"], r["ref"]) not in cited_refs and r["passages"]:
                report["refs_attached"].append({"text": r["text"], "pid": r["passages"][0]["pid"]})
    text = re.sub(r"[ \t]+([.,;:])", r"\1", text)
    text = re.sub(r"  +", " ", text)
    return text.strip(), report


# ---------------------------------------------------------------------------------------------- attributions

def _sentences(text: str) -> list[tuple[int, int]]:
    """Sentence spans that never split inside a quotation; a trailing citation marker stays with its sentence."""
    spans, start, inq, i, n = [], 0, False, 0, len(text)
    while i < n:
        ch = text[i]
        end = None
        if ch == "“":
            inq = True
        elif ch == "”":
            inq = False
            if i > 0 and text[i - 1] in ".!?":
                end = i + 1
        elif ch == '"':
            inq = not inq
            if not inq and i > 0 and text[i - 1] in ".!?":
                end = i + 1
        elif ch == "\n":
            end, inq = i, False
        elif ch in ".!?" and not inq:
            end = i + 1
        if end is not None:
            m = re.match(r"(?:\s*\[(?:N|C|D)?\d{1,2}\])+", text[end:])
            if m:
                end += m.end()
            spans.append((start, end))
            start = end
            i = max(end, i + 1)
            continue
        i += 1
    if start < n:
        spans.append((start, n))
    return [(a, b) for a, b in spans if text[a:b].strip()]


def _name_before(seg: str, speakers, wid: str):
    """Closest speaker name in the few words before a speech verb → (start, end, surface, speaker_id)."""
    toks = list(_TOKEN.finditer(seg))[-6:]
    for i in range(len(toks) - 1, -1, -1):
        for j in (i - 1, i):          # two-word names first ("the Lord", "Śrī Kṛṣṇa"), then one word
            if j < 0:
                continue
            a, b = toks[j].start(), toks[i].end()
            surface = re.sub(r"['’]s$", "", seg[a:b])
            if j == i and not surface[:1].isupper():
                continue
            sid = speakers.resolve_alias(surface, wid)
            if sid:
                return a, a + len(surface), surface, sid
    return None


def _check_attributions(text: str, sources: list[dict], speakers, report: dict) -> str:
    edits: list[tuple[int, int, str]] = []        # (start, end, replacement) on `text`
    appends: list[tuple[int, str]] = []           # (position, note)
    for sa, sb in _sentences(text):
        sent = text[sa:sb]
        found = []
        for vm in _SPEECH.finditer(sent):
            found.append((vm.start(), vm.end(), "verb"))
        for tm in _TOKEN.finditer(sent):
            if re.search(r"['’]s$", tm.group(0)) and _POSS_NOUN.match(sent[tm.end():]):
                found.append((tm.end(), tm.end(), "poss"))
        for vstart, vend, how in found:
            # which passages does this attribution point at? a quote right after the verb, else the sentence's markers
            targets = []
            qm = _QUOTE.search(sent, vend)
            if qm and qm.start() - vend <= 60:
                targets = [c for c in sources if c.get("speakers") and _matches(qm.group(1), _source_keys(c))]
            if not targets:
                for mm in _MARK.finditer(sent):
                    if mm.group(1) is None and 1 <= int(mm.group(2)) <= len(sources):
                        c = sources[int(mm.group(2)) - 1]
                        if c.get("speakers"):
                            targets.append(c)
            for c in targets:
                wid = c.get("work_id")
                hit = _name_before(sent[:vstart], speakers, wid)
                if not hit:
                    m2 = re.match(r"\s+((?:the Lord)|[^\W\d_]+)", sent[vend:])   # "says Kṛṣṇa"
                    if how == "verb" and m2:
                        sid = speakers.resolve_alias(m2.group(1), wid)
                        if sid:
                            hit = (vend + m2.start(1), vend + m2.end(1), m2.group(1), sid)
                if not hit:
                    continue
                a, b, surface, sid = hit
                report["attributions_checked"] += 1
                valid = {sp["id"] for sp in c["speakers"]} | {x for sp in c["speakers"] for x in sp.get("also", [])}
                if sid in valid:
                    continue
                true_names = [sp["name"] for sp in c["speakers"]]
                fix = {"said": surface, "speaker": " / ".join(true_names), "source": c.get("label")}
                object_zone = sent[vend:vend + 25]
                true_in_object = any(speakers.resolve_alias(t.group(0), wid) in valid
                                     for t in _TOKEN.finditer(object_zone))
                if len(c["speakers"]) == 1 and not c["speakers"][0].get("also") and not true_in_object:
                    edits.append((sa + a, sa + b, c["speakers"][0]["name"]))
                    fix["action"] = "name corrected"
                else:
                    appends.append((sb, f" (In {c.get('label')}, these words are spoken by "
                                        f"{' and '.join(true_names)}.)"))
                    fix["action"] = "clarification added"
                report["attributions_fixed"].append(fix)
                break
    # apply from the end so offsets stay valid; drop overlapping edits
    ops = sorted([(a, b, r) for a, b, r in edits] + [(p, p, note) for p, note in appends], key=lambda x: -x[0])
    last_start = len(text) + 1
    for a, b, r in ops:
        if b > last_start:
            continue
        text = text[:a] + r + text[b:]
        last_start = a
    return text
