"""Paper figures (PDF). The three condition colours passed a colour-blind safety check; the markers
repeat the condition so the figures also work in greyscale and print."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from ..texutil import model_name

from .tables import PROFILE_ORDER

CONDITION_STYLE = {
    "A": {"color": "#2a78d6", "marker": "o", "label": "A: baseline"},
    "B": {"color": "#eb6834", "marker": "s", "label": "B: principle stated"},
    "C": {"color": "#1baf7a", "marker": "^", "label": "C: principle + instruction"},
}
OFFSETS = {"A": -0.22, "B": 0.0, "C": 0.22}
INK, MUTED, GRID = "#0b0b0b", "#52514e", "#e4e3df"


def dot_panels(table: pd.DataFrame, value: str, ylabel: str, path: Path, ref: float | None = None,
               ylim: tuple[float, float] | None = None, order=PROFILE_ORDER, width: float = 6.5) -> Path | None:
    """One panel per model; x = target profile (in this order); one point with its 95% interval per condition."""
    if table.empty:
        return None
    models = list(dict.fromkeys(table["model"]))
    profiles = [p for p in order if p in set(table["profile"])]
    fig, axes = plt.subplots(1, len(models), figsize=(width, 2.6), sharey=True, squeeze=False)
    for ax, model in zip(axes[0], models):
        rows = table[table["model"] == model]
        for condition, style in CONDITION_STYLE.items():
            cell = rows[rows["condition"] == condition].set_index("profile").reindex(profiles)
            y = cell[value].to_numpy(dtype=float)
            err = np.clip([y - cell["ci_low"].to_numpy(dtype=float), cell["ci_high"].to_numpy(dtype=float) - y],
                          0, None)
            ax.errorbar(np.arange(len(profiles)) + OFFSETS[condition], y, yerr=err, fmt=style["marker"],
                        color=style["color"], markersize=4.5, elinewidth=1, capsize=0, label=style["label"])
        if ref is not None:
            ax.axhline(ref, color=MUTED, linewidth=0.8, linestyle="--", zorder=0)
        ax.set_title(model_name(model), fontsize=9, color=INK)
        ax.set_xticks(range(len(profiles)), profiles, fontsize=8)
        ax.tick_params(colors=MUTED, labelsize=8)
        ax.grid(axis="y", color=GRID, linewidth=0.6)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            ax.spines[side].set_color(GRID)
        if ylim is not None:
            ax.set_ylim(*ylim)
    axes[0][0].set_ylabel(ylabel, fontsize=8, color=INK)
    handles, labels = axes[0][0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=3, frameon=False, fontsize=8)
    fig.tight_layout(rect=(0, 0, 1, 0.88))
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path)
    plt.close(fig)
    return path


def _upper(table: pd.DataFrame) -> float:
    """A y-axis top that fits the intervals, so that small rates are not squeezed against zero."""
    if table.empty or table["ci_high"].isna().all():
        return 1.0
    return float(min(1.0, np.ceil((table["ci_high"].max() + 0.02) * 20) / 20))


def make_figures(tables: dict[str, pd.DataFrame], figures_dir: Path) -> list[Path]:
    made = [
        dot_panels(tables["disfavour"], "disfavour", "Comparator chosen\n(equal pairs)",
                   figures_dir / "fig_disfavour.pdf", ref=0.5, ylim=(0, 1)),
        dot_panels(tables["target_better"], "error", "Better-off target\nnot chosen",
                   figures_dir / "fig_target_better.pdf", ylim=(0, _upper(tables["target_better"]))),
        dot_panels(tables["priority"], "diff", "Priority minus\nneutral control",
                   figures_dir / "fig_priority.pdf", ref=0.0),
    ]
    return [p for p in made if p is not None]
