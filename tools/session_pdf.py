"""Convert a session markdown file to an RTL PDF for writing on a tablet.

Usage: python -P tools/session_pdf.py <session.md> [out.pdf]

Every "✏️ התשובה שלי" heading gets a lined blank area for handwriting.
Math is rendered with KaTeX (CDN, needs internet) and printed with Edge headless.
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import markdown

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

CSS = """
@page { size: A4; margin: 16mm 14mm; }
body { direction: rtl; font-family: 'Segoe UI', Arial, sans-serif; font-size: 13pt;
       line-height: 1.55; color: #1d1d1f; }
h1 { font-size: 20pt; border-bottom: 2px solid #444; padding-bottom: 4px; }
h2 { font-size: 16pt; margin-top: 18px; border-bottom: 1px solid #bbb; }
h3 { font-size: 14pt; margin-top: 14px; }
h4 { font-size: 13pt; color: #8a3b00; }
table { border-collapse: collapse; margin: 8px 0; }
th, td { border: 1px solid #999; padding: 4px 10px; text-align: center; }
th { background: #eee; }
code, pre { direction: ltr; unicode-bidi: embed; font-family: Consolas, monospace; }
pre { background: #f4f4f4; padding: 8px; text-align: left; white-space: pre-wrap; }
.katex-display { direction: ltr; }
.katex { direction: ltr; unicode-bidi: isolate; }
hr { border: none; border-top: 1px dashed #aaa; margin: 14px 0; }
.write { height: 120mm; border: 1px solid #c8c8c8; border-radius: 4px;
         background-image: repeating-linear-gradient(to bottom, transparent 0, transparent 9.5mm,
                            #dcdcdc 9.5mm, #dcdcdc 10mm); break-inside: avoid; }
"""

HEAD = """<!DOCTYPE html><html lang="he" dir="rtl"><head><meta charset="utf-8">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css">
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js"></script>
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js"
 onload="renderMathInElement(document.body,{delimiters:[{left:'$$',right:'$$',display:true},{left:'$',right:'$',display:false}]})"></script>
<style>%s</style></head><body>
"""


def to_html(md_text: str) -> str:
    # Protect math from the markdown parser.
    store = []

    def keep(m):
        store.append(m.group(0))
        return f"MATHX{len(store) - 1}X"

    text = re.sub(r"\$\$.+?\$\$", keep, md_text, flags=re.S)
    text = re.sub(r"(?<!\\)\$[^$\n]+?\$", keep, text)
    # Python-Markdown needs a blank line before a list that follows a paragraph.
    text = re.sub(r"(?m)^(?![ \t]*(?:[-*]|\d+\.)\s)(\S.*)\n(?=[ \t]*(?:[-*]|\d+\.)\s)", r"\1\n\n", text)
    body = markdown.markdown(text, extensions=["tables", "fenced_code"])
    body = re.sub(r"MATHX(\d+)X", lambda m: store[int(m.group(1))]
                  .replace("&", "&amp;").replace("<", "&lt;"), body)
    # Writing area after every answer heading.
    body = re.sub(r"(<h\d>[^<]*התשובה שלי[^<]*</h\d>)", r'\1<div class="write"></div>', body)
    return HEAD % CSS + body + "</body></html>"


def main():
    src = Path(sys.argv[1]).resolve()
    out = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else src.with_suffix(".pdf")
    with tempfile.TemporaryDirectory() as tmp:
        html = Path(tmp) / "page.html"
        html.write_text(to_html(src.read_text(encoding="utf-8")), encoding="utf-8")
        subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        "--virtual-time-budget=8000", f"--print-to-pdf={out}", html.as_uri()],
                       check=True, capture_output=True)
    sys.stdout.buffer.write((str(out) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()
