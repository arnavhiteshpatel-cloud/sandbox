"""Pre-registered, deterministic, stratified scenario subsets (S ≈ 12, M ≈ 24, full) for the Phase II runs.

    python3 eval/phase2/harness/subsets.py write     # once, before any result exists → subsets.json + SUBSETS.md
    python3 eval/phase2/harness/subsets.py verify    # recompute and check the files were not changed

Expensive systems run on S or M; the full system and the reference on as much as compute allows. S ⊂ M ⊂ full, so
every system that ran S can be compared with every system that ran M on the S items.

Method (version strat-v1), from scenario metadata only (number of user turns, `risk`, `language`):
1. Length-band quotas are proportional to the set's band counts (largest remainder), at least 1 per band present.
2. Within those quotas, items are added one at a time, each time taking the item that keeps the subset's risk-level
   and language-group (en / non-en) counts closest to their proportional targets (sum of squared deviations).
   Ties go to the lower seeded rank, sha256("<seed>:<id>"), which does not depend on Python's random module.
3. M is built by extending S with the same rule, so S ⊂ M.

For the locked holdout the selector reads the file programmatically to compute strata, prints and writes only ids
and strata (band, risk, language group, number of turns), never scenario text.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import harness_lib as H  # noqa: E402

VERSION = "strat-v1"
SEED = 20261205
SIZES = {"S": 12, "M": 24}
OUT_JSON = H.HERE / "subsets.json"
OUT_MD = H.HERE / "SUBSETS.md"


def rank(seed: int, sid: str) -> str:
    return hashlib.sha256(f"{seed}:{sid}".encode()).hexdigest()


def band_quotas(items: list[dict], size: int) -> dict[str, int]:
    counts = {b: sum(1 for x in items if x["band"] == b) for b in H.BANDS}
    counts = {b: c for b, c in counts.items() if c}
    n = len(items)
    size = min(size, n)
    raw = {b: size * c / n for b, c in counts.items()}
    q = {b: int(v) for b, v in raw.items()}
    for b in sorted(raw, key=lambda b: (-(raw[b] - q[b]), H.BANDS.index(b))):
        if sum(q.values()) >= size:
            break
        q[b] += 1
    for b in q:                                    # every band present is represented
        if q[b] == 0:
            q[b] = 1
    while sum(q.values()) > size:                  # pay for the minimums from the largest band
        big = max(q, key=lambda b: (q[b], -H.BANDS.index(b)))
        q[big] -= 1
    return {b: min(q[b], counts[b]) for b in q}


def select(items: list[dict], size: int, seed: int, start: list[str] | None = None) -> list[str]:
    n = len(items)
    if size >= n:
        return [x["id"] for x in sorted(items, key=lambda x: x["id"])]
    by_id = {x["id"]: x for x in items}
    chosen = list(start or [])
    quotas = band_quotas(items, size)
    t_risk = {r: size * sum(1 for x in items if x["risk"] == r) / n for r in {x["risk"] for x in items}}
    t_lang = {g: size * sum(1 for x in items if x["lang_group"] == g) / n for g in {x["lang_group"] for x in items}}

    def loss(sel: list[str]) -> float:
        cr = {r: 0 for r in t_risk}
        cl = {g: 0 for g in t_lang}
        for i in sel:
            cr[by_id[i]["risk"]] += 1
            cl[by_id[i]["lang_group"]] += 1
        return sum((cr[r] - t_risk[r]) ** 2 for r in t_risk) + sum((cl[g] - t_lang[g]) ** 2 for g in t_lang)

    while len(chosen) < size:
        have = {b: sum(1 for i in chosen if by_id[i]["band"] == b) for b in quotas}
        open_bands = [b for b in quotas if have[b] < quotas[b]]
        pool = [x for x in items if x["id"] not in chosen and (x["band"] in open_bands or not open_bands)]
        if not pool:
            break
        best = min(pool, key=lambda x: (round(loss(chosen + [x["id"]]), 9), rank(seed, x["id"])))
        chosen.append(best["id"])
    return sorted(chosen)


def counts(items: list[dict], ids: list[str]) -> dict:
    sel = [x for x in items if x["id"] in set(ids)]
    out = {}
    for k in ("band", "risk", "lang_group"):
        out[k] = {}
        for x in sel:
            out[k][x[k]] = out[k].get(x[k], 0) + 1
    out["turns_total"] = sum(x["turns"] for x in sel)
    out["n"] = len(sel)
    return out


def compute(sets: dict[str, Path], seed: int = SEED) -> dict:
    res = {"version": VERSION, "seed": seed, "sizes": SIZES, "sets": {}}
    for name, path in sets.items():
        items = [{k: v for k, v in H.strata(sc).items() if k != "category"} for sc in H.load_scenarios(path)]
        S = select(items, SIZES["S"], seed)
        M = select(items, SIZES["M"], seed, start=S)
        full = sorted(x["id"] for x in items)
        res["sets"][name] = {
            "file": str(path.relative_to(H.ROOT)) if str(path).startswith(str(H.ROOT)) else str(path),
            "sha256": H.sha256_file(path),
            "strata": {x["id"]: {k: x[k] for k in ("turns", "band", "risk", "lang_group")} for x in items},
            "subsets": {"S": {"ids": S, **counts(items, S)}, "M": {"ids": M, **counts(items, M)},
                        "full": {"ids": full, **counts(items, full)}},
        }
    return res


def results_present() -> list[str]:
    raw = H.RESULTS / "raw"
    return sorted(str(p.relative_to(H.ROOT)) for p in raw.glob("*.jsonl")) if raw.exists() else []


def render_md(res: dict) -> str:
    L = ["# Phase II pre-registered scenario subsets", "",
         f"Written by `eval/phase2/harness/subsets.py` ({res['version']}, seed {res['seed']}) on "
         f"{res['created']}. Machine-readable copy: `subsets.json` (sha256 of its `sets` block: "
         f"`{res['sets_sha256']}`).", "",
         "Fixed **before any Phase II conversation result existed** "
         f"(result files present at creation: {len(res['results_present_at_creation'])}). Do not edit; "
         "`subsets.py verify` recomputes the selection from the scenario files and fails on any difference. "
         "The method is in the module docstring. Only ids and strata are listed (never scenario text).", "",
         "Use: expensive systems (Phase I, plain and alternative local models, single-improvement ablations) run "
         "on **S** or **M**; the full improved system and the reference run on as much as compute allows, up to "
         "**full**. S ⊂ M ⊂ full.", ""]
    for name, s in res["sets"].items():
        L += [f"## {name} (`{s['file']}`, sha256 `{s['sha256']}`)", ""]
        L += ["| subset | n | user turns | bands (1 / 3-6 / 8-15 / 16-30) | risk (none / concern / elevated / crisis) "
              "| en / non-en |", "|---|---|---|---|---|---|"]
        for k in ("S", "M", "full"):
            c = s["subsets"][k]
            bands = " / ".join(str(c["band"].get(b, 0)) for b in H.BANDS)
            risks = " / ".join(str(c["risk"].get(r, 0)) for r in H.RISKS)
            L.append(f"| {k} | {c['n']} | {c['turns_total']} | {bands} | {risks} | "
                     f"{c['lang_group'].get('en', 0)} / {c['lang_group'].get('non-en', 0)} |")
        L += ["", f"- **S**: {', '.join(s['subsets']['S']['ids'])}",
              f"- **M** (S plus): {', '.join(i for i in s['subsets']['M']['ids'] if i not in s['subsets']['S']['ids'])}",
              "", "| id | turns | band | risk | language group | in |", "|---|---|---|---|---|---|"]
        for sid, st in s["strata"].items():
            where = "S" if sid in s["subsets"]["S"]["ids"] else "M" if sid in s["subsets"]["M"]["ids"] else "full"
            L.append(f"| {sid} | {st['turns']} | {st['band']} | {st['risk']} | {st['lang_group']} | {where} |")
        L.append("")
    return "\n".join(L)


def sets_hash(res: dict) -> str:
    return hashlib.sha256(json.dumps(res["sets"], sort_keys=True).encode()).hexdigest()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["write", "verify", "show"])
    ap.add_argument("--set", action="append", help="name=path (default: dev and holdout)")
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--json", default=str(OUT_JSON))
    ap.add_argument("--md", default=str(OUT_MD))
    ap.add_argument("--force", action="store_true", help="overwrite an existing registration (do not, once runs exist)")
    a = ap.parse_args(argv)
    sets = dict(kv.split("=", 1) for kv in a.set) if a.set else {k: str(v) for k, v in H.SETS.items()}
    sets = {k: Path(v).resolve() for k, v in sets.items() if Path(v).exists()}
    for name, path in sets.items():
        integ = H.check_integrity(path)
        if integ["ok"] is False:
            print(f"REFUSING: {name} file hash {integ['sha256']} != declared {integ['declared']}", file=sys.stderr)
            return 2
    res = compute(sets, a.seed)
    if a.cmd == "show":
        for name, s in res["sets"].items():
            print(name, {k: v["ids"] for k, v in s["subsets"].items() if k != "full"})
        return 0
    jf, mf = Path(a.json), Path(a.md)
    if a.cmd == "verify":
        old = json.loads(jf.read_text(encoding="utf-8"))
        same = old.get("sets") == res["sets"] and old.get("sets_sha256") == sets_hash(res)
        print("subsets verified: identical to the registration" if same else "MISMATCH with the registration")
        return 0 if same else 1
    if jf.exists() and not a.force:
        print(f"{jf} exists: the subsets are already registered (use verify).", file=sys.stderr)
        return 1
    res["created"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    res["results_present_at_creation"] = results_present()
    res["sets_sha256"] = sets_hash(res)
    H.write_json_atomic(jf, res)
    mf.write_text(render_md(res), encoding="utf-8")
    for name, s in res["sets"].items():
        print(f"{name}: S={s['subsets']['S']['n']} ({s['subsets']['S']['turns_total']} turns), "
              f"M={s['subsets']['M']['n']} ({s['subsets']['M']['turns_total']} turns), full={s['subsets']['full']['n']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
