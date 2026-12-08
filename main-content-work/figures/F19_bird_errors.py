"""F19: error categories of 500 sampled ChatGPT errors on BIRD."""
from style import *

categories = ["wrong schema linking", "misunderstood database content", "misunderstood the evidence"]
shares = [41.6, 40.8, 17.6]

fig, ax = plt.subplots(figsize=(10.8, 3.3))
bars = ax.barh(categories[::-1], shares[::-1], 0.6, color=LEARNED)
for bar, share in zip(bars, shares[::-1]):
    ax.text(share + 0.8, bar.get_y() + bar.get_height() / 2, f"{share}%", va="center", fontsize=15)
ax.set_xlabel("share of 500 sampled ChatGPT errors (%)", fontsize=15)
ax.set_xlim(0, 50)
ax.tick_params(axis="y", labelsize=15)
ax.tick_params(axis="x", labelsize=14)
fig.tight_layout(pad=0.3)
save(fig, "F19_bird_errors", pad=0.03)
