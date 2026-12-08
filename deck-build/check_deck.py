"""Checks the built deck against slide-content.md: numbers, slide titles, speaker notes, fonts.

Entry point: `python check_deck.py [deck.pptx]` (default: the deliverable in database/), writes render/check-report.md.
What it cannot see: whether a number stands in the right sentence, layout, and whether the notes are
the right text (check_notes.py covers the notes text).
"""
import re
import sys
import zipfile
from collections import Counter
from pathlib import Path

from lxml import etree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build import SMALL_LINES, parse_slide_content  # noqa: E402

NS = {"a": "http://schemas.openxmlformats.org/drawingml/2006/main",
      "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
      "m": "http://schemas.openxmlformats.org/officeDocument/2006/math"}
NUMBER = re.compile(r"\d+(?:[.,]\d+)*")


def main():
    """Compare numbers per slide, titles, notes presence and fonts; write the report."""
    deck = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / "COMP5330_Team13_Wk13_Slides.pptx"
    specs = parse_slide_content(HERE.parent / "slide-content.md")
    archive = zipfile.ZipFile(deck)
    order = slide_order(archive)
    lines = ["# Deck check", "", f"Deck: `{deck.name}`, {len(order)} slides; slide-content.md: {len(specs)} blocks.",
             "", "What it cannot see: whether a number stands in the right sentence, the layout, and the wording "
             "of the notes (check_notes.py checks the notes text).", ""]
    problems = 0
    table2 = next(spec for spec in specs if spec["id"] == "3.4-3")["tables"][0]
    fonts = Counter()
    for spec, slide_path in zip(specs, order):
        root = etree.fromstring(archive.read(slide_path))
        shapes_text, title_text = [], ""
        for shape in root.iter(f"{{{NS['p']}}}sp", f"{{{NS['p']}}}graphicFrame"):
            if any(ancestor.tag.endswith("}Fallback") for ancestor in shape.iterancestors()):
                continue
            name = shape.find(".//p:cNvPr", NS).get("name")
            if name in ("Footer",):
                continue
            text = paragraph_text(shape)
            if shape.find(".//p:ph[@type='title']", NS) is not None:
                title_text = text
            shapes_text.append(text)
        for latin in root.iter(f"{{{NS['a']}}}latin"):
            fonts[latin.get("typeface")] += 1
        added_rows = {51: (2, 4), 55: (3,)}.get(spec["number"], ())
        expected_text = " ".join([*[cell for row in [table2[0]] * bool(added_rows) + [table2[i] for i in added_rows]
                                    for cell in row],spec["title"], spec["body"] if not spec["body"].startswith(("Table:", "Content of", "The seven", "None")) else "",
                                  *[text for _, text in spec["bullets"]],
                                  *[cell for table in spec["tables"] for row in table for cell in row],
                                  spec["table_label"], spec["table_credit"], spec["figure"]["credit"] if spec["figure"] else "",
                                  SMALL_LINES.get(spec["number"], "")])
        expected = Counter(NUMBER.findall(normalize_latex(expected_text)))
        found = Counter(NUMBER.findall(" ".join(shapes_text)))
        missing, extra = expected - found, found - expected
        issues = []
        if normalize_title(title_text) != normalize_title(normalize_latex(spec["title"])):
            issues.append(f"title differs: `{title_text}`")
        if missing:
            issues.append("numbers missing on the slide: " + ", ".join(sorted(missing.elements())))
        if extra:
            issues.append("numbers on the slide not in the block: " + ", ".join(sorted(extra.elements())))
        notes = notes_text(archive, slide_path)
        if spec["number"] <= 77 and spec["number"] not in (1, 2, 64, 76) and not notes.strip():
            issues.append("speaker notes empty")
        if spec["number"] > 77 and notes.strip():
            issues.append("speaker notes present on a slide after the closing slide")
        if issues:
            problems += 1
            lines.append(f"- Slide {spec['number']} ({spec['id']}): " + "; ".join(issues))
    lines += ["", "Fonts named in slide text: " + ", ".join(f"{name} ({count})" for name, count in fonts.most_common()),
              "", f"Slides with problems: {problems}."]
    out = HERE / "render" / "check-report.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[-3:]))


def slide_order(archive):
    presentation = etree.fromstring(archive.read("ppt/presentation.xml"))
    rels = etree.fromstring(archive.read("ppt/_rels/presentation.xml.rels"))
    targets = {rel.get("Id"): rel.get("Target") for rel in rels}
    ids = presentation.findall(".//p:sldIdLst/p:sldId", NS)
    return ["ppt/" + targets[s.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")]
            for s in ids]


def paragraph_text(element):
    paragraphs = []
    for paragraph in element.iter(f"{{{NS['a']}}}p"):
        parts = []
        for node in paragraph.iter(f"{{{NS['a']}}}t", f"{{{NS['m']}}}t"):
            parts.append(f" {node.text} " if node.tag.endswith("}t") and "math" in node.tag else node.text or "")
        paragraphs.append("".join(parts))
    return " ".join(paragraphs).replace("𝟙", "1")


def notes_text(archive, slide_path):
    rels_path = slide_path.replace("slides/", "slides/_rels/") + ".rels"
    rels = etree.fromstring(archive.read(rels_path))
    for rel in rels:
        if rel.get("Type").endswith("/notesSlide"):
            notes = etree.fromstring(archive.read("ppt/notesSlides/" + Path(rel.get("Target")).name))
            body = [sp for sp in notes.iter(f"{{{NS['p']}}}sp")
                    if sp.find(".//p:ph[@type='body']", NS) is not None]
            return paragraph_text(body[0]) if body else ""
    return ""


def normalize_latex(text):
    text = text.replace("{,}", ",").replace("`", "").replace("**", "")
    text = re.sub(r"\^\{?(\d+)\}?", r" \1", text)
    return text


def normalize_title(text):
    text = text.replace("\u2011", "-")
    return re.sub(r"[\s$\\{}*`]", "", re.sub(r"\\text\{([^}]*)\}", r"\1", text))


if __name__ == "__main__":
    main()
