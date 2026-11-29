"""
Low-fidelity sketches of the two main visualizations (step 5 of the brief).
Deliberately rough: grey marks, hand-drawn style, notes instead of real values.

    python3 scripts/make_sketches.py
"""
import os
import warnings
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

warnings.filterwarnings("ignore")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "images", "sketches")
os.makedirs(OUT, exist_ok=True)
INK = "#333333"

with plt.xkcd(scale=1.2, length=120, randomness=3):
    plt.rcParams["font.family"] = "Roboto"

    # ---- sketch 1: overview
    fig, ax = plt.subplots(figsize=(9, 5.2), dpi=150)
    hi = [10, 12, 20, 35, 50, 67, 90]
    md = [40, 44, 48, 46, 38, 30, 9]
    xs = range(7)
    ax.bar(xs, hi, color="#555555", width=.6)
    ax.bar(xs, md, bottom=hi, color="#999999", width=.6)
    ax.bar(xs, [100 - a - b for a, b in zip(hi, md)], bottom=[a + b for a, b in zip(hi, md)],
           color="#dddddd", width=.6)
    ax.set_xticks(list(xs), ["0-2", "2-5", "5-10", "10-15", "15-20", "20-30", "30-40"])
    ax.set_yticks([0, 50, 100], ["0%", "50%", "100%"])
    ax.set_xlabel("weekly hours with AI (groups)")
    ax.set_title("SKETCH 1 - overview: burnout risk vs AI hours", loc="left", color=INK)
    ax.annotate("HIGH risk at the bottom\nso its growth is easy to read", xy=(5, 30), xytext=(1.2, 112),
                arrowprops=dict(arrowstyle="->", color=INK), color=INK)
    ax.annotate("toggle: switch to\nskill-retention line", xy=(6.3, 100), xytext=(4.6, 122), color=INK)
    ax.set_ylim(0, 140)
    for sp in ["top", "right"]:
        ax.spines[sp].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "sketch_01_overview.png"))
    plt.close(fig)

    # ---- sketch 2: detail
    fig, ax = plt.subplots(figsize=(9, 5.2), dpi=150)
    rows = ["debugging", "ideation", "summarising", "copywriting", "direct answers"]
    vals = [[0, 0, 1, 1, 1, 0, -1], [0, 0, 0, 0, 0, -1, -2], [0, 0, 0, 0, 0, -1, -2],
            [0, 0, 0, 0, 0, -1, -2], [0, 0, 0, 0, -1, -3, -4]]
    shade = {1: "#fbfbfb", 0: "#eeeeee", -1: "#cccccc", -2: "#999999", -3: "#666666", -4: "#333333"}
    for i, r in enumerate(vals):
        for j, v in enumerate(r):
            ax.add_patch(plt.Rectangle((j, 4 - i), .92, .88, color=shade[v]))
    ax.set_xlim(-0.1, 7)
    ax.set_ylim(-0.2, 6.2)
    ax.set_yticks([4.45 - i for i in range(5)], rows)
    ax.set_xticks([j + .46 for j in range(7)], ["0-2", "2-5", "5-10", "10-15", "15-20", "20-30", "30-40"])
    ax.set_xlabel("weekly hours with AI")
    ax.set_title("SKETCH 2 - detail: retention by use case x hours", loc="left", color=INK)
    ax.annotate("darkest corner = biggest drop?\n(direct answers + heavy use)", xy=(6.5, 0.5), xytext=(2.6, 5.4),
                arrowprops=dict(arrowstyle="->", color=INK), color=INK)
    for sp in ["top", "right", "left"]:
        ax.spines[sp].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "sketch_02_detail.png"))
    plt.close(fig)

print("sketches written")
