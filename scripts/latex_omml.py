"""Convert the small LaTeX subset used in paper/*.md to Office Math (OMML), so formulas become
native, editable Word equations.

Supported: letters, digits and operators; ^ and _ (with or without braces); \\frac; \\left( \\right)
and \\left[ \\right]; \\text, \\mathrm, \\operatorname; \\exp, \\ln, \\log, \\min, \\max, \\Pr; \\mathbb{E};
Greek letters; \\times \\cdot \\div \\le \\ge \\approx \\sim \\propto \\leftarrow \\to \\mid \\ldots; spacing
commands \\, \\; \\quad \\qquad. Anything else raises ValueError, so an unsupported formula fails
loudly instead of being exported wrong.
"""

import re
from xml.sax.saxutils import escape

GREEK = {n: c for n, c in zip(
    "alpha beta gamma delta epsilon kappa lambda mu rho sigma tau phi omega Delta Gamma Sigma".split(),
    "αβγδεκλμρστφωΔΓΣ")}
SYMBOLS = {"times": "×", "cdot": "·", "div": "÷", "le": "≤", "ge": "≥", "approx": "≈", "sim": "∼",
           "propto": "∝", "leftarrow": "←", "to": "→", "ldots": "…", "mid": "∣", "infty": "∞", "in": "∈"}
SPACES = {",": " ", ";": " ", "quad": " ", "qquad": "  ", " ": " "}
FUNCS = {"exp", "ln", "log", "min", "max", "Pr"}
TOKEN = re.compile(r"\\[A-Za-z]+|\\.|[{}^_]|\s+|.")


def _r(text: str, style: str = "math") -> str:
    """One math run. style: 'math' (italic letters), 'up' (upright math) or 'text' (document font)."""
    if style == "text":
        return f'<m:r><m:rPr><m:nor/></m:rPr><m:t xml:space="preserve">{escape(text)}</m:t></m:r>'
    sty = '<m:rPr><m:sty m:val="p"/></m:rPr>' if style == "up" else ""
    font = '<w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/></w:rPr>'
    return f'<m:r>{sty}{font}<m:t xml:space="preserve">{escape(text)}</m:t></m:r>'


class _Parser:
    def __init__(self, src: str):
        self.toks = TOKEN.findall(src)
        self.i = 0

    def peek(self):
        return self.toks[self.i] if self.i < len(self.toks) else None

    def take(self):
        t = self.peek()
        self.i += 1
        return t

    def raw_group(self) -> str:
        """The literal contents of a {...} argument (for \\text and friends)."""
        if self.take() != "{":
            raise ValueError("expected {")
        depth, out = 1, []
        while True:
            t = self.take()
            if t is None:
                raise ValueError("unclosed {")
            depth += (t == "{") - (t == "}")
            if depth == 0:
                return "".join(out)
            out.append(t)

    def arg(self) -> str:
        """A {group} or a single atom, as OMML."""
        if self.peek() == "{":
            self.take()
            return self.seq("}")
        return self.atom()

    def seq(self, stop: str | None = None) -> str:
        out = []
        while (t := self.peek()) is not None and t != stop:
            if t.isspace():
                self.take()
                continue
            if t == "\\right":
                break
            out.append(self.scripted())
        if stop:
            self.take()
        return "".join(out)

    def scripted(self) -> str:
        base = self.atom()
        sub = sup = None
        while self.peek() in ("^", "_"):
            if self.take() == "^":
                sup = self.arg()
            else:
                sub = self.arg()
        if sub is not None and sup is not None:
            return f"<m:sSubSup><m:e>{base}</m:e><m:sub>{sub}</m:sub><m:sup>{sup}</m:sup></m:sSubSup>"
        if sup is not None:
            return f"<m:sSup><m:e>{base}</m:e><m:sup>{sup}</m:sup></m:sSup>"
        if sub is not None:
            return f"<m:sSub><m:e>{base}</m:e><m:sub>{sub}</m:sub></m:sSub>"
        return base

    def atom(self) -> str:
        t = self.take()
        if t is None:
            raise ValueError("unexpected end of formula")
        if t == "{":
            return self.seq("}")
        if not t.startswith("\\"):
            if t in "}^_":
                raise ValueError(f"unexpected {t!r}")
            if t == "-":
                return _r("−")
            return _r(t, "up" if not t.isalpha() else "math")
        name = t[1:]
        if name in GREEK:  # capital Greek is upright, lower-case italic (ISO convention)
            return _r(GREEK[name], "up" if name[0].isupper() else "math")
        if name in SYMBOLS:
            return _r(SYMBOLS[name])
        if name in SPACES:
            return _r(SPACES[name], "up")
        if name in FUNCS:
            return _r(name, "up")
        if name == "frac":
            num, den = self.arg(), self.arg()
            return f"<m:f><m:num>{num}</m:num><m:den>{den}</m:den></m:f>"
        if name == "text":
            return _r(self.raw_group(), "text")
        if name in ("mathrm", "operatorname"):
            return _r(self.raw_group(), "up")
        if name == "mathbb":
            letter = self.raw_group()
            return _r({"E": "𝔼", "R": "ℝ", "N": "ℕ"}[letter], "up")
        if name == "left":
            opening = self.take()
            inner = self.seq()
            if self.take() != "\\right":
                raise ValueError("\\left without \\right")
            closing = self.take()
            pr = f'<m:dPr><m:begChr m:val="{escape(opening)}"/><m:endChr m:val="{escape(closing)}"/></m:dPr>'
            return f"<m:d>{pr}<m:e>{inner}</m:e></m:d>"
        raise ValueError(f"unsupported LaTeX command {t}")


def omml(latex: str) -> str:
    """LaTeX (no $ delimiters) -> an <m:oMath> element."""
    p = _Parser(latex)
    body = p.seq()
    if p.peek() is not None:
        raise ValueError(f"trailing {p.peek()!r} in {latex!r}")
    return f"<m:oMath>{body}</m:oMath>"
