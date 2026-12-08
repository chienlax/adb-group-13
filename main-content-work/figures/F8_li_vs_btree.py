"""F8: B-tree versus learned index, lookup time and size on three datasets."""
import numpy as np

from style import *

datasets = ["Map", "Web", "Log-\nnormal"]
btree_ns, learned_ns = [265, 260, 263], [82, 144, 152]
btree_mb, learned_mb = [13.11, 12.98, 12.46], [1.53, 1.53, 1.53]

fig, (left, right) = plt.subplots(1, 2, figsize=(6.0, 3.5), gridspec_kw={"wspace": 0.5})
x = np.arange(3)
width = 0.4
for ax, btree, learned, unit, fmt in [(left, btree_ns, learned_ns, "lookup time (ns)", "{:d}"),
                                      (right, btree_mb, learned_mb, "index size (MB)", "{:.2f}")]:
    bars_b = ax.bar(x - width / 2, btree, width - 0.03, color=CLASSIC, label="B-tree\n(page size 128)")
    bars_l = ax.bar(x + width / 2, learned, width - 0.03, color=LEARNED,
                    label="learned index (2-stage RMI,\n100k second-stage models)")
    for bars, values in ((bars_b, btree), (bars_l, learned)):
        for bar, value in zip(bars, values):
            ax.text(bar.get_x() + bar.get_width() / 2, value, fmt.format(value), ha="center",
                    va="bottom", fontsize=12, color=INK)
    ax.set_xticks(x, datasets)
    ax.set_ylabel(unit, fontsize=14)
    ax.set_ylim(0, max(btree) * 1.12)
    ax.set_xlim(-0.65, 2.65)
    ax.tick_params(labelsize=13)
handles, labels = left.get_legend_handles_labels()
fig.legend(handles, labels, loc="upper center", ncol=2, frameon=False, fontsize=12.5, columnspacing=1.0,
           handlelength=1.2, handletextpad=0.5, bbox_to_anchor=(0.5, 1.0))
left.set_yticks([0, 100, 200])
right.set_yticks([0, 5, 10])
fig.subplots_adjust(top=0.78, bottom=0.14, left=0.14, right=0.995)
save(fig, "F8_li_vs_btree", pad=0.03)
