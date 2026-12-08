"""F18: BIRD test-set execution accuracy without and with external-knowledge evidence."""
import numpy as np

from style import *

models = ["T5-3B", "ChatGPT", "Claude-2", "GPT-4", "Human"]
without, with_evidence = [11.17, 26.77, 34.60, 34.88, 72.37], [24.05, 39.30, 49.02, 54.89, 92.96]

fig, ax = plt.subplots(figsize=(8.3, 4.0))
y = np.arange(len(models))[::-1]
height = 0.38
bars_a = ax.barh(y + height / 2, without, height - 0.03, color=MUTED, label="without evidence")
bars_b = ax.barh(y - height / 2, with_evidence, height - 0.03, color=LEARNED, label="with evidence")
for bars, values in ((bars_a, without), (bars_b, with_evidence)):
    for bar, value in zip(bars, values):
        ax.text(value + 1, bar.get_y() + bar.get_height() / 2, f"{value:.2f}", va="center", fontsize=13)
gap_y = (y[3] + y[4]) / 2
ax.annotate("", xy=(with_evidence[4], gap_y), xytext=(with_evidence[3], gap_y),
            arrowprops=dict(arrowstyle="<->", color=BAD, lw=2))
ax.text(70, y[3] - height / 2 - 0.02, "gap 38.07 points", ha="left", va="center", fontsize=14, color=BAD)
ax.set_yticks(y, models)
ax.set_xlabel("execution accuracy on the test set (%)")
ax.set_xlim(0, 105)
ax.legend(loc="upper right", frameon=False, borderaxespad=0.2)
fig.tight_layout(pad=0.3)
save(fig, "F18_bird_ex", pad=0.03)
