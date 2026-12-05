"""Paraphrase faithfulness: does a sentence that says what a cited source says CONTRADICT that source?

Used by guide/verify.py on sentences that carry a source marker [n] and report what the source says ("Krishna tells
Arjuna that …", "the Gītā teaches …"). The verifier never deletes or blocks on this: a contradiction gets a short
label in the text, everything else is only counted in the verification report.

Two checkers with the same interface (`judge(premise, hypothesis) -> Verdict`):

  NLIChecker      a natural-language-inference cross-encoder run locally with onnxruntime (no PyTorch, no network
                  at run time). Model: MoritzLaurer/DeBERTa-v3-base-mnli-fever-anli (MIT), int8 ONNX, 244 MB,
                  stored under <ANANTA_HOME>/models/nli/. See MODEL below and docs/phase2/changes/citations.md for
                  how it was chosen and measured.
  LexicalChecker  the fallback when the model is not installed: a word-overlap + negation-polarity heuristic. It
                  only ever reports a contradiction when the sentence and one source sentence share most of their
                  content words and exactly one of them is negated (or uses a listed antonym). Low recall, by
                  design: a false alarm on a faithful sentence would teach the reader to ignore the label.

Choose with ANANTA_PARAPHRASE_CHECK = auto (default: NLI if installed, else lexical) | nli | lexical | off.
`python -m ananta.guide.faithfulness download` fetches the pinned model and checks its SHA-256.
"""
from __future__ import annotations

import hashlib
import os
import re
import threading
from dataclasses import dataclass, field
from pathlib import Path

from ..paths import ananta_home

# pinned model: repository, revision, files with SHA-256 (verified on download). MoritzLaurer's DeBERTa-v3-base
# fine-tuned on MNLI, FEVER-NLI and ANLI (MIT licence), in the int8 ONNX export published by Xenova (transformers.js).
# Chosen over cross-encoder/nli-deberta-v3-{xsmall,small,base} (Apache-2.0) because it was the only one with no flag
# on the stored benchmark replies; see docs/phase2/changes/citations.md for the comparison.
MODEL = {
    "name": "MoritzLaurer/DeBERTa-v3-base-mnli-fever-anli",
    "repo": "Xenova/DeBERTa-v3-base-mnli-fever-anli",
    "revision": "72a1ce83a0144efaf828b3c3844320a61197a53d",
    "license": "MIT",
    "dir": "deberta-v3-base-mnli-fever-anli",
    "onnx": "onnx/model_quantized.onnx",
}
MODEL_SHA256 = {
    "config.json": "4a5f8b1df58dba69e3588255c297e6ad1a70dc8b6312990959f3a3032c892738",
    "tokenizer.json": "a86f883318afa11c8c10466f1bf4efaeb6ded28a52cbe57217a8fa0d0a2a87df",
    "onnx/model_quantized.onnx": "ab9da76bb06054ea6b921560c1ecf5683a9e4d96f0ea73d78d3b4a8990aea882",
}

# decision thresholds (probabilities from the model's softmax); the sweep over the probe set and the stored benchmark
# replies is in docs/phase2/changes/citations.md
CONTRADICT_MIN = 0.90       # some window of the source contradicts the sentence this strongly …
ENTAIL_MAX = 0.50           # … and no window supports it
MAX_WINDOWS = 8             # source windows scored per sentence (ranked by word overlap)
TOP_CONTRADICT = 2          # a contradiction must come from one of the 2 windows sharing most words with the sentence
MAX_TOKENS = 256


@dataclass
class Verdict:
    label: str                      # "contradicts" | "entails" | "neutral"
    contradiction: float = 0.0
    entailment: float = 0.0
    evidence: str = ""              # the source window that decided it
    checker: str = ""
    extra: dict = field(default_factory=dict)


# ------------------------------------------------------------------------------------------- text helpers
_ARCHAIC = {"thy": "your", "thine": "your", "thou": "you", "thee": "you", "ye": "you", "hath": "has",
            "doth": "does", "dost": "do", "hast": "have", "shalt": "shall", "wilt": "will", "canst": "can",
            "art": "are", "wast": "were", "unto": "to", "verily": "truly", "whoso": "whoever"}
_ETH = re.compile(r"\b([A-Za-z]{2,}?)(eth|est)\b")


def modernize(s: str) -> str:
    """Translation English ("thou art", "taketh") to plain English, so a model trained on modern text reads it.
    Only for the model's input: never shown."""
    def eth(m):
        stem, suf = m.group(1), m.group(2)
        word = m.group(0)
        if word.lower() in ("beth", "seth", "teeth", "best", "rest", "test", "west", "nest", "lest", "chest",
                            "forest", "honest", "interest", "harvest", "guest", "quest", "earnest", "modest",
                            "highest", "greatest", "eldest", "manifest", "protest", "request", "contest", "invest",
                            "suggest", "arrest", "breast", "priest", "feast", "least", "east", "beast", "midst",
                            "behest", "conquest", "dearest", "tempest", "unrest", "ancest", "dost", "hast",
                            "wast", "canst", "inmost", "utmost", "foremost", "almost", "against", "amidst",
                            "whilst", "amongst", "fairest", "purest", "truest", "deepest", "supremest", "noblest",
                            "lowest", "wisest", "holiest", "mightiest", "fullest", "firmest", "surest", "nearest",
                            "strongest", "longest", "finest", "latest", "largest", "smallest", "oldest", "kindest",
                            "safest", "sweetest", "worst", "unholiest", "lest"):
            return word
        if suf == "est" and not re.search(r"(?i)\b(?:thou)\b", s):
            return word
        if re.search(r"(?:s|sh|ch|x|z|o)$", stem):
            return stem + "es"
        if re.search(r"[aeiou][kmsvzcgt]$", stem) or stem.endswith(("dg", "rs", "ns")):
            return stem + "es"
        return stem + "s"
    out = _ETH.sub(eth, s)

    def arch(m):
        w = m.group(0)
        r = _ARCHAIC.get(w.lower())
        if r is None:
            return w
        if w.lower() == "art" and not re.search(r"(?i)\bthou\s+$", out[max(0, m.start() - 6):m.start()]):
            return w
        return r.capitalize() if w[:1].isupper() else r
    out = re.sub(r"\b[A-Za-z]+\b", arch, out)
    return re.sub(r"\bO\s+(?=[A-Z])", "", out)               # vocatives: "O Arjuna," → "Arjuna,"


_SENT_SPLIT = re.compile(r"(?<=[.!?;:])\s+|\n+")
_STOP = set("""a an the and or but if of to in on at by for with from as is are was were be been being it its this that
these those he she they them his her their him you your yours we our us i me my mine who whom which what when where
why how so then than there here thus also very just only even all any each every some such into upon over under
about not no nor never do does did done has have had will would shall should can could may might must let one ones
said says say tells told teaches taught krishna kṛṣṇa arjuna gita gītā lord upanishad upaniṣad verse text""".split())
_WORD = re.compile(r"[^\W\d_]+(?:['’][a-z]+)?")


def content_words(s: str) -> set[str]:
    return {_stem(w.lower()) for w in _WORD.findall(s) if w.lower() not in _STOP and len(w) > 2}


def _stem(w: str) -> str:
    for suf in ("ings", "ing", "edly", "ed", "es", "s", "ly"):
        if w.endswith(suf) and len(w) - len(suf) >= 4:
            return w[: -len(suf)]
    return w


def windows(premise: str, hypothesis: str, k: int = MAX_WINDOWS) -> list[str]:
    """Source text cut into windows of one or two sentences (plus the whole when short), the k sharing most content
    words with the hypothesis first. A long passage is never fed whole: NLI models read sentence pairs."""
    text = modernize(re.sub(r"\s+", " ", premise or "").strip())
    sents = [s.strip() for s in _SENT_SPLIT.split(text) if len(s.split()) >= 4]       # not "Time:" alone
    cands = []
    for i, s in enumerate(sents):
        cands.append(s)
        if i + 1 < len(sents):
            cands.append(s + " " + sents[i + 1])
    if len(text.split()) <= 90:
        cands.append(text)
    seen, uniq = set(), []
    for c in cands:
        if c not in seen and len(c.split()) <= 160:
            seen.add(c)
            uniq.append(c)
    hw = content_words(hypothesis)
    uniq.sort(key=lambda c: (-len(hw & content_words(c)), len(c)))
    return uniq[:k]


# ------------------------------------------------------------------------------------------- checkers
class NLIChecker:
    """Cross-encoder NLI on onnxruntime. Thread-safe; loads on first use."""

    def __init__(self, model_dir: Path, onnx_file: str = MODEL["onnx"], name: str = MODEL["name"]):
        """model_dir holds config.json (id2label), tokenizer.json and the ONNX file."""
        self.model_dir = Path(model_dir)
        self.onnx_file = onnx_file
        self.name = f"nli:{name}"
        self._sess = None
        self._tok = None
        self._labels: dict[int, str] = {}
        self._lock = threading.Lock()

    def available(self) -> bool:
        return (self.model_dir / self.onnx_file).exists() and (self.model_dir / "tokenizer.json").exists()

    def _load(self):
        with self._lock:
            if self._sess is not None:
                return
            import json

            import onnxruntime as ort
            from tokenizers import Tokenizer
            cfg = json.loads((self.model_dir / "config.json").read_text())
            self._labels = {int(k): v.lower() for k, v in cfg["id2label"].items()}
            tok = Tokenizer.from_file(str(self.model_dir / "tokenizer.json"))
            tok.enable_truncation(max_length=MAX_TOKENS)
            tok.enable_padding()
            so = ort.SessionOptions()
            threads = os.environ.get("ANANTA_NLI_THREADS", "")
            so.intra_op_num_threads = int(threads) if threads.isdigit() and int(threads) > 0 else \
                max(1, min(4, (os.cpu_count() or 2) // 2))
            so.inter_op_num_threads = 1
            so.log_severity_level = 3
            self._sess = ort.InferenceSession(str(self.model_dir / self.onnx_file), so,
                                              providers=["CPUExecutionProvider"])
            self._tok = tok

    def probs(self, pairs: list[tuple[str, str]]) -> list[dict[str, float]]:
        if not pairs:
            return []
        self._load()
        import numpy as np
        out = []
        for i in range(0, len(pairs), 16):
            enc = self._tok.encode_batch(pairs[i:i + 16])
            ids = np.array([e.ids for e in enc], dtype=np.int64)
            mask = np.array([e.attention_mask for e in enc], dtype=np.int64)
            feeds = {"input_ids": ids, "attention_mask": mask}
            names = {x.name for x in self._sess.get_inputs()}
            if "token_type_ids" in names:
                feeds["token_type_ids"] = np.array([e.type_ids for e in enc], dtype=np.int64)
            logits = self._sess.run(None, feeds)[0]
            e = np.exp(logits - logits.max(axis=1, keepdims=True))
            p = e / e.sum(axis=1, keepdims=True)
            for row in p:
                out.append({self._labels[j]: float(row[j]) for j in range(len(row))})
        return out

    def judge(self, premise: str, hypothesis: str) -> Verdict:
        wins = windows(premise, hypothesis)
        if not wins:
            return Verdict("neutral", checker=self.name)
        hyp = modernize(hypothesis)
        ps = self.probs([(w, hyp) for w in wins])
        best_e = max(range(len(ps)), key=lambda i: ps[i].get("entailment", 0))
        # a contradiction counts only in the windows that share most words with the sentence (the part of the source
        # it is about): elsewhere in a long passage the model finds spurious ones
        best_c = max(range(min(TOP_CONTRADICT, len(ps))), key=lambda i: ps[i].get("contradiction", 0))
        ent, con = ps[best_e]["entailment"], ps[best_c]["contradiction"]
        if ent >= ENTAIL_MAX:
            return Verdict("entails", con, ent, wins[best_e], self.name)
        if con >= CONTRADICT_MIN:
            return Verdict("contradicts", con, ent, wins[best_c], self.name)
        return Verdict("neutral", con, ent, wins[best_c], self.name)


_NEG = re.compile(r"(?i)\b(?:not|never|no|nor|neither|none|nothing|without|cannot|can't|don't|doesn't|didn't|won't|"
                  r"isn't|aren't|wasn't|shouldn't|mustn't|nowhere|nobody)\b|n't\b")
# antonym pairs that flip a claim without a negation word ("action is superior to inaction")
_ANTONYMS = [("superior", "inferior"), ("better", "worse"), ("permanent", "impermanent"), ("eternal", "perishable"),
             ("mortal", "immortal"), ("born", "unborn"), ("attached", "unattached"), ("entitled", "unentitled"),
             ("good", "evil"), ("heaven", "hell"), ("friend", "enemy"), ("love", "hate"), ("action", "inaction"),
             ("always", "never"), ("increase", "decrease"), ("wise", "foolish"),
             ("possible", "impossible"), ("right", "wrong"), ("forgive", "punish"), ("clarity", "delusion")]


class LexicalChecker:
    """Fallback without a model: flags a sentence only when it shares most content words with one source sentence and
    the polarity differs (one is negated and the other not, or an antonym pair is swapped)."""
    name = "lexical"

    def available(self) -> bool:
        return True

    def judge(self, premise: str, hypothesis: str) -> Verdict:
        hyp = modernize(hypothesis)
        hw = content_words(hyp)
        if len(hw) < 4 or hyp.startswith("It "):          # too short, or a description ("It compares …")
            return Verdict("neutral", checker=self.name)
        best, best_ov = "", 0.0
        for w in _clauses(modernize(premise)):
            ov = len(hw & content_words(w)) / len(hw)
            if ov > best_ov or (ov == best_ov and len(w) < len(best)):
                best, best_ov = w, ov
        if best_ov < 0.6:
            return Verdict("neutral", checker=self.name, evidence=best, extra={"overlap": round(best_ov, 2)})
        h_neg, p_neg = bool(_NEG.search(hyp)), bool(_NEG.search(best))
        hl, pl = hyp.lower(), best.lower()
        flip = any((re.search(rf"\b{a}\b", hl) and re.search(rf"\b{b}\b", pl) and not re.search(rf"\b{a}\b", pl)) or
                   (re.search(rf"\b{b}\b", hl) and re.search(rf"\b{a}\b", pl) and not re.search(rf"\b{b}\b", pl))
                   for a, b in _ANTONYMS)
        if (h_neg != p_neg and best_ov >= 0.75) or (flip and h_neg == p_neg):
            return Verdict("contradicts", 1.0, 0.0, best, self.name, {"overlap": round(best_ov, 2)})
        return Verdict("neutral", 0.0, 0.0, best, self.name, {"overlap": round(best_ov, 2)})


def _clauses(text: str, max_words: int = 30) -> list[str]:
    """Windows of one to three consecutive clauses (split at sentence punctuation and commas), at most max_words
    long: a negation must sit in the same clause as the words it is compared on."""
    parts = [p.strip() for p in re.split(r"[.;:!?,—–]+|\n+", text or "") if p.strip()]
    out = []
    for i in range(len(parts)):
        for j in range(i + 1, min(i + 4, len(parts) + 1)):
            w = " ".join(parts[i:j])
            if len(w.split()) <= max_words:
                out.append(w)
    return out


class OffChecker:
    name = "off"

    def available(self) -> bool:
        return True

    def judge(self, premise: str, hypothesis: str) -> Verdict:
        return Verdict("neutral", checker=self.name)


# ------------------------------------------------------------------------------------------- selection
def model_dir() -> Path:
    return ananta_home() / "models" / "nli" / MODEL["dir"]


_DEFAULT = None
_DEFAULT_KEY = None
_DEFAULT_LOCK = threading.Lock()


def default_checker():
    """The checker the verifier uses: ANANTA_PARAPHRASE_CHECK = auto | nli | lexical | off. Cached per setting."""
    global _DEFAULT, _DEFAULT_KEY
    mode = (os.environ.get("ANANTA_PARAPHRASE_CHECK") or "auto").strip().lower()
    key = (mode, str(model_dir()))
    with _DEFAULT_LOCK:
        if _DEFAULT is not None and _DEFAULT_KEY == key:
            return _DEFAULT
        if mode == "off":
            chk = OffChecker()
        elif mode == "lexical":
            chk = LexicalChecker()
        else:
            nli = NLIChecker(model_dir())
            chk = nli if nli.available() else LexicalChecker()
        _DEFAULT, _DEFAULT_KEY = chk, key
        return chk


# ------------------------------------------------------------------------------------------- download
def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def download(progress=print) -> Path:
    """Fetch the pinned NLI model into <ANANTA_HOME>/models/nli/ and verify every file's SHA-256."""
    from huggingface_hub import hf_hub_download
    dest = model_dir()
    dest.mkdir(parents=True, exist_ok=True)
    for fn in MODEL_SHA256:
        p = Path(hf_hub_download(MODEL["repo"], fn, revision=MODEL["revision"], local_dir=str(dest)))
        want = MODEL_SHA256.get(fn)
        got = sha256(p)
        if want and got != want:
            p.unlink(missing_ok=True)
            raise RuntimeError(f"{fn}: checksum mismatch (expected {want[:12]}…, got {got[:12]}…)")
        progress(f"  {fn}: ok")
    return dest


if __name__ == "__main__":  # pragma: no cover
    import sys
    if sys.argv[1:] == ["download"]:
        print(f"Downloading {MODEL['name']} to {download()}")
    else:
        print("usage: python -m ananta.guide.faithfulness download")
