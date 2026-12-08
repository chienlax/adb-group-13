"""F16: the Bao loop: hint sets, candidate plans, a learned value model, Thompson sampling, retraining.

One data unit is one inch, and the figure is drawn at the size it has on the slide, so a font size in pt is its slide size.
"""
from matplotlib.patches import Circle

from _draw import arrow, box, label, new_axes, save_diagram, text_size
from style import CLASSIC, FILL, INK, LEARNED, MUTED

WIDTH, HEIGHT = 8.3, 4.85
FONT = 12
fig, ax = new_axes(WIDTH, HEIGHT)


def top(y):
    return HEIGHT - y


def draw_tree_icon(center_x, center_y, nodes, links):
    for parent, child in links:
        ax.plot([center_x + nodes[parent][0], center_x + nodes[child][0]],
                [center_y + nodes[parent][1], center_y + nodes[child][1]], color=INK, lw=1.5, zorder=2)
    for offset_x, offset_y in nodes:
        ax.add_patch(Circle((center_x + offset_x, center_y + offset_y), 0.1, fc=CLASSIC, ec=INK, lw=1.1, zorder=3))


icons = [
    ([(0, 0.3), (-0.3, -0.15), (0.3, -0.15)], [(0, 1), (0, 2)]),
    ([(0, 0.32), (-0.25, 0.0), (-0.45, -0.32), (0.05, -0.32)], [(0, 1), (1, 2), (1, 3)]),
    ([(0, 0.32), (0.0, 0.0), (-0.25, -0.32), (0.25, -0.32)], [(0, 1), (1, 2), (1, 3)]),
]
hints = ["H0  no hint", "H1  no nested loop", "H2  no hash join"]
hint_rows = [top(0.75), top(1.7), top(2.65)]
middle_y = hint_rows[1]

# top row: query, optimizer, one hint box and one plan tree per hint set, vectorizer
LEFT, RIGHT, ARROW_GAP = 0.04, WIDTH - 0.04, 0.3
sql_w = text_size(ax, "SQL query", 13)[0] + 0.26
optimizer_text = "Query optimizer\n(PostgreSQL)"
optimizer_w = text_size(ax, optimizer_text, 13)[0] + 0.26
hint_w = max(text_size(ax, hint, FONT)[0] for hint in hints) + 0.24
vectorize_text = "Vectorize each\nplan tree"
vectorize_w = text_size(ax, vectorize_text, FONT)[0] + 0.24
optimizer_left = LEFT + sql_w + ARROW_GAP
hint_left = optimizer_left + optimizer_w + 0.4
icon_x = hint_left + hint_w + ARROW_GAP + 0.45
vectorize_left = RIGHT - vectorize_w
box(ax, LEFT + sql_w / 2, middle_y, sql_w, None, "SQL query", fill=FILL, fontsize=13, pady=0.12)
box(ax, optimizer_left + optimizer_w / 2, middle_y, optimizer_w, None, optimizer_text, edge=CLASSIC, fontsize=13,
    pady=0.1)
arrow(ax, (LEFT + sql_w, middle_y), (optimizer_left, middle_y))
for row_y, hint, (nodes, links) in zip(hint_rows, hints, icons):
    box(ax, hint_left + hint_w / 2, row_y, hint_w, 0.4, hint, fill=FILL, fontsize=FONT)
    arrow(ax, (optimizer_left + optimizer_w, middle_y + (row_y - middle_y) * 0.25), (hint_left, row_y))
    arrow(ax, (hint_left + hint_w, row_y), (icon_x - 0.5, row_y))
    draw_tree_icon(icon_x, row_y, nodes, links)
    arrow(ax, (icon_x + 0.5, row_y), (vectorize_left, middle_y + (row_y - middle_y) * 0.25))
box(ax, vectorize_left + vectorize_w / 2, middle_y, vectorize_w, None, vectorize_text, fill=FILL, fontsize=FONT, pady=0.1)
label(ax, hint_left + hint_w / 2, top(0.2), "one candidate plan per hint set", fontsize=FONT, color=MUTED)

# bottom row, right to left: value model, Thompson sampling, execution, experience
bottom_y = top(3.75)
steps = [("Tree convolutional\nnetwork: predicted\nrun time per plan", LEARNED, "bold"),
         ("Thompson sampling\npicks one plan", INK, "normal"), ("Execution\nengine", INK, "normal"),
         ("Experience:\n(plan, measured run time)", INK, "normal")]
right_edge = WIDTH - 0.04
step_centers = []
for index, (text, edge, weight) in enumerate(steps):
    width, height = text_size(ax, text, FONT, weight)[0] + 0.24, text_size(ax, text, FONT, weight)[1] + 0.2
    center_x = right_edge - width / 2
    box(ax, center_x, bottom_y, width, height, text, edge=edge, fill=FILL if edge == INK else None, fontsize=FONT,
        weight=weight)
    step_centers.append((center_x, width, height))
    if index > 0:
        arrow(ax, (right_edge + 0.35, bottom_y), (right_edge + 0.03, bottom_y))
    right_edge -= width + 0.35
model_x, model_w, model_h = step_centers[0]
arrow(ax, (model_x, middle_y - 0.3), (model_x, bottom_y + model_h / 2))
experience_x, _, experience_h = step_centers[-1]
loop_y = top(4.45)
ax.plot([experience_x, experience_x, model_x - 0.3], [bottom_y - experience_h / 2, loop_y, loop_y], color=LEARNED, lw=1.6,
        ls=(0, (4, 3)), zorder=3)
arrow(ax, (model_x - 0.3, loop_y), (model_x - 0.3, bottom_y - model_h / 2), color=LEARNED, ls=(0, (4, 3)))
label(ax, (experience_x + model_x - 0.3) / 2, loop_y - 0.25, "retrain every n queries on the last k experiences",
      fontsize=FONT, color=LEARNED)
save_diagram(fig, "F16_bao_loop")
