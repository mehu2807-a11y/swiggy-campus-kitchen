import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = r"d:\Swiggy\charts"
os.makedirs(OUT, exist_ok=True)

ORANGE = "#FF5200"
CHARCOAL = "#1F2433"
GREEN = "#1BA672"
MUTED = "#7B8092"
GRID = "#ECE7E3"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "savefig.transparent": True,
    "savefig.dpi": 300,
})

fig, ax = plt.subplots(figsize=(7.6, 3.7))
scenarios = ["Conservative\n(92 orders/night)", "Base Case\n(185 orders/night)", "Bull Case\n(277 orders/night)"]
x = np.arange(len(scenarios))
w = 0.25

k_profit = [26.5, 53.3, 79.8]      # Restaurant net profit (₹K/mo @ ₹47 payout)
sw_59    = [8.4,  19.8, 35.4]      # Swiggy pre-disp @ ₹59
sw_69    = [30.4, 64.2, 101.8]     # Swiggy pre-disp @ ₹69 (below every survey avg!)

b1 = ax.bar(x - w, k_profit, width=w, color=CHARCOAL, label="Restaurant Net Profit (₹12/ea @ ₹47 payout)", zorder=3)
b2 = ax.bar(x,     sw_59,    width=w, color="#F59E0B", label="Swiggy Contrib. @ ₹59 (pre-disp.)", zorder=3)
b3 = ax.bar(x + w, sw_69,    width=w, color=ORANGE,   label="Swiggy Contrib. @ ₹69 (< ₹72 WTP avg!)", zorder=3)

for bars, col in [(b1, CHARCOAL), (b2, "#B45309"), (b3, ORANGE)]:
    for b in bars:
        h = b.get_height()
        ax.text(b.get_x() + b.get_width()/2, h + 1.8, f"₹{h:.1f}K",
                ha="center", va="bottom", fontsize=9.0, fontweight="bold", color=col)

ax.set_xticks(x)
ax.set_xticklabels(scenarios, fontsize=10, fontweight="bold", color=CHARCOAL)
ax.set_ylim(0, 118)
ax.set_ylabel("₹ Thousands / Month (24 nights)", fontsize=9.5, color=CHARCOAL, fontweight="bold")
ax.yaxis.grid(True, color=GRID, linestyle="--", linewidth=0.8, zorder=0)
for s in ["top", "right", "left"]:
    ax.spines[s].set_visible(False)
ax.tick_params(axis="y", labelsize=9, colors=MUTED, length=0)
ax.tick_params(axis="x", length=0, pad=7)
ax.legend(frameon=False, fontsize=8.4, loc="upper left")
ax.set_title("Monthly Profit Pool: ₹59 vs Survey-Backed ₹69 (IITGN · 3,200 Students)", fontsize=10.5, fontweight="bold", color=CHARCOAL, loc="left", pad=10)

plt.tight_layout()
fig.savefig(os.path.join(OUT, "chart_guesstimate_iitgn.png"), bbox_inches="tight", pad_inches=0.12)
plt.close(fig)
print("Updated chart_guesstimate_iitgn.png")
