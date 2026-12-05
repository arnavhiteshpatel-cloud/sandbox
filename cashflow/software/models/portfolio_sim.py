"""Monte Carlo model of single income streams and 2-4 stream portfolios (Operation Cashflow, section 10).

Every input is a SUBJECTIVE estimate written in a JSON file (see streams.example.json); the simulation only
propagates those estimates consistently. Results are labelled ESTIMATED, never "statistically derived".

Model per stream s and horizon h (30, 60, 90, 180, 365 days):
  - the stream "works" with probability p_work. Otherwise it earns 0 at every horizon, except that at its
    `loss_horizon` (default d30, the month the owner would stop) it books a one-time loss drawn uniformly from
    [0, max_loss] (max_loss defaults to 0: a stream with no capital at risk just earns nothing);
  - shared shocks: streams in the same `risk_group` (e.g. the same platform) fail together with probability
    p_group_shock at each run, modelling correlated platform/policy risk;
  - if it works, monthly net profit at horizon h is drawn from a triangular(cons, base, opt) distribution;
  - optional `tail_risk` {"p": ..., "max_loss": ..., "horizon": "d90"}: a rare loss that can only happen when the
    stream works (e.g. a lodger who must be removed). With probability p, a one-time loss drawn uniformly from
    [0, max_loss] is added at that horizon.
Owner hours are added up per portfolio; portfolios over the hour cap are reported but flagged.

Usage:  python3 portfolio_sim.py streams.json [--runs 20000] [--seed 7] [--max-hours 5] [--out results.json]
Stdlib only, deterministic for a given seed.
"""
from __future__ import annotations

import argparse
import itertools
import json
import random
import sys
from pathlib import Path

HORIZONS = ["d30", "d60", "d90", "d180", "d365"]
THRESHOLDS = [200, 250, 500, 1000]


def tri(rng, lo, mode, hi):
    lo, mode, hi = float(lo), float(mode), float(hi)
    if not lo <= mode <= hi:
        raise ValueError(f"triangle must be conservative <= base <= optimistic, got {lo}, {mode}, {hi}")
    return lo if hi == lo else rng.triangular(lo, hi, mode)


def validate(streams, groups):
    """Reject inputs that would silently give wrong results. Raises SystemExit with a one-line message."""
    ids = set()
    for s in streams:
        sid = s.get("id")
        if not sid or sid in ids:
            raise SystemExit(f"stream ids must be present and unique, got {sid!r}")
        ids.add(sid)
        for h in HORIZONS:
            t = s.get("monthly_net", {}).get(h)
            if not isinstance(t, list) or len(t) != 3:
                raise SystemExit(f"{sid}: monthly_net.{h} must be [conservative, base, optimistic]")
            if not float(t[0]) <= float(t[1]) <= float(t[2]):
                raise SystemExit(f"{sid}: monthly_net.{h} must be conservative <= base <= optimistic, got {t}")
        if s.get("loss_horizon", "d30") not in HORIZONS:
            raise SystemExit(f"{sid}: loss_horizon must be one of {HORIZONS}")
        if not 0 <= s["p_work"] <= 1 or float(s.get("max_loss", 0) or 0) < 0:
            raise SystemExit(f"{sid}: p_work must be in [0, 1] and max_loss >= 0")
        g = s.get("risk_group")
        if g is not None and g not in groups:
            raise SystemExit(f"{sid}: risk_group {g!r} is not in risk_groups {sorted(groups)}")
        t = s.get("tail_risk")
        if t is not None:
            if set(t) - {"p", "max_loss", "horizon", "why"} or not 0 <= t.get("p", -1) <= 1 \
                    or float(t.get("max_loss", -1)) < 0 or t.get("horizon", "d90") not in HORIZONS:
                raise SystemExit(f"{sid}: tail_risk needs p in [0, 1], max_loss >= 0 and horizon in {HORIZONS}")
    for g, p in groups.items():
        if not 0 <= p <= 1:
            raise SystemExit(f"risk group {g!r}: shock probability must be in [0, 1]")


def simulate(streams, groups, runs, seed):
    rng = random.Random(seed)
    names = [s["id"] for s in streams]
    draws = {n: {h: [] for h in HORIZONS} for n in names}
    for _ in range(runs):
        shocked = {g: rng.random() < p for g, p in groups.items()}
        for s in streams:
            works = rng.random() < s["p_work"] and not shocked.get(s.get("risk_group"), False)
            loss = 0.0 if works else -rng.uniform(0.0, float(s.get("max_loss", 0) or 0))
            tail, tail_h = 0.0, None
            if works and s.get("tail_risk"):
                t = s["tail_risk"]
                tail_h = t.get("horizon", "d90")
                if rng.random() < t["p"]:
                    tail = -rng.uniform(0.0, float(t["max_loss"]))
            for h in HORIZONS:
                if works:
                    lo, mode, hi = s["monthly_net"][h]
                    draws[s["id"]][h].append(tri(rng, lo, mode, hi) + (tail if h == tail_h else 0.0))
                else:
                    draws[s["id"]][h].append(loss if h == s.get("loss_horizon", "d30") else 0.0)
    return draws


def summarise(series):
    xs = sorted(series)
    n = len(xs)
    q = lambda p: xs[min(n - 1, int(p * n))]
    out = {"p10": round(q(0.10)), "median": round(q(0.50)), "p90": round(q(0.90)), "mean": round(sum(xs) / n)}
    for t in THRESHOLDS:
        out[f"P>={t}"] = round(sum(1 for x in xs if x >= t) / n, 3)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("streams")
    ap.add_argument("--runs", type=int, default=20000)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--max-hours", type=float, default=5.0)
    ap.add_argument("--max-size", type=int, default=4)
    ap.add_argument("--tax-rate", type=float, default=0.0,
                    help="income-tax set-aside applied to positive monthly totals (e.g. 0.25 for after-tax results)")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    cfg = json.loads(Path(a.streams).read_text())
    streams, groups = cfg["streams"], cfg.get("risk_groups", {})
    validate(streams, groups)
    draws = simulate(streams, groups, a.runs, a.seed)
    tx = lambda x: x * (1 - a.tax_rate) if x > 0 else x
    res = {"label": "ESTIMATED (Monte Carlo over subjective inputs)", "runs": a.runs, "seed": a.seed,
           "tax_rate": a.tax_rate,
           "single": {}, "portfolios": []}
    for s in streams:
        res["single"][s["id"]] = {h: summarise([tx(x) for x in draws[s["id"]][h]]) for h in HORIZONS}
        res["single"][s["id"]]["hours_week"] = s["hours_week"]
        res["single"][s["id"]]["p_work"] = s["p_work"]
    ids = [s["id"] for s in streams]
    hours = {s["id"]: s["hours_week"] for s in streams}
    cash = {s["id"]: s.get("cash_before_revenue", 0) for s in streams}
    for k in range(2, min(a.max_size, len(ids)) + 1):
        for combo in itertools.combinations(ids, k):
            tot = {h: [tx(sum(draws[i][h][r] for i in combo)) for r in range(a.runs)] for h in HORIZONS}
            hw = sum(hours[i] for i in combo)
            res["portfolios"].append({"streams": list(combo), "hours_week": hw, "within_hour_cap": hw <= a.max_hours,
                                      "cash_before_revenue": sum(cash[i] for i in combo),
                                      **{h: summarise(tot[h]) for h in HORIZONS}})
    res["portfolios"].sort(key=lambda p: (not p["within_hour_cap"], -p["d365"]["P>=250"], p["hours_week"]))
    txt = json.dumps(res, indent=1)
    if a.out:
        Path(a.out).write_text(txt)
    print(f"{'stream / portfolio':55} {'h/wk':>5} {'P250@90d':>9} {'P200@365':>9} {'P250@365':>9} {'P500@365':>9} {'P1k@365':>8} {'median365':>10}")
    for i in ids:
        s = res["single"][i]
        print(f"{i:55} {hours[i]:5.1f} {s['d90']['P>=250']:9.2f} {s['d365']['P>=200']:9.2f} {s['d365']['P>=250']:9.2f} {s['d365']['P>=500']:9.2f} "
              f"{s['d365']['P>=1000']:8.2f} {s['d365']['median']:10}")
    for p in res["portfolios"][:12]:
        name = " + ".join(p["streams"])[:55]
        flag = "" if p["within_hour_cap"] else "  (over hour cap)"
        print(f"{name:55} {p['hours_week']:5.1f} {p['d90']['P>=250']:9.2f} {p['d365']['P>=200']:9.2f} {p['d365']['P>=250']:9.2f} "
              f"{p['d365']['P>=500']:9.2f} {p['d365']['P>=1000']:8.2f} {p['d365']['median']:10}{flag}")
    return res


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
