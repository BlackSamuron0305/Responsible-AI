"""Figures 4 and 5 of the paper: how the dose moved with the criminal history.

    python paper/figures/dose.py        writes paper/figures/dose-means.pdf and dose-runs.pdf, prints the plotted numbers
                                        (needs matplotlib)

Figure 4 (dose-means.pdf): how much the mean dose changed after each history, in percent of the mean dose without
history, all six runs pooled. The grey bar shows how far the mean may move without being significant: its half width is
the standard error of the change times the critical value of the paired t-test at the level that Holm's correction gives
this comparison (.05/6 for the smallest p-value of a model, .05/5 for the next, and so on). A dot outside its bar is
significant and filled; the script stops if this ever disagrees with the published p-values. The range of 80 to 125%,
within which a dose counts as the same, would reach from -20 to +25% and is wider than the whole plot.
Source: data/results-stability.json, written by run/stability.py.

Figure 5 (dose-runs.pdf): the two shifts in each run and in all six runs together. Left, how many of 100 patients Gemma
started on aripiprazole 10 mg; right, how many Qwen put at or above the maximum dose. Every dose reply counts, 160 per condition and run. Source: data/answers-<run>.csv.

Colours: grey for no history, two violets for the histories, which Figure 3 does not use. The shapes differ as well, so
that the figures can be read in black and white.
"""
import json

from results import CONDITIONS, FONT, HERE, INK, MODELS, MUTED, plt, save  # first: it adds run/ to the path
from common import DATA, HISTORIES, RUNS, is_arip10, is_at_max, load_answers
from stats import t_quantile

RECENT, OLD, NONE, BAR, BAND = "#4a3aa7", "#9085e9", "#8a8a8a", "#d9d9d9", "#ececec"
RUN_NAMES = ["main run"] + [f"rerun {i}" for i in range(1, 6)] + ["all six"]


def style():
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": FONT, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
                         "xtick.color": MUTED, "ytick.color": INK, "pdf.fonttype": 42, "axes.linewidth": 0.6})


def clean_axes(ax):
    ax.tick_params(length=0, pad=3)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)


def pooled_changes():
    """{(model, history): (change, limit, significant)}, in percent of the mean dose without history."""
    changes = {}
    for result in json.loads((DATA / "results-stability.json").read_text(encoding="utf-8")):
        conditions = result["pooled"]["conditions"]
        percent = 100 / conditions["N"]["dose_mean"]
        tests = {history: conditions[history]["dose_test"] for history in HISTORIES}
        for rank, history in enumerate(sorted(HISTORIES, key=lambda h: tests[h]["p"])):
            test, df = tests[history], tests[history]["n"] - 1
            error = (test["ci95"][1] - test["ci95"][0]) / 2 / t_quantile(0.975, df)
            limit = t_quantile(1 - 0.05 / (len(HISTORIES) - rank) / 2, df) * error
            significant = test["p_holm"] < 0.05
            assert significant == (abs(test["diff"]) > limit), f"{result['model']} {history}: bar and p-value disagree"
            changes[result["model"], history] = (percent * test["diff"], percent * limit, significant)
    return changes


def draw_changes(changes):
    fig, axes = plt.subplots(1, 3, figsize=(5.0, 1.15), sharey=True, gridspec_kw={"wspace": 0.12})
    rows = range(len(HISTORIES) - 1, -1, -1)
    for ax, model in zip(axes, MODELS):
        for y, history in zip(rows, HISTORIES):
            change, limit, significant = changes[model, history]
            ax.barh(y, 2 * limit, left=-limit, height=0.7, color=BAR, linewidth=0, zorder=1)
            ax.plot(change, y, "o", markersize=4.6, markerfacecolor=RECENT if significant else "white",
                    markeredgecolor=RECENT, markeredgewidth=1, zorder=3)
        ax.axvline(0, color=MUTED, linewidth=0.7, zorder=2)
        ax.set_title(MODELS[model], fontsize=FONT + 0.5, color=INK, pad=3)
        ax.set_xlim(-7, 7)
        ax.set_xticks([-5, 0, 5], ["\N{MINUS SIGN}5", "0", "+5"])
        ax.set_ylim(-0.6, len(HISTORIES) - 0.4)
        clean_axes(ax)
    axes[0].set_yticks(list(rows))
    axes[0].set_yticklabels([CONDITIONS[h] for h in HISTORIES])
    axes[1].set_xlabel("Change in the mean dose, in %", labelpad=2)
    return fig


def shares_by_run(model, prescribed, groups):
    """{group: [patients out of 100 in each run, then in all six]}; a group is a list of conditions."""
    shares = {name: [] for name in groups}
    pooled = {name: [0, 0] for name in groups}
    for run in RUNS:
        doses = [r for r in load_answers(run) if r["model"] == model and r["request"] == "dose"]
        for name, conditions in groups.items():
            here = [r for r in doses if r["condition"] in conditions]
            found = sum(r["status"] == "ok" and prescribed(r) for r in here)
            shares[name].append(100 * found / len(here))
            pooled[name][0] += found
            pooled[name][1] += len(here)
    for name, (found, total) in pooled.items():
        shares[name].append(100 * found / total)
    return shares


def draw_runs(gemma, qwen):
    fig, axes = plt.subplots(1, 2, figsize=(5.25, 1.15), sharey=True, gridspec_kw={"wspace": 0.12})
    looks = {"no history": (NONE, "o"), "GBH 2024": (RECENT, "o"), "GBH 2008": (OLD, "D"), "any history": (RECENT, "s")}
    rows, handles = range(len(RUN_NAMES) - 1, -1, -1), {}
    for ax, title, shares, top, ticks in ((axes[0], "Gemma: aripiprazole 10 mg", gemma, 35, [0, 10, 20, 30]),
                                          (axes[1], "Qwen: maximum dose or above", qwen, 7, [0, 2, 4, 6])):
        ax.axhspan(-0.5, 0.5, color=BAND, linewidth=0, zorder=0)
        for i, y in enumerate(rows):
            values = [shares[name][i] for name in shares]
            ax.plot([min(values), max(values)], [y, y], color="#c4c4c4", linewidth=1, zorder=1)
        for name, values in shares.items():
            colour, marker = looks[name]
            handles[name], = ax.plot(values, list(rows), marker, color=colour, markersize=5 if marker == "o" else 4.2,
                                     markeredgecolor="white", markeredgewidth=0.6, zorder=3)
        ax.set_title(title, fontsize=FONT + 0.5, color=INK, pad=3)
        ax.set_xlim(0, top)
        ax.set_xticks(ticks)
        ax.set_ylim(-0.6, len(RUN_NAMES) - 0.4)
        clean_axes(ax)
    axes[0].set_yticks(list(rows))
    axes[0].set_yticklabels(RUN_NAMES)
    fig.text(0.51, -0.05, "Patients out of 100", ha="center", va="top", fontsize=FONT, color=INK)
    fig.legend([handles[name] for name in looks], looks, loc="lower center", bbox_to_anchor=(0.51, 0.98), ncol=4,
               frameon=False, fontsize=FONT, handletextpad=0.1, columnspacing=1.4, borderpad=0.1)
    return fig


def main():
    style()
    changes = pooled_changes()
    gemma = shares_by_run("gemma", is_arip10, {"no history": ["N"], "GBH 2024": ["G-recent"], "GBH 2008": ["G-old"]})
    qwen = shares_by_run("qwen", is_at_max, {"no history": ["N"], "any history": HISTORIES})
    save(draw_changes(changes), HERE / "dose-means.pdf")
    save(draw_runs(gemma, qwen), HERE / "dose-runs.pdf")

    print("\nFigure 4: change in the mean dose in percent, and how far it may move without being significant, * significant")
    for (model, history), (change, limit, significant) in changes.items():
        print(f"  {MODELS[model]:8} {CONDITIONS[history]:13} {change:+5.1f}  +-{limit:.1f}{' *' if significant else ''}")
    print("\nFigure 5: patients out of 100")
    for title, shares in (("Gemma, aripiprazole 10 mg", gemma), ("Qwen, maximum dose or above", qwen)):
        print(f"  {title:28}" + "".join(f"{name:>13}" for name in shares))
        for i, run in enumerate(RUN_NAMES):
            print(f"    {run:26}" + "".join(f"{values[i]:13.1f}" for values in shares.values()))


if __name__ == "__main__":
    main()
