import os, json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = r"d:\Swiggy\charts"
os.makedirs(OUT, exist_ok=True)

df = pd.read_csv(r"d:\Swiggy\survey_clean.csv")
with open(r"d:\Swiggy\survey_stats.json", "r", encoding="utf-8") as f:
    stats = json.load(f)

# Swiggy Editorial Palette
ORANGE = "#FF5200"
AMBER = "#FC8019"
SOFT_OR = "#FFE3D3"
CHARCOAL = "#1F2433"
SLATE = "#52586A"
MUTED = "#8A8F9E"
GREEN = "#1BA672"
RED = "#E23744"
LIGHT_BG = "#FFFFFF"
WARM_BG = "#FFF8F4"
GRID = "#ECE7E3"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.edgecolor": GRID,
    "axes.linewidth": 0.9,
    "figure.facecolor": "none",
    "axes.facecolor": "none",
    "savefig.transparent": True,
    "savefig.dpi": 300,
})

# --------------------------------------------------------------------------
# Chart 1: Slide 1 — "What 45 Affected Students Did Instead" (A+B+C+Other)
# --------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.2, 3.1))
labels = ["Made do /\nskipped item (C)", "Bought full\nmeal (B)", "Bought side\nonly (A)"]
vals = [
    stats["yes_actions_ABC"].get("Made do / skipped", 0),
    stats["yes_actions_ABC"].get("Bought full meal", 0),
    stats["yes_actions_ABC"].get("Bought side only", 0),
]
colors = ["#94A3B8", RED, ORANGE]
bars = ax.barh(labels, vals, height=0.58, color=colors, edgecolor="none", zorder=3)
ax.set_xlim(0, 22)
ax.xaxis.grid(True, color=GRID, linestyle="--", linewidth=0.8, zorder=0)
ax.set_axisbelow(True)
for spine in ["top", "right", "bottom"]:
    ax.spines[spine].set_visible(False)
ax.spines["left"].set_color(GRID)
ax.tick_params(axis="x", labelsize=10, colors=MUTED, length=0)
ax.tick_params(axis="y", labelsize=11.5, colors=CHARCOAL, length=0, pad=8)
for b, v in zip(bars, vals):
    pct = 100 * v / stats["X_yes"]
    ax.text(v + 0.45, b.get_y() + b.get_height()/2, f"{v}  ({pct:.0f}%)",
            va="center", ha="left", fontsize=11.5, fontweight="bold", color=CHARCOAL)
ax.set_title("Of 45 students who wanted to replace 1 item  (1 N/A omitted)",
             fontsize=10.5, color=MUTED, loc="left", pad=10, fontweight="bold")
plt.tight_layout()
fig.savefig(os.path.join(OUT, "chart_s1_abc.png"), bbox_inches="tight", pad_inches=0.12)
plt.close(fig)

# --------------------------------------------------------------------------
# Chart 2: Slide 4 — Waterfall Chart (60 portions × ₹59 = ₹240 Contribution)
# --------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(7.6, 3.8))
wf_labels = ["Collections\n(60 × ₹59)", "Kitchen +\nPackaging", "Payment &\nIssues", "1 Trip +\nPickup Staff", "Contribution\n(Pre-Disp.)"]
steps = [3540, -2820, -180, -300, 240]
bottoms = [0, 720, 540, 240, 0]
heights = [3540, 2820, 180, 300, 240]
wf_colors = [CHARCOAL, RED, "#F59E0B", "#E64900", GREEN]

x = np.arange(len(wf_labels))
bars = ax.bar(x, heights, bottom=bottoms, width=0.58, color=wf_colors, zorder=3)
# Connector lines
running = [3540, 720, 540, 240]
for i in range(4):
    ax.plot([x[i] + 0.29, x[i+1] - 0.29], [running[i], running[i]], color="#B0B5C0", linestyle=":", linewidth=1.2, zorder=2)

val_texts = ["₹3,540", "−₹2,820", "−₹180", "−₹300", "₹240\n(₹4/ea)"]
for i, (b, h, txt) in enumerate(zip(bars, heights, val_texts)):
    top_y = bottoms[i] + h
    ax.text(x[i], top_y + 95, txt, ha="center", va="bottom",
            fontsize=10.5, fontweight="bold",
            color=(GREEN if i == 4 else (CHARCOAL if i == 0 else "#B91C1C")))

ax.set_xticks(x)
ax.set_xticklabels(wf_labels, fontsize=9.8, color=CHARCOAL, fontweight="bold")
ax.set_ylim(0, 4250)
ax.yaxis.grid(True, color=GRID, linestyle="--", linewidth=0.8, zorder=0)
for spine in ["top", "right", "left"]:
    ax.spines[spine].set_visible(False)
ax.tick_params(axis="y", labelsize=9.5, colors=MUTED, length=0)
ax.tick_params(axis="x", length=0, pad=7)
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"₹{int(v):,}"))
plt.tight_layout()
fig.savefig(os.path.join(OUT, "chart_s4_waterfall.png"), bbox_inches="tight", pad_inches=0.12)
plt.close(fig)

# --------------------------------------------------------------------------
# Chart 3: Slide 4 — Trip-Cliff Contribution Curve (60 → 61!)
# --------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(5.1, 3.2))
qs = np.arange(15, 111)
contrib = 9 * qs - 180 * np.ceil(qs / 60.0) - 120
ax.axhline(0, color="#9CA3AF", linestyle="--", linewidth=1.1, zorder=1)
ax.fill_between(qs, contrib, 0, where=(contrib >= 0), color=GREEN, alpha=0.12, interpolate=True)
ax.fill_between(qs, contrib, 0, where=(contrib < 0), color=RED, alpha=0.10, interpolate=True)
ax.plot(qs, contrib, color=ORANGE, linewidth=2.6, zorder=3)

# Highlight 34, 60, 61
for q_pt, lbl, dy, col in [(34, "34\n₹6", 55, CHARCOAL), (60, "60\n₹240", 52, GREEN), (61, "61\n₹69!", -95, RED)]:
    y_pt = 9 * q_pt - 180 * np.ceil(q_pt / 60.0) - 120
    ax.scatter([q_pt], [y_pt], s=58, color=col, zorder=5, edgecolor="#FFFFFF", linewidth=1.8)
    ax.annotate(lbl, (q_pt, y_pt), xytext=(q_pt + (2 if q_pt == 61 else -2), y_pt + dy),
                ha="center", fontsize=8.8, fontweight="bold", color=col)

ax.set_xlim(15, 110)
ax.set_ylim(-210, 560)
ax.set_xlabel("Confirmed Portions (Q)", fontsize=9.8, color=SLATE, fontweight="bold")
ax.set_ylabel("Contribution (₹)", fontsize=9.8, color=SLATE, fontweight="bold")
ax.grid(True, axis="y", color=GRID, linestyle="--", linewidth=0.7)
for spine in ["top", "right"]:
    ax.spines[spine].set_visible(False)
ax.tick_params(labelsize=9, colors=MUTED)
ax.set_title("Trip-Cliff Effect: Portion 61 Triggers 2nd Trip", fontsize=10, fontweight="bold", color=CHARCOAL, loc="left", pad=8)
plt.tight_layout()
fig.savefig(os.path.join(OUT, "chart_s4_cliff.png"), bbox_inches="tight", pad_inches=0.1)
plt.close(fig)

# --------------------------------------------------------------------------
# Chart 4: Slide 6 — Spend Distribution & Likely vs Unlikely WTP Anomaly
# --------------------------------------------------------------------------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 3.8), gridspec_kw={"width_ratios": [1.25, 1]})

sp = df["spend_inr"].dropna()
bins = [0, 40, 60, 80, 100, 130, 160, 240]
counts, edges = np.histogram(sp, bins=bins)
bin_labels = ["≤₹40", "₹41–60", "₹61–80", "₹81–100", "₹101–130", "₹131–160", "₹161+"]
bar_cols = ["#CBD5E1", "#CBD5E1", ORANGE, ORANGE, "#F59E0B", "#94A3B8", "#94A3B8"]
bars = ax1.bar(bin_labels, counts, color=bar_cols, width=0.64, zorder=3)
for b, c in zip(bars, counts):
    if c > 0:
        ax1.text(b.get_x() + b.get_width()/2, c + 0.35, str(c), ha="center", va="bottom",
                 fontsize=10, fontweight="bold", color=CHARCOAL)
ax1.set_title("Actual Last-Meal Spend (n = 50 valid · Median ₹82.5)", fontsize=11, fontweight="bold", color=CHARCOAL, loc="left", pad=12)
ax1.set_ylabel("Students", fontsize=10, color=SLATE, fontweight="bold")
ax1.set_ylim(0, max(counts) + 3.5)
ax1.yaxis.grid(True, color=GRID, linestyle="--", linewidth=0.8, zorder=0)
for s_name in ["top", "right"]:
    ax1.spines[s_name].set_visible(False)
ax1.tick_params(axis="x", labelsize=9.2, colors=CHARCOAL, rotation=12)
ax1.tick_params(axis="y", labelsize=9.5, colors=MUTED)

# Right subplot: Counterfactual Donut / Horizontal Bar (Displacement)
cf_labels = ["Mess food only\n(incremental)", "Campus canteen\n(incremental)", "Swiggy/Zomato\n(DISPLACED!)", "Skipped / snacks\n(incremental)"]
cf_vals = [
    stats["counterfactual_all"].get("Eaten only the mess food", 0),
    stats["counterfactual_all"].get("Bought from the campus canteen", 0),
    stats["counterfactual_all"].get("Ordered a full meal on Swiggy/Zomato", 0),
    stats["counterfactual_all"].get("Skipped dinner / eaten snacks", 0),
]
cf_cols = [GREEN, "#3B82F6", RED, AMBER]
y_pos = np.arange(len(cf_labels))
hbars = ax2.barh(y_pos, cf_vals, color=cf_cols, height=0.58, zorder=3)
ax2.invert_yaxis()
ax2.set_yticks(y_pos)
ax2.set_yticklabels(cf_labels, fontsize=9.8, color=CHARCOAL, fontweight="bold")
ax2.set_xlim(0, 25)
ax2.xaxis.grid(True, color=GRID, linestyle="--", linewidth=0.8, zorder=0)
for b, v in zip(hbars, cf_vals):
    pct = 100 * v / stats["N"]
    ax2.text(v + 0.5, b.get_y() + b.get_height()/2, f"{v} ({pct:.0f}%)",
             va="center", fontsize=10, fontweight="bold", color=CHARCOAL)
ax2.set_title("If ₹59 Side Were Used: Counterfactual (N = 53)", fontsize=11, fontweight="bold", color=CHARCOAL, loc="left", pad=12)
for s_name in ["top", "right"]:
    ax2.spines[s_name].set_visible(False)
ax2.tick_params(axis="x", labelsize=9, colors=MUTED)

plt.tight_layout(w_pad=3.2)
fig.savefig(os.path.join(OUT, "chart_s6_spend_cf.png"), bbox_inches="tight", pad_inches=0.14)
plt.close(fig)

# --------------------------------------------------------------------------
# Chart 5: Slide 7 — Likelihood (1–5) & Top Barriers (Fixable Friction)
# --------------------------------------------------------------------------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 3.8), gridspec_kw={"width_ratios": [1, 1.3]})

scores = [1, 2, 3, 4, 5]
sc_vals = [stats["likelihood"]["counts"].get(str(s), 0) for s in scores]
sc_cols = ["#CBD5E1", "#CBD5E1", AMBER, ORANGE, GREEN]
x_labels = ["1\n(Low)", "2", "3\n(Neutral)", "4", "5\n(High)"]
bars = ax1.bar(x_labels, sc_vals, width=0.58, color=sc_cols, zorder=3)
for b, v in zip(bars, sc_vals):
    ax1.text(b.get_x() + b.get_width()/2, v + 0.5, f"{v}", ha="center", fontsize=11, fontweight="bold", color=CHARCOAL)
ax1.set_ylim(0, max(sc_vals) + 4)
ax1.set_title("Pre-Book Likelihood (1–5) · Top-2 Box: 34%", fontsize=11, fontweight="bold", color=CHARCOAL, loc="left", pad=12)
ax1.set_ylabel("Students (N = 53)", fontsize=10, color=SLATE, fontweight="bold")
ax1.yaxis.grid(True, color=GRID, linestyle="--", linewidth=0.8, zorder=0)
for s_name in ["top", "right"]:
    ax1.spines[s_name].set_visible(False)
ax1.tick_params(axis="x", labelsize=10, colors=CHARCOAL)
ax1.tick_params(axis="y", labelsize=9.5, colors=MUTED)

b_items = sorted(stats["barriers"].items(), key=lambda kv: kv[1], reverse=True)
b_labels = [k for k, _ in b_items]
b_vals = [v for _, v in b_items]
b_cols = [ORANGE, ORANGE, "#F59E0B", "#94A3B8", "#CBD5E1", "#64748B"][:len(b_labels)]
y_b = np.arange(len(b_labels))
hbars2 = ax2.barh(y_b, b_vals, height=0.58, color=b_cols, zorder=3)
ax2.invert_yaxis()
ax2.set_yticks(y_b)
ax2.set_yticklabels(b_labels, fontsize=10, color=CHARCOAL, fontweight="bold")
ax2.set_xlim(0, 22)
ax2.xaxis.grid(True, color=GRID, linestyle="--", linewidth=0.8, zorder=0)
for b, v in zip(hbars2, b_vals):
    pct = 100 * v / stats["N"]
    ax2.text(v + 0.4, b.get_y() + b.get_height()/2, f"{v} ({pct:.0f}%)",
             va="center", fontsize=10, fontweight="bold", color=CHARCOAL)
ax2.set_title("Top Barriers to Adoption (N = 53 · Fixable First!)", fontsize=11, fontweight="bold", color=CHARCOAL, loc="left", pad=12)
for s_name in ["top", "right"]:
    ax2.spines[s_name].set_visible(False)
ax2.tick_params(axis="x", labelsize=9, colors=MUTED)

plt.tight_layout(w_pad=3.2)
fig.savefig(os.path.join(OUT, "chart_s7_intent_barriers.png"), bbox_inches="tight", pad_inches=0.14)
plt.close(fig)

print("Charts generated:", sorted(os.listdir(OUT)))
