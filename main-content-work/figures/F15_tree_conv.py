"""F15: tree convolution filter on the binarized plan tree, and the network head that follows.

One data unit is one inch, and the figure is drawn at the size it has on the slide, so a font size in pt is its slide size.
"""
from matplotlib.patches import Polygon

from _draw import arrow, box, label, new_axes, save_diagram, text_size
from style import CLASSIC, INK, LEARNED, MUTED, NULL_FILL

WIDTH, HEIGHT = 7.95, 4.6
NODE_H, FONT = 0.34, 12
fig, ax = new_axes(WIDTH, HEIGHT)


def top(y):
    return HEIGHT - y


levels = [top(0.95 + 0.75 * level) for level in range(4)]
positions = {"Aggregate": (2.0, levels[0]), "Merge join": (2.0, levels[1]), "Sort": (1.1, levels[2]),
             "Seq scan B": (3.05, levels[2]), "Seq scan A": (0.6, levels[3])}
nulls = {"null 1": (3.1, levels[1]), "null 2": (1.6, levels[3])}
links = [("Aggregate", "Merge join"), ("Aggregate", "null 1"), ("Merge join", "Sort"), ("Merge join", "Seq scan B"),
         ("Sort", "Seq scan A"), ("Sort", "null 2")]
all_positions = {**positions, **nulls}

# active filter on the upper parent, ghost filter on the lower parent
for parent, left, right, alpha, line_style in [("Sort", "Seq scan A", "null 2", 0.10, (0, (4, 3))),
                                               ("Merge join", "Sort", "Seq scan B", 0.22, "-")]:
    (parent_x, parent_y), (left_x, left_y), (right_x, right_y) = (all_positions[name] for name in (parent, left, right))
    ax.add_patch(Polygon([(parent_x, parent_y + 0.3), (left_x - 0.55, left_y - 0.3), (right_x + 0.4, right_y - 0.3)],
                         closed=True, fc=LEARNED, alpha=alpha, ec=LEARNED, lw=2.0, ls=line_style, zorder=1.5))
for upper, lower in links:
    (upper_x, upper_y), (lower_x, lower_y) = all_positions[upper], all_positions[lower]
    ax.plot([upper_x, lower_x], [upper_y - NODE_H / 2, lower_y + NODE_H / 2], color=INK, lw=1.5, zorder=2)
for name, (x, y) in positions.items():
    box(ax, x, y, None, NODE_H, name, edge=CLASSIC, fontsize=FONT, padx=0.1)
for name, (x, y) in nulls.items():
    box(ax, x, y, 0.55, NODE_H, "null", edge=MUTED, fill=NULL_FILL, fontsize=FONT, color=MUTED, lw=1.2)

label(ax, 4.5, top(0.4), "out(node) = ReLU(W_p·x_parent +\nW_l·x_left + W_r·x_right + b)", fontsize=13,
      ha="left")
label(ax, 4.5, top(1.95), "filter: parent +\nleft and right child", fontsize=FONT, color=LEARNED, ha="left", weight="bold")
label(ax, 2.95, top(3.2), "slides to the next parent\nwith the same weights", fontsize=FONT, color=LEARNED, ha="left")
arrow(ax, (2.88, levels[3]), (2.1, levels[3]), color=LEARNED, ls=(0, (3, 2)))

# network head: one row of boxes under the tree
steps = [("stack 3 layers", "normal"), ("dynamic pooling:\none vector per plan", "normal"),
         ("2 fully connected\nlayers", "normal"), ("predicted run time", "bold")]
widths = [text_size(ax, text, FONT, weight)[0] + 0.24 for text, weight in steps]
head_y, arrow_gap = top(4.25), 0.35
arrow(ax, (widths[0] / 2 + 0.04, top(3.65)), (widths[0] / 2 + 0.04, head_y + 0.33), color=LEARNED, lw=1.8)
left_edge = 0.04
for index, ((text, weight), width) in enumerate(zip(steps, widths)):
    box(ax, left_edge + width / 2, head_y, width, None, text, edge=LEARNED,
        fontsize=FONT, weight=weight, pady=0.1)
    if index < len(steps) - 1:
        arrow(ax, (left_edge + width, head_y), (left_edge + width + arrow_gap, head_y), color=LEARNED, lw=1.8)
    left_edge += width + arrow_gap
save_diagram(fig, "F15_tree_conv")
