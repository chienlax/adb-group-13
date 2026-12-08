"""Builds the lecture deck from slide-content.md with python-pptx.

Entry point: `python build.py` writes deck-build/out/deck.pptx (fonts are embedded later by finish.py).
Steps: parse the slide blocks, set up the theme and the title-only layout, lay out each slide by its
layout kind, put the speaker notes of notes.json into each notes field.
"""
import copy
import json
import math
import re
import sys
from pathlib import Path

from fontTools.ttLib import TTFont
from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

HERE = Path(__file__).resolve().parent
DATABASE = HERE.parent
sys.path.insert(0, str(HERE))
import omml  # noqa: E402  LaTeX to Office math, written for this build

INK, MUTED = "2D3139", "8B929C"
LEARNED = "4A6FA5"
CLASSIC, CLASSIC_TINT = "C98B4F", "F5E9DC"
GOOD, GOOD_TINT = "5B9A78", "E2EFE7"
NEUTRAL_FILL, RULE = "F3F4F6", "D5D8DD"
TITLE_FONT, BODY_FONT = "Inter SemiBold", "Inter"

SLIDE_W, SLIDE_H = 13.333, 7.5          # inches
MARGIN_X = 0.45
CONTENT_W = SLIDE_W - 2 * MARGIN_X
TITLE_TOP, TITLE_SIZE = 0.28, 28
CONTENT_BOTTOM = 6.95
FOOTER_TOP = 7.12
LINE_FACTOR = 1.2                       # line height as a multiple of the font size
TABLE_LINE_SPACING = 0.92

# F1 boxes in fractions of the image (x0, y0, x1, y1), measured on F1_dbms_map.png
F1_BOXES = {
    "storage": (0.395, 0.631, 0.605, 0.725),
    "optimizer": (0.395, 0.388, 0.605, 0.482),
    "interface": (0.395, 0.146, 0.605, 0.239),
    "frame": (0.008, 0.011, 0.992, 0.977),
    "badge_bao": (0.031, 0.351, 0.089, 0.395),
    "badge_index": (0.031, 0.594, 0.185, 0.637),
    "badge_bird": (0.904, 0.108, 0.969, 0.152),
}
# diagrams with many small labels: the layout gives them the largest place at either bullet size
DENSE_FIGURES = {"F1_dbms_map", "F2_btree_vs_model", "F6_rmi", "F10_learned_bloom", "F11_explain_analyze",
                 "F14_plan_vectors", "F15_tree_conv", "F16_bao_loop", "F20_integration_map"}
DIVIDER_HIGHLIGHT = {
    "D1": ["storage"], "D2": ["optimizer"], "D3": ["interface"], "D4": ["frame"],
    "D5": ["badge_bao", "badge_index", "badge_bird"],
}
PART_NAMES = {
    "0": "Opening and map", "1": "Learned indexes", "2": "Bao: learned steering of a query optimizer",
    "3": "LLMs as database interfaces", "4": "DBMS-LLM integration strategies", "5": "Synthesis",
    "6": "Final quiz", "7": "Closing",
}


def main():
    """Parse slide-content.md, build every slide, attach notes, save out/deck.pptx."""
    slides = parse_slide_content(DATABASE / "slide-content.md")
    notes = json.loads((HERE / "notes.json").read_text(encoding="utf-8"))
    only = {int(arg) for arg in sys.argv[1:]}   # optional slide numbers for a quick partial build

    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(SLIDE_W), Inches(SLIDE_H)
    set_theme_fonts_and_colors(prs)
    prs.part._element.set("embedTrueTypeFonts", "1")
    layout = prs.slide_layouts[5]                  # "Title Only"
    set_layout_title_style(layout)

    table2 = next(s for s in slides if s["id"] == "3.4-3")["tables"][0]
    specs_by_id = {s["id"]: s for s in slides}
    builders = {
        "Title": build_title_slide, "Outline": build_table_slide, "Divider": build_divider,
        "Figure + bullets": build_figure_bullets, "Figure": build_figure_bullets,
        "Table": build_table_slide, "Table + bullets": build_table_slide,
        "Bullets": build_bullets_slide, "Equation + bullets": build_bullets_slide,
        "Question": build_question, "Answer": build_answer, "Quiz": build_quiz,
        "Closing": build_closing, "Reference": build_reference,
    }
    current_part = "0"
    for spec in slides:
        divider = re.fullmatch(r"D(\d)", spec["id"])
        if divider:
            current_part = divider.group(1)
        spec["part"] = current_part if spec["section"] == "Video section" and spec["number"] > 2 else ""
        if only and spec["number"] not in only:
            continue
        slide = prs.slides.add_slide(layout)
        builders[spec["layout"]](slide, spec, {"table2": table2, "specs_by_id": specs_by_id})
        if spec["layout"] != "Title":
            add_footer(slide, spec)
        note_text = notes.get(str(spec["number"]), "")
        if note_text:
            write_notes(slide, note_text)

    out = HERE / "out"
    out.mkdir(exist_ok=True)
    prs.save(out / "deck.pptx")
    print(f"wrote {out / 'deck.pptx'}: {len(prs.slides)} slides")


def parse_slide_content(path):
    """Return one dict per slide block: number, id, layout, section, title, body, bullets, figure, tables, build_note."""
    text = path.read_text(encoding="utf-8")
    slides = []                       # one dict per slide, in deck order
    section = ""
    for chunk in re.split(r"^(?=## |### Slide )", text, flags=re.M):
        if chunk.startswith("## "):
            section = chunk.splitlines()[0][3:].strip()
            continue
        if not chunk.startswith("### Slide "):
            continue
        lines = chunk.splitlines()
        number, slide_id, layout = [part.strip() for part in lines[0][len("### Slide "):].split("·")]
        fields = {}                   # field name -> list of raw lines (first line without the label)
        current = None
        for line in lines[1:]:
            label_match = re.match(r"^- \*\*(\w[\w ]*):\*\*\s?(.*)$", line)
            if label_match:
                current = label_match.group(1)
                fields[current] = [label_match.group(2)]
            elif current:
                fields[current].append(line)
        body_inline = fields.get("Body", [""])[0].strip()
        bullets = []                  # (level, text)
        for line in fields.get("Body", [])[1:]:
            bullet_match = re.match(r"^( +)- (.*)$", line)
            if bullet_match:
                bullets.append((len(bullet_match.group(1)) // 2, bullet_match.group(2).strip()))
        figure = None
        if "Figure" in fields:
            figure_line = " ".join(fields["Figure"]).strip()
            figure_match = re.match(r"`([^`]+)`,?\s*(.*?)\s*·\s*Credit:\s*\"?(.*?)\"?\s*$", figure_line)
            credit_text = figure_match.group(3).strip()
            figure = {"path": DATABASE / figure_match.group(1), "placement": figure_match.group(2),
                      "credit": "" if credit_text.lower().startswith("none") else credit_text}
        tables, table_label, table_credit = [], "", ""
        if "Table" in fields:
            table_lines = fields["Table"]
            label_match = re.search(r'label "([^"]+)"', table_lines[0])
            table_label = label_match.group(1) if label_match else ""
            credit_match = re.search(r'Credit: "([^"]+)"', table_lines[0])
            if credit_match and not credit_match.group(1).lower().startswith("none"):
                table_credit = credit_match.group(1)
            block = []
            for line in table_lines[1:] + [""]:
                if line.strip().startswith("|"):
                    block.append(line.strip())
                elif block:
                    rows = [[cell.strip() for cell in row.strip("|").split("|")] for row in block
                            if not re.match(r"^\|[-| ]+\|$", row)]
                    tables.append(rows)
                    block = []
        slides.append({
            "number": int(number), "id": slide_id, "layout": layout, "section": section,
            "title": fields["Title"][0].strip(), "body": body_inline, "bullets": bullets,
            "figure": figure, "tables": tables, "table_label": table_label, "table_credit": table_credit,
            "build_note": " ".join(fields.get("Build note", [""])).strip(),
            "presenter": fields.get("Presenter", [""])[0].strip(),
        })
    return slides


def set_theme_fonts_and_colors(prs):
    """Point the theme fonts at Inter and the theme colors at the palette of the figures."""
    from pptx.opc.constants import RELATIONSHIP_TYPE as RT
    ns = {"a": "http://schemas.openxmlformats.org/drawingml/2006/main"}
    colors = {"dk1": INK, "dk2": MUTED, "accent1": LEARNED, "accent2": CLASSIC, "accent3": GOOD,
              "accent4": "B85C5C", "lt2": NEUTRAL_FILL}
    for master in (prs.slide_master, prs.notes_master):
        theme_part = master.part.part_related_by(RT.THEME)
        theme = etree.fromstring(theme_part.blob)
        theme.find(".//a:majorFont/a:latin", ns).set("typeface", TITLE_FONT)
        theme.find(".//a:minorFont/a:latin", ns).set("typeface", BODY_FONT)
        for name, value in colors.items():
            slot = theme.find(f".//a:clrScheme/a:{name}", ns)
            for child in list(slot):
                slot.remove(child)
            etree.SubElement(slot, qn("a:srgbClr")).set("val", value)
        blob = etree.tostring(theme, xml_declaration=True, encoding="UTF-8", standalone=True)
        if hasattr(theme_part, "_element"):            # a theme that python-pptx created is an XML part
            from pptx.oxml import parse_xml
            theme_part._element = parse_xml(blob)
        else:
            theme_part._blob = blob
    for style_name in ("p:titleStyle", "p:bodyStyle", "p:otherStyle"):
        style = prs.slide_master._element.find(f".//{qn(style_name)}")
        for level in style:
            run_props = level.find(qn("a:defRPr"))
            if run_props is not None:
                for tag in ("a:latin", "a:ea", "a:cs"):
                    old = run_props.find(qn(tag))
                    if old is not None:
                        run_props.remove(old)
                etree.SubElement(run_props, qn("a:latin")).set(
                    "typeface", TITLE_FONT if style_name == "p:titleStyle" else BODY_FONT)


def set_layout_title_style(layout):
    """Place the layout title at the top left, Inter SemiBold 28 pt, top-anchored."""
    title = layout.placeholders[0]
    title.left, title.top = Inches(MARGIN_X), Inches(TITLE_TOP)
    title.width, title.height = Inches(CONTENT_W), Inches(1.0)


# ---------------------------------------------------------------- text measurement
FONT_FILES = {
    (BODY_FONT, False): DATABASE / "fonts" / "Inter-Regular.ttf",
    (BODY_FONT, True): DATABASE / "fonts" / "Inter-Bold.ttf",
    (TITLE_FONT, False): DATABASE / "fonts" / "Inter-SemiBold.ttf",
    (TITLE_FONT, True): DATABASE / "fonts" / "Inter-SemiBold.ttf",
}
_METRICS = {}


def text_width(text, size_pt, font=BODY_FONT, bold=False):
    """Width in inches of one line of plain text in Inter (advance widths, no kerning)."""
    key = (font, bold)
    if key not in _METRICS:
        ttfont = TTFont(FONT_FILES[key])
        _METRICS[key] = (ttfont.getBestCmap(), ttfont["hmtx"].metrics, ttfont["head"].unitsPerEm)
    cmap, hmtx, units = _METRICS[key]
    total = sum(hmtx[cmap[ord(ch)]][0] if ord(ch) in cmap else 0.6 * units for ch in text)
    return total / units * size_pt / 72


def plain(text):
    """Text as it shows on the slide: markup removed, math shortened to its visible symbols."""
    text = re.sub(r"\$\$?([^$]+)\$\$?", lambda m: latex_visible(m.group(1)), text)
    return text.replace("**", "").replace("`", "").replace("*", "")


def latex_visible(latex):
    shown = re.sub(r"\\(text|mathrm|mathbb|operatorname)\{([^}]*)\}", r"\2", latex)
    shown = re.sub(r"\\(left|right|big|Big|,|;|!)", "", shown)
    shown = re.sub(r"\\[a-zA-Z]+", "x", shown)
    return re.sub(r"[{}_^]", "", shown) + "  "


def count_lines(text, width_in, size_pt, font=BODY_FONT, bold=False):
    """Number of lines that greedy word wrapping gives for one paragraph."""
    words = [word for word in re.split(r"[ \t\n]+", plain(typeset(text))) if word]
    if not words:
        return 1
    lines, current = 1, 0.0
    space = text_width(" ", size_pt, font, bold)
    for word in words:
        word_w = text_width(word, size_pt, font, bold)
        if current and current + space + word_w > width_in:
            lines += 1
            current = word_w
        else:
            current = current + space + word_w if current else word_w
        while current > width_in:                    # a word longer than the line
            lines += 1
            current -= width_in
    return lines


def paragraphs_height(paragraphs, width_in, size_pt, space_after_pt, font=BODY_FONT):
    """Height in inches of a list of (indent_in, text) paragraphs."""
    total = 0.0
    for indent, text in paragraphs:
        math_factor = 1.0 + 0.15 * ("$" in text) + 0.5 * bool(re.search(r"\\(frac|sum|sqrt)", text))
        total += count_lines(text, width_in - indent, size_pt, font) * size_pt * LINE_FACTOR * math_factor / 72
    return total + space_after_pt * max(len(paragraphs) - 1, 0) / 72


def fit_size(paragraphs, width_in, height_in, sizes=(24, 22, 20, 18), space_ratio=0.5):
    """Largest size of `sizes` at which the paragraphs fit the box; the smallest if none fits."""
    for size in sizes:
        if paragraphs_height(paragraphs, width_in - 0.2, size, size * space_ratio) <= height_in - 0.1:
            return size
    return sizes[-1]


# ---------------------------------------------------------------- text writing
def new_textbox(slide, left, top, width, height, anchor=MSO_ANCHOR.TOP, name=None):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(max(height, 0.4)))
    frame = box.text_frame
    frame.word_wrap = True
    frame.auto_size = MSO_AUTO_SIZE.NONE
    frame.vertical_anchor = anchor
    frame.margin_left = frame.margin_right = Inches(0.1)
    frame.margin_top = frame.margin_bottom = Inches(0.05)
    if name:
        box.name = name
    return box


def write_rich(paragraph, text, size_pt, color=INK, bold=False, italic=False, font=BODY_FONT):
    """Append text with **bold**, *italic*, `code` and $math$ markup to a python-pptx paragraph."""
    text = re.sub(r"\$([+-])(\d+(?:\.\d+)?)\$", lambda m: ("\u2212" if m.group(1) == "-" else "+") + m.group(2),
                  text)
    text = typeset(text)
    for piece, piece_bold, piece_italic in split_emphasis(text):
        omml.add_rich_paragraph_content(paragraph, piece, size_pt, color, font=font,
                                        bold=bold or piece_bold, italic=italic or piece_italic)
    has_text = any((run.text or "").strip() for run in paragraph.runs)
    math_tag = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"
    if not has_text and not re.fullmatch(r"\s*\$\$.*\$\$\s*", text):
        for omath in paragraph._p.iter(f"{math_tag}oMath"):
            if omath.getparent().tag == f"{math_tag}oMathPara":
                continue
            para = etree.Element(f"{math_tag}oMathPara")
            jc = etree.SubElement(etree.SubElement(para, f"{math_tag}oMathParaPr"), f"{math_tag}jc")
            jc.set(f"{math_tag}val", "left")
            omath.addprevious(para)
            para.append(omath)


def typeset(text):
    """Outside math: U+2011 in a hyphenated word whose shorter side has at most 5 letters, U+00A0 before a unit."""
    pieces = re.split(r"(\$\$?[^$]+\$\$?)", text)
    for index in range(0, len(pieces), 2):
        piece = re.sub(r"\b(\w+)-(?=(\w+))",
                       lambda m: m.group(1) + ("\u2011" if min(len(m.group(1)), len(m.group(2))) <= 5 else "-"),
                       pieces[index])
        pieces[index] = re.sub(r"(\d) (s|ms|ns|MB|GB|min|seconds|hours|times)\b", "\\1\u00a0\\2", piece)
    return "".join(pieces)


def split_emphasis(text):
    """Split on **bold** and *italic* markers outside math and code; return (text, bold, italic) pieces."""
    pieces = []                       # (text, bold, italic)
    pattern = re.compile(r"(\$\$?[^$]+\$\$?|`[^`]+`|\*\*[^*]+\*\*|\*[^*\s][^*]*\*)")
    position = 0
    for match in pattern.finditer(text):
        token = match.group(0)
        if token.startswith("$") or token.startswith("`"):
            continue
        if match.start() > position:
            pieces.append((text[position:match.start()], False, False))
        if token.startswith("**"):
            pieces.append((token[2:-2], True, False))
        else:
            pieces.append((token[1:-1], False, True))
        position = match.end()
    if position < len(text):
        pieces.append((text[position:], False, False))
    return [piece for piece in pieces if piece[0]]


def set_paragraph(paragraph, size_pt, space_after_pt=0, bullet=False, indent_in=0.0, align=None,
                  line_factor=None):
    """Spacing, bullet and indent of a paragraph; bullets use the Inter bullet character."""
    props = paragraph._p.get_or_add_pPr()
    if bullet:
        hang = size_pt * 0.9 / 72
        props.set("marL", str(Inches(indent_in + hang)))
        props.set("indent", str(-Inches(hang)))
        for tag in ("a:buNone", "a:buChar", "a:buFont", "a:buClr"):
            old = props.find(qn(tag))
            if old is not None:
                props.remove(old)
        color = etree.SubElement(props, qn("a:buClr"))
        etree.SubElement(color, qn("a:srgbClr")).set("val", LEARNED)
        etree.SubElement(props, qn("a:buFont")).set("typeface", BODY_FONT)
        etree.SubElement(props, qn("a:buChar")).set("char", "•")
    else:
        props.set("marL", str(Inches(indent_in)))
        props.set("indent", "0")
        etree.SubElement(props, qn("a:buNone"))
    if space_after_pt:
        paragraph.space_after = Pt(space_after_pt)
    if line_factor:
        paragraph.line_spacing = line_factor
    if align is not None:
        paragraph.alignment = align


def fill_paragraphs(frame, items, size_pt, bullets=True, space_ratio=0.5, color=INK, align=None):
    """Write (level, text) items into a text frame, one paragraph each."""
    for index, (level, text) in enumerate(items):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        display = re.fullmatch(r"\$\$(.+)\$\$", text.strip())
        if display:
            set_paragraph(paragraph, size_pt + 4, size_pt * space_ratio, align=PP_ALIGN.CENTER)
            write_rich(paragraph, text.strip(), size_pt + 4, color)
            continue
        set_paragraph(paragraph, size_pt, size_pt * space_ratio, bullet=bullets and level == 1,
                      indent_in=0.45 * max(level - 1, 0), align=align)
        write_rich(paragraph, text, size_pt, color)


def add_title(slide, text, size=TITLE_SIZE, top=TITLE_TOP, width=CONTENT_W, left=MARGIN_X):
    """Fill the title placeholder; return the bottom edge of the title text in inches."""
    lines = count_lines(text, width - 0.2, size, TITLE_FONT)
    height = lines * size * 1.15 / 72 + 0.15
    title = slide.shapes.title
    title.left, title.top, title.width, title.height = Inches(left), Inches(top), Inches(width), Inches(height)
    frame = title.text_frame
    frame.word_wrap = True
    frame.vertical_anchor = MSO_ANCHOR.TOP
    frame.margin_left = frame.margin_right = Inches(0.1)
    frame.margin_top = frame.margin_bottom = Inches(0.05)
    paragraph = frame.paragraphs[0]
    paragraph.alignment = PP_ALIGN.LEFT
    paragraph.line_spacing = 0.95
    write_rich(paragraph, text, size, INK, font=TITLE_FONT)
    return top + height


def add_footer(slide, spec):
    """Slide number at the bottom left, followed by the part name or the section "Read after the video"."""
    part = spec["part"]
    label = f"{spec['number']}"
    if spec["section"] == "Read after the video":
        label += "   ·   Read after the video"
    elif part and spec["layout"] != "Divider":
        label += f"   ·   Part {part}. {PART_NAMES[part]}"
    box = new_textbox(slide, MARGIN_X, FOOTER_TOP, 6.0, 0.3, MSO_ANCHOR.MIDDLE, name="Footer")
    paragraph = box.text_frame.paragraphs[0]
    run = paragraph.add_run()
    run.text = label
    style_run(run, 10, MUTED)


def add_credit(slide, text):
    if not text:
        return
    box = new_textbox(slide, SLIDE_W - MARGIN_X - 7.5, FOOTER_TOP, 7.5, 0.3, MSO_ANCHOR.MIDDLE, name="Credit")
    paragraph = box.text_frame.paragraphs[0]
    paragraph.alignment = PP_ALIGN.RIGHT
    run = paragraph.add_run()
    run.text = text
    style_run(run, 10, MUTED)


def style_run(run, size_pt, color=INK, bold=False, italic=False, font=BODY_FONT):
    run.font.name = font
    run.font.size = Pt(size_pt)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = RGBColor.from_string(color)


def write_notes(slide, text):
    frame = slide.notes_slide.notes_text_frame
    for index, paragraph_text in enumerate(text.split("\n")):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        run = paragraph.add_run()
        run.text = paragraph_text
        style_run(run, 12)


# ---------------------------------------------------------------- figures and tables
def add_picture_fit(slide, path, left, top, width, height, align="center", valign="top"):
    """Insert a PNG scaled to fit the box, keeping its aspect ratio; return (left, top, width, height)."""
    from PIL import Image
    pixel_w, pixel_h = Image.open(path).size
    scale = min(width / pixel_w, height / pixel_h)
    shown_w, shown_h = pixel_w * scale, pixel_h * scale
    x = left + {"left": 0, "center": (width - shown_w) / 2, "right": width - shown_w}[align]
    y = top + {"top": 0, "middle": (height - shown_h) / 2, "bottom": height - shown_h}[valign]
    picture = slide.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(shown_w), Inches(shown_h))
    picture.name = Path(path).stem
    return x, y, shown_w, shown_h


def table_column_widths(rows, width_in, size_pt, min_col=0.55):
    """Column widths: short columns at content width, the rest share the remaining width."""
    columns = len(rows[0])
    word_min = [max(text_width(word, size_pt, BODY_FONT, True) for row in rows
                    for word in re.split(r"[ \n]+", plain(typeset(row[column]))) if word) + 0.22
                for column in range(columns)]     # one width per column: its longest word in bold
    natural = []                      # one width per column: the widest cell on one line
    for column in range(columns):
        widest = max(text_width(plain(row[column]), size_pt, BODY_FONT, row is rows[0]) for row in rows)
        natural.append(max(widest + 0.25, min_col, word_min[column]))
    if sum(natural) <= width_in:
        spare = width_in - sum(natural)
        total = sum(natural)
        return [w + spare * w / total for w in natural]
    widths = [None] * columns
    remaining, open_columns = width_in, list(range(columns))
    while open_columns:
        share = remaining / len(open_columns)
        fixed = [c for c in open_columns if natural[c] <= share]
        if not fixed:
            weights = {c: math.sqrt(natural[c]) for c in open_columns}
            total = sum(weights.values())
            for c in open_columns:
                widths[c] = remaining * weights[c] / total
            break
        for c in fixed:
            widths[c] = natural[c]
            remaining -= natural[c]
            open_columns.remove(c)
    # lift a column below its longest word, taking the width from the widest columns
    for column in range(columns):
        while widths[column] < word_min[column] - 1e-6:
            widest = max(range(columns), key=lambda c: widths[c] - word_min[c])
            if widths[widest] - word_min[widest] <= 0.05:
                break
            moved = min(0.05, word_min[column] - widths[column])
            widths[widest] -= moved
            widths[column] += moved
    # move width between columns while the estimated table height drops
    step = 0.1
    cell_widths = [[text_width(plain(cell), size_pt) for cell in row] for row in rows]   # one line each

    def objective(trial):
        spread = sum(w / trial[c] for row in cell_widths for c, w in enumerate(row))
        return sum(table_height(rows, trial, size_pt)) + 0.002 * spread

    best = objective(widths)
    improved = True
    while improved:
        improved = False
        for donor in range(columns):
            for receiver in range(columns):
                if donor == receiver or widths[donor] - step < max(min_col, word_min[donor]):
                    continue
                trial = list(widths)
                trial[donor] -= step
                trial[receiver] += step
                height = objective(trial)
                if height < best - 1e-6:
                    widths, best, improved = trial, height, True
    return widths


def table_height(rows, widths, size_pt):
    heights = []
    for row in rows:
        lines = max(count_lines(cell, width - 0.2, size_pt) + 0.5 * bool(re.search(r"\\(sqrt|frac)", cell))
                    for cell, width in zip(row, widths))
        heights.append(lines * size_pt * LINE_FACTOR * TABLE_LINE_SPACING / 72 + 0.1)
    return heights


def add_table(slide, rows, left, top, width, size_pt=16, bold_first_column=False, bold_last_row=False,
              max_height=None, sizes=None, width_rows=None):
    """Native table with a neutral header row and thin row rules; return (bottom, size_pt)."""
    for size in (sizes or (size_pt,)):
        widths = table_column_widths(width_rows or rows, width, size)
        heights = table_height(rows, widths, size)
        if max_height is None or sum(heights) <= max_height:
            break
    size_pt = size
    shape = slide.shapes.add_table(len(rows), len(rows[0]), Inches(left), Inches(top),
                                   Inches(sum(widths)), Inches(sum(heights)))
    table = shape.table
    tbl_pr = table._tbl.tblPr
    for attribute in ("firstRow", "bandRow"):
        tbl_pr.attrib.pop(attribute, None)
    style_id = tbl_pr.find(qn("a:tableStyleId"))
    if style_id is None:
        style_id = etree.SubElement(tbl_pr, qn("a:tableStyleId"))
    style_id.text = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"     # No Style, No Grid
    for column, column_width in enumerate(widths):
        table.columns[column].width = Inches(column_width)
    for row_index, row in enumerate(rows):
        table.rows[row_index].height = Inches(heights[row_index])
        for column, text in enumerate(row):
            cell = table.cell(row_index, column)
            cell.margin_left = cell.margin_right = Inches(0.08)
            cell.margin_top = cell.margin_bottom = Inches(0.035)
            cell.vertical_anchor = MSO_ANCHOR.TOP
            header = row_index == 0
            bold = header or (bold_first_column and column == 0) or (bold_last_row and row_index == len(rows) - 1)
            paragraph = cell.text_frame.paragraphs[0]
            paragraph.line_spacing = TABLE_LINE_SPACING
            write_rich(paragraph, text, size_pt, INK, font=TITLE_FONT if bold else BODY_FONT)
            style_cell(cell, header, row_index == len(rows) - 1)
    return top + sum(heights), size_pt


def style_cell(cell, header, last):
    tc_pr = cell._tc.get_or_add_tcPr()
    for child in list(tc_pr):
        tc_pr.remove(child)
    for tag, color, width in (("a:lnL", None, 0), ("a:lnR", None, 0), ("a:lnT", INK if header else None, 12700),
                              ("a:lnB", INK if (header or last) else RULE, 12700)):
        line = etree.SubElement(tc_pr, qn(tag), w=str(width if color else 0))
        if color:
            fill = etree.SubElement(line, qn("a:solidFill"))
            etree.SubElement(fill, qn("a:srgbClr")).set("val", color)
        else:
            etree.SubElement(line, qn("a:noFill"))
    fill = etree.SubElement(tc_pr, qn("a:solidFill"))
    etree.SubElement(fill, qn("a:srgbClr")).set("val", NEUTRAL_FILL if header else "FFFFFF")


def add_caption(slide, text, left, top, width):
    box = new_textbox(slide, left, top, width, 0.35, name="Table label")
    paragraph = box.text_frame.paragraphs[0]
    write_rich(paragraph, text, 12, MUTED)
    return top + 0.4


# ---------------------------------------------------------------- layouts
def build_title_slide(slide, spec, context):
    add_title(slide, spec["title"], size=40, top=2.2, width=10.5)
    parts = [part.strip() for part in spec["body"].split(";")]
    box = new_textbox(slide, MARGIN_X, 3.75, 10.5, 2.4, name="Subtitle")
    frame = box.text_frame
    for index, (text, size, color, font) in enumerate([
            (parts[0], 24, LEARNED, TITLE_FONT), (parts[1], 20, INK, BODY_FONT),
            (parts[2], 18, MUTED, BODY_FONT), (parts[3], 18, MUTED, BODY_FONT)]):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        set_paragraph(paragraph, size, 8)
        write_rich(paragraph, text, size, color, font=font)


def build_divider(slide, spec, context):
    has_inset = spec["figure"] is not None
    text_width_in = 6.6 if has_inset else CONTENT_W
    bottom = add_title(slide, spec["title"], size=40, top=2.7, width=text_width_in)
    if spec["body"]:
        box = new_textbox(slide, MARGIN_X, bottom + 0.2, text_width_in, 2.0, name="Subtitle")
        write_rich(box.text_frame.paragraphs[0], spec["body"], 20, MUTED)
    if has_inset:
        left, top, width, height = add_picture_fit(slide, spec["figure"]["path"], SLIDE_W - MARGIN_X - 5.3, 1.35,
                                                   5.3, 4.6,
                                                   align="right", valign="middle")
        for key in DIVIDER_HIGHLIGHT[spec["id"]]:
            x0, y0, x1, y1 = F1_BOXES[key]
            pad = 0.015 if key.startswith("badge") else 0.04
            rect = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                          Inches(left + x0 * width - pad), Inches(top + y0 * height - pad),
                                          Inches((x1 - x0) * width + 2 * pad), Inches((y1 - y0) * height + 2 * pad))
            rect.name = f"Highlight {key}"
            rect.fill.background()
            rect.line.color.rgb = RGBColor.from_string(CLASSIC)
            rect.line.width = Pt(2.25 if key.startswith("badge") else 3)
            rect.shadow.inherit = False
            rect.adjustments[0] = 0.12
        add_credit(slide, spec["figure"]["credit"])


def build_bullets_slide(slide, spec, context):
    """Bullets, Equation + bullets and the read-after-the-video text slides; slide 12 has a table on top."""
    top = add_title(slide, spec["title"]) + 0.3
    if spec["tables"]:
        top, _ = add_table(slide, spec["tables"][0], MARGIN_X, top, CONTENT_W, size_pt=18)
        top += 0.35
    items = spec["bullets"] or [(1, spec["body"])]
    if spec["number"] == 85:
        items = [(0, re.sub(r"^(\d\. [^.]+\.)", r"**\1**", text)) for level, text in items]
    if spec["number"] == 87:                          # the equation on its own centred line
        before, equation, after = re.match(r"^(.*?),\s*(\$R_q.*?\$),\s*(.*)$", spec["body"]).groups()
        items = [(1, before + ","), (1, "$" + equation + "$"), (1, after)]
    if spec["bullets"] and spec["body"] and not spec["body"].startswith("Content of"):
        items = [(0, spec["body"])] + items
    bullets = bool(spec["bullets"])
    small_line = SMALL_LINES.get(spec["number"])
    bottom = CONTENT_BOTTOM - (0.85 if small_line else 0)
    width = min(CONTENT_W, 11.4)
    size = fit_size([(0.4 * (level > 0), text) for level, text in items], width, bottom - top,
                    sizes=(24, 22, 20, 18))
    box = new_textbox(slide, MARGIN_X, top, width, bottom - top, name="Body")
    fill_paragraphs(box.text_frame, items, size, bullets=bullets)
    if small_line:
        small = new_textbox(slide, MARGIN_X, CONTENT_BOTTOM - 0.8, width, 0.8, name="Note")
        write_rich(small.text_frame.paragraphs[0], small_line, 16, "5F6670")


SMALL_LINES = {
    97: "ACID: atomic, consistent, isolated and durable. Retrieval: looking up documents and placing them in the prompt.",
    98: "DB-first is rated strong on coupling, real-time support and security, and weak on extensibility, "
        "which the other four strategies all rate strong.",
}


def build_figure_bullets(slide, spec, context):
    top = add_title(slide, spec["title"]) + 0.3
    figure, placement = spec["figure"], spec["figure"]["placement"].lower()
    items = spec["bullets"]
    number = spec["number"]
    if number == 22:                                   # table left 45%, figure right 55%, bullets below
        table_bottom, _ = add_table(slide, spec["tables"][0], MARGIN_X, top, 6.0, size_pt=14)
        _, _, _, fig_h = add_picture_fit(slide, figure["path"], MARGIN_X + 6.25, top, CONTENT_W - 6.25, 3.4, align="right")
        bullet_top = max(table_bottom, top + fig_h) + 0.35
        box = new_textbox(slide, MARGIN_X, bullet_top, CONTENT_W, CONTENT_BOTTOM - bullet_top, name="Body")
        fill_paragraphs(box.text_frame, items, fit_size(items, CONTENT_W, CONTENT_BOTTOM - bullet_top, (20, 18)))
    elif number == 27:                                 # figure top left, bullets right, table below
        _, _, fig_w, fig_h = add_picture_fit(slide, figure["path"], MARGIN_X, top, 5.6, 2.95, align="left")
        left = MARGIN_X + fig_w + 0.3
        box = new_textbox(slide, left, top, SLIDE_W - MARGIN_X - left, fig_h, name="Body")
        fill_paragraphs(box.text_frame, items, fit_size(items, SLIDE_W - MARGIN_X - left, fig_h, (20, 18)),
                        space_ratio=0.3)
        add_table(slide, spec["tables"][0], MARGIN_X, top + fig_h + 0.25, CONTENT_W, size_pt=16,
                  max_height=CONTENT_BOTTOM - top - fig_h - 0.25, sizes=(16, 14))
    elif number == 18:                                 # figure top left, bullets right, table below
        _, _, fig_w, fig_h = add_picture_fit(slide, figure["path"], MARGIN_X, top, 6.6, 3.1, align="left")
        left = MARGIN_X + fig_w + 0.3
        box = new_textbox(slide, left, top, SLIDE_W - MARGIN_X - left, fig_h, name="Body")
        fill_paragraphs(box.text_frame, items, fit_size(items, SLIDE_W - MARGIN_X - left, fig_h, (20, 18)),
                        space_ratio=0.35)
        add_table(slide, spec["tables"][0], MARGIN_X, top + fig_h + 0.3, CONTENT_W, size_pt=16,
                  max_height=CONTENT_BOTTOM - top - fig_h - 0.3, sizes=(16, 14))
    else:
        layout_kind, fig_w, size = largest_figure_layout(figure["path"], items, CONTENT_BOTTOM - top)
        if layout_kind == "right":                     # figure left, bullets right
            _, _, fig_w, fig_h = add_picture_fit(slide, figure["path"], MARGIN_X, top, fig_w, CONTENT_BOTTOM - top,
                                                 align="left")
            left = MARGIN_X + fig_w + 0.3
            box = new_textbox(slide, left, top, SLIDE_W - MARGIN_X - left, CONTENT_BOTTOM - top, name="Body")
            fill_paragraphs(box.text_frame, items, size)
        else:                                          # figure on top, bullets below in one or two columns
            columns = 2 if layout_kind == "below2" else 1
            text_h = bullets_below_height(items, size, columns)
            _, _, _, fig_h = add_picture_fit(slide, figure["path"], MARGIN_X, top, CONTENT_W,
                                             CONTENT_BOTTOM - top - text_h - 0.25)
            bullet_top = top + fig_h + 0.25
            column_w = (CONTENT_W - 0.4 * (columns - 1)) / columns
            split = math.ceil(len(items) / columns)
            for column in range(columns):
                box = new_textbox(slide, MARGIN_X + column * (column_w + 0.4), bullet_top, column_w,
                                  CONTENT_BOTTOM - bullet_top, name="Body" if column == 0 else "Body 2")
                fill_paragraphs(box.text_frame, items[column * split:(column + 1) * split], size, space_ratio=0.4)
    add_credit(slide, figure["credit"])


def largest_figure_layout(path, items, region_h):
    """Choose bullets right of the figure or below it (one or two columns), whichever shows the figure largest.

    Returns (kind, figure width in inches, bullet size); bullets stay at 20 pt unless 18 pt gives a figure 8% wider.
    """
    from PIL import Image
    pixel_w, pixel_h = Image.open(path).size
    aspect = pixel_w / pixel_h
    dense = Path(path).stem in DENSE_FIGURES
    candidates = []                   # (figure width, size, kind)
    for size in (20, 18):
        for step in range(15):
            fig_w = 6.0 + 0.25 * step
            text_w = CONTENT_W - fig_w - 0.3
            fits = paragraphs_height([(0, t) for _, t in items], text_w - 0.6, size, size * 0.5) <= region_h - 0.1
            if text_w >= (3.0 if dense else 3.4) and fits:
                candidates.append((min(fig_w, region_h * aspect), size, "right"))
        for columns, kind in ((1, "below1"), (2, "below2")):
            fig_h = region_h - bullets_below_height(items, size, columns) - 0.25
            candidates.append((min(CONTENT_W, fig_h * aspect), size, kind))
    best_20 = max(c for c in candidates if c[1] == 20)
    best_18 = max(c for c in candidates if c[1] == 18)
    best = best_18 if best_18[0] > best_20[0] * (1.0 if dense else 1.08) else best_20
    return best[2], best[0], best[1]


def bullets_below_height(items, size, columns):
    column_w = (CONTENT_W - 0.4 * (columns - 1)) / columns
    split = math.ceil(len(items) / columns)
    return max(paragraphs_height([(0, t) for _, t in items[c * split:(c + 1) * split]], column_w - 0.6, size,
                                 size * 0.4) for c in range(columns)) + 0.15


def build_table_slide(slide, spec, context):
    """Table and Table + bullets: the table on top at full width, bullets below (slide 33: table left)."""
    top = add_title(slide, spec["title"]) + 0.3
    number = spec["number"]
    items = spec["bullets"]
    bold_first = spec["tables"] and spec["tables"][0][0][0] in ("Question", "ID", "Term", "Figure", "Strategy",
                                                                 "Challenge")
    if number == 33:
        table_bottom, _ = add_table(slide, spec["tables"][0], MARGIN_X, top + 0.1, 5.6, size_pt=18)
        left = MARGIN_X + 6.0
        box = new_textbox(slide, left, top, SLIDE_W - MARGIN_X - left, CONTENT_BOTTOM - top, name="Body")
        fill_paragraphs(box.text_frame, items, fit_size(items, SLIDE_W - MARGIN_X - left, CONTENT_BOTTOM - top,
                                                        (22, 20, 18)))
        return
    bullet_h = 0.0
    if items:
        bullet_h = paragraphs_height([(0.3, text) for _, text in items], CONTENT_W - 0.4, 20, 8) + 0.3
    caption_h = 0.4 if spec["table_label"] else 0.0
    table_space = CONTENT_BOTTOM - top - bullet_h - caption_h
    for table_index, rows in enumerate(spec["tables"]):
        sizes = (18, 16, 14) if spec["layout"] != "Outline" else (18,)
        if table_index == 0 and len(spec["tables"]) > 1:
            sizes = (16, 14)
        partner = {"G": "G-2", "G-2": "G", "FC": "FC-2", "FC-2": "FC"}.get(spec["id"])
        width_rows = rows + context["specs_by_id"][partner]["tables"][0][1:] if partner else None
        top, _ = add_table(slide, rows, MARGIN_X, top, CONTENT_W, bold_first_column=bool(bold_first),
                           max_height=table_space / len(spec["tables"]),
                           sizes=sizes if not partner else (16,), width_rows=width_rows)
        top += 0.2
    if spec["table_label"]:
        top = add_caption(slide, spec["table_label"], MARGIN_X, top - 0.15, CONTENT_W)
    add_credit(slide, spec["table_credit"])
    if items:
        box = new_textbox(slide, MARGIN_X, top + 0.1, CONTENT_W, CONTENT_BOTTOM - top - 0.1, name="Body")
        fill_paragraphs(box.text_frame, items, fit_size(items, CONTENT_W, CONTENT_BOTTOM - top - 0.1,
                                                        (20, 18)), space_ratio=0.35)


def build_question(slide, spec, context):
    top = add_title(slide, spec["title"]) + 0.35
    if spec["bullets"]:
        texts = [text for _, text in spec["bullets"]]
    else:
        texts = [spec["body"]]
    texts = [re.sub(r"\s*Pause the video and answer\.?$", "", text) for text in texts]
    texts = [text for text in texts if text]
    rows = None
    if spec["number"] == 51:
        rows = [context["table2"][0], context["table2"][2], context["table2"][4]]
    elif spec["number"] == 55:
        rows = [context["table2"][0], context["table2"][3]]
    left = MARGIN_X
    width = SLIDE_W - MARGIN_X - left
    table_h = 0.0
    if rows:
        widths = table_column_widths(rows, CONTENT_W, 14)
        table_h = sum(table_height(rows, widths, 14)) + 0.3
    text_bottom = CONTENT_BOTTOM - table_h - 0.6
    items = [(0, text) for text in texts]
    size = fit_size(items, width, text_bottom - top, sizes=(26, 24, 22, 20, 18), space_ratio=0.45)
    box = new_textbox(slide, left, top - 0.05, width, text_bottom - top, name="Question")
    fill_paragraphs(box.text_frame, items, size, bullets=False, space_ratio=0.45)
    used = paragraphs_height(items, width - 0.2, size, size * 0.45)
    pause_top = top + used + 0.25
    pause = new_textbox(slide, left, pause_top, width, 0.5, name="Pause line")
    write_rich(pause.text_frame.paragraphs[0], "Pause the video and answer", 22, LEARNED, font=TITLE_FONT)
    if rows:
        add_table(slide, rows, MARGIN_X, pause_top + 0.75, CONTENT_W, size_pt=14)


def build_answer(slide, spec, context):
    top = add_title(slide, spec["title"]) + 0.35
    items = [(0, text) for _, text in spec["bullets"]] or [(0, spec["body"])]
    width = min(CONTENT_W, 11.6)
    size = fit_size(items, width, CONTENT_BOTTOM - top, sizes=(24, 22, 20, 18), space_ratio=0.5)
    box = new_textbox(slide, MARGIN_X, top, width, CONTENT_BOTTOM - top, name="Answer")
    frame = box.text_frame
    for index, (_, text) in enumerate(items):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        set_paragraph(paragraph, size, size * 0.5)
        number_match = re.match(r"^(\d\.\s|\([a-c]\)\s)(.*)$", text)
        if number_match:
            write_rich(paragraph, number_match.group(1), size, LEARNED, font=TITLE_FONT)
            text = number_match.group(2)
        write_rich(paragraph, text, size, INK)


def build_quiz(slide, spec, context):
    top = add_title(slide, spec["title"]) + 0.3
    items = []
    for level, text in spec["bullets"]:
        items.append((level, text))
    width = min(CONTENT_W, 11.8)
    size = fit_size([(0.45 * (level - 1), text) for level, text in items], width, CONTENT_BOTTOM - top,
                    sizes=(22, 20, 18), space_ratio=0.35)
    box = new_textbox(slide, MARGIN_X, top, width, CONTENT_BOTTOM - top, name="Quiz")
    frame = box.text_frame
    for index, (level, text) in enumerate(items):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        gap = size * (0.7 if level == 1 and index > 0 else 0.15)
        set_paragraph(paragraph, size, 0, indent_in=0.5 * max(level - 1, 0))
        paragraph.space_before = Pt(gap)
        number_match = re.match(r"^(\d\.\s)(.*)$", text)
        if number_match and level == 1:
            write_rich(paragraph, number_match.group(1), size, LEARNED, font=TITLE_FONT)
            text = number_match.group(2)
        write_rich(paragraph, text, size, INK)


def build_closing(slide, spec, context):
    top = add_title(slide, spec["title"]) + 0.6
    box = new_textbox(slide, MARGIN_X, top, CONTENT_W, CONTENT_BOTTOM - top, name="Body")
    frame = box.text_frame
    for index, (_, text) in enumerate(spec["bullets"]):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        set_paragraph(paragraph, 24, 18)
        label, colon, value = text.partition(":")
        if colon:
            write_rich(paragraph, label + ":", 24, LEARNED, font=TITLE_FONT)
            write_rich(paragraph, value, 24, INK)
        else:
            write_rich(paragraph, text, 20, MUTED)


def build_reference(slide, spec, context):
    top = add_title(slide, spec["title"]) + 0.3
    box = new_textbox(slide, MARGIN_X, top, CONTENT_W, CONTENT_BOTTOM - top, name="References")
    frame = box.text_frame
    for index, (_, text) in enumerate(spec["bullets"]):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        props = paragraph._p.get_or_add_pPr()
        props.set("marL", str(Inches(0.4)))
        props.set("indent", str(-Inches(0.4)))
        etree.SubElement(props, qn("a:buNone"))
        paragraph.space_after = Pt(9)
        write_rich(paragraph, text, 14, INK)


if __name__ == "__main__":
    main()
