"""SonoGuide command-line interface.

  sonoguide serve [--host 127.0.0.1 --port 8765]     research workstation UI
  sonoguide analyze <file|dir|igtl://host:port> [--out result.json] [--max-frames N]
  sonoguide info <file>                              acquisition metadata with provenance
"""
import argparse
import json
import sys

from . import RESEARCH_USE_NOTICE


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sonoguide", description=RESEARCH_USE_NOTICE)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("serve"); s.add_argument("--host", default="127.0.0.1"); s.add_argument("--port", type=int, default=8765)
    a = sub.add_parser("analyze"); a.add_argument("source"); a.add_argument("--out"); a.add_argument("--max-frames", type=int)
    a.add_argument("--backend", default="torch", choices=["torch", "onnx"])
    i = sub.add_parser("info"); i.add_argument("source")
    args = ap.parse_args(argv)
    if args.cmd == "serve":
        from .app.server import main as serve
        print(f"SonoGuide workstation on http://{args.host}:{args.port}\n{RESEARCH_USE_NOTICE}")
        serve(args.host, args.port)
    elif args.cmd == "info":
        from .ingest import open_source
        print(json.dumps(open_source(args.source).describe(), indent=1, default=str))
    elif args.cmd == "analyze":
        from .ingest import open_source
        from .pipeline import AnalysisEngine
        src = open_source(args.source)
        eng = AnalysisEngine(backend=args.backend)
        sp = src.metadata.pixel_spacing
        px = float(sp.value[0]) if sp.is_known and sp.value else None
        res = []
        for k, f in enumerate(src.frames()):
            if args.max_frames and k >= args.max_frames:
                break
            r = eng.process(f, px)
            res.append(r)
            g = r["guidance"]["messages"][0]
            print(f"frame {f.index:5d}  view={(r.get('view') or {}).get('top_plane', '-'):16s} "
                  f"P(TT)={r['temporal']['target_prob']:.2f} acquired={r['temporal']['acquired']!s:5s} "
                  f"abstain={r['reliability']['abstain']!s:5s} | {g['text'][:70]}", file=sys.stderr)
        if args.out:
            from .app.server import _jsonable
            json.dump(_jsonable({"source": src.describe(), "frames": res}), open(args.out, "w"), indent=1)


if __name__ == "__main__":
    main()
