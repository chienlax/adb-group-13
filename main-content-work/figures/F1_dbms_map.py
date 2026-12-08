"""F1: map of a DBMS, where machine learning (AI4DB) and LLMs (LLM x DATA) enter each part, and the four papers.

One data unit is one inch, and the figure is drawn at the size it has on the slide, so a font size in pt is its slide size.
"""
from _draw import arrow, box, crop_fractions, label, new_axes, save_diagram, text_size
from style import FILL, INK, LEARNED, LEARNED_TINT, MUTED

SIDE_W, MID_W, GAP, MARGIN = 3.1, 1.9, 0.3, 0.12
W = 2 * SIDE_W + MID_W + 2 * GAP + 2 * MARGIN
H = 6.1
left_x = MARGIN + SIDE_W / 2
mid_x = MARGIN + SIDE_W + GAP + MID_W / 2
right_x = W - MARGIN - SIDE_W / 2
SIDE_FS, MID_FS, BADGE_FS = 12, 13, 12
LINE_H = SIDE_FS * 1.2 / 72
PAD_Y = 0.08
BADGE_H = 0.27

fig, ax = new_axes(W, H)
DASH = (0, (2, 2))


def top(y):
    return H - y


# column headers
label(ax, left_x, top(0.3), "Learned with machine learning\nAI for DB (Li et al. 2021)", fontsize=13, weight="bold", color=LEARNED)
label(ax, mid_x, top(0.3), "Part of the DBMS", fontsize=13, weight="bold")
label(ax, right_x, top(0.3), "With a large language model\nLLM for data (Zhou et al. 2025)", fontsize=13, weight="bold", color=LEARNED)

# one row per part: (name, ML entry of AI4DB, LLM entry, paper on the ML side, paper on the LLM side)
rows = [
    ("Interface", None, "Data analysis:\nNL2SQL (text-to-SQL)", None, "BIRD"),
    ("Parser", None, None, None, None),
    ("Optimizer", "Optimization: cardinality and cost\nestimation, join order, end-to-end",
     "System optimization: query\nrewrite, hint and plan selection", "Bao", None),
    ("Executor", None, "LLM as an operator or UDF\n(Yan et al. 2025)", None, None),
    ("Storage and\naccess methods", "Design: learned indexes, learned\ndata structures, transactions", None,
     "Learned index", None),
]
ys = [top(1.15 + 0.75 * i) for i in range(len(rows))]
MID_H = 0.58
mid_boxes = {}
side_boxes = {}
for y, (name, ml_entry, llm_entry, ml_paper, llm_paper) in zip(ys, rows):
    box(ax, mid_x, y, MID_W, MID_H, name, edge=INK, fill=FILL, fontsize=MID_FS)
    mid_boxes[name] = (mid_x - MID_W / 2, y - MID_H / 2, mid_x + MID_W / 2, y + MID_H / 2)
    for x, entry, paper, side in [(left_x, ml_entry, ml_paper, -1), (right_x, llm_entry, llm_paper, 1)]:
        if entry is None:
            label(ax, x, y, "—", fontsize=MID_FS, color=MUTED)
            continue
        w, h = box(ax, x, y, SIDE_W, None, entry, edge=LEARNED, fill=LEARNED_TINT, fontsize=SIDE_FS, pady=PAD_Y)
        arrow(ax, (x - side * SIDE_W / 2, y), (mid_x + side * MID_W / 2 + side * 0.03, y),
              color=LEARNED, ls=DASH, lw=1.5)
        if paper:
            bw = text_size(ax, paper, BADGE_FS, "bold")[0] + 0.2
            bx = x + side * (SIDE_W / 2 - bw / 2 - 0.12)
            badge_y = y + h / 2 + BADGE_H / 2 - 0.03
            box(ax, bx, badge_y, bw, BADGE_H, paper, edge=LEARNED, fill=LEARNED, fontsize=BADGE_FS, weight="bold",
                color="white")
            side_boxes[paper] = (bx - bw / 2, badge_y - BADGE_H / 2, bx + bw / 2, badge_y + BADGE_H / 2)
for i in range(len(rows) - 1):
    arrow(ax, (mid_x, ys[i] - MID_H / 2), (mid_x, ys[i + 1] + MID_H / 2))

# configuration, monitoring and security act on the whole system
yb = top(5.1)
box(ax, mid_x, yb, MID_W, MID_H, "Configuration,\nmonitoring, security", edge=INK, fill=FILL, fontsize=MID_FS)
box(ax, left_x, yb, SIDE_W, None,
    "Configuration: knobs, index and\nview advisor; monitoring: health,\nperformance prediction; security:\naccess, injection",
    edge=LEARNED, fill=LEARNED_TINT, fontsize=SIDE_FS, pady=PAD_Y)
box(ax, right_x, yb, SIDE_W, None, "System optimization:\nconfiguration tuning,\nanomaly diagnosis",
    edge=LEARNED, fill=LEARNED_TINT, fontsize=SIDE_FS, pady=PAD_Y)
for x, side in [(left_x, -1), (right_x, 1)]:
    arrow(ax, (x - side * SIDE_W / 2, yb), (mid_x + side * MID_W / 2 + side * 0.03, yb),
          color=LEARNED, ls=DASH, lw=1.5)

# whole-system frame: the survey of Yan et al. sorts how the DBMS and an LLM are connected
frame_y = yb - 0.48 - 0.12 - 0.15
ax.plot([0.03, W - 0.03, W - 0.03, 0.03, 0.03], [frame_y, frame_y, H - 0.03, H - 0.03, frame_y],
        color=LEARNED, lw=1.3, ls=(0, (5, 3)), zorder=1)
pill = "Whole system: five integration strategies (Yan et al. 2025)"
pw = box(ax, mid_x, frame_y, None, 0.3, pill, edge=LEARNED, fill=LEARNED, fontsize=SIDE_FS, weight="bold",
         color="white", padx=0.15)[0]

frac = crop_fractions(fig, {
    "storage": mid_boxes["Storage and\naccess methods"], "optimizer": mid_boxes["Optimizer"],
    "interface": mid_boxes["Interface"], "frame": (0.03, frame_y - 0.15, W - 0.03, H - 0.03),
    "badge_bao": side_boxes["Bao"], "badge_index": side_boxes["Learned index"], "badge_bird": side_boxes["BIRD"]})
print("F1_BOXES =", {name: tuple(float(v) for v in fractions) for name, fractions in frac.items()})
print("figure size in inches:", round(W, 2), "x", round(H, 2))
save_diagram(fig, "F1_dbms_map")
