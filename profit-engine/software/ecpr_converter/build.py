"""Build dist/ecpr_converter.html: one self-contained, offline HTML file.

Inlines src/ecpr.js into src/app.html. No network access, no dependencies.
Run:  python3 build.py
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
MARKER = "/*__ECPR_JS__*/"


def main():
    html = (HERE / "src" / "app.html").read_text(encoding="utf-8")
    js = (HERE / "src" / "ecpr.js").read_text(encoding="utf-8")
    if html.count(MARKER) != 1:
        raise SystemExit("build: expected exactly one %s marker in src/app.html" % MARKER)
    if "</script" in js.lower():
        raise SystemExit("build: src/ecpr.js must not contain '</script'")
    out = HERE / "dist" / "ecpr_converter.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(html.replace(MARKER, js), encoding="utf-8")
    print("wrote %s (%d KB)" % (out, len(out.read_bytes()) // 1024))


if __name__ == "__main__":
    main()
