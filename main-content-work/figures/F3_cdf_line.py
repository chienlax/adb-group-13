"""F3: the 12 running keys as an empirical CDF with the hand line and the least-squares line."""
import numpy as np

from style import *
import examples

keys = np.array(examples.KEYS)
positions = np.array(examples.POS)
slope, intercept = examples.fit_line(examples.KEYS, examples.POS)

fig, ax = plt.subplots(figsize=(8.2, 4.5))
ax.step(keys, positions, where="post", color=MUTED, lw=1.5, zorder=1)
ax.scatter(keys, positions, s=80, color=INK, zorder=3, label="keys (position in the sorted array)")
grid = np.linspace(0, 48, 100)
ax.plot(grid, grid / 4, color=LEARNED, lw=2.5, zorder=2, label="model p̂ = key/4")
ax.plot(grid, slope * grid + intercept, color=MUTED, lw=2.5, ls="--", zorder=2,
        label=f"least-squares fit p̂ = {slope:.3f}·key + {intercept:.3f}")
ax.set_xlabel("key")
ax.set_ylabel("position in the sorted array")
ax.set_xlim(0, 48)
ax.set_ylim(-0.7, 12.5)
ax.set_yticks(range(0, 12, 2))
ax.legend(loc="lower right", frameon=False, borderaxespad=0.3)
fig.tight_layout(pad=0.3)
save(fig, "F3_cdf_line", pad=0.03)
