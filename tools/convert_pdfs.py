"""Extract the text of the course PDFs into markdown files, one section per page.

Run from the repo root:  python -P tools/convert_pdfs.py
Output: lectures-text/DCNN.md (lectures), lectures-text/exams/*.md (exams and assignments).
Scanned PDFs (no text layer) are listed but produce no text: read them with the Read tool (pages=...).
"""
import pathlib
import pymupdf

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "דחיסת נתונים"
OUT = ROOT / "lectures-text"


def convert(pdf: pathlib.Path, out: pathlib.Path) -> int:
    doc = pymupdf.open(pdf)
    rel = pdf.relative_to(ROOT).as_posix()
    parts = [f"# {pdf.stem}\n\n> טקסט שחולץ אוטומטית מ-`{rel}` ({doc.page_count} עמודים). "
             "נוסחאות וטקסט עברי עלולים להיות משובשים: במקרה של ספק קוראים את העמוד ב-PDF.\n"]
    chars = 0
    for i, page in enumerate(doc, 1):
        text = page.get_text().strip()
        chars += len(text)
        parts.append(f"\n## עמוד {i}\n\n{text}\n")
    if chars < 100:          # scanned PDF without a text layer: nothing useful to write
        return chars
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(parts), encoding="utf-8")
    return chars


def main() -> None:
    for pdf in sorted((SRC / "הרצאות").glob("*.pdf")):
        n = convert(pdf, OUT / f"{pdf.stem}.md")
        print(f"{pdf.name}: {n} chars" + ("  (סרוק, אין טקסט)" if n < 100 else ""))
    for pdf in sorted(SRC.glob("*.pdf")):
        n = convert(pdf, OUT / "exams" / f"{pdf.stem}.md")
        print(f"{pdf.name}: {n} chars" + ("  (סרוק, אין טקסט)" if n < 100 else ""))


if __name__ == "__main__":
    main()
