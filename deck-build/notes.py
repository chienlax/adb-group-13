"""Speaker-notes extractor of the lecture deck.

extract_notes(slide_content_path, main_content_path) -> {slide number: notes text}

The Notes field of each slide block in slide-content.md names a range of the
backbone (main-content.md) by section and by its first and last words. The
range is cut from the cleaned narration of that section.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------- cleaning

SYMBOLS = {
    "cdot": "·", "times": "×", "le": "≤", "leq": "≤", "ge": "≥", "geq": "≥",
    "ne": "≠", "neq": "≠", "theta": "θ", "tau": "τ", "pm": "±", "approx": "≈",
    "sim": "∼", "to": "→", "rightarrow": "→", "infty": "∞", "sum": "Σ",
    "lfloor": "⌊", "rfloor": "⌋", "lceil": "⌈", "rceil": "⌉", "mid": "|",
    "max": "max", "min": "min", "log": "log", "bmod": " mod ", "mod": " mod ",
    "ldots": "...", "dots": "...", "alpha": "α", "mu": "μ", "sigma": "σ",
    "left": "", "right": "", "big": "", "Big": "", "bigg": "", "Bigg": "",
    ",": "", ";": " ", " ": " ", "!": "", "quad": " ",
}
SUP = str.maketrans("0123456789-+n", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺ⁿ")
SUP_OK = set("0123456789-+n")
UNKNOWN = set()


def _group(s, i):
    """Return (content, next index) of the {...} group or single token at i."""
    while i < len(s) and s[i] == " ":
        i += 1
    if i >= len(s):
        return "", i
    if s[i] == "{":
        depth, j = 1, i + 1
        while j < len(s) and depth:
            depth += {"{": 1, "}": -1}.get(s[j], 0)
            j += 1
        return s[i + 1:j - 1], j
    if s[i] == "\\":
        m = re.match(r"\\([A-Za-z]+|.)", s[i:])
        return m.group(0), i + len(m.group(0))
    m = re.match(r"[A-Za-z0-9.]+", s[i:])
    if m and s[i].isdigit():
        return m.group(0), i + len(m.group(0))
    return s[i], i + 1


def _wrap(a):
    return "(" + a + ")" if re.search(r"\s", a) else a


def conv(s):
    out, i = [], 0
    while i < len(s):
        c = s[i]
        if c == "\\":
            m = re.match(r"\\([A-Za-z]+|.)", s[i:])
            name = m.group(1)
            i += len(m.group(0))
            if name == "text":
                a, i = _group(s, i)
                out.append(a)
            elif name == "mathbb":
                a, i = _group(s, i)
                out.append(a)
            elif name == "frac":
                a, i = _group(s, i)
                b, i = _group(s, i)
                out.append(_wrap(conv(a)) + "/" + _wrap(conv(b)))
            elif name == "sqrt":
                a, i = _group(s, i)
                a = conv(a)
                out.append("√" + (a if re.fullmatch(r"[\w.]+", a) else "(" + a + ")"))
            elif name == "hat":
                a, i = _group(s, i)
                out.append(conv(a) + "̂")
            elif name in SYMBOLS:
                out.append(SYMBOLS[name])
            else:
                UNKNOWN.add(name)
                out.append("\\" + name)
        elif c in "_^":
            a, i = _group(s, i + 1)
            a = conv(a)
            if c == "^" and a and all(ch in SUP_OK for ch in a):
                out.append(a.translate(SUP))
            else:
                out.append(c + (a if re.fullmatch(r"[\w.]+", a) else "(" + a + ")"))
        elif c == "{":
            a, i = _group(s, i)
            out.append(conv(a))
        else:
            out.append(c)
            i += 1
    r = "".join(out)
    r = re.sub(r"([⌊⌈(\[]) +", r"\1", r)
    r = re.sub(r" +([⌋⌉)\]])", r"\1", r)
    return re.sub(r" {2,}", " ", r).strip()


MONEY = re.compile(r"\$(?=\d[\d,]*(?:\.\d+)?(?:[\s,.);:`]|$))(?!\d[\d,]*(?:\.\d+)?\s*[\\=+*/^<>-])")


def clean(text):
    """Strip markdown markup and turn inline LaTeX into plain Unicode."""
    t = re.sub(r"(?<=US)\$", "\x01", text)
    t = MONEY.sub("\x01", t)
    t = re.sub(r"\$\$(.+?)\$\$", lambda m: conv(m.group(1)), t, flags=re.S)
    t = re.sub(r"\$([^$\n]+?)\$", lambda m: conv(m.group(1)), t)
    t = t.replace("\x01", "$")
    t = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", t)
    t = re.sub(r"\*\*(.+?)\*\*", r"\1", t)
    t = re.sub(r"(?<![\w*])\*([^*\n]+)\*(?![\w*])", r"\1", t)
    t = t.replace("`", "")
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r" *\n *", "\n", t)
    return t.strip()


# ---------------------------------------------------------------- backbone

CAPTION = re.compile(r"^Table \d+\.( [^\n]*\.)?$")       # a caption paragraph: "Table N." or "Table N. <one line>."


def narration_blocks(raw_blocks):
    """Keep the narration paragraphs; leave out tables, blockquotes (figure,
    check, Read after the video, slide body), bullet lists, answer and
    discussion headings, table credit lines and the source line."""
    keep = []
    for b in raw_blocks:
        b = b.strip()
        if (not b or b[0] in "|>" or b.startswith("- ") or b == "---"
                or b.startswith("**Answers to the checks")
                or b.startswith("**Questions for the discussion")
                or b.startswith("*Source") or b.startswith("<!--")
                or CAPTION.match(b)):
            continue
        keep.append(b)
    return keep


def parse_backbone(main_text):
    """Return dict: units {key: {takeaway, paras, raw, readafter}},
    openings {part: [paras]}, checks {n: text}, answers {n: text},
    quiz_q {n: text}, quiz_a {n: text}."""
    lines = main_text.split("\n")
    # stop at the appendix
    end = next(i for i, l in enumerate(lines) if l.startswith("## Foundations appendix"))
    lines = lines[:end]
    sections = []  # (kind, key, title, [lines])
    for l in lines:
        if l.startswith("### "):
            title = l[4:].strip()
            sections.append(["unit", title.split()[0], title, []])
        elif l.startswith("## "):
            title = l[3:].strip()
            m = re.match(r"(\d+)\.", title)
            sections.append(["part", m.group(1) if m else None, title, []])
        elif sections:
            sections[-1][3].append(l)

    units, openings = {}, {}
    checks, answers = {}, {}
    quiz_q, quiz_a = {}, {}
    for kind, key, title, body in sections:
        txt = "\n".join(body)
        txt = txt.split("\n---\n")[0]
        for m in re.finditer(r"^> \*\*Check Q(\d+)\.\*\* (.+(?:\n>.*)*)", txt, re.M):
            checks[int(m.group(1))] = clean(" ".join(
                x.lstrip("> ").strip() for x in m.group(2).split("\n")))
        for m in re.finditer(r"^- \*\*Q(\d+)\.\*\* (.+)$", txt, re.M):
            answers[int(m.group(1))] = clean(m.group(2))
        blocks = re.split(r"\n\s*\n", txt)
        if kind == "part":
            paras = narration_blocks([b for b in blocks if not re.match(r"\d+\. \*\*", b.strip())])
            openings[key] = [clean(p) for p in paras]
            if key == "6":
                quiz_q = _items(txt)
        elif key == "Quiz":
            quiz_a = _items(txt)
        else:
            tk = ""
            rest = []
            for b in blocks:
                if b.strip().startswith("**Takeaway:**"):
                    tk = clean(b.strip()[len("**Takeaway:**"):])
                else:
                    rest.append(b)
            units[key] = dict(
                title=title, takeaway=tk,
                paras=[clean(p) for p in narration_blocks(rest)],
                readafter="read after the video" in title)
    return dict(units=units, openings=openings, checks=checks, answers=answers,
                quiz_q=quiz_q, quiz_a=quiz_a)


def _items(txt):
    """Numbered list items of the quiz; options of a question each on a line."""
    items = {}
    cur = None
    for l in txt.split("\n"):
        m = re.match(r"(\d+)\. (.*)", l)
        if m:
            cur = int(m.group(1))
            items[cur] = [m.group(2)]
        elif cur and l.startswith("   "):
            items[cur].append(l.strip())
        elif l.strip() == "":
            cur = None if cur and False else cur
    out = {}
    for n, ls in items.items():
        lines = []
        for x in ls:
            if re.match(r"A\. .*\bB\. ", x):  # options on one line
                lines += re.split(r"(?<=\.)\s+(?=[B-D]\. )", x)
            else:
                lines.append(x)
        out[n] = clean("\n".join(lines))
    return out


def unit_text(u):
    """Takeaway and narration paragraphs of a unit, joined by blank lines."""
    return "\n\n".join(([u["takeaway"]] if u["takeaway"] else []) + u["paras"])


# ------------------------------------------------------------------ slides

def parse_slides(path):
    slides = []
    cur = None
    for l in Path(path).read_text(encoding="utf-8").split("\n"):
        m = re.match(r"### Slide (\d+) · (\S+) · (.+)$", l)
        if m:
            cur = dict(num=int(m.group(1)), id=m.group(2), layout=m.group(3), notes=None)
            slides.append(cur)
        elif cur and cur["notes"] is None and l.startswith("- **Notes:** "):
            cur["notes"] = l[len("- **Notes:** "):].strip()
    return slides


def quotes_of(field):
    return [a or b for a, b in re.findall(r'"([^"]*)"|\'([^\']*)\'', field)]


# Special cases keyed by slide number.
#   end: end phrase of the range, where the quotes of the Notes field cannot give it
#   para_end: the range runs to the end of the paragraph that holds the end phrase
SPECIAL = {
    23: dict(end='an entirely new research direction".'),
    34: dict(para_end=True),
}


def cut(text, num, field, takeaway_len=0):
    q = quotes_of(field)
    sp = SPECIAL.get(num, {})
    start = clean(q[0])
    end = clean(sp.get("end", q[1]))
    a = text.find(start)
    if a < 0:
        raise ValueError(f"slide {num}: start phrase not found: {start!r}")
    b = text.find(end, a)
    if b < 0:
        raise ValueError(f"slide {num}: end phrase not found: {end!r}")
    if sp.get("para_end"):
        nl = text.find("\n\n", b)
        return a, len(text) if nl < 0 else nl
    return a, b + len(end)


def slide_notes(s, bb):
    num, sid, field = s["num"], s["id"], s["notes"]
    if field is None:
        raise ValueError(f"slide {num}: no Notes field")
    if field.startswith("None"):
        return ""
    m = re.fullmatch(r"Q(\d)", sid)
    if m:
        return bb["checks"][int(m.group(1))] + "\n\nPause the video and answer."
    m = re.fullmatch(r"A(\d)", sid)
    if m:
        return bb["answers"][int(m.group(1))]
    m = re.fullmatch(r"(QZA?)(\d)", sid)
    if m:
        src = bb["quiz_a" if m.group(1) == "QZA" else "quiz_q"]
        k = int(m.group(2))
        return "\n\n".join(src[n] for n in (2 * k - 1, 2 * k))
    m = re.fullmatch(r"D(\d)", sid)
    if m:
        text = "\n\n".join(bb["openings"][m.group(1)])
        a, b = cut(text, num, field)
        return text[a:b]
    m = re.fullmatch(r"(\d+\.\d+[ab]?)(-\d+)?", sid)
    if m:
        u = bb["units"][m.group(1)]
        text = unit_text(u)
        a, b = cut(text, num, field)
        out = text[a:b]
        if not m.group(2) and u["takeaway"] and a > 0:
            out = u["takeaway"] + "\n\n" + out
        return out
    raise ValueError(f"slide {num}: id {sid} not handled but Notes field is {field!r}")


def extract_notes(slide_content_path, main_content_path):
    bb = parse_backbone(Path(main_content_path).read_text(encoding="utf-8"))
    slides = parse_slides(slide_content_path)
    notes = {s["num"]: slide_notes(s, bb) for s in slides}
    assert sorted(notes) == list(range(1, 119)), "slide numbers are not 1..118"
    for s in slides:
        if not s["notes"].startswith("None") and not notes[s["num"]]:
            raise ValueError(f"slide {s['num']}: empty notes")
    return notes


if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    notes = extract_notes(ROOT / "slide-content.md", ROOT / "main-content.md")
    (here / "notes.json").write_text(
        json.dumps(notes, ensure_ascii=False, indent=1), encoding="utf-8")
    if UNKNOWN:
        print("unknown LaTeX commands:", sorted(UNKNOWN), file=sys.stderr)
    print(sum(1 for v in notes.values() if v), "of", len(notes), "slides with notes")
