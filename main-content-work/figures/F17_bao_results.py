"""F17: PostgreSQL optimizer versus Bao on cost, tail latency and training time."""
from style import *

fig, axes = plt.subplots(1, 3, figsize=(9.2, 3.3), gridspec_kw={"wspace": 0.38})
panels = [
    ("(a) cost of the IMDb\nworkload on an N1-16\nVM, US$", ["PostgreSQL\noptimizer", "Bao"], [4.60, 2.20],
     ["$4.60", "$2.20"], [CLASSIC, LEARNED], [0, 2, 4]),
    ("(b) 99th-percentile\nquery latency on an\nN1-8 VM, s", ["PostgreSQL\noptimizer", "Bao"], [130, 20],
     ["130 s", "< 20 s"], [CLASSIC, LEARNED], [0, 50, 100]),
    ("(c) time to match a\ntraditional optimizer,\nhours (Table 2)", ["Neo (earlier\nlearned optimizer)", "Bao"],
     [24, 1], ["24 h", "1 h"], [MUTED, LEARNED], [0, 10, 20]),
]
for ax, (title, names, values, texts, colors, ticks) in zip(axes, panels):
    bars = ax.bar(names, values, 0.6, color=colors)
    for bar, value, text in zip(bars, values, texts):
        ax.text(bar.get_x() + bar.get_width() / 2, value, text, ha="center", va="bottom", fontsize=13)
    ax.set_title(title, loc="left", fontsize=13, pad=6)
    ax.set_ylim(0, max(values) * 1.15)
    ax.set_yticks(ticks)
    ax.tick_params(axis="x", labelsize=12)
    ax.tick_params(axis="y", labelsize=12)
fig.subplots_adjust(left=0.05, right=0.995, top=0.74, bottom=0.17)
save(fig, "F17_bao_results", pad=0.03)
