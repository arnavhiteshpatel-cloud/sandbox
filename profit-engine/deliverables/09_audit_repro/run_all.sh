#!/usr/bin/env bash
# Re-runs every audit reproduction. Usage: bash run_all.sh   (needs python3, node, and Chrome/Chromium for AW UI repros; set CHROME=/path/to/chromium if not google-chrome)
set -u; CHROME="${CHROME:-google-chrome}"; HERE="$(cd "$(dirname "$0")" && pwd)"; SW="$HERE/../../software"; T="$(mktemp -d)"
echo "### signal_engine"; python3 "$HERE/se_repro.py"
cp "$SW/signal_engine/data/signals.db" "$T/live.db"; python3 "$HERE/se_perf.py" "$T/live.db"
(cd "$SW/signal_engine" && python3 -m signalengine --db "$T/live.db" export --out "$T/leads.csv" >/dev/null; python3 -c "import csv,sys;r=list(csv.DictReader(open(sys.argv[1])));print('rows',len(r),'reasons starting with +:',sum(x['reasons'].startswith('+') for x in r))" "$T/leads.csv")
echo "### atlas_workbench"; node "$HERE/fin.cjs"
DIST="$SW/atlas_workbench/dist/atlas_workbench.html"
# t_pipe.js (old inline exporter) is superseded by t_pipe2.js (the app's own Export CSV)
for t in t_fund t_pipe2 t_ls; do python3 "$HERE/inject.py" "$DIST" "$T/$t.html" "$HERE/$t.js"
  "$CHROME" --headless=new --no-sandbox --disable-gpu --virtual-time-budget=3000 --dump-dom "file://$T/$t.html" 2>/dev/null \
  | python3 -c "import sys,re,html;m=re.search(r'<pre id=\"OUT\">(.*?)</pre>',sys.stdin.read(),re.S);print(html.unescape(m.group(1)) if m else 'no output')"; done
python3 "$HERE/inject.py" "$DIST" "$T/h.html" "$HERE/t_hash.js"
"$CHROME" --headless=new --no-sandbox --disable-gpu --dump-dom "file://$T/h.html#foo" 2>/dev/null | grep -o 'visible sections: [0-9]*'
echo "### acquisition_evaluator"; cd "$SW/acquisition_evaluator"
python3 - <<'PY'
import json,sys; sys.path.insert(0,'.')
from acqeval.core import Listing, evaluate
ex=json.load(open('examples/saas_example.json'))
for ask in (49_999, 50_000): print('SaaS ask',ask,'-> max_bid',evaluate(Listing(**dict(ex,asking_price=ask))).max_bid)
r=evaluate(Listing(**dict(ex,financials_verifiable=None,asking_price=30000,ttm_net_profit=30000,last3m_net_profit=7500))); print(r.verdict)
r=evaluate(Listing(**dict(ex,google_organic_share=55))); print([a for a in r.adjustments if 'google' in a[0]])
PY
python3 -m acqeval screen ../../research/F_acquisitions/listings_observed.csv | grep -E '^(98280|13434962|12207526|12266720),' | cut -d, -f1,3,7,9
diff <(python3 -m acqeval screen ../../research/F_acquisitions/listings_observed.csv) data/screened_listings_2026-12-05.csv | grep -c '^<' | sed 's/^/stale rows in committed screened CSV: /'
printf 'listing_id,asking_price_usd\n' > "$T/e.csv"; python3 -m acqeval screen "$T/e.csv" 2>&1 | tail -1
