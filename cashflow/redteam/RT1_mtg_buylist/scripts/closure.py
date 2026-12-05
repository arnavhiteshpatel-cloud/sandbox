"""Why do CK-buylist > retail gaps close? Classify each closed episode by whether CK's buy price fell or retail rose on the closing day."""
import ijson, lzma, sys, collections, statistics, json
MULT, ADD, CAP = 1.15, 1.0, 100.0
cls = collections.Counter(); ck_drop_pct = []; dur_by = collections.defaultdict(list)
spike = collections.Counter(); spike_days = []
with lzma.open(sys.argv[1], 'rb') as f:
    for uuid, v in ijson.kvitems(f, 'data', use_float=True):
        paper = v.get('paper') or {}
        ck = (paper.get('cardkingdom') or {}).get('buylist') or {}
        tcg = (paper.get('tcgplayer') or {}).get('retail') or {}
        mp = (paper.get('manapool') or {}).get('retail') or {}
        for fin in ('normal', 'foil'):
            c = ck.get(fin) or {}; t = tcg.get(fin) or {}; m = mp.get(fin) or {}
            # CK buy spikes: day-over-day +30% and >= $3; how long until it returns below 90% of the spike level
            cd = sorted(c)
            for i in range(1, len(cd)):
                a, b = c[cd[i-1]], c[cd[i]]
                if a and b >= 3 and b >= 1.3 * a:
                    spike['n'] += 1
                    k = None
                    for j in range(i + 1, len(cd)):
                        if c[cd[j]] < 0.9 * b: k = j - i; break
                    if k is None: spike['not_reverted'] += 1
                    else: spike_days.append(k)
            if not c or not t: continue
            dates = sorted(set(c) & set(t)); run = None
            def ref(d):
                mv = m.get(d); return max(t[d], mv) if mv else t[d]
            for idx, d in enumerate(dates):
                cb = c[d]; ok = cb and cb < CAP and cb >= MULT * ref(d) + ADD
                if ok:
                    if run is None: run = [d, d]
                    else: run[1] = d
                elif run is not None:
                    s, e = run; ck_s, ck_e, ck_x = c[s], c[e], cb; r_e, r_x = ref(e), ref(d)
                    drop = ck_x < 0.97 * ck_e; rise = r_x > 1.03 * r_e
                    k = 'both' if drop and rise else ('ck_buy_fell' if drop else ('retail_rose' if rise else 'small_moves'))
                    cls[k] += 1; dur_by[k].append(dates.index(e) - dates.index(s) + 1)
                    if drop: ck_drop_pct.append(1 - ck_x / ck_e)
                    run = None
print(json.dumps({'closed_episodes_by_cause': cls, 'median_duration_by_cause': {k: statistics.median(v) for k, v in dur_by.items()},
                  'median_ck_drop_when_fell': round(statistics.median(ck_drop_pct), 3) if ck_drop_pct else None,
                  'ck_buy_spikes_30pct': spike, 'spike_days_to_revert_below_90pct': {'median': statistics.median(spike_days) if spike_days else None,
                  'share_le_3d': round(sum(1 for x in spike_days if x <= 3) / len(spike_days), 3) if spike_days else None,
                  'share_le_7d': round(sum(1 for x in spike_days if x <= 7) / len(spike_days), 3) if spike_days else None}}, indent=1, default=dict))
