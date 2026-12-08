"""F4: error band around the hand line and the search window of key 34."""
import numpy as np

from style import *
import examples

keys = np.array(examples.KEYS)
positions = np.array(examples.POS)
errs = examples.errors(examples.KEYS, examples.POS, examples.A_HAND, examples.B_HAND)
emin, emax = min(errs), max(errs)

fig, ax = plt.subplots(figsize=(8.2, 4.5))
grid = np.linspace(0, 48, 100)
ax.fill_between(grid, grid / 4 + emin, grid / 4 + emax, color=LEARNED, alpha=0.18, lw=0,
                label="band p̂ + min error … p̂ + max error")
ax.plot(grid, grid / 4, color=LEARNED, lw=2.5, label="model p̂ = key/4")
ax.scatter(keys, positions, s=70, color=INK, zorder=6, label="keys")

key = 34
pred = examples.predict(key)
lo, hi = pred + emin, pred + emax
true_pos = examples.POS[examples.KEYS.index(key)]
ax.plot([key, key], [lo, hi], color=BAD, lw=5, solid_capstyle="butt", zorder=4)
ax.scatter([key], [true_pos], s=200, facecolor="none", edgecolor=GOOD, lw=3, zorder=5)
ax.scatter([key] * 4, [7, 8, 9, 10], marker="_", s=400, color=INK, lw=2, zorder=5)
ax.scatter([key], [pred], marker="D", s=70, color=BAD, zorder=5)
ax.annotate(f"lookup of key 34: p̂ = {pred}\nsearch range [{lo}, {hi}] → positions 7..10\ntrue position {true_pos}",
            xy=(key, hi), xytext=(1.0, 11.6), fontsize=14, va="center",
            arrowprops=dict(arrowstyle="-", color=MUTED))
ax.annotate(f"min error {emin:+.1f}".replace("-", "−"), xy=(10, 10 / 4 + emin), xytext=(13, -1.6),
            fontsize=14, ha="center", arrowprops=dict(arrowstyle="->", color=INK))
ax.annotate(f"max error {emax:+.1f}", xy=(14, 14 / 4 + emax), xytext=(19.5, 8.6), fontsize=14,
            ha="center", arrowprops=dict(arrowstyle="->", color=INK))
ax.set_xlabel("key")
ax.set_ylabel("position in the sorted array")
ax.set_xlim(0, 48)
ax.set_ylim(-2.5, 13.5)
ax.legend(loc="lower right", frameon=False, borderaxespad=0.3)
fig.tight_layout(pad=0.3)
save(fig, "F4_error_window", pad=0.03)
