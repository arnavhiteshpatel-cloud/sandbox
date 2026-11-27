#!/usr/bin/env bash
# Download the CC BY 4.0 datasets used by SonoGuide's experiments (~2.3 GB) and unpack them.
# Licences: FETAL_PLANES_DB (CC BY 4.0), HC18 (CC BY 4.0), African fetal planes (CC BY 4.0). Cite the papers (see README).
set -euo pipefail
cd "$(dirname "$0")/.."
R=data/raw; Z=https://zenodo.org/api/records
mkdir -p $R/fetal_planes $R/hc18 $R/african_planes
get() { [ -s "$2" ] || curl -fL --retry 4 -o "$2" "$1"; }
get $Z/1327317/files/training_set.zip/content $R/hc18/training_set.zip
get $Z/1327317/files/training_set_pixel_size_and_HC.csv/content $R/hc18/training_set_pixel_size_and_HC.csv
get $Z/7540448/files/Zenodo_dataset.tar.xz/content $R/african_planes/Zenodo_dataset.tar.xz
get $Z/3904280/files/FETAL_PLANES_ZENODO.zip/content $R/fetal_planes/FETAL_PLANES_ZENODO.zip
(cd $R/hc18 && unzip -q -o training_set.zip)
(cd $R/african_planes && tar xJf Zenodo_dataset.tar.xz)
(cd $R/fetal_planes && unzip -q -o FETAL_PLANES_ZENODO.zip)
echo "Datasets ready under $R"
