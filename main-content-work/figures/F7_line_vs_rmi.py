"""F7: one line over all keys versus a two-stage RMI with two expert lines."""
import numpy as np

from style import *
import examples

keys = np.array(examples.KEYS)
positions = np.array(examples.POS)
experts = examples.rmi_experts()

fig, (left, right) = plt.subplots(1, 2, figsize=(6.6, 3.2), sharey=True, gridspec_kw={"wspace": 0.05})
grid = np.linspace(0, 48, 100)

errs = examples.errors(examples.KEYS, examples.POS, examples.A_HAND, examples.B_HAND)
width = max(errs) - min(errs)
left.plot(grid, grid / 4, color=LEARNED, lw=2.5)
left.vlines(keys, keys / 4, positions, color=BAD, lw=2)
left.scatter(keys, positions, s=40, color=INK, zorder=3)
left.text(47.5, 0.2, f"one line p̂ = key/4\nerror range {width:.1f} positions", ha="right", va="bottom",
          fontsize=12)
left.set_ylabel("position in the sorted array", fontsize=13)
left.set_xlabel("key", fontsize=13)

for j, ex in experts.items():
    ks = np.array(ex["keys"])
    ps = np.array(ex["pos"])
    span = np.linspace(ks.min() - 1, ks.max() + 1, 20)
    right.plot(span, ex["a"] * span + ex["b"], color=LEARNED, lw=2.5)
    right.vlines(ks, ex["a"] * ks + ex["b"], ps, color=BAD, lw=2)
    right.scatter(ks, ps, s=40, color=INK, zorder=3)
    w = ex["emax"] - ex["emin"]
    label_x, label_y = (0.8, 9.8) if j == 0 else (27, 3.0)
    right.text(label_x, label_y, f"expert {j}:\nerror width\n{w:.2f} positions", ha="left", va="center", fontsize=12)
right.axvline(24, ymax=1.0, color=MUTED, ls="--", lw=1.5, clip_on=False)
right.text(24, 12.9, "router: expert = floor(2·p̂/12)", ha="center", va="bottom", fontsize=12, color=INK)
right.set_xlabel("key", fontsize=13)
for ax in (left, right):
    ax.set_xlim(0, 48)
    ax.set_ylim(-1, 12.8)
    ax.tick_params(labelsize=12)
left.set_yticks(range(0, 13, 4))
fig.subplots_adjust(left=0.115, right=0.995, top=0.9, bottom=0.17)
save(fig, "F7_line_vs_rmi", pad=0.03)
