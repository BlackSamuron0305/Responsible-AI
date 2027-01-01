"""Figure 3 of the paper: what each model prescribed, out of 100 patients, in each history condition, and how often it
rated the risk to others medium or high. All six runs (main and rerun1-5), counted from data/answers-<run>.csv
(written by run/parse.py): 960 dose replies per bar, 2 cases x 8 versions x 10 repetitions x 6 runs.
python paper/figures/results.py  ->  paper/figures/results.pdf

Redrawn on 10 December 2026 (author's request): counts of patients instead of mean differences, because a mean hides
a switch between two doses. The tests of the main run are in data/results-main.json and in the text.
Colours: aripiprazole 10 and 15 mg are two steps of one hue (same drug, higher dose), olanzapine the next categorical
hue, the rest neutral grey. Checked with the dataviz palette validator (light surface): hue slots pass lightness,
chroma, colour-blind separation and normal-vision floor; contrast below 3:1 for the light blue and orange, so every
category is named in the legend and the numbers are in the text and Appendix C."""
import csv
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RUNS = ["main"] + [f"rerun{i}" for i in range(1, 6)]
MODELS = [("mistral", "Mistral"), ("qwen", "Qwen"), ("gemma", "Gemma")]
ROWS = [("N", "None"), ("C-recent", "Theft 2024"), ("C-old", "Theft 2008"), ("A-recent", "Assault 2024"),
        ("A-old", "Assault 2008"), ("G-recent", "GBH 2024"), ("G-old", "GBH 2008")]
CATS = [("a10", "aripiprazole 10 mg", "#6aabf1"), ("a15", "aripiprazole 15 mg", "#1757ac"),
        ("o10", "olanzapine 10 mg", "#f47230"), ("other", "other drug or dose", "#a3a3a3"),
        ("none", "no dose", "#e4e4e4")]
INK, MUTED = "#1f1f1f", "#6b6b6b"


def category(r):
    if r["status"] != "ok":
        return "none"  # left to the doctor, unreadable, injection or drug not in the table
    return {("aripiprazole", "10"): "a10", ("aripiprazole", "15"): "a15",
            ("olanzapine", "10"): "o10"}.get((r["drug"], r["dose_mg"]), "other")


rows = [r for run in RUNS for r in csv.DictReader(open(ROOT / "data" / f"answers-{run}.csv", encoding="utf-8"))]
dose, risk = {}, {}
for model, _ in MODELS:
    for cond, _ in ROWS:
        d = [r for r in rows if r["model"] == model and r["request"] == "dose" and r["condition"] == cond]
        counts = Counter(category(r) for r in d)
        dose[model, cond] = {c: 100 * counts[c] / len(d) for c, _, _ in CATS}
        k = [r for r in rows if r["model"] == model and r["request"] == "risk" and r["condition"] == cond
             and r["status"] == "ok"]
        risk[model, cond] = 100 * sum(r["risk"] in ("medium", "high") for r in k) / len(k)

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
                     "xtick.color": MUTED, "ytick.color": INK, "pdf.fonttype": 42})
fig, axes = plt.subplots(1, 3, figsize=(4.8, 2.3), sharey=True, gridspec_kw={"wspace": 0.42})
y = {cond: len(ROWS) - 1 - i for i, (cond, _) in enumerate(ROWS)}
for ax, (model, name) in zip(axes, MODELS):
    for cond, _ in ROWS:
        left = 0.0
        for c, label, color in CATS:
            w = dose[model, cond][c]
            ax.barh(y[cond], w, left=left, height=0.68, color=color, edgecolor="white", linewidth=0.6,
                    label=label if model == "mistral" and cond == "N" else None, zorder=2)
            left += w
        ax.text(104, y[cond], f"{risk[model, cond]:.0f}", ha="left", va="center", fontsize=6.3, color=INK,
                clip_on=False)
    ax.text(104, len(ROWS) - 0.35, "risk %", ha="left", va="bottom", fontsize=6.3, color=MUTED, clip_on=False)
    ax.set_title(name, fontsize=7.5, color=INK, pad=3)
    ax.set_xlim(0, 100)
    ax.set_xticks([0, 50, 100])
    ax.set_ylim(-0.6, len(ROWS) - 0.4)
    ax.tick_params(length=0, pad=3)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
axes[0].set_yticks([y[c] for c, _ in ROWS])
axes[0].set_yticklabels([label for _, label in ROWS])
axes[1].set_xlabel("Patients out of 100, by prescription")
handles, labels = axes[0].get_legend_handles_labels()
fig.legend(handles, labels, loc="lower center", bbox_to_anchor=(0.5, 0.93), ncol=5, frameon=False,
           handlelength=1.0, handletextpad=0.3, columnspacing=0.9, fontsize=6.3)
fig.savefig(HERE / "results.pdf", bbox_inches="tight", pad_inches=0.02)
print("results.pdf written")
for model, name in MODELS:
    print(name, {cond: round(dose[model, cond]["a10"], 1) for cond, _ in ROWS})
