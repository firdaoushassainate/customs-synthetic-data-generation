"""Redraw the comparison from the archived, reported internship metrics."""
import argparse
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("results/reported_metrics.csv"))
    parser.add_argument("--output", type=Path, default=Path("results/benchmark_comparison.png"))
    args = parser.parse_args()
    df = pd.read_csv(args.input)
    fig, axes = plt.subplots(1, 2, figsize=(12, 5), gridspec_kw={"width_ratios": [1.5, 1]})
    fig.patch.set_facecolor("#ffffff")
    colors = ["#224e75", "#1b927e"]
    fig.suptitle("Reported internship benchmark", fontsize=19, fontweight="bold", x=0.07, ha="left")
    x = np.arange(3)
    for index, row in df.iterrows():
        vals = row[["column_shapes_pct", "column_pair_trends_pct", "overall_quality_pct"]].astype(float)
        bars = axes[0].bar(x + (index - .5) * .35, vals, .32, label=row["model"], color=colors[index])
        axes[0].bar_label(bars, fmt="%.2f", fontsize=9, padding=3)
    axes[0].set_title("Statistical similarity (%)", loc="left", fontweight="bold")
    axes[0].set_xticks(x, ["Column\nShapes", "Column Pair\nTrends", "Overall\nquality"])
    axes[0].set_ylim(0, 110)
    fig.legend(frameon=False, loc="upper center", bbox_to_anchor=(.67, .90), ncol=2, fontsize=10)
    axes[0].set_yticks([0, 25, 50, 75, 100])
    values = [0.530, *df["weight_value_correlation"].tolist()]
    bars = axes[1].bar(["Reference", "Gaussian\nCopula", "CTGAN"], values,
                       color=["#8b969f", *colors], width=.58)
    axes[1].bar_label(bars, fmt="%.3f", fontsize=10, padding=3)
    axes[1].set_title("Weight–value correlation", loc="left", fontweight="bold")
    axes[1].set_ylim(0, .7)
    axes[1].set_yticks([0, .2, .4, .6])
    for ax in axes:
        ax.grid(axis="y", alpha=.2)
        ax.set_axisbelow(True)
        ax.spines[["top", "right"]].set_visible(False)
    fig.text(.07, .045, "Reference: entirely rule-generated synthetic data. Not a comparison against real customs transactions.",
             color="#43505c", fontsize=10)
    fig.tight_layout(rect=(.04, .09, .99, .89), w_pad=2)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.output, dpi=160, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
