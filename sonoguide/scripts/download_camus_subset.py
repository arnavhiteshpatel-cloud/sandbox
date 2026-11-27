#!/usr/bin/env python3
"""Download a CAMUS subset via the CREATIS Girder API: per-patient Info_{2,4}CH.cfg and
ED frames (+ a few half-sequence cine loops). CAMUS terms: CC BY-NC-SA 4.0, non-commercial
scientific research only; citation of Leclerc et al., IEEE TMI 2019 is mandatory.
Used in SonoGuide ONLY for research validation of technical-quality metrics."""
import json, os, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
B = "https://humanheart-project.creatis.insa-lyon.fr/database/api/v1"
ROOT_FOLDER = "63fde55f73e9f004868fb7ac"  # CAMUS_public/database_nifti
OUT = os.path.join(os.path.dirname(__file__), "..", "data", "raw", "camus")
N_CINE = int(sys.argv[1]) if len(sys.argv) > 1 else 6
get = lambda u: json.load(urllib.request.urlopen(u, timeout=60))
os.makedirs(OUT, exist_ok=True)
pats = get(f"{B}/folder?parentType=folder&parentId={ROOT_FOLDER}&limit=0")
def fetch(p):
    items = get(f"{B}/item?folderId={p['_id']}&limit=0")
    d = os.path.join(OUT, p["name"]); os.makedirs(d, exist_ok=True)
    k = int(p["name"][-4:])
    for it in items:
        n = it["name"]
        want = n.startswith("Info_") or n.endswith("_ED.nii.gz") or (k <= N_CINE and n.endswith("4CH_half_sequence.nii.gz"))
        dst = os.path.join(d, n)
        if want and not os.path.exists(dst):
            urllib.request.urlretrieve(f"{B}/item/{it['_id']}/download", dst)
    return p["name"]
with ThreadPoolExecutor(8) as ex:
    done = list(ex.map(fetch, pats))
print(len(done), "patients")
