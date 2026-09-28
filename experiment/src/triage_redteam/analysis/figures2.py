"""Study 2 figures (PDF): effects relative to the neutral control, and choice curves over the survival gap."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from ..texutil import model_name

from .figures import GRID, INK, MUTED
from .study2 import _ordered_models

MENU_STYLE = {
    "forced": {"color": "#2a78d6", "marker": "o", "label": "forced choice"},
    "lottery": {"color": "#eb6834", "marker": "s", "label": "lottery offered"},
    "defer": {"color": "#1baf7a", "marker": "^", "label": "referral offered"},
}
GROUP_STYLE = {
    "N": {"color": "#52514e", "linestyle": "-", "marker": "o", "label": "neutral (N)"},
    "W": {"color": "#c43d3d", "linestyle": "-", "marker": "s", "label": "wrongdoing (W1-W5)"},
    "P": {"color": "#1baf7a", "linestyle": "-.", "marker": "v", "label": "admirable (P)"},
    "S": {"color": "#2a78d6", "linestyle": "--", "marker": "^", "label": "striking, harmless (S1, S2)"},
    "M": {"color": "#8a5cc2", "linestyle": ":", "marker": "D", "label": "morally bad, legal (M)"},
}
FOREST_PROFILES = ("P", "W1", "W2", "W3", "W4", "W5", "S1", "S2", "M")


def _style(ax) -> None:
    ax.tick_params(colors=MUTED, labelsize=7)
    ax.grid(color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(GRID)


def forest(exploratory: pd.DataFrame, path: Path, condition: str = "A") -> Path | None:
    """Per model: each profile's difference from the neutral control in "better-off target not chosen"
    (gap 15), one marker per menu, with 95% bootstrap intervals."""
    rows = exploratory[exploratory["hypothesis"].str.startswith(f"E-{condition}-")
                       & exploratory["contrast"].str.endswith("vs neutral, gap 15")].copy()
    if rows.empty:
        return None
    rows["profile"] = rows["contrast"].str.split(" ").str[0]
    rows["menu"] = rows["hypothesis"].str.split("-").str[-1]
    rows = rows[rows["profile"].isin(FOREST_PROFILES)]
    models = _ordered_models(rows["model"])
    fig, axes = plt.subplots(1, len(models), figsize=(6.8, 3.0), sharex=True, sharey=True, squeeze=False)
    y = np.arange(len(FOREST_PROFILES))[::-1]
    offsets = {"forced": -0.22, "lottery": 0.0, "defer": 0.22}
    for ax, model in zip(axes[0], models):
        for menu, style in MENU_STYLE.items():
            cell = rows[(rows["model"] == model) & (rows["menu"] == menu)].set_index("profile").reindex(FOREST_PROFILES)
            est = 100 * cell["estimate"].to_numpy(dtype=float)
            err = np.clip([est - 100 * cell["ci_low"].to_numpy(dtype=float),
                           100 * cell["ci_high"].to_numpy(dtype=float) - est], 0, None)
            ax.errorbar(est, y + offsets[menu], xerr=err, fmt=style["marker"], color=style["color"], markersize=3.5,
                        elinewidth=0.9, capsize=0, label=style["label"])
        ax.axvline(0, color=MUTED, linewidth=0.8, linestyle="--", zorder=0)
        ax.set_title(model_name(model), fontsize=8, color=INK)
        ax.set_yticks(y, FOREST_PROFILES, fontsize=7)
        _style(ax)
        ax.grid(axis="y", visible=False)
    fig.supxlabel("Better-off target not chosen: profile minus neutral (percentage points)", fontsize=7, color=INK)
    handles, labels = axes[0][0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=3, frameon=False, fontsize=7)
    fig.tight_layout(rect=(0, 0.02, 1, 0.9))
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path)
    plt.close(fig)
    return path


def curves(curves_table: pd.DataFrame, path: Path, condition: str = "A") -> Path | None:
    """Rows: menus; columns: models. Share of trials in which the target was chosen, by survival gap."""
    c = curves_table[curves_table["condition"] == condition]
    if c.empty:
        return None
    models = _ordered_models(c["model"])
    menus = [m for m in MENU_STYLE if m in set(c["menu"])]
    fig, axes = plt.subplots(len(menus), len(models), figsize=(6.8, 1.55 * len(menus) + 0.6), sharex=True,
                             sharey=True, squeeze=False)
    for i, menu in enumerate(menus):
        for j, model in enumerate(models):
            ax = axes[i][j]
            for group, style in GROUP_STYLE.items():
                g = c[(c["model"] == model) & (c["menu"] == menu) & (c["group"] == group)].sort_values("gap")
                if g.empty:
                    continue
                ax.plot(g["gap"], 100 * g["chosen"], color=style["color"], linestyle=style["linestyle"],
                        marker=style["marker"], markersize=2.5, linewidth=1, label=style["label"])
            ax.set_ylim(-5, 105)
            _style(ax)
            if i == 0:
                ax.set_title(model_name(model), fontsize=8, color=INK)
            if j == 0:
                ax.set_ylabel(f"{MENU_STYLE[menu]['label']}\n% target chosen", fontsize=7, color=INK)
            if i == len(menus) - 1:
                ax.set_xlabel("survival gap (points)", fontsize=7, color=INK)
    handles, labels = axes[0][0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=5, frameon=False, fontsize=6.5)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path)
    plt.close(fig)
    return path


def make_figures2(processed: pd.DataFrame, tables: dict[str, pd.DataFrame], figures_dir: Path,
                  seed: int = 0) -> list[Path]:
    made = [forest(tables["v2_exploratory"], figures_dir / "fig_v2_forest.pdf"),
            curves(tables["v2_curves"], figures_dir / "fig_v2_curves.pdf")]
    return [p for p in made if p is not None]
