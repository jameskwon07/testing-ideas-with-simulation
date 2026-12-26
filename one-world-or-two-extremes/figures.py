"""Draws the three figures of the post from results/family.json and results/opinions.json.

    python figures.py
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "figures")
BLUE, ORANGE, INK, MUTED, GRID = "#2a73cf", "#c8611f", "#1f2430", "#5b6270", "#e4e6ea"
SHARE = "Share of people who get into trouble or don't do their part"
PERCENT = [0, 25, 50, 75, 100]

plt.rcParams.update({
    "font.family": ["Helvetica Neue", "Arial", "DejaVu Sans"], "font.size": 15,
    "text.color": INK, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.edgecolor": GRID, "axes.linewidth": 1})


def load(name):
    with open(os.path.join(HERE, "results", name)) as f:
        return json.load(f)


def clean(ax):
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.grid(axis="y", color=GRID, lw=1)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)


def percent_axis(ax):
    ax.set_yticks(PERCENT)
    ax.set_yticklabels([f"{v}%" for v in PERCENT])
    ax.set_xlabel("Generation")


def save(fig, name):
    os.makedirs(OUT, exist_ok=True)
    fig.savefig(os.path.join(OUT, name + ".png"), dpi=150, facecolor="white")
    plt.close(fig)


def parents_alone(family):
    fig, ax = plt.subplots(figsize=(8, 4.6))
    clean(ax)
    for start, label in (("0.9", "Start: 90%"), ("0.5", "Start: 50%"), ("0.0", "Start: 0%")):
        y = family["parents_alone"][start][:11]
        ax.plot(range(11), y, color=BLUE, lw=2.5, marker="o", ms=7, mec="white", mew=1.2)
        ax.annotate(label, (0, y[0]), xytext=(-12, 0), textcoords="offset points", ha="right",
                    va="center", fontsize=16, color=INK, bbox=dict(fc="white", ec="none", pad=3))
    ax.text(10, 20, "All end near 13%", ha="right", fontsize=17, fontweight="bold")
    percent_axis(ax)
    ax.set_ylim(-5, 100)
    ax.set_xlim(-2.3, 10.3)
    ax.set_xticks(range(0, 11, 2))
    ax.set_title(SHARE, loc="left", fontsize=16, color=MUTED, pad=14)
    fig.tight_layout()
    save(fig, "family-rules-converge-to-13-percent")


def neighbour_children(family):
    fig, ax = plt.subplots(figsize=(8, 4.6))
    clean(ax)
    for start, color in ((0.4, BLUE), (0.42, ORANGE)):
        for run in family["neighbour_children"][str(start)]["runs"]:
            ax.plot(range(26), ([start * 100] + run)[:26], color=color, lw=1.6, alpha=0.7)
    ax.text(25, 97, "Start 42%: all 16 end near 91%", ha="right", fontsize=16, fontweight="bold")
    ax.text(25, 3, "Start 40%: 15 of 16 return to about 13%", ha="right", fontsize=16, fontweight="bold")
    percent_axis(ax)
    ax.set_ylim(0, 106)
    ax.set_xlim(-0.3, 25.3)
    ax.set_title(SHARE + "\nSame rules, 16 runs from each starting point", loc="left",
                 fontsize=16, color=MUTED, pad=14)
    fig.tight_layout()
    save(fig, "same-rules-two-outcomes")


def one_world_or_two_extremes(opinions):
    rng = np.random.default_rng(1)          # only spreads the dots sideways
    fig, axes = plt.subplots(1, 2, figsize=(8, 4.2), sharey=True)
    for ax, key, title in ((axes[0], "one world", "One world"), (axes[1], "two extremes", "Two extremes")):
        clean(ax)
        for row in opinions["first_100_steps"][key]:
            y = np.array(row["opinions"])
            x = row["step"] + rng.uniform(-1.3, 1.3, y.size)
            colors = np.array([MUTED] * y.size if row["camps"] is None
                              else [ORANGE if c else BLUE for c in row["camps"]])
            o = rng.permutation(y.size)
            ax.scatter(x[o], y[o], s=9, c=colors[o], alpha=0.55, lw=0)
        ax.set_title(title, loc="left", fontsize=19, color=INK, pad=10)
        ax.set_xlabel("Step")
        ax.set_ylim(-4, 104)
        ax.set_xlim(-3, 103)
        ax.set_xticks([0, 50, 100])
        ax.set_yticks([0, 50, 100])
    axes[0].set_ylabel("Opinion")
    fig.tight_layout(w_pad=2.5)
    fig.subplots_adjust(bottom=0.27)
    fig.legend([Line2D([], [], color=c, marker="o", ls="", ms=9) for c in (BLUE, ORANGE)],
               ["Camp A", "Camp B"], loc="lower center", ncol=2, frameon=False, fontsize=16)
    save(fig, "one-world-or-two-extremes")


if __name__ == "__main__":
    family, opinions = load("family.json"), load("opinions.json")
    parents_alone(family)
    neighbour_children(family)
    one_world_or_two_extremes(opinions)
