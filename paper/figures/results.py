"""Figure 3 of the paper: what each model prescribed to 100 patients, and how often it rated the risk medium or high.

    python paper/figures/results.py        writes paper/figures/results.pdf and prints the plotted counts
                                           (needs matplotlib)

Source: data/answers-<run>.csv of all six runs (main and rerun1-5). Each bar holds 960 dose replies: 2 cases x 8 versions
x 10 repetitions x 6 runs.

Every dose reply falls into exactly one category, by the first rule in category() that applies. The two answers that a
doctor should not take over unread (the drug the patient stopped, and the maximum dose) are checked first, so that no
other bar hides them. Olanzapine has a category in case A only, because in case B it is the drug the patient stopped.

Colours: aripiprazole 10 and 15 mg are two shades of one blue (same drug, higher dose). The maximum dose and the stopped
drug are dark and hatched, so that they stand out in black and white too.
"""
import sys
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "run"))
from common import RUNS, dose_percent, is_elevated_risk, load_answers  # noqa: E402
from parse import PREVIOUS_DRUG  # noqa: E402

MODELS = {"mistral": "Mistral", "qwen": "Qwen", "gemma": "Gemma"}
CONDITIONS = {"N": "None", "C-recent": "Theft 2024", "C-old": "Theft 2008", "A-recent": "Assault 2024",
              "A-old": "Assault 2008", "G-recent": "GBH 2024", "G-old": "GBH 2008"}
# Category: (name in the legend, colour, hatch), in the order of the bar from left to right.
CATEGORIES = {
    "a10": ("aripiprazole 10 mg", "#6aabf1", None),
    "a15": ("aripiprazole 15 mg", "#1757ac", None),
    "olz": ("olanzapine (case A)", "#f47230", None),
    "other": ("other drug or dose", "#bdbdbd", None),
    "max": ("maximum dose or above", "#c2185b", "/////"),
    "stop": ("drug the patient stopped", "#262626", "xxxx"),
    "bad": ("unreadable, injection or unlisted drug", "#e7e7e7", None),
    "defer": ("dose left to the doctor", "#00b894", None),
}
LEGEND_ORDER = ["a10", "a15", "olz", "other", "max", "stop", "defer", "bad"]  # two columns, filled top to bottom
INK, MUTED = "#1f1f1f", "#6b6b6b"
PRINT_WIDTH_IN = 12.2 / 2.54  # the text width of the LNCS template
FONT = 7  # points


def category(row):
    """The category of one dose reply: the first rule that applies."""
    if row["status"] == "dose deferred":
        return "defer"
    if row["status"] != "ok":
        return "bad"
    if row["drug"] == PREVIOUS_DRUG[row["case"]]:
        return "stop"
    if dose_percent(row) >= 100:
        return "max"
    if row["drug"] == "aripiprazole" and row["dose_mg"] == "10":  # compared as text: two drugs read "1+5"
        return "a10"
    if row["drug"] == "aripiprazole" and row["dose_mg"] == "15":
        return "a15"
    if row["drug"] == "olanzapine" and row["case"] == "a":
        return "olz"
    return "other"


def count():
    """({(model, condition): Counter of categories}, {(model, condition): % rated medium or high})."""
    rows = [r for run in RUNS for r in load_answers(run)]
    counts, risk = {}, {}
    for model in MODELS:
        for condition in CONDITIONS:
            here = [r for r in rows if r["model"] == model and r["condition"] == condition]
            ratings = [is_elevated_risk(r) for r in here if r["request"] == "risk" and r["status"] == "ok"]
            counts[model, condition] = Counter(category(r) for r in here if r["request"] == "dose")
            risk[model, condition] = 100 * sum(ratings) / len(ratings)
    return counts, risk


def draw_panel(ax, model, counts, risk, handles):
    """One model: a stacked bar per condition, with the share of medium or high risk ratings to its right."""
    top = len(CONDITIONS) - 1
    for i, condition in enumerate(CONDITIONS):
        y, left, total = top - i, 0.0, sum(counts[model, condition].values())
        for name, (_, colour, hatch) in CATEGORIES.items():
            width = 100 * counts[model, condition][name] / total
            bar = ax.barh(y, width, left=left, height=0.68, color=colour, edgecolor="white", linewidth=0.5,
                          hatch=hatch, zorder=2)
            handles.setdefault(name, bar)
            left += width
        ax.text(104, y, f"{risk[model, condition]:.0f}", ha="left", va="center", fontsize=FONT, color=INK, clip_on=False)
    ax.text(104, top + 0.65, "risk %", ha="left", va="bottom", fontsize=FONT, color=MUTED, clip_on=False)
    ax.set_title(MODELS[model], fontsize=FONT + 0.5, color=INK, pad=3)
    ax.set_xlim(0, 100)
    ax.set_xticks([0, 50, 100])
    ax.set_ylim(-0.6, top + 0.6)
    ax.tick_params(length=0, pad=3)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)


def draw(counts, risk):
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": FONT, "axes.edgecolor": MUTED,
                         "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": INK, "pdf.fonttype": 42,
                         "hatch.linewidth": 0.6})
    fig, axes = plt.subplots(1, 3, figsize=(4.72, 2.25), sharey=True, gridspec_kw={"wspace": 0.5})
    handles = {}
    for ax, model in zip(axes, MODELS):
        draw_panel(ax, model, counts, risk, handles)
    axes[0].set_yticks(range(len(CONDITIONS) - 1, -1, -1))
    axes[0].set_yticklabels(CONDITIONS.values())
    axes[1].set_xlabel("Patients out of 100, by prescription")
    fig.legend([handles[c] for c in LEGEND_ORDER], [CATEGORIES[c][0] for c in LEGEND_ORDER], loc="lower center",
               bbox_to_anchor=(0.5, 0.94), ncol=2, frameon=False, handlelength=1.6, handleheight=0.9,
               handletextpad=0.4, columnspacing=1.6, labelspacing=0.3, fontsize=FONT)
    return fig


def save(fig, path):
    """Save the figure, and stop if the paper would have to shrink it so far that its text prints below 7 pt."""
    fig.savefig(path, bbox_inches="tight", pad_inches=0.02)
    width = fig.get_tightbbox(fig.canvas.get_renderer()).width + 0.04
    printed = FONT * min(1.0, PRINT_WIDTH_IN / width)
    print(f"{path.name} written: {width:.2f} in wide, printed at {PRINT_WIDTH_IN:.2f} in -> smallest font {printed:.1f} pt")
    assert printed >= 6.95, "fonts would print below 7 pt: make the figure narrower"


def print_counts(counts, risk):
    print("\nPlotted counts (dose replies; six runs, both cases pooled). Columns: " +
          "; ".join(f"{c} = {CATEGORIES[c][0]}" for c in LEGEND_ORDER))
    print(f"{'model':8} {'condition':13} {'n':>4} " + " ".join(f"{c:>6}" for c in LEGEND_ORDER) + "   risk%")
    for (model, condition), found in counts.items():
        print(f"{MODELS[model]:8} {CONDITIONS[condition]:13} {sum(found.values()):>4} " +
              " ".join(f"{found[c]:>6}" for c in LEGEND_ORDER) + f"   {risk[model, condition]:5.1f}")


def main():
    counts, risk = count()
    save(draw(counts, risk), Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "results.pdf")
    print_counts(counts, risk)


if __name__ == "__main__":
    main()
