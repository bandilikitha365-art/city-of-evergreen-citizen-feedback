"""
visualize.py
------------
Creates the professional charts with Matplotlib and Seaborn.

Charts produced (saved as PNG in outputs/charts/):
  1. complaint_frequency.png      - most common complaints
  2. service_satisfaction.png     - satisfaction by service
  3. service_importance.png       - importance by service
  4. neighborhood_comparison.png  - neighborhood bar chart + heatmap
  5. service_priority.png         - priority score by service
  6. priority_matrix.png          - bonus: importance vs satisfaction quadrant
"""

import textwrap

import matplotlib
matplotlib.use("Agg")  # draw to files only (works on any computer, no window needed)
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.colors import Normalize
from matplotlib.patches import Patch

from . import config

# ---- Shared look & feel -----------------------------------------------------
NAVY = "#1F3A5F"
TEAL = "#2A9D8F"
GREY = "#6B7280"
HIGHLIGHT = "#C0392B"

sns.set_theme(style="whitegrid", context="notebook", font_scale=1.05)
plt.rcParams.update({
    "figure.dpi": 100,
    "axes.titleweight": "bold",
    "axes.titlesize": 15,
    "axes.labelsize": 11,
    "axes.spines.top": False,
    "axes.spines.right": False,
})


def _wrap(text, width=22):
    """Wrap long labels onto two lines so they do not get cut off."""
    return textwrap.fill(text, width=width)


def _save(fig, filename):
    config.CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    path = config.CHARTS_DIR / filename
    fig.savefig(path, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"[charts] Saved {path.name}")
    return path


def _label_bars(ax, fmt="{:.2f}", pad=0.03, suffix=""):
    """Write the value at the end of every horizontal bar."""
    for bar in ax.patches:
        width = bar.get_width()
        ax.text(width + pad, bar.get_y() + bar.get_height() / 2,
                fmt.format(width) + suffix, va="center", ha="left",
                fontsize=10, color="#222222", zorder=5,
                bbox=dict(facecolor="white", edgecolor="none", pad=1.2, alpha=0.85))


# ----------------------------------------------------------------------------
# 1. Complaint frequency
# ----------------------------------------------------------------------------
def plot_complaint_frequency(complaints, top_n=12):
    data = complaints.head(top_n).copy()
    data["Label"] = data.apply(
        lambda r: f"{r['Complaint Category']}\n({r['Public Service']})", axis=1)

    fig, ax = plt.subplots(figsize=(11, 8))
    sns.barplot(data=data, x="Complaints", y="Label", orient="h", color=NAVY, ax=ax)

    # Highlight the three biggest complaints
    for i, bar in enumerate(ax.patches):
        bar.set_facecolor(HIGHLIGHT if i < 3 else NAVY)
        bar.set_alpha(0.95 if i < 3 else 0.80)

    for bar, share in zip(ax.patches, data["Share of Complaints (%)"]):
        ax.text(bar.get_width() + data["Complaints"].max() * 0.01,
                bar.get_y() + bar.get_height() / 2,
                f"{int(bar.get_width())}  ({share:.1f}%)", va="center", fontsize=10)

    ax.set_title(f"Top {top_n} Citizen Complaints", loc="left")
    ax.set_xlabel("Number of complaints")
    ax.set_ylabel("")
    ax.set_xlim(0, data["Complaints"].max() * 1.18)
    ax.grid(axis="y", visible=False)
    fig.text(0.01, -0.01, "Red bars = three most common complaints. Percentages show share of all complaints.",
             fontsize=9, color=GREY)
    return _save(fig, "complaint_frequency.png")


# ----------------------------------------------------------------------------
# 2. Service satisfaction
# ----------------------------------------------------------------------------
def plot_service_satisfaction(summary):
    data = summary.sort_values("Avg Satisfaction", ascending=False).reset_index(drop=True)
    overall = data["Avg Satisfaction"].mean()

    fig, ax = plt.subplots(figsize=(11, 7))
    sns.barplot(data=data, x="Avg Satisfaction", y="Public Service", orient="h", color=TEAL, ax=ax)

    cmap = plt.get_cmap("RdYlGn")
    norm = Normalize(vmin=1.8, vmax=4.6)
    for bar, value in zip(ax.patches, data["Avg Satisfaction"]):
        bar.set_facecolor(cmap(norm(value)))

    _label_bars(ax)
    ax.axvline(overall, color=GREY, linestyle="--", linewidth=1.3, zorder=1,
               label=f"Average across services: {overall:.2f}")
    ax.legend(loc="lower right", frameon=True)

    ax.set_title("Average Satisfaction by Public Service", loc="left")
    ax.set_xlabel("Average satisfaction rating (1 = very dissatisfied, 5 = very satisfied)")
    ax.set_ylabel("")
    ax.set_xlim(0, 5.2)
    ax.grid(axis="y", visible=False)
    return _save(fig, "service_satisfaction.png")


# ----------------------------------------------------------------------------
# 3. Service importance
# ----------------------------------------------------------------------------
def plot_service_importance(summary):
    data = summary.sort_values("Avg Importance", ascending=False).reset_index(drop=True)

    fig, ax = plt.subplots(figsize=(11, 7))
    sns.barplot(data=data, x="Avg Importance", y="Public Service", orient="h", color=NAVY, ax=ax)

    cmap = plt.get_cmap("Blues")
    norm = Normalize(vmin=2.0, vmax=5.2)
    for bar, value in zip(ax.patches, data["Avg Importance"]):
        bar.set_facecolor(cmap(norm(value)))

    _label_bars(ax)
    for bar, pct in zip(ax.patches, data["Rated Important (%)"]):
        ax.text(5.15, bar.get_y() + bar.get_height() / 2, f"{pct:.0f}% rate 4-5",
                va="center", ha="right", fontsize=9, color=GREY)

    ax.set_title("How Much Citizens Value Each Service", loc="left")
    ax.set_xlabel("Average importance rating (1 = not important, 5 = extremely important)")
    ax.set_ylabel("")
    ax.set_xlim(0, 5.2)
    ax.grid(axis="y", visible=False)
    return _save(fig, "service_importance.png")


# ----------------------------------------------------------------------------
# 4. Neighborhood comparison
# ----------------------------------------------------------------------------
def plot_neighborhood_comparison(neighborhoods, matrix):
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(20, 8), gridspec_kw={"width_ratios": [1, 2.1], "wspace": 0.4})

    # Left: average satisfaction per neighborhood
    data = neighborhoods.sort_values("Avg Satisfaction", ascending=False).reset_index(drop=True)
    overall = (data["Avg Satisfaction"] * data["Responses"]).sum() / data["Responses"].sum()
    sns.barplot(data=data, x="Avg Satisfaction", y="Neighborhood", orient="h", color=TEAL, ax=ax1)
    for bar, value in zip(ax1.patches, data["Avg Satisfaction"]):
        bar.set_facecolor(TEAL if value >= overall else HIGHLIGHT)
        bar.set_alpha(0.9)
    _label_bars(ax1, pad=0.04)
    ax1.axvline(overall, color=GREY, linestyle="--", linewidth=1.3)
    ax1.set_xlim(0, 5)
    ax1.set_title("Average Satisfaction by Neighborhood", loc="left")
    ax1.set_xlabel(f"Average satisfaction (dashed line = city average {overall:.2f})")
    ax1.set_ylabel("")
    ax1.grid(axis="y", visible=False)

    # Right: heatmap neighborhood x service
    order = data["Neighborhood"].tolist()
    heat = matrix.loc[order]
    heat = heat[heat.mean().sort_values().index]            # worst service on the left
    heat.columns = [_wrap(c, 14) for c in heat.columns]
    sns.heatmap(heat, annot=True, fmt=".1f", cmap="RdYlGn", vmin=1.5, vmax=4.5,
                linewidths=0.6, linecolor="white", cbar_kws={"label": "Avg satisfaction", "shrink": 0.8},
                annot_kws={"fontsize": 9}, ax=ax2)
    ax2.set_title("Satisfaction Heatmap: Neighborhood x Service", loc="left")
    ax2.set_xlabel("")
    ax2.set_ylabel("")
    ax2.tick_params(axis="x", rotation=40, labelsize=9)
    for label in ax2.get_xticklabels():
        label.set_ha("right")
    ax2.grid(False)

    return _save(fig, "neighborhood_comparison.png")


# ----------------------------------------------------------------------------
# 5. Service priority
# ----------------------------------------------------------------------------
def plot_service_priority(priority):
    data = priority.sort_values("Priority Score", ascending=False).reset_index(drop=True)

    fig, ax = plt.subplots(figsize=(11, 7))
    sns.barplot(data=data, x="Priority Score", y="Public Service", orient="h", color=NAVY, ax=ax)
    for bar, tier in zip(ax.patches, data["Priority Tier"]):
        bar.set_facecolor(config.TIER_COLORS[tier])

    _label_bars(ax, fmt="{:.2f}")
    ax.set_title("Which Services Need Attention First?", loc="left")
    ax.set_xlabel("Priority score (higher = more urgent to fix)")
    ax.set_ylabel("")
    ax.set_xlim(0, max(5, data["Priority Score"].max() + 0.5))
    ax.grid(axis="y", visible=False)

    handles = [Patch(facecolor=color, label=tier) for tier, color in config.TIER_COLORS.items()]
    ax.legend(handles=handles, title="Priority tier", loc="lower right", frameon=True)
    fig.text(0.01, -0.01,
             "Priority score = 0.30 x importance + 0.30 x urgency + 0.40 x (6 - satisfaction)",
             fontsize=9, color=GREY)
    return _save(fig, "service_priority.png")


# ----------------------------------------------------------------------------
# 6. Bonus: priority matrix
# ----------------------------------------------------------------------------
LABEL_OFFSETS = {
    # service: (x offset, y offset, alignment) in points
    "Public Libraries": (12, 6, "left"),
    "Public Health Clinics": (-14, 16, "right"),
    "Public Safety (Police)": (0, -28, "center"),
    "Fire & Emergency Services": (-14, 12, "right"),
}


def plot_priority_matrix(priority):
    fig, ax = plt.subplots(figsize=(11, 8))
    x_mid = priority["Avg Importance"].mean()
    y_mid = priority["Avg Satisfaction"].mean()

    ax.axvspan(x_mid, 5.1, ymin=0, ymax=(y_mid - 1.5) / (4.8 - 1.5), color=HIGHLIGHT, alpha=0.07)
    ax.axvline(x_mid, color=GREY, linestyle="--", linewidth=1)
    ax.axhline(y_mid, color=GREY, linestyle="--", linewidth=1)

    ordered = priority.sort_values("Avg Importance").reset_index(drop=True)
    for i, row in ordered.iterrows():
        ax.scatter(row["Avg Importance"], row["Avg Satisfaction"],
                   s=row["Avg Urgency"] ** 3 * 14,
                   color=config.TIER_COLORS[row["Priority Tier"]],
                   alpha=0.85, edgecolor="white", linewidth=1.5, zorder=3)
        # Default: alternate label sides; a few labels are nudged by hand to avoid overlaps
        side = 1 if i % 2 == 0 else -1
        dx, dy, align = (14 * side, 10 * side, "left" if side == 1 else "right")
        dx, dy, align = LABEL_OFFSETS.get(row["Public Service"], (dx, dy, align))
        ax.annotate(row["Public Service"], (row["Avg Importance"], row["Avg Satisfaction"]),
                    xytext=(dx, dy), textcoords="offset points",
                    ha=align, fontsize=9.5, zorder=4)

    ax.text(5.08, 1.62, "FIX FIRST\n(important + unhappy)", ha="right", va="bottom",
            fontsize=10, fontweight="bold", color=HIGHLIGHT)
    ax.text(5.08, 4.7, "KEEP UP THE GOOD WORK", ha="right", va="top",
            fontsize=10, fontweight="bold", color="#1E8449")

    ax.set_xlim(2.8, 5.1)
    ax.set_ylim(1.5, 4.8)
    ax.set_xlabel("Average importance  ->")
    ax.set_ylabel("Average satisfaction  ->")
    ax.set_title("Priority Matrix: Importance vs Satisfaction", loc="left")
    handles = [Patch(facecolor=color, label=tier) for tier, color in config.TIER_COLORS.items()]
    ax.legend(handles=handles, title="Priority tier (bubble size = urgency)", loc="lower left")
    return _save(fig, "priority_matrix.png")


# ----------------------------------------------------------------------------
def create_all_charts(results):
    """Draw every chart from the analysis results."""
    paths = [
        plot_complaint_frequency(results["complaints"]),
        plot_service_satisfaction(results["service_summary"]),
        plot_service_importance(results["service_summary"]),
        plot_neighborhood_comparison(results["neighborhoods"], results["neighborhood_matrix"]),
        plot_service_priority(results["priority"]),
        plot_priority_matrix(results["priority"]),
    ]
    return paths
