"""Collect every math snippet of slide-content.md, build scratch/omml_test.pptx, export PNGs with PowerPoint.

Usage: python omml_test.py [--no-render]
"""
import re
import sys
from pathlib import Path

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

sys.path.insert(0, str(Path(__file__).parent))
import omml

HERE = Path(__file__).parent
SRC = HERE.parent / "slide-content.md"
OUT = HERE / "scratch"
COLOR = "2D3139"


def collect():
    snippets, slide = [], 0
    for line in SRC.read_text(encoding="utf-8").splitlines():
        m = re.match(r"### Slide (\d+)", line)
        if m:
            slide = int(m.group(1))
            continue
        for kind, s in omml.split_math(line):
            if kind != "text":
                snippets.append((slide, kind, s))
    return snippets


def add_box(slide, y, h, n, kind, latex):
    tb = slide.shapes.add_textbox(Inches(0.3), Inches(y), Inches(12.7), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    label = "slide %02d: " % n
    p = tf.paragraphs[0]
    if kind == "display":
        omml.add_rich_paragraph_content(p, label + "(display)", 18, COLOR)
        p2 = tf.add_paragraph()
        omml.add_rich_paragraph_content(p2, "$$" + latex + "$$", 18, COLOR)
    else:
        omml.add_rich_paragraph_content(p, label + "$" + latex + "$", 18, COLOR)


def build(snippets):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    layout = prs.slide_layouts[6]
    slide, y, cnt = None, 0, 0
    for n, kind, latex in snippets:
        h = 1.55 if kind == "display" else 0.75
        if slide is None or y + h > 7.4 or cnt >= 8:
            slide, y, cnt = prs.slides.add_slide(layout), 0.1, 0
        add_box(slide, y, h, n, kind, latex)
        y += h + 0.1
        cnt += 1
    # table slide: math in cells
    cells = [(n, l) for n, k, l in snippets if k == "math"
             and n in (10, 14, 20, 32, 38, 52, 60)][:12]
    slide = prs.slides.add_slide(layout)
    rows, cols = 5, 3
    tbl = slide.shapes.add_table(rows, cols, Inches(0.5), Inches(0.5), Inches(12.3), Inches(5)).table
    for k in range(rows * cols):
        if k >= len(cells):
            break
        n, latex = cells[k]
        cell = tbl.cell(k // cols, k % cols)
        cell.text_frame.paragraphs[0].text = ""
        omml.add_rich_paragraph_content(cell.text_frame.paragraphs[0], "s%02d $%s$ x" % (n, latex), 16, COLOR)
    return prs


def render(path):
    import win32com.client
    app = win32com.client.Dispatch("PowerPoint.Application")
    pres = app.Presentations.Open(str(path), ReadOnly=True, Untitled=False, WithWindow=False)
    try:
        n = pres.Slides.Count
        for i in range(1, n + 1):
            pres.Slides(i).Export(str(OUT / ("omml_%02d.png" % i)), "PNG", 1600, 900)
    finally:
        pres.Close()
    return n


if __name__ == "__main__":
    snippets = collect()
    OUT.mkdir(exist_ok=True)
    for _, _, l in snippets:
        omml.latex_to_omml(l, 18)  # raises on unsupported input
    print("snippets:", len(snippets))
    prs = build(snippets)
    path = OUT / "omml_test.pptx"
    prs.save(path)
    print("saved", path, "slides:", len(prs.slides))
    if "--no-render" not in sys.argv:
        print("rendered", render(path.resolve()))
