"""Export paper/*.md to Word (.docx), writing the Office Open XML directly (no extra dependencies).

    uv run python scripts/export_docx.py
    # -> paper/manuscript.docx, ODD_abm.docx, supplement_tables.docx, cover_letter.docx

Handles the Markdown used in the paper: headings, paragraphs, bullet and numbered lists, pipe
tables (as real Word tables), bold, italics, inline code, and LaTeX math ($...$ inline, $$...$$
on its own line for a display equation, optionally numbered with \tag{n}), which becomes native Word
equations via scripts/latex_omml.py. Body text is Times New Roman 12 pt,
double-spaced, as journals usually ask for; tables are single-spaced 9 pt. Figures are submitted
separately (paper/figures/).
"""

import re
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

from latex_omml import omml

PAPER = Path(__file__).resolve().parents[1] / "paper"
FILES = ("manuscript", "ODD_abm", "supplement_tables", "cover_letter")

CONTENT_TYPES = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
<Override PartName="/word/settings.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.settings+xml"/>
</Types>"""
RELS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>"""
DOC_RELS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/settings" Target="settings.xml"/>
</Relationships>"""
# Word 2013+ compatibility, so Word opens the file normally (not in Compatibility Mode, where
# equations cannot be edited).
SETTINGS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:settings xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"
 xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math">
<m:mathPr><m:mathFont m:val="Cambria Math"/><m:dispDef/><m:wrapIndent m:val="1440"/></m:mathPr>
<w:compat><w:compatSetting w:name="compatibilityMode" w:uri="http://schemas.microsoft.com/office/word" w:val="15"/></w:compat>
</w:settings>"""
W = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
     'xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math"')


def _heading(level: int, size: int) -> str:
    return (f'<w:style w:type="paragraph" w:styleId="Heading{level}"><w:name w:val="heading {level}"/>'
            f'<w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/>'
            f'<w:pPr><w:keepNext/><w:spacing w:before="240" w:after="120" w:line="276" w:lineRule="auto"/>'
            f'<w:outlineLvl w:val="{level - 1}"/></w:pPr><w:rPr><w:b/><w:sz w:val="{size}"/></w:rPr></w:style>')


STYLES = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles {W}>
<w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman" w:eastAsia="Times New Roman"/>
<w:sz w:val="24"/><w:lang w:val="en-US"/></w:rPr></w:rPrDefault>
<w:pPrDefault><w:pPr><w:spacing w:after="0" w:line="480" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults>
<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/></w:style>
{_heading(1, 32)}{_heading(2, 28)}{_heading(3, 24)}
<w:style w:type="paragraph" w:styleId="TableText"><w:name w:val="Table Text"/><w:basedOn w:val="Normal"/>
<w:pPr><w:spacing w:before="20" w:after="20" w:line="240" w:lineRule="auto"/></w:pPr><w:rPr><w:sz w:val="18"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="ListPara"><w:name w:val="List Para"/><w:basedOn w:val="Normal"/>
<w:pPr><w:ind w:left="720" w:hanging="360"/></w:pPr></w:style>
<w:style w:type="table" w:styleId="PaperTable"><w:name w:val="Paper Table"/><w:tblPr>
<w:tblBorders><w:top w:val="single" w:sz="8" w:color="000000"/><w:bottom w:val="single" w:sz="8" w:color="000000"/>
<w:insideH w:val="single" w:sz="4" w:color="BFBFBF"/></w:tblBorders>
<w:tblCellMar><w:left w:w="80" w:type="dxa"/><w:right w:w="80" w:type="dxa"/></w:tblCellMar></w:tblPr></w:style>
</w:styles>"""

MATH = re.compile(r"(\$[^$]+\$)")
DISPLAY = re.compile(r"\s*\$\$(.+?)\$\$\s*$")
INLINE = re.compile(r"(\*\*.+?\*\*|`[^`]+`|(?<![A-Za-z*])\*(?!\s).+?(?<!\s)\*(?![\w*]))")


def runs(text: str, bold: bool = False) -> str:
    out = []
    if "$" in text:
        for part in MATH.split(text):
            if part.startswith("$") and part.endswith("$") and len(part) > 2:
                out.append(omml(part[1:-1]))
            elif part:
                out.append(runs(part, bold))
        return "".join(out)
    for part in INLINE.split(text):
        if not part:
            continue
        b, i, code = bold, False, False
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            inner, b = part[2:-2], True
            out.append(runs(inner, bold=True) if "*" in inner else _run(inner, b, False, False))
            continue
        if part.startswith("`") and part.endswith("`"):
            part, code = part[1:-1], True
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            part, i = part[1:-1], True
        out.append(_run(part, b, i, code))
    return "".join(out)


def _run(t: str, b: bool, i: bool, code: bool) -> str:
    props = ("<w:b/>" if b else "") + ("<w:i/>" if i else "") + \
            ('<w:rFonts w:ascii="Courier New" w:hAnsi="Courier New"/><w:sz w:val="20"/>' if code else "")
    rpr = f"<w:rPr>{props}</w:rPr>" if props else ""
    return f'<w:r>{rpr}<w:t xml:space="preserve">{escape(t)}</w:t></w:r>'


def para(text: str, style: str | None = None, bold: bool = False) -> str:
    ppr = f'<w:pPr><w:pStyle w:val="{style}"/></w:pPr>' if style else ""
    return f"<w:p>{ppr}{runs(text, bold)}</w:p>"


def display_math(latex: str) -> str:
    """A display equation. Numbered ones (\\tag{n}) use the usual Word layout: a borderless
    three-column table with the equation centred and its number right-aligned."""
    tag = re.search(r"\\tag\{([^}]*)\}", latex)
    latex = re.sub(r"\\tag\{[^}]*\}", "", latex).strip()
    single = '<w:spacing w:before="120" w:after="120" w:line="240" w:lineRule="auto"/>'
    eq = f'<w:p><w:pPr>{single}</w:pPr><m:oMathPara>{omml(latex)}</m:oMathPara></w:p>'
    if not tag:
        return eq
    cells = [(900, '<w:p/>'), (7560, eq),
             (900, f'<w:p><w:pPr>{single}<w:jc w:val="right"/></w:pPr><w:r><w:t>({tag.group(1)})</w:t></w:r></w:p>')]
    tcs = "".join(f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/><w:vAlign w:val="center"/></w:tcPr>{c}</w:tc>'
                  for w, c in cells)
    none = "".join(f'<w:{s} w:val="nil"/>' for s in ("top", "left", "bottom", "right", "insideH", "insideV"))
    tblpr = (f'<w:tblPr><w:tblW w:w="9360" w:type="dxa"/><w:tblBorders>{none}</w:tblBorders>'
             '<w:tblLayout w:type="fixed"/></w:tblPr>')
    grid = "".join(f'<w:gridCol w:w="{w}"/>' for w, _ in cells)
    return f"<w:tbl>{tblpr}<w:tblGrid>{grid}</w:tblGrid><w:tr>{tcs}</w:tr></w:tbl>"


def table(rows: list[list[str]]) -> str:
    ncol = max(len(r) for r in rows)
    rows = [r + [""] * (ncol - len(r)) for r in rows]
    # Column widths in proportion to content (capped), within 6.5 in of text width.
    weight = [min(max(8, max(len(re.sub(r"[*`]", "", r[c])) for r in rows)), 60) for c in range(ncol)]
    widths = [int(9360 * w / sum(weight)) for w in weight]
    grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)
    body = []
    for r, row in enumerate(rows):
        cells = "".join(
            f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/></w:tcPr>{para(c, "TableText", bold=(r == 0))}</w:tc>'
            for c, w in zip(row, widths))
        hdr = "<w:trPr><w:tblHeader/></w:trPr>" if r == 0 else ""
        body.append(f"<w:tr>{hdr}{cells}</w:tr>")
    borders = ('<w:tblBorders><w:top w:val="single" w:sz="8" w:space="0" w:color="000000"/>'
               '<w:bottom w:val="single" w:sz="8" w:space="0" w:color="000000"/>'
               '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="BFBFBF"/></w:tblBorders>')
    tblpr = (f'<w:tblPr><w:tblStyle w:val="PaperTable"/><w:tblW w:w="9360" w:type="dxa"/>{borders}'
             '<w:tblLayout w:type="fixed"/></w:tblPr>')
    return f"<w:tbl>{tblpr}<w:tblGrid>{grid}</w:tblGrid>{''.join(body)}</w:tbl>" + "<w:p/>"


def to_body(md: str) -> str:
    out, lines, i = [], md.splitlines(), 0
    while i < len(lines):
        ln = lines[i]
        if not ln.strip() or ln.strip() == "---":
            i += 1
            continue
        if m := re.match(r"(#{1,6})\s+(.*)", ln):
            out.append(para(m.group(2), f"Heading{min(len(m.group(1)), 3)}"))
            i += 1
        elif ln.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-+:?", c) for c in cells):
                    rows.append(cells)
                i += 1
            out.append(table(rows))
        elif re.match(r"\s*([-*]|\d+\.)\s+", ln):
            n = 0
            while i < len(lines) and re.match(r"\s*([-*]|\d+\.)\s+", lines[i]):
                m = re.match(r"\s*([-*]|\d+\.)\s+(.*)", lines[i])
                n += 1
                mark = "•" if m.group(1) in "-*" else f"{n}."
                out.append(para(f"{mark}\t{m.group(2)}", "ListPara"))
                i += 1
        elif m := DISPLAY.match(ln):
            out.append(display_math(m.group(1)))
            i += 1
        elif ln.startswith("```"):
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                out.append(f'<w:p>{_run(lines[i], False, False, True)}</w:p>')
                i += 1
            i += 1
        else:
            buf = []
            while i < len(lines) and lines[i].strip() and not re.match(r"(#{1,6}\s|\||\s*([-*]|\d+\.)\s|```|\s*\$\$)", lines[i]):
                buf.append(lines[i].strip())
                i += 1
            out.append(para(" ".join(buf)))
            j = i
            while j < len(lines) and not lines[j].strip():
                j += 1
            if not (j < len(lines) and DISPLAY.match(lines[j])):
                out.append("<w:p/>")  # blank line between paragraphs, but not before an equation
    sect = ('<w:sectPr><w:pgSz w:w="12240" w:h="15840"/><w:pgMar w:top="1440" w:right="1440" w:bottom="1440" '
            'w:left="1440" w:header="720" w:footer="720" w:gutter="0"/></w:sectPr>')
    return f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<w:document {W}><w:body>{"".join(out)}{sect}</w:body></w:document>'


def write_docx(md_path: Path, out: Path) -> None:
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", CONTENT_TYPES)
        z.writestr("_rels/.rels", RELS)
        z.writestr("word/_rels/document.xml.rels", DOC_RELS)
        z.writestr("word/styles.xml", STYLES)
        z.writestr("word/settings.xml", SETTINGS)
        z.writestr("word/document.xml", to_body(md_path.read_text()))


def main() -> None:
    for name in FILES:
        out = PAPER / f"{name}.docx"
        write_docx(PAPER / f"{name}.md", out)
        print("wrote", out)


if __name__ == "__main__":
    main()
