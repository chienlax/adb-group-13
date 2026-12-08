"""F5: smooth full CDF of 10,000 log-normal keys, and a zoom on 40 keys with irregular gaps."""
import numpy as np
from matplotlib.patches import ConnectionPatch
from matplotlib.ticker import FixedLocator, MaxNLocator

from style import *

rng = np.random.default_rng(0)
keys = np.sort(rng.lognormal(mean=0, sigma=2, size=10_000))
positions = np.arange(keys.size)
median = keys.size // 2
zoom = slice(median - 20, median + 20)

fig, (left, right) = plt.subplots(1, 2, figsize=(9, 3.5), gridspec_kw={"wspace": 0.35, "width_ratios": [1.1, 1]})
left.plot(keys, positions, color=LEARNED, lw=2.5)
left.set_xscale("log")
left.xaxis.set_major_locator(FixedLocator([1e-3, 1e-1, 1e1, 1e3]))
left.set_xlabel("key (log scale)")
left.set_ylabel("position in the sorted array")
left.set_yticks([0, 5000, 10000])

zoom_keys, zoom_pos = keys[zoom], positions[zoom]
x_pad = (zoom_keys[-1] - zoom_keys[0]) * 0.05
left.add_patch(plt.Rectangle((zoom_keys[0], zoom_pos[0]), zoom_keys[-1] - zoom_keys[0],
                             zoom_pos[-1] - zoom_pos[0], fill=False, ec=BAD, lw=2, zorder=5))
left.annotate("zoom: 40\nconsecutive\nkeys around\nthe median", xy=(zoom_keys[0], zoom_pos[0]),
              xytext=(0.05, 0.5), textcoords="axes fraction", color=INK, fontsize=13,
              arrowprops=dict(arrowstyle="->", color=BAD))

right.step(zoom_keys, zoom_pos, where="post", color=LEARNED, lw=2)
right.scatter(zoom_keys, zoom_pos, s=35, color=INK, zorder=3)
right.set_xlabel("key (linear scale)")
right.yaxis.tick_right()
right.spines["right"].set_visible(True)
right.spines["left"].set_visible(True)
right.yaxis.set_label_position("right")
right.set_ylabel("position in the sorted array", rotation=270, labelpad=24)
right.set_xlim(zoom_keys[0] - x_pad, zoom_keys[-1] + x_pad)
right.xaxis.set_major_locator(MaxNLocator(4))
right.yaxis.set_major_locator(MaxNLocator(5))

for corner_left, corner_right in [((zoom_keys[-1], zoom_pos[-1]), (0, 1)),
                                  ((zoom_keys[-1], zoom_pos[0]), (0, 0))]:
    fig.add_artist(ConnectionPatch(xyA=corner_right, coordsA=right.transAxes, xyB=corner_left,
                                   coordsB=left.transData, color=BAD, lw=1.2, ls=":"))
save(fig, "F5_cdf_zoom", pad=0.03)
