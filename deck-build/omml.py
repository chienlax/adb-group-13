"""LaTeX to OMML converter for python-pptx decks.

Public API
    split_math(text)                      -> [("text"|"math"|"display", str), ...]
    latex_to_omml(latex, size_pt, color_hex="2D3139", display=False) -> m:oMath element
    math_alternate_content(omath, display=False) -> mc:AlternateContent element
    math_paragraph_xml(latex, size_pt, color_hex="2D3139", display=False) -> str
    add_rich_paragraph_content(p, text, size_pt, color_hex, font="Inter", bold=False, italic=False)

Inline math sits in an a:p as mc:AlternateContent / mc:Choice Requires="a14" / a14:m / m:oMath,
between ordinary a:r runs. Display math is a:p / mc:AlternateContent / a14:m / m:oMathPara / m:oMath
and must be the only content of its paragraph (add_rich_paragraph_content does not enforce this).
"""
import re
from lxml import etree

M = "http://schemas.openxmlformats.org/officeDocument/2006/math"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
MC = "http://schemas.openxmlformats.org/markup-compatibility/2006"
A14 = "http://schemas.microsoft.com/office/drawing/2010/main"
_NS = {"m": M, "a": A}


def _m(tag):
    return "{%s}%s" % (M, tag)


def _a(tag):
    return "{%s}%s" % (A, tag)


# ---------------------------------------------------------------- split_math

def split_math(text):
    """Split text into ("text", s), ("math", latex) and ("display", latex) pieces.

    Rules (as in pandoc): an opening $ is followed by a non-space and not preceded by a letter or
    digit; the next $ must close it (preceded by a non-space, not followed by a digit), otherwise the
    opening $ is text. Backtick code spans are never searched for math. "$4.60 to $2.20" stays text.
    """
    out, buf, i, n = [], [], 0, len(text)

    def flush():
        if buf:
            out.append(("text", "".join(buf)))
            buf.clear()

    while i < n:
        ch = text[i]
        if ch == "`":
            j = text.find("`", i + 1)
            if j >= 0:
                buf.append(text[i:j + 1])
                i = j + 1
                continue
        if ch == "$":
            if text.startswith("$$", i):
                j = text.find("$$", i + 2)
                if j >= 0:
                    flush()
                    out.append(("display", text[i + 2:j].strip()))
                    i = j + 2
                    continue
            elif (i + 1 < n and not text[i + 1].isspace() and text[i + 1] != "$"
                  and (i == 0 or not text[i - 1].isalnum())):
                j = text.find("$", i + 1)
                if (j > 0 and not text[j - 1].isspace() and text[j - 1] != "\\"
                        and (j + 1 == n or not text[j + 1].isdigit())):
                    flush()
                    out.append(("math", text[i + 1:j]))
                    i = j + 1
                    continue
        buf.append(ch)
        i += 1
    flush()
    return out


# ---------------------------------------------------------------- parser

GREEK = {
    "alpha": "α", "beta": "β", "gamma": "γ", "delta": "δ", "epsilon": "ε", "varepsilon": "ε",
    "zeta": "ζ", "eta": "η", "theta": "θ", "iota": "ι", "kappa": "κ", "lambda": "λ", "mu": "μ",
    "nu": "ν", "xi": "ξ", "pi": "π", "rho": "ρ", "sigma": "σ", "tau": "τ", "phi": "φ",
    "varphi": "φ", "chi": "χ", "psi": "ψ", "omega": "ω",
}
GREEK_UP = {
    "Gamma": "Γ", "Delta": "Δ", "Theta": "Θ", "Lambda": "Λ", "Xi": "Ξ", "Pi": "Π", "Sigma": "Σ",
    "Phi": "Φ", "Psi": "Ψ", "Omega": "Ω",
}
SYMBOLS = {
    "cdot": "⋅", "times": "×", "le": "≤", "leq": "≤", "ge": "≥", "geq": "≥", "approx": "≈",
    "mid": "∣", "top": "⊤", "neq": "≠", "ne": "≠", "pm": "±", "infty": "∞", "in": "∈",
    "to": "→", "rightarrow": "→", "ldots": "…", "cdots": "⋯", "sim": "∼", "equiv": "≡",
    ",": " ", ";": " ", ":": " ", " ": " ", "{": "{", "}": "}", "%": "%",
    "$": "$", "&": "&", "_": "_", "|": "∥",
}
RELATIONS = {"le", "leq", "ge", "geq", "approx", "mid", "neq", "ne", "pm", "in", "to",
             "rightarrow", "sim", "equiv"}
FUNCS = {"log", "ln", "exp", "min", "max", "sin", "cos", "tan", "lim", "sup", "inf", "arg", "det"}
NARY = {"sum": "∑", "prod": "∏", "int": "∫"}
BLACKBOARD = {"1": "𝟙", "R": "ℝ", "N": "ℕ", "Z": "ℤ", "Q": "ℚ", "C": "ℂ", "E": "𝔼", "P": "ℙ"}
ACCENTS = {"hat": "̂", "bar": "̄", "tilde": "̃", "vec": "⃗", "dot": "̇"}
CLOSE_OF = {"(": ")", "[": "]", "\\lfloor": "⌋", "\\lceil": "⌉"}
CLOSE_CH = {")": ")", "]": "]", "\\rfloor": "⌋", "\\rceil": "⌉"}
OPEN_CH = {")": "(", "]": "[", "⌋": "⌊", "⌉": "⌈"}
LATEX_OPEN = {"(": "(", "[": "[", "\\lfloor": "⌊", "\\lceil": "⌈", ".": ""}
BIGSIZE = r"(?:big|Big|bigg|Bigg)"
_OPEN_RE = re.compile(r"\\(?:" + BIGSIZE + r"l?|left)\s*(\(|\[|\\lfloor|\\lceil|\.)|(\\lfloor|\\lceil)")
_CLOSE_RE = re.compile(r"\\(?:" + BIGSIZE + r"r?|right)\s*(\)|\]|\\rfloor|\\rceil|\.)|(\)|\]|\\rfloor|\\rceil)")
_NUM_RE = re.compile(r"\d+(?:(?:\{,\}|\.)\d+)*")
_CMD_RE = re.compile(r"\\([a-zA-Z]+|.)")


class _Parser:
    def __init__(self, s):
        self.s, self.i = s, 0

    def ws(self):
        while self.i < len(self.s) and self.s[self.i].isspace():
            self.i += 1

    def closer_at(self):
        m = _CLOSE_RE.match(self.s, self.i)
        if not m:
            return None
        tok = m.group(1) or m.group(2)
        return (CLOSE_CH.get(tok, "."), m.end() - self.i)

    def parse_seq(self, stop=None):
        out = []
        while True:
            self.ws()
            if self.i >= len(self.s):
                break
            c = self.s[self.i]
            if c == "}":
                if stop == "}":
                    break
                self.i += 1
                continue
            cl = self.closer_at()
            if cl:
                if cl[0] == stop:
                    break
                tok = cl[0]
                self.i += cl[1]
                if tok != ".":
                    out.append(("r", tok, False))
                continue
            out.append(self.parse_scripted())
        return out

    def parse_scripted(self):
        atom = self.parse_atom()
        return self.scripts(atom)

    def read_scripts(self):
        sub = sup = None
        while True:
            self.ws()
            if self.i < len(self.s) and self.s[self.i] in "_^":
                c = self.s[self.i]
                self.i += 1
                arg = self.parse_arg()
                if c == "_":
                    sub = arg
                else:
                    sup = arg
            else:
                return sub, sup

    def scripts(self, atom):
        sub, sup = self.read_scripts()
        base = [atom]
        if sub is not None and sup is not None:
            return ("subsup", base, sub, sup)
        if sub is not None:
            return ("sub", base, sub)
        if sup is not None:
            return ("sup", base, sup)
        return atom

    def parse_arg(self):
        self.ws()
        if self.i >= len(self.s):
            return []
        c = self.s[self.i]
        if c == "{":
            self.i += 1
            seq = self.parse_seq("}")
            if self.i < len(self.s):
                self.i += 1
            return seq
        if c.isdigit():
            self.i += 1
            return [("r", c, False)]
        return [self.parse_atom()]

    def raw_group(self):
        self.ws()
        if self.i >= len(self.s) or self.s[self.i] != "{":
            raise ValueError("expected { in %r" % self.s)
        depth, j = 0, self.i
        while j < len(self.s):
            if self.s[j] == "{":
                depth += 1
            elif self.s[j] == "}":
                depth -= 1
                if depth == 0:
                    break
            j += 1
        txt = self.s[self.i + 1:j]
        self.i = j + 1
        return txt

    def parse_body(self):
        """Operand of \\sum or a function: atoms up to a relation, + - , / or a closer."""
        out = []
        while True:
            self.ws()
            if self.i >= len(self.s):
                break
            c = self.s[self.i]
            if c in "=<>+-,/;}" or self.closer_at():
                break
            m = _CMD_RE.match(self.s, self.i)
            if m and m.group(1) in RELATIONS:
                break
            out.append(self.parse_scripted())
        return out

    def parse_atom(self):
        s = self.s
        c = s[self.i]
        if c == "{":
            self.i += 1
            seq = self.parse_seq("}")
            if self.i < len(s):
                self.i += 1
            return ("grp", seq)
        if c.isdigit():
            m = _NUM_RE.match(s, self.i)
            self.i = m.end()
            return ("r", m.group().replace("{,}", ","), False)
        if c.isalpha():
            self.i += 1
            return ("r", c, True)
        mo = _OPEN_RE.match(s, self.i)
        if mo:
            tok = mo.group(1) or mo.group(2)
            self.i = mo.end()
            return self.delimited(tok)
        if c in "([":
            self.i += 1
            return self.delimited(c)
        if c == "\\":
            return self.parse_command()
        self.i += 1
        if c == "," and self.i < len(s) and s[self.i].isspace():
            return ("r", ", ", False)
        return ("r", {"-": "−", "*": "∗"}.get(c, c), False)

    def delimited(self, tok):
        close = CLOSE_OF.get(tok, ".")
        seq = self.parse_seq(close)
        cl = self.closer_at()
        beg = LATEX_OPEN[tok]
        if cl and cl[0] == close:
            self.i += cl[1]
            return ("d", beg, close if close != "." else "", seq)
        return ("grp", [("r", beg, False)] + seq)

    def parse_command(self):
        m = _CMD_RE.match(self.s, self.i)
        name = m.group(1)
        self.i = m.end()
        if name == "text" or name == "mathrm":
            txt = self.raw_group()
            return ("r", txt, False)
        if name == "mathbb":
            txt = self.raw_group().strip()
            return ("r", "".join(BLACKBOARD.get(ch, ch) for ch in txt), False)
        if name == "frac":
            return ("frac", self.parse_arg(), self.parse_arg())
        if name == "sqrt":
            return ("rad", self.parse_arg())
        if name in ACCENTS:
            return ("acc", ACCENTS[name], self.parse_arg())
        if name in NARY:
            sub, sup = self.read_scripts()
            return ("nary", NARY[name], sub, sup, self.parse_body())
        if name in FUNCS:
            sub, sup = self.read_scripts()
            body = self.parse_body()
            nm = ("r", name, False)
            if not body:
                base = [nm]
                if sub is not None and sup is not None:
                    return ("subsup", base, sub, sup)
                if sub is not None:
                    return ("sub", base, sub)
                if sup is not None:
                    return ("sup", base, sup)
                return nm
            if sub is not None and name in ("min", "max", "lim", "sup", "inf"):
                head = [("limlow", [nm], sub)]
            elif sub is not None:
                head = [("sub", [nm], sub)]
            else:
                head = [nm]
            return ("func", head, body)
        if name in GREEK:
            return ("r", GREEK[name], True)
        if name in GREEK_UP:
            return ("r", GREEK_UP[name], False)
        if name in SYMBOLS:
            return ("r", SYMBOLS[name], False)
        raise ValueError("unsupported LaTeX command \\%s in %r" % (name, self.s))


def parse_latex(latex):
    p = _Parser(latex)
    seq = p.parse_seq(None)
    return seq


# ---------------------------------------------------------------- emitter

class _Emitter:
    def __init__(self, size_pt, color_hex, display):
        self.sz = str(int(round(size_pt * 100)))
        self.color = color_hex
        self.display = display

    def rpr(self, italic, tag=None):
        r = etree.Element(_a("rPr"), nsmap=_NS)
        r.set("lang", "en-US")
        r.set("sz", self.sz)
        r.set("i", "1" if italic else "0")
        sf = etree.SubElement(r, _a("solidFill"))
        etree.SubElement(sf, _a("srgbClr")).set("val", self.color)
        for t in ("latin", "cs"):
            e = etree.SubElement(r, _a(t))
            e.set("typeface", "Cambria Math")
            e.set("panose", "02040503050406030204")
            e.set("pitchFamily", "18")
            e.set("charset", "0")
        return r

    def run(self, parent, text, italic):
        r = etree.SubElement(parent, _m("r"))
        if not italic:
            rp = etree.SubElement(r, _m("rPr"))
            etree.SubElement(rp, _m("sty")).set(_m("val"), "p")
        r.append(self.rpr(italic))
        t = etree.SubElement(r, _m("t"))
        t.text = text
        if text != text.strip() or "  " in text:
            t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
        return r

    def struct(self, parent, tag, prtag, props=()):
        el = etree.SubElement(parent, _m(tag))
        pr = etree.SubElement(el, _m(prtag))
        for k, v in props:
            etree.SubElement(pr, _m(k)).set(_m("val"), v)
        cp = etree.SubElement(pr, _m("ctrlPr"))
        cp.append(self.rpr(True))
        return el

    def cont(self, parent, tag, nodes):
        c = etree.SubElement(parent, _m(tag))
        self.nodes(c, nodes)
        return c

    def nodes(self, parent, nodes):
        flat = []
        for n in nodes:
            if n[0] == "grp":
                flat.extend(_flatten(n[1]))
            else:
                flat.append(n)
        pend = None  # merge adjacent runs of the same style
        for n in flat:
            if n[0] == "r":
                if pend and pend[1] == n[2] and pend[2] is not None:
                    pend[0] += n[1]
                    continue
                if pend:
                    self.run(parent, pend[0], pend[1])
                pend = [n[1], n[2], True]
                continue
            if pend:
                self.run(parent, pend[0], pend[1])
                pend = None
            self.node(parent, n)
        if pend:
            self.run(parent, pend[0], pend[1])

    def node(self, parent, n):
        k = n[0]
        if k == "frac":
            f = self.struct(parent, "f", "fPr")
            self.cont(f, "num", n[1])
            self.cont(f, "den", n[2])
        elif k == "sub":
            f = self.struct(parent, "sSub", "sSubPr")
            self.cont(f, "e", n[1])
            self.cont(f, "sub", n[2])
        elif k == "sup":
            f = self.struct(parent, "sSup", "sSupPr")
            self.cont(f, "e", n[1])
            self.cont(f, "sup", n[2])
        elif k == "subsup":
            f = self.struct(parent, "sSubSup", "sSubSupPr")
            self.cont(f, "e", n[1])
            self.cont(f, "sub", n[2])
            self.cont(f, "sup", n[3])
        elif k == "nary":
            props = [("chr", n[1]), ("limLoc", "undOvr" if self.display else "subSup")]
            if n[2] is None:
                props.append(("subHide", "1"))
            if n[3] is None:
                props.append(("supHide", "1"))
            f = self.struct(parent, "nary", "naryPr", props)
            self.cont(f, "sub", n[2] or [])
            self.cont(f, "sup", n[3] or [])
            self.cont(f, "e", n[4])
        elif k == "rad":
            f = self.struct(parent, "rad", "radPr", [("degHide", "1")])
            self.cont(f, "deg", [])
            self.cont(f, "e", n[1])
        elif k == "d":
            props = []
            if n[1] != "(":
                props.append(("begChr", n[1]))
            if n[2] != ")":
                props.append(("endChr", n[2]))
            f = self.struct(parent, "d", "dPr", props)
            self.cont(f, "e", n[3])
        elif k == "acc":
            f = self.struct(parent, "acc", "accPr", [("chr", n[1])])
            self.cont(f, "e", n[2])
        elif k == "func":
            f = self.struct(parent, "func", "funcPr")
            self.cont(f, "fName", n[1])
            self.cont(f, "e", n[2])
        elif k == "limlow":
            f = self.struct(parent, "limLow", "limLowPr")
            self.cont(f, "e", n[1])
            self.cont(f, "lim", n[2])
        else:
            raise ValueError(k)


def _flatten(nodes):
    out = []
    for n in nodes:
        if n[0] == "grp":
            out.extend(_flatten(n[1]))
        else:
            out.append(n)
    return out


def latex_to_omml(latex, size_pt, color_hex="2D3139", display=False):
    """Return an m:oMath element for a LaTeX math string."""
    seq = parse_latex(latex)
    omath = etree.Element(_m("oMath"), nsmap=_NS)
    _Emitter(size_pt, color_hex, display).nodes(omath, seq)
    return omath


# ---------------------------------------------------------------- pptx glue

def math_alternate_content(omath, display=False):
    """Wrap an m:oMath in mc:AlternateContent/mc:Choice/a14:m (m:oMathPara when display)."""
    ac = etree.Element("{%s}AlternateContent" % MC, nsmap={"mc": MC})
    ch = etree.SubElement(ac, "{%s}Choice" % MC, nsmap={"a14": A14})
    ch.set("Requires", "a14")
    a14m = etree.SubElement(ch, "{%s}m" % A14)
    if display:
        para = etree.SubElement(a14m, _m("oMathPara"), nsmap={"m": M})
        para.append(omath)
    else:
        a14m.append(omath)
    return ac


def math_paragraph_xml(latex, size_pt, color_hex="2D3139", display=False):
    """XML string of the mc:AlternateContent element for one equation."""
    ac = math_alternate_content(latex_to_omml(latex, size_pt, color_hex, display), display)
    return etree.tostring(ac, encoding="unicode")


def _append_to_paragraph(p_el, child):
    end = p_el.find(_a("endParaRPr"))
    if end is not None:
        end.addprevious(child)
    else:
        p_el.append(child)


def _add_text_runs(p, text, size_pt, color_hex, font, bold, italic):
    from pptx.dml.color import RGBColor
    from pptx.util import Pt
    for k, piece in enumerate(re.split(r"`([^`]*)`", text)):
        if not piece:
            continue
        r = p.add_run()
        r.text = piece
        f = r.font
        f.size = Pt(size_pt)
        f.name = font
        f.bold = bold
        f.italic = italic
        f.color.rgb = RGBColor.from_string(color_hex)


def add_rich_paragraph_content(p, text, size_pt, color_hex, font="Inter", bold=False, italic=False):
    """Append runs and equations for text with $...$ math and `code` spans to a python-pptx paragraph."""
    for kind, s in split_math(text):
        if kind == "text":
            _add_text_runs(p, s, size_pt, color_hex, font, bold, italic)
        else:
            disp = kind == "display"
            ac = math_alternate_content(latex_to_omml(s, size_pt, color_hex, disp), disp)
            _append_to_paragraph(p._p, ac)
