"""F9: random hash versus CDF-model hash on the 12 running keys, and conflict rates of the paper."""
import numpy as np
from matplotlib.patches import Rectangle

from style import *
import examples

keys = examples.KEYS
rows = [("random hash", [examples.random_slot(k) for k in keys]),
        ("learned hash\n(CDF model)", [examples.model_slot(k) for k in keys])]

fig, (left, right) = plt.subplots(1, 2, figsize=(10.2, 3.5), gridspec_kw={"width_ratios": [1.75, 1], "wspace": 0.3})
left.set_xlim(-3.9, 11.6)
left.set_ylim(-0.1, 7.5)
left.axis("off")
row_base = {0: 2.95, 1: 0.1}
chip_height = 0.9
box_height = 0.6
for index, (name, slots) in enumerate(rows):
    base = row_base[index]
    occupancy = {}
    for key, slot in zip(keys, slots):
        occupancy.setdefault(slot, []).append(key)
    count = examples.conflicts(slots)
    for slot in range(examples.N):
        crowded = len(occupancy.get(slot, [])) > 1
        left.add_patch(Rectangle((slot - 0.45, base), 0.9, box_height, fc=BAD if crowded else FILL, ec=INK, lw=1))
        left.text(slot, base + box_height / 2, str(slot), ha="center", va="center", fontsize=11.5, color="white" if crowded else INK)
        for level, key in enumerate(occupancy.get(slot, [])):
            top = base + box_height + 0.08 + level * (chip_height + 0.08)
            left.add_patch(Rectangle((slot - 0.45, top), 0.9, chip_height, fc="white",
                                     ec=BAD if crowded else LEARNED if index else CLASSIC, lw=1.5))
            left.text(slot, top + chip_height / 2, str(key), ha="center", va="center", fontsize=11.5, color=INK)
    left.text(-0.8, base + 1.55, name, ha="right", va="center", fontsize=13, color=INK)
    left.text(-0.8, base + 0.85, f"{count} conflicts", ha="right", va="top", fontsize=14,
              color=BAD if count else GOOD, fontweight="bold")
left.text(5.5, 7.4, "slot (0..11) and the keys stored in it", ha="center", va="top", fontsize=13, color=NEUTRAL_DARK)

datasets = ["Map", "Web", "Log-normal"]
random_pct, learned_pct = [35.3, 35.3, 35.4], [7.9, 24.7, 25.9]
x = np.arange(3)
width = 0.38
for offset, values, color, label in [(-width / 2, random_pct, CLASSIC, "random hash"),
                                     (width / 2, learned_pct, LEARNED, "learned hash")]:
    bars = right.bar(x + offset, values, width - 0.03, color=color, label=label)
    for bar, value in zip(bars, values):
        right.text(bar.get_x() + bar.get_width() / 2, value, f"{value}", ha="center", va="bottom", fontsize=12)
right.set_xticks(x, datasets)
right.tick_params(labelsize=12)
right.set_ylabel("keys in conflict, %\n(table size = number of keys)")
right.set_ylim(0, 50)
right.set_yticks(range(0, 41, 10))
right.legend(loc="upper center", frameon=False, ncol=2, fontsize=12, columnspacing=1.0, handlelength=1.2,
             handletextpad=0.5, borderaxespad=0)
fig.subplots_adjust(left=0.005, right=0.995, top=0.98, bottom=0.12)
save(fig, "F9_hash_conflicts", pad=0.03)
print([examples.conflicts(s) for _, s in rows])
