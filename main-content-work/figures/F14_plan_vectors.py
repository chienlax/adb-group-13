"""F14: a plan tree, its binarized form with null children, and the vector of each node.

One data unit is one inch, and the figure is drawn at the size it has on the slide, so a font size in pt is its slide size.
"""
from matplotlib.patches import Rectangle

from _draw import bracket, box, label, new_axes, save_diagram
from style import CLASSIC, CLASSIC_TINT, INK, LEARNED, MUTED, NULL_FILL

WIDTH, HEIGHT = 11.3, 4.15
FONT, NODE_H, LEVEL_PITCH = 12, 0.34, 0.75
fig, ax = new_axes(WIDTH, HEIGHT)


def top(y):
    return HEIGHT - y


def draw_tree(positions, nulls, links):
    for name, (x, y) in positions.items():
        box(ax, x, y, None, NODE_H, name, edge=CLASSIC, fontsize=FONT, padx=0.1)
    for x, y in nulls:
        box(ax, x, y, 0.55, NODE_H, "null", edge=MUTED, fill=NULL_FILL, fontsize=FONT, color=MUTED, lw=1.2)
    for (x0, y0), (x1, y1) in links:
        ax.plot([x0, x1], [y0 - NODE_H / 2, y1 + NODE_H / 2], color=INK, lw=1.5, zorder=1)


levels = [top(0.75 + LEVEL_PITCH * level) for level in range(4)]
label(ax, 1.25, top(0.15), "plan tree", fontsize=14, weight="bold")
label(ax, 4.7, top(0.15), "binarized tree", fontsize=14, weight="bold")
label(ax, 9.1, top(0.15), "vector of each node", fontsize=14, weight="bold")

plan = {"Aggregate": (1.25, levels[0]), "Merge join": (1.25, levels[1]), "Sort": (0.55, levels[2]),
        "Seq scan B": (1.9, levels[2]), "Seq scan A": (0.55, levels[3])}
draw_tree(plan, [], [(plan["Aggregate"], plan["Merge join"]), (plan["Merge join"], plan["Sort"]),
                     (plan["Merge join"], plan["Seq scan B"]), (plan["Sort"], plan["Seq scan A"])])

binarized = {"Aggregate": (4.9, levels[0]), "Merge join": (4.9, levels[1]), "Sort": (4.0, levels[2]),
             "Seq scan B": (5.95, levels[2]), "Seq scan A": (3.5, levels[3])}
null_aggregate, null_sort = (6.0, levels[1]), (4.5, levels[3])
draw_tree(binarized, [null_aggregate, null_sort],
          [(binarized["Aggregate"], binarized["Merge join"]), (binarized["Aggregate"], null_aggregate),
           (binarized["Merge join"], binarized["Sort"]), (binarized["Merge join"], binarized["Seq scan B"]),
           (binarized["Sort"], binarized["Seq scan A"]), (binarized["Sort"], null_sort)])

OPERATORS = ["Agg", "Merge join", "Hash join", "Loop join", "Sort", "Seq scan", "Index scan"]
CELL_W, CELL_H, ROW_PITCH, VECTOR_X = 0.27, 0.3, 0.34, 8.15
CARD_W, COST_W = 0.68, 0.5
rows = [("Aggregate", 0, "1", "920"), ("Merge join", 1, "5,000", "900"), ("Sort", 4, "20,000", "600"),
        ("Seq scan A", 5, "20,000", "300"), ("Seq scan B", 5, "8,000", "120"),
        ("null (Aggregate)", None, "0", "0"), ("null (Sort)", None, "0", "0")]
for row, (name, operator, cardinality, cost) in enumerate(rows):
    row_y = top(1.1 + row * ROW_PITCH + CELL_H)
    is_null = operator is None
    label(ax, VECTOR_X - 0.08, row_y + CELL_H / 2, name, ha="right", fontsize=FONT, color=MUTED if is_null else INK)
    for column in range(7):
        is_one = column == operator
        ax.add_patch(Rectangle((VECTOR_X + column * CELL_W, row_y), CELL_W, CELL_H, fc=LEARNED if is_one else "white",
                               ec=INK, lw=1.0, zorder=2))
        ax.text(VECTOR_X + (column + 0.5) * CELL_W, row_y + CELL_H / 2, "1" if is_one else "0", ha="center",
                va="center", fontsize=FONT, color="white" if is_one else INK, zorder=3)
    for part, (value, width) in enumerate([(cardinality, CARD_W), (cost, COST_W)]):
        part_x = VECTOR_X + 7 * CELL_W + part * CARD_W
        ax.add_patch(Rectangle((part_x, row_y), width, CELL_H, fc=NULL_FILL if is_null else CLASSIC_TINT, ec=INK,
                               lw=1.0, zorder=2))
        ax.text(part_x + width / 2, row_y + CELL_H / 2, value, ha="center", va="center", fontsize=FONT, zorder=3)
header_y = top(1.0)
for column, operator in enumerate(OPERATORS):
    ax.text(VECTOR_X + (column + 0.5) * CELL_W - 0.05, header_y, operator, ha="left", va="bottom", rotation=45,
            rotation_mode="anchor", fontsize=FONT, color=INK)
ax.text(VECTOR_X + 7 * CELL_W + CARD_W / 2, header_y, "card", ha="center", va="bottom", fontsize=FONT)
ax.text(VECTOR_X + 7 * CELL_W + CARD_W + COST_W / 2, header_y, "cost", ha="center", va="bottom", fontsize=FONT)

bracket_y = top(3.55)
vector_end = VECTOR_X + 7 * CELL_W
bracket(ax, VECTOR_X, vector_end, bracket_y, down=False, color=LEARNED, tick=0.1)
bracket(ax, vector_end + 0.05, vector_end + CARD_W + COST_W, bracket_y, down=False, color=CLASSIC, tick=0.1)
label(ax, VECTOR_X, bracket_y - 0.22, "operator (one-hot)", fontsize=FONT, color=LEARNED, ha="left")
label(ax, vector_end + CARD_W + COST_W, bracket_y - 0.48, "estimates from the optimizer", fontsize=FONT, color=CLASSIC,
      ha="right")
save_diagram(fig, "F14_plan_vectors")
