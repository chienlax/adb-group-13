"""F13: cumulative regret of three hint-selection policies in a toy bandit."""
import numpy as np

from style import *
from style import CLASSIC_TINT, LEARNED_TINT
import examples

policies = [("default", "always default hint set (H0)", MUTED, False),
            ("greedy", "greedy: best average so far", CLASSIC, True),
            ("thompson", "Thompson sampling", LEARNED, True)]
runs = np.arange(1, examples.TOY_ROUNDS + 1)

fig, ax = plt.subplots(figsize=(8.0, 4.5))
for policy, label, color, band in policies:
    curves = np.array(examples.simulate_all(policy))   # shape: (seeds, rounds)
    mean = curves.mean(axis=0)
    print(policy, round(mean[-1], 1))
    if band:
        low, high = np.percentile(curves, [5, 95], axis=0)
        tint = LEARNED_TINT if color == LEARNED else CLASSIC_TINT
        ax.fill_between(runs, low, high, color=tint, alpha=0.75, lw=0)
        ax.plot(runs, low, color=color, lw=0.8, ls="--")
        ax.plot(runs, high, color=color, lw=0.8, ls="--")
    ax.plot(runs, mean, color=color, lw=2.5, label=label)
ax.set_xlabel("number of runs")
ax.set_ylabel("mean cumulative regret (s)")
ax.set_xlim(0, examples.TOY_ROUNDS)
ax.set_ylim(bottom=0)
ax.legend(loc="upper left", frameon=False, borderaxespad=0.2)
fig.subplots_adjust(left=0.115, right=0.985, top=0.98, bottom=0.27)
fig.text(0.115, 0.005, "Simulation: H0 12 s, H1 10 s, H2 15 s, noisy runs\nShaded: 5th to 95th percentile of 1000 seeds",
         ha="left", va="bottom", fontsize=12, color=NEUTRAL_DARK)
save(fig, "F13_bandit_regret", pad=0.03)
