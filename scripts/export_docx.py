"""Export paper/*.md to Word (.docx) with macOS textutil (no extra dependencies).

    uv run python scripts/export_docx.py     # -> paper/manuscript.docx, paper/ODD_abm.docx, paper/supplement_tables.docx

Handles the Markdown used in the paper: headings, paragraphs, bullet and numbered lists, pipe
tables, bold, italics and inline code. Figures are submitted separately (paper/figures/).
"""

import html
import re
import subprocess
import sys
from pathlib import Path

PAPER = Path(__file__).resolve().parents[1] / "paper"


def inline(s: str) -> str:
    s = html.escape(s, quote=False)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<![A-Za-z*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<i>\1</i>", s)
    return s


def to_html(md: str) -> str:
    out, lines, i = [], md.splitlines(), 0
    while i < len(lines):
        ln = lines[i]
        if not ln.strip() or ln.strip() == "---":
            i += 1
            continue
        if m := re.match(r"(#{1,6})\s+(.*)", ln):
            n = len(m.group(1))
            out.append(f"<h{n}>{inline(m.group(2))}</h{n}>")
            i += 1
        elif ln.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-+:?", c) for c in cells):
                    rows.append(cells)
                i += 1
            body = "".join("<tr>" + "".join(f"<{'th' if r == 0 else 'td'}>{inline(c)}</{'th' if r == 0 else 'td'}>"
                                              for c in row) + "</tr>" for r, row in enumerate(rows))
            out.append(f'<table border="1" cellpadding="3" style="border-collapse:collapse;font-size:9pt">{body}</table>')
        elif re.match(r"\s*([-*]|\d+\.)\s+", ln):
            tag = "ol" if re.match(r"\s*\d+\.", ln) else "ul"
            items = []
            while i < len(lines) and re.match(r"\s*([-*]|\d+\.)\s+", lines[i]):
                items.append(re.sub(r"\s*([-*]|\d+\.)\s+", "", lines[i], count=1))
                i += 1
            out.append(f"<{tag}>" + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>")
        else:
            para = []
            while i < len(lines) and lines[i].strip() and not re.match(r"(#|\||\s*([-*]|\d+\.)\s)", lines[i]):
                para.append(lines[i].strip())
                i += 1
            out.append(f"<p>{inline(' '.join(para))}</p>")
    style = "body{font-family:'Times New Roman';font-size:12pt;line-height:2} h1{font-size:16pt} h2{font-size:14pt} h3{font-size:12pt}"
    return f"<html><head><meta charset='utf-8'><style>{style}</style></head><body>{''.join(out)}</body></html>"


def main() -> None:
    if sys.platform != "darwin":
        sys.exit("textutil is macOS-only; use pandoc elsewhere")
    for name in ("manuscript", "ODD_abm", "supplement_tables", "cover_letter"):
        src = PAPER / f"{name}.md"
        tmp = PAPER / f".{name}.html"
        tmp.write_text(to_html(src.read_text()))
        subprocess.run(["textutil", "-convert", "docx", "-output", str(PAPER / f"{name}.docx"), str(tmp)], check=True)
        tmp.unlink()
        print("wrote", PAPER / f"{name}.docx")


if __name__ == "__main__":
    main()
