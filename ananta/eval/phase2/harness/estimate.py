"""Estimate how many hours system X needs for subset Y, from timing logs of runs already made.

    python3 eval/phase2/harness/estimate.py --system full-gemma26 --set dev --subset M
    python3 eval/phase2/harness/estimate.py --like phase1-gemma26 --scale 1.3 --set holdout --subset S
    python3 eval/phase2/harness/estimate.py --from-raw eval/results/raw/gemma4-12b.jsonl --set dev --subset S
    python3 eval/phase2/harness/estimate.py --sec-per-turn 420 --set dev --subset full

Timing sources, in order: the per-turn checkpoints of a Phase II run (<raw>/<system>/turns/*.jsonl: wall_seconds
inside the CPU lock, turn number, user message length), its finished records (<raw>/<system>.jsonl), or a Phase I
results file (timing.total per turn). The model is seconds = a + b·(turn − 1) + c·(user words / 100), fitted by
least squares when there are at least 8 turns with some spread (later turns carry more history; long messages are
read in chunks), otherwise the mean per turn. The range is the fitted total ± 1.28 × residual SD × turns: turn
errors within one run are correlated (machine load, the model's verbosity), so this treats them as fully correlated;
extrapolating to turn numbers beyond those observed adds error this band does not include. Time spent waiting
for the CPU lock (other jobs) is not included; its median per turn is reported. With --remaining, turns already
checkpointed for that system are not counted again.
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import harness_lib as H  # noqa: E402


def observations(raw: Path, system: str | None, from_raw: list[str]) -> tuple[list[tuple], list[float], dict]:
    """[(turn, user_words, seconds)], lock waits, per-stage call seconds."""
    obs, waits, stages = [], [], {}
    if system:
        ck = raw / system / "turns"
        files = sorted(ck.glob("*.jsonl")) if ck.exists() else []
        if files:
            for f in files:
                for i, t in enumerate(H.read_jsonl(f), 1):
                    s = t.get("wall_seconds")
                    if s is not None:
                        obs.append((t.get("turn") or i, len((t.get("user") or "").split()), float(s)))
                        waits.append(float(t.get("lock_wait_seconds") or 0))
        else:
            from_raw = list(from_raw) + [str(raw / f"{system}.jsonl")]
        for c in H.read_jsonl(raw / system / "calls.jsonl"):
            if c.get("seconds") is not None and not c.get("error"):
                stages.setdefault(c.get("stage") or "?", []).append(float(c["seconds"]))
    for fr in from_raw:
        for r in H.read_jsonl(Path(fr)):
            for i, t in enumerate(r.get("turns") or [], 1):
                s = t.get("wall_seconds") or (t.get("timing") or {}).get("total")
                if s is not None:
                    obs.append((t.get("turn") or i, len((t.get("user") or "").split()), float(s)))
    return obs, waits, {k: {"calls": len(v), "median_s": round(statistics.median(v), 1)} for k, v in stages.items()}


def _solve(A, b):
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c]))
        if abs(M[p][c]) < 1e-9:
            return None
        M[c], M[p] = M[p], M[c]
        for r in range(n):
            if r != c:
                f = M[r][c] / M[c][c]
                M[r] = [x - f * y for x, y in zip(M[r], M[c])]
    return [M[i][n] / M[i][i] for i in range(n)]


def fit(obs: list[tuple]) -> dict:
    secs = [o[2] for o in obs]
    mean = sum(secs) / len(secs)
    sd = statistics.pstdev(secs) if len(secs) > 1 else mean * 0.3
    model = {"kind": "mean", "coef": [mean, 0.0, 0.0], "resid_sd": sd, "n": len(obs)}
    if len(obs) >= 8 and len({o[0] for o in obs}) > 1:
        X = [[1.0, o[0] - 1, o[1] / 100] for o in obs]
        if len({o[1] for o in obs}) <= 1:
            X = [[x[0], x[1], 0.0] for x in X]
        XtX = [[sum(r[i] * r[j] for r in X) for j in range(3)] for i in range(3)]
        Xty = [sum(r[i] * y for r, y in zip(X, secs)) for i in range(3)]
        if XtX[2][2] == 0:
            XtX[2][2] = 1.0
        coef = _solve(XtX, Xty)
        if coef:
            res = [y - sum(c * x for c, x in zip(coef, r)) for r, y in zip(X, secs)]
            model = {"kind": "ols", "coef": coef, "resid_sd": statistics.pstdev(res), "n": len(obs)}
    model["floor"] = min(secs) * 0.5
    return model


def predict(model: dict, turn: int, words: int) -> float:
    a, b, c = model["coef"]
    return max(model["floor"], a + b * (turn - 1) + c * words / 100)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--system", help="system whose own timing to use (and whose finished turns --remaining skips)")
    ap.add_argument("--like", help="use another system's timing as a proxy")
    ap.add_argument("--scale", type=float, default=1.0, help="multiply the proxy's times (e.g. a slower model)")
    ap.add_argument("--from-raw", action="append", default=[], help="Phase I / Phase II results JSONL with timings")
    ap.add_argument("--sec-per-turn", type=float, help="no logs: assume this many seconds per turn")
    ap.add_argument("--set", default="dev")
    ap.add_argument("--subset", default="S")
    ap.add_argument("--ids")
    ap.add_argument("--subsets-file", default=str(H.HERE / "subsets.json"))
    ap.add_argument("--raw", default=str(H.RESULTS / "raw"))
    ap.add_argument("--remaining", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)

    raw = Path(a.raw)
    scs = {s["id"]: s for s in H.load_scenarios(H.scenario_path(a.set))}
    if a.ids:
        ids = a.ids.split(",")
    elif a.subset == "full":
        ids = sorted(scs)
    else:
        ids = json.loads(Path(a.subsets_file).read_text())["sets"][a.set]["subsets"][a.subset]["ids"]
    if a.sec_per_turn:
        model = {"kind": "assumed", "coef": [a.sec_per_turn, 0.0, 0.0], "resid_sd": 0.3 * a.sec_per_turn, "n": 0,
                 "floor": 0.0}
        waits, stages = [], {}
    else:
        obs, waits, stages = observations(raw, a.like or a.system, a.from_raw)
        if not obs:
            print("no timing observations: run something first, or give --sec-per-turn", file=sys.stderr)
            return 1
        model = fit([(t, w, s * a.scale) for t, w, s in obs])
    done = {}
    if a.remaining and a.system:
        for sid in ids:
            done[sid] = len(H.read_jsonl(raw / a.system / "turns" / f"{sid}.jsonl"))
    total, n_turns, per = 0.0, 0, {}
    for sid in ids:
        users = H.user_turns(scs[sid])
        s = sum(predict(model, i + 1, len(u.split())) for i, u in enumerate(users) if i >= done.get(sid, 0))
        k = len(users) - done.get(sid, 0)
        per[sid] = round(s / 3600, 2)
        total += s
        n_turns += k
    band = 1.28 * model["resid_sd"] * n_turns          # errors of one run are correlated (machine load, model)
    source = a.system or a.like or ",".join(Path(f).stem for f in a.from_raw) or "assumed"
    out = {"system": source, "set": a.set, "subset": a.ids or a.subset, "scenarios": len(ids),
           "turns": n_turns, "hours": round(total / 3600, 1),
           "hours_range": [round(max(0.0, total - band) / 3600, 1), round((total + band) / 3600, 1)],
           "model": {k: (([round(c, 2) for c in v]) if k == "coef" else (round(v, 1) if isinstance(v, float) else v))
                     for k, v in model.items()},
           "median_lock_wait_s": round(statistics.median(waits), 1) if waits else None,
           "stages": stages, "per_scenario_hours": per}
    if a.json:
        print(json.dumps(out, indent=1))
    else:
        print(f"{out['system']} on {a.set}/{out['subset']}: {out['scenarios']} scenarios, {n_turns} "
              f"turns → about {out['hours']} h (range {out['hours_range'][0]}–{out['hours_range'][1]} h; "
              f"{model['kind']} model from {model['n']} turns; s/turn = {out['model']['coef'][0]} + "
              f"{out['model']['coef'][1]}·(turn−1) + {out['model']['coef'][2]}·(words/100))")
        if out["median_lock_wait_s"]:
            print(f"  plus waiting for the CPU lock: median {out['median_lock_wait_s']} s per turn so far")
        for k, v in sorted(stages.items()):
            print(f"  stage {k}: {v['calls']} calls, median {v['median_s']} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
