#!/usr/bin/env bash
# Re-run every experiment reported in docs/ and reports/ (CPU: several hours). Requires datasets (scripts/download_data.sh).
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=src
mkdir -p results/logs
for c in mobilenet smallcnn resnet18 mobilenet_noaloka; do
  python -m sonoguide.views.train --config configs/views_$c.yaml | tee results/logs/views_$c.log
done
python scripts/run_view_extras.py --run views_mobilenet_v3s --baseline | tee results/logs/view_extras.log
python -m sonoguide.seg.train --epochs 40 | tee results/logs/seg.log
python scripts/run_quality_validation.py | tee results/logs/quality.log
python scripts/run_nav_experiments.py --stage all | tee results/logs/nav.log
python scripts/run_realtime_benchmark.py | tee results/logs/realtime.log
python scripts/build_reports.py
