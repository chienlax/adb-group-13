"""F20: five DBMS-LLM integration strategies as nested-box sketches, with the survey's rating table.

One data unit is one inch, and the figure is drawn at the size it has on the slide, so a font size in pt is its slide size.
"""
from matplotlib.patches import Rectangle

from _draw import arrow, box, label, new_axes, save_diagram
from style import CLASSIC, FILL, INK, LEARNED, LEARNED_TINT

LABEL_W, COL_W, LEFT = 1.7, 1.65, 0.04
WIDTH, HEIGHT = LEFT + LABEL_W + 5 * COL_W + 0.04, 4.75
FONT = 12
fig, ax = new_axes(WIDTH, HEIGHT)


def top(y):
    return HEIGHT - y


names = ["DB-First", "LLM-First", "Middle-Layer", "Pipe-Connected", "Platform-Based"]
centers = [LEFT + LABEL_W + COL_W * (index + 0.5) for index in range(5)]

# rating table of the survey (Table 3)
rows = [("Coupling Degree", ["✓", "×", "≈", "×", "≈"]),
        ("Real-Time", ["✓", "×", "≈", "≈", "✓"]),
        ("Scalability", ["Limited by DB", "Limited by LLM", "✓", "✓", "✓"]),
        ("Extensibility", ["×", "✓", "✓", "✓", "✓"]),
        ("Complexity", ["×", "×", "✓", "≈", "×"]),
        ("Security", ["✓", "×", "≈", "≈", "✓"])]

# sketches, one per strategy
for center_x, title in zip(centers, names):
    label(ax, center_x, top(0.15), title, fontsize=13, weight="bold")
SKETCH_W, SKETCH_TOP, SKETCH_H = 1.5, 0.4, 1.1
sketch_mid = top(SKETCH_TOP + SKETCH_H / 2)
inner_y = top(SKETCH_TOP + SKETCH_H - 0.3)

center_x = centers[0]
box(ax, center_x, sketch_mid, SKETCH_W, SKETCH_H, "", edge=CLASSIC)
label(ax, center_x, top(SKETCH_TOP + 0.22), "DBMS", fontsize=FONT, weight="bold")
box(ax, center_x, inner_y, 0.9, 0.4, "LLM", edge=LEARNED, fontsize=FONT)

center_x = centers[1]
box(ax, center_x, sketch_mid, SKETCH_W, SKETCH_H, "", edge=LEARNED)
label(ax, center_x, top(SKETCH_TOP + 0.22), "LLM", fontsize=FONT, weight="bold")
box(ax, center_x, inner_y, 0.9, 0.4, "DBMS", edge=CLASSIC, fontsize=FONT)

center_x = centers[2]
layer_y, pair_y = top(SKETCH_TOP + 0.17), top(SKETCH_TOP + SKETCH_H - 0.2)
box(ax, center_x, layer_y, SKETCH_W, 0.34, "middle layer", fill=FILL, fontsize=FONT)
for offset, text, edge in [(-0.4, "DBMS", CLASSIC), (0.4, "LLM", LEARNED)]:
    box(ax, center_x + offset, pair_y, 0.7, 0.4, text, edge=edge, fontsize=FONT, padx=0.08)
    arrow(ax, (center_x + offset, pair_y + 0.2), (center_x + offset, layer_y - 0.17), style="<|-|>", ms=10)

center_x = centers[3]
pipe_y = top(SKETCH_TOP + SKETCH_H / 2 + 0.1)
box(ax, center_x - 0.5, pipe_y, 0.62, 0.4, "DBMS", edge=CLASSIC, fontsize=FONT, padx=0.06)
box(ax, center_x + 0.5, pipe_y, 0.54, 0.4, "LLM", edge=LEARNED, fontsize=FONT, padx=0.06)
arrow(ax, (center_x - 0.17, pipe_y), (center_x + 0.2, pipe_y), style="<|-|>", ms=10, lw=2.2)
label(ax, center_x, pipe_y + 0.42, "data pipes", fontsize=FONT)

center_x = centers[4]
ax.add_patch(Rectangle((center_x - SKETCH_W / 2, top(SKETCH_TOP + SKETCH_H)), SKETCH_W, SKETCH_H, fc="white", ec=INK,
                       lw=1.4, ls=(0, (4, 3)), zorder=1))
label(ax, center_x, top(SKETCH_TOP + 0.22), "cloud platform", fontsize=FONT, weight="bold")
box(ax, center_x - 0.38, inner_y, 0.64, 0.4, "DBMS", edge=CLASSIC, fontsize=FONT, padx=0.06)
box(ax, center_x + 0.42, inner_y, 0.56, 0.4, "LLM", edge=LEARNED, fontsize=FONT, padx=0.06)

# table
table_top, header_h, row_h = SKETCH_TOP + SKETCH_H + 0.25, 0.36, 0.34
ax.add_patch(Rectangle((LEFT, top(table_top + header_h)), LABEL_W + 5 * COL_W, header_h, fc=FILL, ec=INK, lw=1.0, zorder=1))
label(ax, LEFT + 0.1, top(table_top + header_h / 2), "Dimension", fontsize=FONT, weight="bold", ha="left")
for center_x, name in zip(centers, names):
    label(ax, center_x, top(table_top + header_h / 2), name, fontsize=FONT, weight="bold")
SYMBOL_FILL = {"✓": "#c5d3e8", "≈": LEARNED_TINT, "×": "white"}   # shade is strength, not good or bad
for row, (row_name, cells) in enumerate(rows):
    row_top = table_top + header_h + row * row_h
    ax.add_patch(Rectangle((LEFT, top(row_top + row_h)), LABEL_W, row_h, fc="white", ec=INK, lw=1.0, zorder=1))
    label(ax, LEFT + 0.1, top(row_top + row_h / 2), row_name, fontsize=FONT, ha="left")
    for center_x, text in zip(centers, cells):
        is_symbol = text in SYMBOL_FILL
        ax.add_patch(Rectangle((center_x - COL_W / 2, top(row_top + row_h)), COL_W, row_h,
                               fc=SYMBOL_FILL.get(text, "white"), ec=INK, lw=1.0, zorder=1))
        label(ax, center_x, top(row_top + row_h / 2), text, fontsize=16 if is_symbol else FONT,
              weight="bold" if is_symbol else "normal")
legend_top = table_top + header_h + 6 * row_h + 0.25
label(ax, LEFT, top(legend_top), "✓ strong    ≈ moderate    × weak", fontsize=FONT, ha="left")
label(ax, LEFT, top(legend_top + 0.27),
      "ratings of the survey; shading shows strength, not good or bad: high complexity is a cost", fontsize=FONT, ha="left")
save_diagram(fig, "F20_integration_map")
