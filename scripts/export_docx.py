"""Export paper/*.md to Word (.docx), writing the Office Open XML directly (no extra dependencies).

    uv run python scripts/export_docx.py
    # -> paper/manuscript.docx, ODD_abm.docx, supplement_tables.docx, supplementary_figures.docx,
    #    cover_letter.docx, and paper/tables/Table1.docx ... (one file per manuscript table)

Layout follows Paleobiology's style guide: Times New Roman 12 pt, double-spaced throughout, 1 in
margins on US Letter, left-aligned, page numbers, continuous line numbers; the title in bold;
primary headings (##) centred bold, secondary headings (###) bold italic, tertiary run-in headings
written as ***Heading.***; Literature Cited with hanging indents. Manuscript tables go to their
own files, with the caption above the table, and their captions are listed after the figure
captions, as the journal asks.

Markdown handled: headings, paragraphs, bullet and numbered lists, pipe tables (as real Word
tables), bold, italics, bold italics, inline code, <sup>…</sup>, \\* (a literal asterisk),
<!-- pagebreak --> (other HTML comments are dropped), and LaTeX math ($...$ inline, $$...$$ on its
own line for a display equation, optionally numbered with \\tag{n}), which becomes native Word
equations via scripts/latex_omml.py.
"""

import re
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

from latex_omml import omml

PAPER = Path(__file__).resolve().parents[1] / "paper"
FILES = ("manuscript", "ODD_abm", "supplement_tables", "supplementary_figures", "cover_letter")
SEPARATE_TABLES = {"manuscript"}  # documents whose tables are submitted as individual files
TABLE_DIR = PAPER / "tables"

CONTENT_TYPES = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
<Override PartName="/word/settings.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.settings+xml"/>
<Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>
</Types>"""
RELS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>"""
DOC_RELS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/settings" Target="settings.xml"/>
<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/>
</Relationships>"""
# Word 2013+ compatibility, so Word opens the file normally (not in Compatibility Mode, where
# equations cannot be edited). No automatic hyphenation (the journal asks for none).
SETTINGS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:settings xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"
 xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math">
<w:autoHyphenation w:val="false"/>
<m:mathPr><m:mathFont m:val="Cambria Math"/><m:dispDef/><m:wrapIndent m:val="1440"/></m:mathPr>
<w:compat><w:compatSetting w:name="compatibilityMode" w:uri="http://schemas.microsoft.com/office/word" w:val="15"/></w:compat>
</w:settings>"""
W = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
     'xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" '
     'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"')
FOOTER = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:ftr {W}><w:p><w:pPr><w:jc w:val="center"/><w:spacing w:line="240" w:lineRule="auto"/></w:pPr>
<w:r><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:instrText xml:space="preserve"> PAGE </w:instrText></w:r>
<w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:t>1</w:t></w:r><w:r><w:fldChar w:fldCharType="end"/></w:r>
</w:p></w:ftr>"""


def _pstyle(sid: str, name: str, ppr: str = "", rpr: str = "", extra: str = "") -> str:
    return (f'<w:style w:type="paragraph" w:styleId="{sid}"><w:name w:val="{name}"/><w:basedOn w:val="Normal"/>'
            f'{extra}<w:pPr>{ppr}</w:pPr><w:rPr>{rpr}</w:rPr></w:style>')


STYLES = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles {W}>
<w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman" w:eastAsia="Times New Roman"/>
<w:sz w:val="24"/><w:lang w:val="en-US"/></w:rPr></w:rPrDefault>
<w:pPrDefault><w:pPr><w:spacing w:after="0" w:line="480" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults>
<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/></w:style>
{_pstyle("Title", "Title", '<w:keepNext/><w:spacing w:after="240"/>', "<w:b/>", '<w:qFormat/>')}
{_pstyle("Heading1", "heading 1", '<w:keepNext/><w:spacing w:before="240"/><w:jc w:val="center"/><w:outlineLvl w:val="0"/>', "<w:b/>", '<w:next w:val="Normal"/><w:qFormat/>')}
{_pstyle("Heading2", "heading 2", '<w:keepNext/><w:spacing w:before="120"/><w:outlineLvl w:val="1"/>', "<w:b/><w:i/>", '<w:next w:val="Normal"/><w:qFormat/>')}
{_pstyle("Heading3", "heading 3", '<w:keepNext/><w:outlineLvl w:val="2"/>', "<w:b/><w:i/>", '<w:next w:val="Normal"/><w:qFormat/>')}
{_pstyle("TableText", "Table Text", '<w:spacing w:before="20" w:after="20" w:line="240" w:lineRule="auto"/><w:suppressLineNumbers/>', '<w:sz w:val="18"/>')}
{_pstyle("ListPara", "List Para", '<w:ind w:left="720" w:hanging="360"/>')}
{_pstyle("Reference", "Reference", '<w:ind w:left="720" w:hanging="720"/>')}
<w:style w:type="table" w:styleId="PaperTable"><w:name w:val="Paper Table"/><w:tblPr>
<w:tblBorders><w:top w:val="single" w:sz="8" w:color="000000"/><w:bottom w:val="single" w:sz="8" w:color="000000"/>
<w:insideH w:val="single" w:sz="4" w:color="BFBFBF"/></w:tblBorders>
<w:tblCellMar><w:left w:w="80" w:type="dxa"/><w:right w:w="80" w:type="dxa"/></w:tblCellMar></w:tblPr></w:style>
</w:styles>"""

MATH = re.compile(r"(\$[^$]+\$)")
DISPLAY = re.compile(r"\s*\$\$(.+?)\$\$\s*$")
INLINE = re.compile(r"(\*\*\*.+?\*\*\*|\*\*.+?\*\*|<sup>.*?</sup>|`[^`]+`|(?<![A-Za-z*\\])\*(?!\s).+?(?<!\s)\*(?![\w*]))")
TABLE_CAPTION = re.compile(r"\*\*Table (\d+)\.\*\*")
PAGEBREAK = '<w:p><w:r><w:br w:type="page"/></w:r></w:p>'


def runs(text: str, bold: bool = False, italic: bool = False) -> str:
    out = []
    if "$" in text:
        for part in MATH.split(text):
            if part.startswith("$") and part.endswith("$") and len(part) > 2:
                out.append(omml(part[1:-1]))
            elif part:
                out.append(runs(part, bold, italic))
        return "".join(out)
    for part in INLINE.split(text):
        if not part:
            continue
        if part.startswith("***") and part.endswith("***") and len(part) > 6:
            out.append(runs(part[3:-3], True, True))
        elif part.startswith("**") and part.endswith("**") and len(part) > 4:
            out.append(runs(part[2:-2], True, italic))
        elif part.startswith("<sup>"):
            out.append(_run(part[5:-6], bold, italic, sup=True))
        elif part.startswith("`") and part.endswith("`"):
            out.append(_run(part[1:-1], bold, italic, code=True))
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            out.append(runs(part[1:-1], bold, True))
        else:
            out.append(_run(part, bold, italic))
    return "".join(out)


def _run(t: str, b: bool = False, i: bool = False, code: bool = False, sup: bool = False) -> str:
    t = t.replace("\\*", "*")
    props = ("<w:b/>" if b else "") + ("<w:i/>" if i else "") + \
            ('<w:rFonts w:ascii="Courier New" w:hAnsi="Courier New"/><w:sz w:val="20"/>' if code else "") + \
            ('<w:vertAlign w:val="superscript"/>' if sup else "")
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


def _read_table(lines: list[str], i: int) -> tuple[list[list[str]], int]:
    rows = []
    while i < len(lines) and lines[i].startswith("|"):
        cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
        if not all(re.fullmatch(r":?-+:?", c) for c in cells):
            rows.append(cells)
        i += 1
    return rows, i


def _next_nonblank(lines: list[str], i: int) -> int:
    while i < len(lines) and not lines[i].strip():
        i += 1
    return i


def to_body(md: str, separate_tables: bool = False) -> tuple[str, dict[int, str]]:
    """Body XML, and (when separate_tables) {table number: table document body XML}."""
    out, tables, lines, i, section = [], {}, md.splitlines(), 0, ""
    while i < len(lines):
        ln = lines[i]
        if not ln.strip() or ln.strip() == "---":
            i += 1
            continue
        if ln.strip() == "<!-- pagebreak -->":
            out.append(PAGEBREAK)
            i += 1
            continue
        if ln.strip().startswith("<!--"):
            while i < len(lines) and "-->" not in lines[i]:
                i += 1
            i += 1
            continue
        if separate_tables and (m := TABLE_CAPTION.match(ln)):
            # caption, table and an optional italic note line -> their own file; caption kept for the list
            j = _next_nonblank(lines, i + 1)
            if j < len(lines) and lines[j].startswith("|"):
                caption = ln.strip()
                rows, k = _read_table(lines, j)
                parts = [para(caption), table(rows)]
                n = _next_nonblank(lines, k)
                if n < len(lines) and re.fullmatch(r"\*[^*].*\*", lines[n].strip()):
                    parts.append(para(lines[n].strip()))
                    k = n + 1
                tables[int(m.group(1))] = "".join(parts)
                i = k
                continue
        if m := re.match(r"(#{1,6})\s+(.*)", ln):
            level = len(m.group(1))
            section = m.group(2).strip()
            out.append(para(section, "Title" if level == 1 else f"Heading{min(level - 1, 3)}"))
            i += 1
        elif ln.startswith("|"):
            rows, i = _read_table(lines, i)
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
                out.append(f'<w:p>{_run(lines[i], code=True)}</w:p>')
                i += 1
            i += 1
        else:
            buf = []
            while i < len(lines) and lines[i].strip() and not re.match(
                    r"(#{1,6}\s|\||\s*([-*]|\d+\.)\s|```|\s*\$\$|<!--)", lines[i]):
                buf.append(lines[i].strip())
                i += 1
            text = " ".join(buf)
            out.append(para(text, "Reference" if section == "Literature Cited" else None))
            j = _next_nonblank(lines, i)
            label = re.fullmatch(r"\*\*[^*]+\*\*", text)  # a bold label line, e.g. **Abstract**
            if not label and not (j < len(lines) and DISPLAY.match(lines[j])):
                out.append("<w:p/>")  # blank line between paragraphs, but not before an equation
    if tables:
        out.append(para("Table Captions", "Heading1"))
        for n in sorted(tables):
            caption = next(ln.strip() for ln in md.splitlines() if TABLE_CAPTION.match(ln) and
                           int(TABLE_CAPTION.match(ln).group(1)) == n)
            out += [para(caption), "<w:p/>"]
    return "".join(out), tables


def _document(body: str, line_numbers: bool = True) -> str:
    lnnum = '<w:lnNumType w:countBy="1" w:restart="continuous"/>' if line_numbers else ""
    sect = ('<w:sectPr><w:footerReference w:type="default" r:id="rId3"/><w:pgSz w:w="12240" w:h="15840"/>'
            '<w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" w:header="720" w:footer="720" '
            f'w:gutter="0"/>{lnnum}</w:sectPr>')
    return f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<w:document {W}><w:body>{body}{sect}</w:body></w:document>'


def write_docx(out: Path, document_xml: str) -> None:
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", CONTENT_TYPES)
        z.writestr("_rels/.rels", RELS)
        z.writestr("word/_rels/document.xml.rels", DOC_RELS)
        z.writestr("word/styles.xml", STYLES)
        z.writestr("word/settings.xml", SETTINGS)
        z.writestr("word/footer1.xml", FOOTER)
        z.writestr("word/document.xml", document_xml)


def main() -> None:
    for name in FILES:
        body, tables = to_body((PAPER / f"{name}.md").read_text(), separate_tables=name in SEPARATE_TABLES)
        out = PAPER / f"{name}.docx"
        write_docx(out, _document(body, line_numbers=name != "cover_letter"))
        print("wrote", out)
        for n, tbody in tables.items():
            TABLE_DIR.mkdir(exist_ok=True)
            tout = TABLE_DIR / f"Table{n}.docx"
            write_docx(tout, _document(tbody, line_numbers=False))
            print("wrote", tout)


if __name__ == "__main__":
    main()
