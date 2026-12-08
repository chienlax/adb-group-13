"""Coverage check of the speaker notes against the narration of the backbone.

Writes notes-report.md: one row per narration unit with its slides, a status
and the sentences that are missing (gap), repeated (overlap) or invented.
"""
import re
from collections import Counter
from pathlib import Path

from notes import ROOT, extract_notes, parse_backbone, parse_slides, quotes_of, unit_text

LIMITS = """\
What this check cannot see:

- It shares the block filter and the cleaning of `notes.py`. If a paragraph of the backbone is wrongly treated as a table, figure, check or "Read after the video" block, it is missing from both sides and no row reports it.
- It compares words, not meaning. A LaTeX formula converted to a wrong Unicode text is invisible when the backbone side goes through the same converter.
- It cannot judge whether the slide that carries a sentence is the right slide for the picture, only that every sentence is in exactly one slide of the unit.
- Sentences are compared as strings after whitespace collapsing. Two slides that split one sentence in the middle would show as one gap and one extra sentence.
- It does not check the spoken order inside a slide beyond the concatenation of the slides of a unit.
- The slides of the section "Read after the video", the glossary and the appendix have no notes by design; units marked *(read after the video)* have no row.
"""


def normalize(text):
    return re.sub(r"\s+", " ", text).strip()


def sentences(text):
    parts = []
    for line in text.split("\n"):
        parts += re.split(r"(?<=[.?!:])\s+(?=[A-Z\"“])", line.strip())
    return [normalize(p) for p in parts if p.strip()]


def compare(expected, per_slide):
    """Return (gaps, overlaps, extras, order_ok) for the expected text and the notes of each slide."""
    expected_count = Counter(sentences(expected))
    slide_counts = [Counter(sentences(t)) for t in per_slide]
    total = sum(slide_counts, Counter())
    gaps = [s for s in expected_count if total[s] < expected_count[s]]
    overlaps = [s for s in total if total[s] > expected_count[s] > 0]
    extras = [s for s in total if s not in expected_count]
    order_ok = normalize(" ".join(per_slide)) == normalize(expected)
    return gaps, overlaps, extras, order_ok


def row(name, slide_numbers, expected, notes, strip_suffix=""):
    texts = [notes[n].removesuffix(strip_suffix) for n in slide_numbers]
    gaps, overlaps, extras, order_ok = compare(expected, texts)
    problems = [f"GAP: {s}" for s in gaps] + [f"OVERLAP: {s}" for s in overlaps] + [
        f"NOT IN BACKBONE: {s}" for s in extras]
    if not problems and not order_ok:
        problems.append("same sentences, different order or text")
    status = "ok" if not problems else "PROBLEM"
    return dict(name=name, slides=slide_numbers, status=status, problems=problems)


def range_problems(slides, notes):
    """Check that each ranged slide starts and ends with the words that its Notes field quotes."""
    problems = []
    for slide in slides:
        sid, field = slide["id"], slide["notes"]
        if field.startswith("None") or not re.fullmatch(r"(\d+\.\d+[ab]?(-\d+)?|D\d)", sid):
            continue
        quoted = quotes_of(field)
        if slide["num"] in (23, 34):
            continue
        text = notes[slide["num"]]
        from notes import clean
        start, end = clean(quoted[0]), clean(quoted[1])
        if start not in text or not text.rstrip().endswith(end):
            problems.append(f"slide {slide['num']}: notes do not run from {start!r} to {end!r}")
    return problems


def main():
    slides = parse_slides(ROOT / "slide-content.md")
    main_text = (ROOT / "main-content.md").read_text(encoding="utf-8")
    backbone = parse_backbone(main_text)
    notes = extract_notes(ROOT / "slide-content.md", ROOT / "main-content.md")
    by_id = {slide["id"]: slide["num"] for slide in slides}
    rows = []

    # part openings
    for part in "01234567":
        expected = "\n\n".join(backbone["openings"].get(part, []))
        slide_numbers = [by_id[f"D{part}"]] if f"D{part}" in by_id else []
        if part == "6":
            expected = "\n\n".join(backbone["openings"]["6"])
        rows.append(row(f"Part {part} opening", slide_numbers, expected, notes))

    # units of the video section
    unit_slides = {}
    for slide in slides:
        match = re.fullmatch(r"(\d+\.\d+[ab]?)(-\d+)?", slide["id"])
        if match:
            unit_slides.setdefault(match.group(1), []).append(slide["num"])
    for key, unit in backbone["units"].items():
        if unit["readafter"] or not re.match(r"\d", key) or key[0] not in "0123456789":
            continue
        part = key.split(".")[0]
        if int(part) > 7 or key not in unit_slides and not unit_text(unit):
            continue
        label = f"{key} {unit['title'].split(' ', 1)[1]}"
        label += " (closing bridge)" if not unit["takeaway"] else ""
        rows.append(row(label, unit_slides.get(key, []), unit_text(unit), notes))

    # checks, answers and the quiz
    for n in range(1, 7):
        rows.append(row(f"Check Q{n}", [by_id[f"Q{n}"]], backbone["checks"][n], notes,
                        "\n\nPause the video and answer."))
        rows.append(row(f"Answer A{n}", [by_id[f"A{n}"]], backbone["answers"][n], notes))
    rows.append(row("Quiz questions 1 to 8", [by_id[f"QZ{k}"] for k in range(1, 5)],
                    "\n\n".join(backbone["quiz_q"][n] for n in range(1, 9)), notes))
    rows.append(row("Quiz answers 1 to 8", [by_id[f"QZA{k}"] for k in range(1, 5)],
                    "\n\n".join(backbone["quiz_a"][n] for n in range(1, 9)), notes))

    # slides with a Notes field other than None must have notes
    empty = [s["num"] for s in slides if not s["notes"].startswith("None") and not notes[s["num"]]]
    leftovers = [n for n, t in notes.items() if re.search(r"\*\*|`|\\[A-Za-z]|\$(?!\d)", t.replace("US$", ""))]
    extra = range_problems(slides, notes)

    lines = ["# Notes coverage report", "", LIMITS,
             f"Slides with non-empty notes: {sum(1 for t in notes.values() if t)} of {len(notes)}.",
             f"Slides with a Notes field other than None and empty notes: {empty or 'none'}.",
             f"Slides whose notes still hold markup or LaTeX: {leftovers or 'none'}.", "",
             "| Unit | Slides | Status | Problems |", "|---|---|---|---|"]
    for r in rows:
        slide_text = ", ".join(map(str, r["slides"])) or "none"
        problem_text = "<br>".join(p.replace("|", "\\|") for p in r["problems"]) or ""
        lines.append(f"| {r['name']} | {slide_text} | {r['status']} | {problem_text} |")
    lines += ["", "## Range ends", ""]
    lines += extra or ["Every ranged slide starts and ends with the words that its Notes field quotes (slides 23 and 34 are hard-coded and not tested)."]
    report = ROOT / "deck-build" / "notes-report.md"
    report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(sum(r["status"] != "ok" for r in rows), "problem rows of", len(rows))


if __name__ == "__main__":
    main()
