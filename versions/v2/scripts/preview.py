#!/usr/bin/env python3
"""Local preview: renders README.md with GitHub's own Markdown API and serves it.

  python scripts/preview.py        -> http://localhost:8787/preview.html
Needs the GitHub CLI (`gh`) logged in. Toggle light/dark with your OS/browser theme.
"""
import functools
import http.server
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PORT = 8787


def render() -> None:
    body = json.dumps({"text": (ROOT / "README.md").read_text(encoding="utf-8"), "mode": "gfm",
                       "context": "itsmeradiant/itsmeradiant"})
    html = subprocess.run(["gh", "api", "markdown", "--input", "-"], input=body, capture_output=True,
                          text=True, encoding="utf-8", check=True).stdout
    page = f"""<!doctype html><html><head><meta charset="utf-8"><title>README preview</title>
<meta name="color-scheme" content="light dark"><meta name="viewport" content="width=device-width,initial-scale=1"><style>img{{max-width:100%;height:auto}}</style>
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/github-markdown-css/5.8.1/github-markdown.min.css">
<style>body{{margin:0;background:#fff}} @media (prefers-color-scheme:dark){{body{{background:#0d1117}}}}
.wrap{{max-width:1012px;margin:32px auto;padding:0 12px}} @media (max-width:600px){{.markdown-body{{padding:16px!important}}}}
.markdown-body{{box-sizing:border-box;border:1px solid #d0d7de;border-radius:6px;padding:32px}}
@media (prefers-color-scheme:dark){{.markdown-body{{border-color:#30363d}}}}</style></head>
<body><div class="wrap"><article class="markdown-body">{html}</article></div></body></html>"""
    (ROOT / "preview.html").write_text(page, encoding="utf-8")


if __name__ == "__main__":
    render()
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
    print(f"http://localhost:{PORT}/preview.html")
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), handler).serve_forever()
