"""Figures 2 and 3 of the paper, drawn from the data and the saved results."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from common import RESULTS, load

BLUE, ORANGE, GREY, INK = "#257de0", "#f47230", "#9a9a9a", "#191919"
plt.rcParams.update({"font.family": ["Arial", "DejaVu Sans"], "font.size": 8, "pdf.fonttype": 42, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "axes.axisbelow": True, "grid.color": "#e3e3e3", "legend.edgecolor": "white"})
WIDTH = 140 / 25.4


def figure_2():
    actual, _, official = load()
    plan = load(plan_2025=True)[2]["2025"]
    fig, ax = plt.subplots(figsize=(WIDTH, 2.15), layout="constrained")
    for i, (_, g) in enumerate(official.groupby(official.index.year)):
        ax.plot(g.index, g, color=BLUE, lw=2.4, alpha=0.9, label=None if i else "Official forecast")
    ax.plot(plan.index, plan, color=ORANGE, lw=1.6, ls=(0, (2.2, 1.2)), label="2025 Supply Plan")
    a = actual["2017":].reindex(official.index)
    ax.plot(a.index, a, color=INK, lw=0.9, marker="o", ms=2.3, label="Actual peak")
    ax.axvline(pd.Timestamp("2023-12-16"), color="#666666", lw=0.8, ls=":")
    ax.set_ylim(1800, 4800)
    ax.set_ylabel("Monthly system peak (MW)")
    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:,.0f}")
    ax.legend(loc="upper left", ncol=3)
    fig.savefig(RESULTS / "figure_2.pdf")


def figure_3():
    Y = pd.read_csv(RESULTS / "figure_3_error_by_year.csv", index_col=0)
    x = np.arange(len(Y))
    fig, ax = plt.subplots(figsize=(WIDTH, 2.3), layout="constrained")
    for k, (c, colour, hatch) in enumerate((("Official", GREY, None), ("Hybrid set once a year", ORANGE, "////"), ("Proposed hybrid", BLUE, None))):
        ax.bar(x + (k - 1) * 0.27, Y[c], 0.25, color=colour, hatch=hatch, edgecolor="white", lw=0, label=c)
    ax.set_xticks(x, [f"{y}*" if y in (2024, 2026) else str(y) for y in Y.index])
    ax.set_ylim(0, 300)
    ax.set_ylabel("Mean absolute error (MW)")
    ax.grid(axis="x", visible=False)
    ax.legend(loc="upper left", ncol=3, fontsize=7.2)
    fig.savefig(RESULTS / "figure_3.pdf")


if __name__ == "__main__":
    figure_2()
    figure_3()
    print("figure_2.pdf and figure_3.pdf written to results/")
