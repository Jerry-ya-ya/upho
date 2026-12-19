"""Summarize saved runs without retraining."""
from ablation import OUT, COUNTS, save
import csv
import matplotlib.pyplot as plt
import numpy as np


def main():
    with (OUT/"runs.csv").open(encoding="utf8") as stream:
        runs = list(csv.DictReader(stream))
    summary = []
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.7))
    styles = [("Spline", "Cubic Spline", "#106a87", "o"),
              ("MLP", "MLP", "#bb5021", "^"),
              ("PINN", "Rayleigh PINN", "#7040ab", "s")]
    for method, label, color, marker in styles:
        rows = []
        for n in COUNTS:
            group = [r for r in runs if r["method"] == method and int(r["count"]) == n]
            row = dict(method=method, count=n)
            for metric in ("rmse_MHz", "mean_mismatch"):
                values = [float(r[metric]) for r in group]
                for suffix, func in [("min", min), ("median", np.median), ("max", max)]:
                    row[metric+"_"+suffix] = func(values)
            rows.append(row)
        summary.extend(rows)
        for ax, metric in zip(axes, ["rmse_MHz", "mean_mismatch"]):
            lo, mid, hi = [[r[metric+"_"+k] for r in rows] for k in ("min","median","max")]
            ax.fill_between(COUNTS, lo, hi, color=color, alpha=.12)
            ax.plot(COUNTS, mid, marker=marker, label=label, color=color, lw=2)
    save("summary.csv", summary)
    for ax, title in zip(axes, ["Frequency RMSE (MHz)", "Mean mode error (1 − MAC)"]):
        ax.set_yscale("log")
        ax.set_xticks(COUNTS)
        ax.set_xlabel("Known Mode 3 vectors")
        ax.set_title(title, loc="left", weight="bold", fontsize=11)
        ax.grid(axis="y", alpha=.25)
        ax.spines[["right","top"]].set_visible(False)
    fig.subplots_adjust(top=.75, bottom=.19, wspace=.23)
    fig.suptitle("Ordered Cu₃Au   /   Γ–X   /   Mode 3", weight="bold", x=.075, ha="left")
    fig.legend(*axes[0].get_legend_handles_labels(), ncol=3, frameon=False,
               loc="upper right", bbox_to_anchor=(.98, .995))
    fig.text(.075,.855,"12 held-out points   •   Lines: median   •   Shading: range over 5 seeds   •   Lower is better")
    fig.text(.075,.035,"All methods use the same Rayleigh quotient at inference. Spline is deterministic.", fontsize=9)
    fig.savefig(OUT/"errors.png", dpi=140)
    plt.close(fig)


if __name__ == "__main__":
    main()
