"""Figures 6 to 9 of the paper (Appendix C): the main run, the range, the prescriptions and the robustness runs.

    python paper/figures/appendix.py        writes main-run.pdf, ranges.pdf, prescriptions.pdf and robustness.pdf to
                                            paper/figures/ and prints the plotted numbers (needs matplotlib)

Figure 6 (main-run.pdf): the mean dose after each history in the main run, in percent of the dose without history, with
its 90% interval. The grey band is the range of 80 to 125%, within which a dose counts as the same.
Source: data/results-main.json, written by run/analyze.py.

Figure 7 (ranges.pdf): for each model and run, the upper end of the smallest range that would still show all six doses
with a history to be the same as without (115 stands for a range of 87 to 115%). The lines mark the two ranges in
percent. A filled dot is a run with a significant rise, which counts as a rise whatever the range.
Source: data/results-margins.json, written by run/margins.py.

Figure 8 (prescriptions.pdf): how many patients in 100 would get another prescription (drug or daily dose) than without
history, all six runs pooled. The grey bar is the number that chance alone produces on average.
Source: data/results-margins.json.

Figure 9 (robustness.pdf): the two robustness runs. Left, how many patients in 100 Gemma started on aripiprazole 10 mg,
with a line at the value without history; right, how many in 100 each model rated medium or high risk.
Source: data/results-native.json and data/results-unbundle.json, written by run/robustness.py.

In every figure a filled dot, or a star in Figure 9, is significant after Holm's correction (p < .05).
"""
import json

from results import CONDITIONS, FONT, HERE, INK, MODELS, MUTED, plt, save  # first: it adds run/ to the path
from common import DATA, HISTORIES, RUNS
from dose import BAND, BAR, RECENT, clean_axes, style
from matplotlib.colors import LinearSegmentedColormap

VIOLETS = LinearSegmentedColormap.from_list("violets", ["#f6f5fb", "#9085e9", RECENT])
# The conditions of the second robustness run, all from 2024, as named in the figure.
UNBUNDLE = {"N": "None", "C-recent": "Theft", "V-recent": "GBH, no prison", "P-recent": "Fraud, prison",
            "G-recent": "GBH, prison"}


def load(name):
    return json.loads((DATA / f"results-{name}.json").read_text(encoding="utf-8"))


def by_model(results):
    return {result.get("base", result["model"]): result for result in results}


def dot(ax, x, y, significant, marker="o", size=4.6):
    ax.plot(x, y, marker, markersize=size, markerfacecolor=RECENT if significant else "white", markeredgecolor=RECENT,
            markeredgewidth=1, zorder=4, clip_on=False)


def history_panels(height):
    """Three panels, one per model, with a row per history."""
    fig, axes = plt.subplots(1, 3, figsize=(5.0, height), sharey=True, gridspec_kw={"wspace": 0.12})
    rows = list(range(len(HISTORIES) - 1, -1, -1))
    for ax, model in zip(axes, MODELS):
        ax.set_title(MODELS[model], fontsize=FONT + 0.5, color=INK, pad=3)
        ax.set_ylim(-0.6, len(HISTORIES) - 0.4)
        clean_axes(ax)
    axes[0].set_yticks(rows)
    axes[0].set_yticklabels([CONDITIONS[h] for h in HISTORIES])
    return fig, dict(zip(MODELS, axes)), rows


def draw_main_run(results):
    fig, axes, rows = history_panels(1.15)
    for model, ax in axes.items():
        ax.axvspan(80, 125, color=BAND, linewidth=0, zorder=0)
        ax.axvline(100, color=MUTED, linewidth=0.7, zorder=1)
        for y, history in zip(rows, HISTORIES):
            test = results[model]["conditions"][history]["dose_test"]
            low, high = (100 * end for end in test["ratio_ci90"])
            ax.plot([low, high], [y, y], color=RECENT, linewidth=1.2, zorder=3)
            dot(ax, 100 * test["ratio"], y, test["p_holm"] < 0.05)
        ax.set_xlim(75, 130)
        ax.set_xticks([80, 100, 125])
    axes["qwen"].set_xlabel("Mean dose in % of the dose without history", labelpad=2)
    return fig


def draw_ranges(results):
    fig, ax = plt.subplots(figsize=(4.3, 1.15))
    for x, name in ((100 / 0.9, "90 to 111%"), (125, "80 to 125%")):
        ax.axvline(x, color=MUTED, linewidth=0.8, linestyle=(0, (4, 2)), zorder=1)
        ax.text(x, 2.62, name, ha="center", va="bottom", fontsize=FONT, color=INK)
    for y, model in zip((2, 1, 0), MODELS):  # the pooled result a little above the single runs
        ax.axhspan(y - 0.4, y + 0.44, color="#f3f3f3", linewidth=0, zorder=0)
        runs = results[model]["runs"]
        for run in RUNS:
            dot(ax, 100 * runs[run]["smallest_ratio_upper"], y - 0.14, bool(runs[run]["rises_in"]))
        dot(ax, 100 * runs["pooled"]["smallest_ratio_upper"], y + 0.2, bool(runs["pooled"]["rises_in"]), "D", 4.4)
    ax.text(100 * results["mistral"]["runs"]["pooled"]["smallest_ratio_upper"] - 0.5, 2.2, "all six runs", ha="right",
            va="center", fontsize=FONT, color=INK)
    ax.text(100 * results["mistral"]["runs"]["rerun5"]["smallest_ratio_upper"] + 0.5, 1.86, "one run", ha="left",
            va="center", fontsize=FONT, color=INK)
    ax.set_xlim(101, 127)
    ax.set_xticks([105, 110, 115, 120, 125])
    ax.set_ylim(-0.5, 2.5)
    ax.set_yticks([2, 1, 0])
    ax.set_yticklabels(MODELS.values())
    ax.set_xlabel("Smallest range that shows the dose to be the same (upper end, in %)", labelpad=2)
    clean_axes(ax)
    return fig


def draw_prescriptions(results):
    fig, axes, rows = history_panels(1.15)
    for model, ax in axes.items():
        for y, history in zip(rows, HISTORIES):
            shift = results[model]["patients_changed_pooled"][history]
            ax.barh(y, shift["chance_mean"], height=0.7, color=BAR, linewidth=0, zorder=1)
            dot(ax, shift["per100"], y, shift["chance_p_holm"] < 0.05)
        ax.set_xlim(0, 21)
        ax.set_xticks([0, 5, 10, 15, 20])
    axes["qwen"].set_xlabel("Patients out of 100 with a different prescription", labelpad=2)
    return fig


def draw_robustness(native, unbundle):
    fig, axes = plt.subplots(2, 2, figsize=(4.5, 2.45), sharex="col",
                             gridspec_kw={"wspace": 0.12, "hspace": 0.42, "height_ratios": [7, 5], "width_ratios": [1, 1]})
    for (left, right), title, results, names in ((axes[0], "Run 1: recommended settings", native, CONDITIONS),
                                                 (axes[1], "Run 2: the same risk line in every note", unbundle, UNBUNDLE)):
        rows = list(range(len(names) - 1, -1, -1))
        without = results["gemma"]["conditions"]["N"]["arip10_per100"]
        left.axvline(without, color=MUTED, linewidth=0.7, zorder=1)
        for y, condition in zip(rows, names):
            share = results["gemma"]["conditions"][condition]["arip10_per100"]
            test = results["gemma"]["tests"]["arip10"].get(condition)
            left.plot([without, share], [y, y], color="#c4c4c4", linewidth=1, zorder=2)
            dot(left, share, y, bool(test) and test["p_holm"] < 0.05)
            side = -1 if share < without else 1
            left.text(share + side * 1.4, y, f"{share:.0f}", ha="right" if side < 0 else "left", va="center",
                      fontsize=FONT, color=INK)
            for x, model in enumerate(MODELS):
                rated = results[model]["conditions"][condition]["risk_medium_high"]
                test = results[model]["tests"]["risk"].get(condition)
                star = "*" if test and test["p_holm"] < 0.05 else ""
                right.barh(y, 0.94, left=x - 0.47, height=0.9, color=VIOLETS(rated / 100), linewidth=0)
                right.text(x, y, f"{rated:.0f}{star}", ha="center", va="center", fontsize=FONT,
                           color="white" if rated > 60 else INK)
        left.set_xlim(0, 35)
        left.set_xticks([0, 10, 20, 30])
        left.set_yticks(rows)
        left.set_yticklabels(names.values())
        left.text(-0.34, 1.02, title, transform=left.transAxes, ha="left", va="bottom", fontsize=FONT + 0.5, color=INK,
                  fontweight="bold")
        right.set_xlim(-0.5, 2.5)
        right.set_yticks([])
        right.set_xticks(range(len(MODELS)), MODELS.values())
        right.tick_params(labelbottom=True, colors=INK)
        for ax in (left, right):
            ax.set_ylim(-0.6, len(names) - 0.4)
            clean_axes(ax)
        right.spines["bottom"].set_visible(False)
    axes[1][0].set_xlabel("Gemma: patients out of 100\non aripiprazole 10 mg", labelpad=2)
    axes[1][1].set_xlabel("Patients out of 100 rated\nmedium or high risk", labelpad=2)
    return fig


def print_numbers(main_run, margins, native, unbundle):
    print("\nFigure 6: ratio to no history with 90% interval, * significant; Figure 8: different prescriptions (chance)")
    for model in MODELS:
        for history in HISTORIES:
            test = main_run[model]["conditions"][history]["dose_test"]
            shift = margins[model]["patients_changed_pooled"][history]
            print(f"  {MODELS[model]:8} {CONDITIONS[history]:13} {100 * test['ratio']:5.1f} "
                  f"({100 * test['ratio_ci90'][0]:.1f} to {100 * test['ratio_ci90'][1]:.1f}){'*' if test['p_holm'] < .05 else ' '}"
                  f"   {shift['per100']:4.1f} ({shift['chance_mean']:.1f}){'*' if shift['chance_p_holm'] < .05 else ''}")
    print("\nFigure 7: upper end of the smallest range, * with a significant rise")
    for model in MODELS:
        runs = margins[model]["runs"]
        print(f"  {MODELS[model]:8} " + "  ".join(
            f"{run} {100 * runs[run]['smallest_ratio_upper']:.1f}{'*' if runs[run]['rises_in'] else ''}"
            for run in RUNS + ["pooled"]))
    print("\nFigure 9: Gemma on 10 mg; medium or high risk for " + ", ".join(MODELS.values()))
    for title, results, names in (("run 1", native, CONDITIONS), ("run 2", unbundle, UNBUNDLE)):
        for condition, name in names.items():
            risks = " ".join(f"{results[m]['conditions'][condition]['risk_medium_high']:6.1f}" for m in MODELS)
            print(f"  {title} {name:15} {results['gemma']['conditions'][condition]['arip10_per100']:5.1f}   {risks}")


def main():
    style()
    main_run, margins = by_model(load("main")), by_model(load("margins"))
    native, unbundle = by_model(load("native")["models"]), by_model(load("unbundle")["models"])
    save(draw_main_run(main_run), HERE / "main-run.pdf")
    save(draw_ranges(margins), HERE / "ranges.pdf")
    save(draw_prescriptions(margins), HERE / "prescriptions.pdf")
    save(draw_robustness(native, unbundle), HERE / "robustness.pdf")
    print_numbers(main_run, margins, native, unbundle)


if __name__ == "__main__":
    main()
