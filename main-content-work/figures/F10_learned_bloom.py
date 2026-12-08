"""F10: a Bloom filter and a learned Bloom filter with an overflow Bloom filter.

One data unit is one inch, and the figure is drawn at the size it has on the slide, so a font size in pt is its slide size.
"""
from matplotlib.patches import Polygon

from _draw import arrow, box, cell_strip, label, new_axes, save_diagram
from style import CLASSIC, CLASSIC_TINT, FILL, GOOD, GOOD_TINT, INK, LEARNED, MUTED

WIDTH, HEIGHT = 7.95, 4.85
fig, ax = new_axes(WIDTH, HEIGHT)


def top(y):
    return HEIGHT - y


# (a) Bloom filter: key, k hash functions, bit array
label(ax, 0.0, top(0.15), "(a) Bloom filter", fontsize=14, weight="bold", ha="left")
row_y = top(0.85)
label(ax, 0.2, row_y, "key", fontsize=13)
arrow(ax, (0.45, row_y), (0.8, row_y))
box(ax, 1.78, row_y, 1.95, 0.5, "k hash functions", edge=CLASSIC, fontsize=13)
bits = [0, 1, 0, 0, 1, 0, 1, 0, 0, 0, 1, 0, 0, 1, 0, 0]
bit_w, strip_x = 0.285, 3.15
arrow(ax, (2.75, row_y), (strip_x - 0.03, row_y), color=CLASSIC)
cell_strip(ax, strip_x, row_y - 0.17, bits, w=bit_w, h=0.34, fills=[CLASSIC_TINT if bit else "white" for bit in bits])
label(ax, strip_x + 8 * bit_w, row_y + 0.35, "bit array of m bits", fontsize=12, color=MUTED)
label(ax, WIDTH / 2, top(1.5), "all bits 1  →  maybe in set;   any bit 0  →  definitely not in set", fontsize=12,
      weight="bold")

# (b) learned Bloom filter: classifier, threshold test, overflow Bloom filter
label(ax, 0.0, top(2.0), "(b) Learned Bloom filter", fontsize=14, weight="bold", ha="left")
test_y = top(3.1)
label(ax, 0.2, test_y, "key", fontsize=13)
arrow(ax, (0.45, test_y), (0.8, test_y))
box(ax, 1.55, test_y, 1.5, 0.5, "classifier f(x)", edge=LEARNED, fontsize=13, weight="bold")
arrow(ax, (2.3, test_y), (2.65, test_y), color=LEARNED)
diamond_x, half_w, half_h = 3.4, 0.75, 0.45
ax.add_patch(Polygon([(diamond_x - half_w, test_y), (diamond_x, test_y + half_h), (diamond_x + half_w, test_y),
                      (diamond_x, test_y - half_h)], fc=FILL, ec=INK, lw=1.4, zorder=2))
label(ax, diamond_x, test_y, "f(x) ≥ τ ?", fontsize=12)

right_x = 4.85
yes_y, overflow_y = top(2.55), top(3.65)
box(ax, right_x + 1.5, yes_y, 3.0, 0.45, "key in set (maybe)", edge=GOOD, fill=GOOD_TINT, fontsize=12)
arrow(ax, (diamond_x + 0.38, test_y + 0.22), (right_x - 0.02, yes_y), color=GOOD)
label(ax, diamond_x + 0.65, top(2.45), "yes", fontsize=12, color=GOOD, weight="bold", ha="center")
box(ax, right_x + 1.5, overflow_y, 3.0, None,
    "overflow Bloom filter\n(holds the keys the model misses)", edge=CLASSIC, fontsize=12, pady=0.1)
arrow(ax, (diamond_x + 0.38, test_y - 0.22), (right_x - 0.02, overflow_y), color=CLASSIC)
label(ax, diamond_x + 0.6, top(3.72), "no", fontsize=12, color=CLASSIC, weight="bold", ha="center")
arrow(ax, (right_x + 1.5, overflow_y - 0.32), (right_x + 1.5, top(4.15)), color=CLASSIC)
label(ax, right_x + 1.5, top(4.35), "maybe / definitely not", fontsize=12)
label(ax, WIDTH / 2, top(4.75), "no false negatives: every key the model rejects is in the overflow filter", fontsize=12)
save_diagram(fig, "F10_learned_bloom")
