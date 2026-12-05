"""Build dist/atlas_workbench.html: one self-contained file (no server, no internet needed).

Funder list: research/L_atlas/funders.csv in the Profit Engine tree, or data/funders.csv here (takes priority).
Run:  python3 build.py   (fails if no funders are found; --allow-empty overrides)"""
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CANDIDATES = [HERE / "data" / "funders.csv", HERE.parents[1] / "research" / "L_atlas" / "funders.csv"]


def load_funders():
    for p in CANDIDATES:
        if p.exists():
            with open(p, newline="") as f:
                rows = [{k: None if (v is None or v.strip().lower() in ("", "null", "none", "n/a")) else v.strip() for k, v in r.items()} for r in csv.DictReader(f)]
            rows = [r for r in rows if r.get("name")]
            retrieved = sorted({r.get("retrieved") or "" for r in rows} - {""})
            return rows, {"source": p.name, "retrieved": ", ".join(retrieved[-1:]) or "unknown"}
    return [], {"source": "none", "retrieved": ""}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    html = (HERE / "src" / "app.html").read_text()
    funders, meta = load_funders()
    if not funders and "--allow-empty" not in argv:
        # audit N-7: never ship a Workbench with an empty funder list by accident
        print("error: no funders loaded. Looked for:\n  " + "\n  ".join(str(p) for p in CANDIDATES) +
              "\nCopy funders.csv to data/funders.csv, or pass --allow-empty to build without funders.", file=sys.stderr)
        return 1
    safe = lambda o: json.dumps(o).replace("</", "<\\/")
    html = (html.replace("/*FINANCE*/", (HERE / "src" / "finance.js").read_text())
                .replace("/*SIMULATOR*/", (HERE / "src" / "simulator.js").read_text())
                .replace("/*FUNDERLIB*/", (HERE / "src" / "funders.js").read_text())
                .replace("/*PIPELINELIB*/", (HERE / "src" / "pipeline.js").read_text())
                .replace("/*FUNDERS*/", safe(funders)).replace("/*FUNDERS_META*/", safe(meta)))
    out = HERE / "dist" / "atlas_workbench.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(html)
    print(f"wrote {out} ({len(html) // 1024} KB, {len(funders)} funders)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
