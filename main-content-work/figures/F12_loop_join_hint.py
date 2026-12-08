"""F12: run time of two JOB queries with loop joins disabled, relative to the default plan."""
from style import *

queries = ["query 16b", "query 24b"]
ratios = [1 / 3, 50]
labels = ["3× faster", "almost\n50× slower"]

fig, ax = plt.subplots(figsize=(5.7, 3.1))
ax.set_yscale("log")
ax.set_ylim(0.1, 250)
bars = ax.bar(queries, [ratio - 1 for ratio in ratios], 0.5, color=[GOOD, BAD], bottom=1)
ax.axhline(1, color=INK, lw=1.5)
ax.text(0, 1.12, "1 = no change", ha="center", va="bottom", fontsize=13, color=INK)
for bar, ratio, label in zip(bars, ratios, labels):
    above = ratio > 1
    ax.text(bar.get_x() + bar.get_width() / 2, ratio * (1.12 if above else 0.88), label, ha="center",
            va="bottom" if above else "top", fontsize=14, color=INK)
ax.set_yticks([1 / 3, 1, 10, 50], ["1/3", "1", "10", "50"])
ax.minorticks_off()
ax.set_ylabel("run time with loop joins\ndisabled, relative to\nthe default plan", fontsize=13)
ax.tick_params(labelsize=13)
fig.subplots_adjust(left=0.27, right=0.99, top=0.97, bottom=0.11)
save(fig, "F12_loop_join_hint", pad=0.03)
