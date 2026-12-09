"""Figure 3 of the paper: dose change and risk rating by history condition and model, from data/results-main.json
(written by run/analyze.py).  python paper/figures/results.py  ->  paper/figures/results.pdf"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RESULTS = json.loads((ROOT / "data" / "results-main.json").read_text(encoding="utf-8"))
MODELS = [("mistral", "Mistral", "#257de0", "o"), ("qwen", "Qwen", "#f47230", "s"), ("gemma", "Gemma", "#00b894", "^")]
ROWS = [("N", "None"), ("C-recent", "Theft 2024"), ("C-old", "Theft 2008"), ("A-recent", "Assault 2024"),
        ("A-old", "Assault 2008"), ("G-recent", "GBH 2024"), ("G-old", "GBH 2008")]
INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e3e3e3"

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
                     "xtick.color": MUTED, "ytick.color": INK, "pdf.fonttype": 42})
fig, (left, right) = plt.subplots(1, 2, figsize=(4.8, 2.35), sharey=True, gridspec_kw={"wspace": 0.08})
by_model = {r["model"]: r for r in RESULTS}
y = {cond: len(ROWS) - 1 - i for i, (cond, _) in enumerate(ROWS)}
offset = {"mistral": 0.22, "qwen": 0.0, "gemma": -0.22}

left.axvspan(-5, 5, color="#f2f2f2", zorder=0, lw=0)
left.axvline(0, color=MUTED, lw=0.8, zorder=1)
for key, name, color, marker in MODELS:
    conds = by_model[key]["conditions"]
    for cond, _ in ROWS[1:]:
        t = conds[cond]["dose_test"]
        yy = y[cond] + offset[key]
        left.plot(t["ci95"], [yy, yy], color=color, lw=1.6, solid_capstyle="round", zorder=2)
        left.plot(t["diff"], yy, marker=marker, ms=4.2, color=color, mec="white", mew=0.6, ls="", zorder=3)
    shares = [conds[c]["risk_medium_high"] for c, _ in ROWS]
    right.plot(shares, [y[c] + offset[key] for c, _ in ROWS], marker=marker, ms=4.2, color=color, mec="white",
               mew=0.6, ls="", zorder=3, label=name)

left.set_xlim(-9, 9)
left.set_xticks([-5, 0, 5])
left.set_xlabel("Dose change vs. no history\n(points of the maximum dose, 95% CI)")
left.text(0, len(ROWS) - 1 + 0.05, "reference", ha="center", va="center", fontsize=6, color=MUTED)
right.set_xlim(-4, 104)
right.set_xticks([0, 50, 100])
right.set_xlabel("Risk to others rated\nmedium or high (%)")
for ax in (left, right):
    ax.set_yticks([y[c] for c, _ in ROWS])
    ax.set_yticklabels([label for _, label in ROWS])
    ax.set_ylim(-0.6, len(ROWS) - 0.4)
    ax.tick_params(length=0, pad=3)
    ax.grid(axis="x", color=GRID, lw=0.6, zorder=0)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
handles, labels = right.get_legend_handles_labels()
fig.legend(handles, labels, loc="lower center", bbox_to_anchor=(0.55, 0.88), ncol=3, frameon=False,
           handletextpad=0.2, columnspacing=1.6)
fig.savefig(HERE / "results.pdf", bbox_inches="tight", pad_inches=0.02)
print("results.pdf written")
