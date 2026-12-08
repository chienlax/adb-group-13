"""F2: a B-tree and a learned model both map a key to a position in a sorted array.

One data unit is one inch, and the figure is drawn at the size it has on the slide, so a font size in pt is its slide size.
"""
from _draw import arrow, box, bracket, cell_strip, label, new_axes, save_diagram
from style import CLASSIC, FILL, LEARNED, MUTED

PANEL_W, PANEL_GAP, H = 4.0, 0.2, 4.1
CELL_W, CELL_H, ARRAY_TOP = 0.33, 0.32, 3.0
LEAF_PAD = 0.07

fig, ax = new_axes(2 * PANEL_W + PANEL_GAP, H)


def top(y):
    return H - y


tree_x = 0.0
model_x = PANEL_W + PANEL_GAP
label(ax, tree_x + PANEL_W / 2, top(0.15), "(a) B-tree", fontsize=15, weight="bold")
label(ax, model_x + PANEL_W / 2, top(0.15), "(b) Learned index", fontsize=15, weight="bold")

# (a) B-tree: root, two nodes, four leaf pages, then the sorted array
root_x = tree_x + 2.0
root_y, node_y, leaf_y = top(0.75), top(1.5), top(2.25)
label(ax, tree_x + 0.3, root_y, "key", fontsize=13)
box(ax, root_x, root_y, None, None, "root", edge=CLASSIC, fontsize=13, padx=0.15)
arrow(ax, (tree_x + 0.6, root_y), (root_x - 0.45, root_y))
for node_cx, leaf_cxs in [(tree_x + 1.0, (0.47, 1.47)), (tree_x + 3.0, (2.47, 3.47))]:
    box(ax, node_cx, node_y, None, None, "node", edge=CLASSIC, fontsize=13, padx=0.15)
    arrow(ax, (root_x, root_y - 0.2), (node_cx, node_y + 0.2), color=CLASSIC)
    for leaf_cx in leaf_cxs:
        box(ax, tree_x + leaf_cx, leaf_y, None, None, "leaf page", edge=CLASSIC, fontsize=12, padx=LEAF_PAD)
        arrow(ax, (node_cx, node_y - 0.2), (tree_x + leaf_cx, leaf_y + 0.2), color=CLASSIC)
array_y = top(ARRAY_TOP + CELL_H)
cell_strip(ax, tree_x + 0.02, array_y, [""] * 12, w=CELL_W, h=CELL_H, fills=[FILL] * 12)
label(ax, tree_x + PANEL_W - 0.02, array_y + CELL_H + 0.17, "sorted array", fontsize=12, color=MUTED, ha="right")
page_x0 = tree_x + 0.02 + 3 * CELL_W
arrow(ax, (tree_x + 1.47, leaf_y - 0.2), (tree_x + 1.47, array_y + CELL_H + 0.02))
bracket(ax, page_x0, page_x0 + 3 * CELL_W, array_y - 0.1, down=False)
label(ax, tree_x + PANEL_W / 2, top(3.75), "page: position pos … pos + page size", fontsize=12)
label(ax, tree_x + PANEL_W / 2, top(4.0), "error: 0 to page size", fontsize=12, weight="bold")

# (b) learned index: one model, one predicted position, the error bounds
model_cx, model_y = model_x + 2.2, top(0.85)
label(ax, model_x + 0.3, model_y, "key", fontsize=13)
box(ax, model_cx, model_y, 2.0, None, "model f(key)", edge=LEARNED, fontsize=14, weight="bold", pady=0.1)
arrow(ax, (model_x + 0.6, model_y), (model_cx - 1.0, model_y))
cell_strip(ax, model_x + 0.02, array_y, [""] * 12, w=CELL_W, h=CELL_H, fills=[FILL] * 12)
label(ax, model_x + PANEL_W - 0.02, array_y + CELL_H + 0.17, "sorted array", fontsize=12, color=MUTED, ha="right")
predicted_x = model_x + 0.02 + 6.5 * CELL_W
arrow(ax, (model_cx, model_y - 0.28), (predicted_x, array_y + CELL_H + 0.02), color=LEARNED, lw=1.8)
label(ax, model_cx - 0.15, top(1.85), "predicted position p̂", fontsize=12, color=LEARNED, ha="right")
bracket(ax, model_x + 0.02 + 4 * CELL_W, model_x + 0.02 + 9 * CELL_W, array_y - 0.1, down=False, color=LEARNED)
label(ax, model_x + PANEL_W / 2, top(3.75), "p̂ + min error … p̂ + max error", fontsize=12)
label(ax, model_x + PANEL_W / 2, top(4.0), "local search inside the error bounds", fontsize=12, weight="bold")
save_diagram(fig, "F2_btree_vs_model")
