#!/usr/bin/env bash
# SonoGuide reproducible installation (macOS Apple Silicon or Linux, Python ≥3.10).
#   ./scripts/install.sh            # venv + package + demo data (uses committed model checkpoints)
#   ./scripts/install.sh --full     # also downloads datasets (~2.3 GB), rebuilds caches and re-runs all experiments (hours on CPU)
set -euo pipefail
cd "$(dirname "$0")/.."
PY=${PYTHON:-python3}
$PY -c 'import sys; assert sys.version_info >= (3, 10), "Python >= 3.10 required"'
[ -d .venv ] || $PY -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip wheel
if [[ "$(uname -s)" == "Linux" ]]; then
  # CPU wheels keep the install small on Linux; macOS uses the default PyPI wheels (MPS-capable)
  pip install --index-url https://download.pytorch.org/whl/cpu torch torchvision
fi
pip install -e ".[dev]"
pip install nibabel  # only needed for the optional CAMUS research validation
if [[ "${1:-}" == "--full" ]]; then
  ./scripts/download_data.sh
  python scripts/prepare_data.py
  python scripts/download_camus_subset.py 6 || echo "CAMUS download skipped (optional, research-only licence)"
  ./scripts/reproduce_all.sh
fi
if [ -f data/processed/fetal_planes_160.npz ]; then python scripts/make_demo_data.py; else echo "Demo data needs the datasets: run with --full (or scripts/download_data.sh + scripts/prepare_data.py)"; fi
python -m pytest -q
echo
echo "Installed. Start the workstation with:  source .venv/bin/activate && sonoguide serve   →  http://127.0.0.1:8765"
