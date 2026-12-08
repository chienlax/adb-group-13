"""F6: two-stage recursive model index on the 12 keys of the example.

One data unit is one inch, and the figure is drawn at the size it has on the slide, so a font size in pt is its slide size.
"""
import style  # noqa: F401  (adds checks/ to the path)
import examples
from _draw import arrow, box, bracket, cell_strip, label, new_axes, save_diagram
from style import FILL, LEARNED, LEARNED_TINT, MUTED

experts = examples.rmi_experts()
for expert_index, expert in experts.items():
    print(expert_index, expert["keys"], expert["a"], expert["b"], round(expert["emax"] - expert["emin"], 2))
assert examples.KEYS == experts[0]["keys"] + experts[1]["keys"]

CELL_W, CELL_H = 0.5, 0.45
ARRAY_X = 1.0
WIDTH, HEIGHT = ARRAY_X + 12 * CELL_W + 0.05, 3.8
fig, ax = new_axes(WIDTH, HEIGHT)


def top(y):
    return HEIGHT - y


middle_x = ARRAY_X + 6 * CELL_W
box(ax, middle_x, top(0.25), None, None, "Stage 1: p̂ = key / 4 (all 12 keys)", edge=LEARNED, fontsize=13, weight="bold",
    padx=0.2, pady=0.1)
label(ax, middle_x, top(0.85), "expert =\nfloor(2 · p̂ / 12)", fontsize=12)

array_y = top(2.55 + CELL_H)
cell_strip(ax, ARRAY_X, array_y, examples.KEYS, w=CELL_W, h=CELL_H, fills=[LEARNED_TINT] * 6 + [FILL] * 6, fontsize=13)
label(ax, ARRAY_X - 0.08, array_y + CELL_H / 2, "sorted\nkeys", ha="right", fontsize=12, color=MUTED)
for expert_index, expert in experts.items():
    center_x = ARRAY_X + (6 * expert_index + 3) * CELL_W
    sign = "−" if expert["b"] < 0 else "+"
    text = (f"Stage 2, expert {expert_index}:\np̂ = {expert['a']:.2f}·key {sign} {abs(expert['b']):.2f}\n"
            f"(keys {expert['keys'][0]}–{expert['keys'][-1]})")
    box(ax, center_x, top(1.55), None, None, text, edge=LEARNED, fontsize=13, padx=0.15, pady=0.1)
    arrow(ax, (middle_x + (-0.6 if expert_index == 0 else 0.6), top(0.47)), (center_x, top(1.15)), color=LEARNED, lw=1.8)
    arrow(ax, (center_x, top(1.95)), (center_x, array_y + CELL_H + 0.2), color=LEARNED, ls=(0, (3, 2)), lw=1.8)
    bracket(ax, ARRAY_X + 6 * expert_index * CELL_W + 0.04, ARRAY_X + (6 * expert_index + 6) * CELL_W - 0.04,
            array_y + CELL_H + 0.1, down=True, color=LEARNED)
    label(ax, center_x, array_y - 0.22, f"error range {expert['emax'] - expert['emin']:.2f}", fontsize=13, weight="bold")
label(ax, middle_x, array_y - 0.62, "the stage-1 output picks the expert; no search between stages", fontsize=12, color=MUTED)
save_diagram(fig, "F6_rmi")
