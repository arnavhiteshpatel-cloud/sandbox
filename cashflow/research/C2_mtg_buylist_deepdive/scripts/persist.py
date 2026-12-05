"""Backtest: how often and how long Card Kingdom's NM buylist price exceeds TCGplayer and Mana Pool retail by >=15%+$1.
Input: MTGJSON AllPrices.json.xz (90-day history). Output: summary JSON + episodes CSV."""
import ijson, lzma, json, sys, csv, collections, statistics
src, outdir = sys.argv[1], sys.argv[2]
MULT, ADD, CAP = 1.15, 1.0, 100.0
days_all = set(); episodes = []; daily_q = collections.Counter(); daily_net = collections.Counter(); n_series = 0
def net(ck, p):  # same cost model as Team C: 7% tax, $0.50/card shipping both ways, 20% downgraded to 85%
    return ck * (0.8 + 0.2 * 0.85) - (p * 1.07 + 0.5)
with lzma.open(src, 'rb') as f:
    for uuid, v in ijson.kvitems(f, 'data', use_float=True):
        paper = v.get('paper') or {}
        ck = (paper.get('cardkingdom') or {}).get('buylist') or {}
        tcg = (paper.get('tcgplayer') or {}).get('retail') or {}
        mp = (paper.get('manapool') or {}).get('retail') or {}
        for fin in ('normal', 'foil'):
            c = ck.get(fin) or {}; t = tcg.get(fin) or {}; m = mp.get(fin) or {}
            if not c or not t: continue
            n_series += 1
            dates = sorted(set(c) & set(t))
            days_all.update(dates)
            run = None
            for d in dates:
                cb, tp = c[d], t[d]; mpv = m.get(d)
                ref = max(tp, mpv) if mpv else tp       # must beat BOTH where Mana Pool has a price
                buy = min(tp, mpv) if mpv else tp
                ok = cb and tp and cb < CAP and cb >= MULT * ref + ADD
                if ok:
                    daily_q[d] += 1; daily_net[d] += net(cb, buy)
                    if run is None: run = [d, d, 1, net(cb, buy), cb, buy]
                    else: run[1] = d; run[2] += 1
                elif run is not None:
                    episodes.append((uuid, fin, *run, True)); run = None
            if run is not None: episodes.append((uuid, fin, *run, False))
days = sorted(days_all)
first, last = days[0], days[-1]
closed = [e for e in episodes if e[-1]]
dur = [e[4] for e in closed]
starts = collections.Counter(e[2] for e in episodes if e[2] != first)
weeks = max(1, (len(days) - 1) / 7)
summary = {
 "window": [first, last], "n_days": len(days), "series_compared": n_series,
 "episodes_total": len(episodes), "episodes_started_after_day1": sum(starts.values()),
 "new_episodes_per_week": round(sum(starts.values()) / weeks, 1),
 "closed_episode_duration_days": {"n": len(dur), "median": statistics.median(dur) if dur else None,
     "share_ge_2d": round(sum(1 for x in dur if x >= 2) / len(dur), 3) if dur else None,
     "share_ge_3d": round(sum(1 for x in dur if x >= 3) / len(dur), 3) if dur else None},
 "qualifying_per_day": {"median": statistics.median(daily_q[d] for d in days), "min": min(daily_q[d] for d in days), "max": max(daily_q[d] for d in days)},
 "median_first_day_net_per_card_new_episodes": round(statistics.median(e[5] for e in episodes if e[2] != first), 2) if starts else None,
 "est_net_from_new_episodes_per_week_2_copies": round(2 * sum(e[5] for e in episodes if e[2] != first) / weeks, 2),
}
json.dump(summary, open(f"{outdir}/persistence_summary.json", "w"), indent=1)
with open(f"{outdir}/episodes.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["uuid", "finish", "start", "end", "days", "net_first_day", "ck_buy_first_day", "buy_price_first_day", "closed"])
    w.writerows(episodes)
with open(f"{outdir}/daily_counts.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["date", "qualifying_printings", "sum_net_1_copy"])
    for d in days: w.writerow([d, daily_q[d], round(daily_net[d], 2)])
print(json.dumps(summary, indent=1))
