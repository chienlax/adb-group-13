"""Finishes the deck in PowerPoint through COM: embedded fonts, PDF, slide PNGs and a layout measurement.

Entry point: `python finish.py [--no-pdf] [slide numbers to export as PNG]`.
Steps: open out/deck.pptx, save it as the deliverable with embedded TrueType fonts, print the PDF through
the "Microsoft Print to PDF" printer and set each page to the slide size, export the slide PNGs to render/,
measure text and table bounds and write render/layout-report.json.
"""
import json
import shutil
import sys
import time
import zipfile
from pathlib import Path

import pymupdf
import win32com.client
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

HERE = Path(__file__).resolve().parent
DATABASE = HERE.parent
STEM = "COMP5330_Team13_Wk13_Slides"
PPT_SAVE_AS_PPTX, MSO_TRUE = 24, -1
SLIDE_W_PT, SLIDE_H_PT, CONTENT_BOTTOM_PT = 960, 540, 7.1 * 72


def main():
    """Save with embedded fonts, export PDF and PNGs, report text that leaves its box or overlaps."""
    arguments = sys.argv[1:]
    export_pdf = "--no-pdf" not in arguments
    only = {int(a) for a in arguments if a.isdigit()}
    source = HERE / "out" / "deck.pptx"
    target = DATABASE / f"{STEM}.pptx"
    render = HERE / "render"
    render.mkdir(exist_ok=True)

    app = win32com.client.Dispatch("PowerPoint.Application")
    pres = app.Presentations.Open(str(source), False, False, False)
    pres.SaveAs(str(target), PPT_SAVE_AS_PPTX, MSO_TRUE)
    if export_pdf:
        # the PDF writer of SaveAs substitutes Calibri for fonts installed only for the user; printing embeds Inter
        printed = HERE / "out" / "printed.pdf"
        printed.unlink(missing_ok=True)
        pres.PrintOptions.ActivePrinter = "Microsoft Print to PDF"
        pres.PrintOptions.PrintInBackground = False
        pres.PrintOptions.FitToPage = True
        pres.PrintOptions.FrameSlides = False
        pres.PrintOptions.PrintColorType = 1          # colour
        pres.PrintOptions.OutputType = 1              # slides
        pres.PrintOut(PrintToFile=str(printed))
        size = -1
        while not printed.exists() or printed.stat().st_size != size:
            size = printed.stat().st_size if printed.exists() else -1
            time.sleep(3)
        reframe_pdf(printed, DATABASE / f"{STEM}.pdf", source)
    report = {}                       # slide number -> list of problem strings
    for slide in pres.Slides:
        number = slide.SlideIndex
        if only and number not in only:
            continue
        slide.Export(str(render / f"slide-{number:03d}.png"), "PNG", 1920, 1080)
        boxes = []                    # (name, left, top, right, bottom) of visible content, in points
        problems = []
        for shape in slide.Shapes:
            name = shape.Name
            if shape.HasTable:
                boxes.append((name, shape.Left, shape.Top, shape.Left + shape.Width, shape.Top + shape.Height))
                continue
            if shape.Type == 13:      # picture
                boxes.append((name, shape.Left, shape.Top, shape.Left + shape.Width, shape.Top + shape.Height))
                continue
            if not shape.HasTextFrame or not shape.TextFrame2.HasText:
                continue
            text_range = shape.TextFrame2.TextRange
            bound_top, bound_height = text_range.BoundTop, text_range.BoundHeight
            bound_left, bound_width = text_range.BoundLeft, text_range.BoundWidth
            if bound_top + bound_height > shape.Top + shape.Height + 2:
                problems.append(f"{name}: text {bound_top + bound_height - shape.Top - shape.Height:.0f} pt "
                                f"taller than its box")
            if name.startswith(("Read after", "Highlight")) or shape.Type == 1 and name.startswith("Pause"):
                continue
            boxes.append((name, bound_left, bound_top, bound_left + bound_width, bound_top + bound_height))
        for name, left, top, right, bottom in boxes:
            if bottom > (SLIDE_H_PT if name in ("Footer", "Credit") else CONTENT_BOTTOM_PT) + 1:
                problems.append(f"{name}: bottom at {bottom / 72:.2f} in, below the content area")
            if right > SLIDE_W_PT - 20:
                problems.append(f"{name}: right edge at {right / 72:.2f} in")
        for index, first in enumerate(boxes):
            for second in boxes[index + 1:]:
                overlap_w = min(first[3], second[3]) - max(first[1], second[1])
                overlap_h = min(first[4], second[4]) - max(first[2], second[2])
                if overlap_w > 2 and overlap_h > 2:
                    problems.append(f"overlap {first[0]} / {second[0]}: {overlap_w:.0f} x {overlap_h:.0f} pt")
        if problems:
            report[number] = problems
    pres.Close()

    if not only:
        strip_subset_flag(target)
    (render / "layout-report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    print(f"saved {target.name}; {len(report)} slides with layout problems")
    for number, problems in report.items():
        print(number, "; ".join(problems))


def reframe_pdf(printed, target, deck):
    """Place the slide band of each printed letter page on a page of the slide size; fonts and text stay vector.

    The print driver downsamples pictures, so each page image is replaced by the full-resolution picture of its slide.
    """
    source = pymupdf.open(printed)
    output = pymupdf.open()
    for page in source:
        width, height = page.rect.width, page.rect.height
        band_h = width * SLIDE_H_PT / SLIDE_W_PT
        clip = pymupdf.Rect(0, (height - band_h) / 2, width, (height + band_h) / 2)
        output.new_page(width=SLIDE_W_PT, height=SLIDE_H_PT).show_pdf_page(
            pymupdf.Rect(0, 0, SLIDE_W_PT, SLIDE_H_PT), source, page.number, clip=clip)
    for slide, page in zip(Presentation(deck).slides, output):
        pictures = [shape.image.blob for shape in slide.shapes if shape.shape_type == MSO_SHAPE_TYPE.PICTURE]
        images = page.get_images(full=True)
        assert len(pictures) == len(images), (page.number + 1, len(pictures), len(images))
        for blob, image in zip(pictures, images):
            page.replace_image(image[0], stream=blob)
    output.save(target, garbage=3, deflate=True)
    fonts = {font[3].split("+")[-1] for page in output for font in page.get_fonts(full=True)}
    print(f"PDF: {len(output)} pages, fonts {sorted(fonts)}")


def strip_subset_flag(path):
    """Remove saveSubsetFonts so that a later save in PowerPoint keeps all characters of the fonts."""
    temporary = path.with_suffix(".tmp")
    with zipfile.ZipFile(path) as source, zipfile.ZipFile(temporary, "w", zipfile.ZIP_DEFLATED) as target:
        for item in source.infolist():
            data = source.read(item.filename)
            if item.filename == "ppt/presentation.xml":
                data = data.replace(b' saveSubsetFonts="1"', b"")
            target.writestr(item, data)
    shutil.move(temporary, path)


if __name__ == "__main__":
    main()
