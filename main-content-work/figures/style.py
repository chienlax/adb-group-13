"""Shared style of all figures of main-content.md (slide size, fonts, colours, saving)."""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

HERE_FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "fonts")
for font_file in sorted(os.listdir(HERE_FONTS)):          # static Inter Regular, SemiBold, Bold
    if font_file.endswith(".ttf"):
        font_manager.fontManager.addfont(os.path.join(HERE_FONTS, font_file))

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "checks"))   # makes `import examples` work

# A chart is placed about 8 inches wide on the slide (6 to 12 inches), so a figure is drawn at
# about its placed size and the font sizes below are the sizes the viewer sees.
FIGSIZE = (8.2, 4.5)
plt.rcParams.update({
    "font.family": ["Inter", "DejaVu Sans"],   # DejaVu Sans only for glyphs Inter lacks
    "font.size": 14,
    "axes.titlesize": 14,
    "axes.labelsize": 15,
    "xtick.labelsize": 13,
    "ytick.labelsize": 13,
    "legend.fontsize": 14,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "svg.fonttype": "none",        # text stays text in SVG, so PowerPoint can edit it
})

# Calm, low-saturation palette. Blue and ochre separate the learned and the traditional
# component (also under red-green colour blindness); sage and brick mark right and wrong,
# always together with a text label.
INK = "#2d3139"          # text, lines, borders
MUTED = "#8b929c"        # secondary text, grid, credit lines
LEARNED = "#4a6fa5"      # learned model, Bao, LLM: the new component
CLASSIC = "#c98b4f"      # B-tree, PostgreSQL optimizer, random hash: the traditional component
GOOD = "#5b9a78"         # correct, best choice
BAD = "#b85c5c"          # error, wrong, conflict
FILL = "#f3f4f6"         # neutral box fill of diagrams
LEARNED_TINT = "#e3eaf4"
CLASSIC_TINT = "#f5e9dc"
GOOD_TINT = "#e2efe7"
BAD_TINT = "#f3e1e1"
NULL_FILL = "#e6e8eb"    # null nodes, empty cells
NEUTRAL_DARK = "#5f6670" # moderate rating, secondary marks


def credit(fig, text):
    """Draws nothing: the slide prints the credit line, so the figure does not repeat it."""


def save(fig, stem, pad=0.1):
    """Write <stem>.png (400 dpi) and <stem>.svg next to this file, with `pad` inches around the content."""
    for ext in ("png", "svg"):
        fig.savefig(os.path.join(HERE, f"{stem}.{ext}"), dpi=400, bbox_inches="tight", pad_inches=pad)
    plt.close(fig)
