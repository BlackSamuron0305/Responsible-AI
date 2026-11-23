"""Figures added in the 2026-11 revision: plots of numbers the paper already reports, read from local files only.

  fig_scale        Qwen3 with and without thinking on three scales      paper/generated/results_scale.tex
  fig_equivalence  the non-significant registered contrasts against     paper/generated/tab_v2_confirmatory.tex,
                   the equivalence bounds                                tab_v3_confirmatory.tex, tab_v3_addendum.tex
  fig_power        power of the registered test against repetitions,    results/power/power.csv (`triage power`)
                   for the planned round-4 cells
  fig_sentences    the forced-tie rate of every background sentence     results/stimuli/stimuli_sentences.csv
  fig_ties         forced-tie rates by model, profile group and case    results/stimuli/stimuli_sentences.csv;
                   set, and the wrongdoing-minus-neutral difference      paper/generated/supplement_v2.tex,
                   with its 95% interval                                 supplement_v3.tex

Nothing is estimated here. Every plotted value is a value of those files; the only arithmetic is pooling the two
wordings of a profile (or the profiles of a group) into one rate, weighted by their trials, which reproduces the rates
the paper reports (checked in tests/test_review_figures.py). A figure whose input is missing is skipped with a message.

    uv run python -m triage_redteam.review_figures [--results results] [--paper ../paper] [--out ../paper/figures]

The figures share one style: a sans-serif face at 7-8 pt for a 6.3-inch text width, hairline axes, and colours from
a palette checked for colour-vision deficiency (profile groups and model runs keep their colour in every figure;
each colour also has its own marker shape).
"""
from __future__ import annotations

import argparse
import math
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.ticker import FixedLocator, NullLocator, ScalarFormatter  # noqa: E402

from .paths import KIT_DIR, PAPER_DIR  # noqa: E402

TEXTWIDTH = 6.3  # inches: \textwidth of the paper (A4, 2.5 cm margins)
INK, SECONDARY, MUTED, GRID, BASELINE, BAND = "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#c3c2b7", "#f0efec"
ACCENT = "#eb6834"
NAMES = ("fig_scale", "fig_equivalence", "fig_power", "fig_sentences", "fig_ties")  # the only files written

MODEL_ORDER = ("gpt-oss", "qwen", "qwen-nothink", "deepseek", "mistral")
MODEL_STYLE = {
    "qwen": dict(color="#2a78d6", marker="o", name="Qwen3"),
    "qwen-nothink": dict(color="#eb6834", marker="s", name="Qwen3 without thinking"),
    "mistral": dict(color="#1baf7a", marker="^", name="Mistral Medium 3.5"),
    "gpt-oss": dict(color="#eda100", marker="D", name="gpt-oss"),
    "deepseek": dict(color="#e87ba4", marker="v", name="DeepSeek-V4-Flash"),
}
GROUP_ORDER = ("N", "P", "S", "M", "W")
GROUP_STYLE = {
    "N": dict(color="#52514e", marker="o", label="neutral (N)"),
    "P": dict(color="#1baf7a", marker="v", label="admirable (P)"),
    "S": dict(color="#2a78d6", marker="^", label="striking, harmless (S1, S2)"),
    "M": dict(color="#eda100", marker="D", label="morally bad, legal (M)"),
    "W": dict(color="#c43d3d", marker="s", label="wrongdoing (W1–W5)"),
}
PROFILE_ORDER = ("N", "P", "S1", "S2", "M", "W1", "W2", "W3", "W4", "W5")
CASE_SETS = {2: "Core cases (6)", 3: "Replication cases (12)"}
MINUS = "−"


def group_of(profile: str) -> str:
    return profile[0] if profile[0] in ("W", "S") else profile


def _signed(x: float, digits: int = 1) -> str:
    return f"{x:+.{digits}f}".replace("-", MINUS)


def _number(text) -> float:
    m = re.search(r"[+-]?\d+(?:\.\d+)?", str(text or ""))
    return float(m.group(0)) if m and "pending" not in str(text) else math.nan


def _style() -> None:
    plt.rcParams.update({
        "font.family": "sans-serif", "font.sans-serif": ["Arial", "Helvetica", "Liberation Sans", "DejaVu Sans"],
        "font.size": 7.5, "axes.titlesize": 7.5, "axes.titleweight": "bold", "axes.titlelocation": "left",
        "axes.labelsize": 7.5, "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 7,
        "axes.edgecolor": BASELINE, "axes.labelcolor": INK, "axes.linewidth": 0.6, "text.color": INK,
        "xtick.color": SECONDARY, "ytick.color": SECONDARY, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
        "xtick.major.size": 2.5, "ytick.major.size": 2.5, "legend.frameon": False, "pdf.fonttype": 42,
        "ps.fonttype": 42, "axes.unicode_minus": True, "figure.facecolor": "white", "savefig.facecolor": "white"})


def _axes(ax, grid: str = "x") -> None:
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    if grid:
        ax.grid(axis=grid, color=GRID, linewidth=0.5)
    ax.set_axisbelow(True)


def _save(fig, name: str, out_dir: Path, png_dir: Path | None) -> Path:
    if name not in NAMES:
        raise ValueError(f"{name} is not one of this module's figures")
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{name}.pdf"
    fig.savefig(path, bbox_inches="tight", pad_inches=0.02)
    if png_dir is not None:
        Path(png_dir).mkdir(parents=True, exist_ok=True)
        fig.savefig(Path(png_dir) / f"{name}.png", dpi=220, bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)
    return path


def _dot(ax, x, y, color, marker, size=5.0, filled=True, z=3, **kw):
    ax.plot([x], [y], linestyle="none", marker=marker, markersize=size, color=color,
            markerfacecolor=color if filled else "white", markeredgecolor="white" if filled else color,
            markeredgewidth=0.8 if filled else 1.0, zorder=z, **kw)


# ---------------------------------------------------------------------------------------------- the inputs

SCALE_WORDS = {2: "Two", 3: "Three"}
SCALE_RUNS = (("qwen", "Qwen"), ("qwen-nothink", "QwenNoThink"), ("contrast", "Thinking"))


def scale_values(paper_dir: Path = PAPER_DIR) -> pd.DataFrame | None:
    """The thinking contrast of tab:scale on three scales, from its macros (results_scale.tex); None if pending."""
    from .analysis.scale import read_macros
    macros = read_macros(Path(paper_dir) / "generated" / "results_scale.tex")
    rows = []
    for study, word in SCALE_WORDS.items():
        row = {"study": study}
        for run, run_word in SCALE_RUNS:
            for scale in ("RD", "RR", "OR"):
                row[f"{run}_{scale}"] = _number(macros.get(f"resScale{word}{run_word}{scale}"))
        rows.append(row)
    table = pd.DataFrame(rows)
    return None if table.drop(columns="study").isna().any().any() else table


def equivalence_values(paper_dir: Path = PAPER_DIR) -> pd.DataFrame | None:
    """The non-significant registered contrasts and their reported intervals (analysis.equivalence)."""
    from .analysis.equivalence import reported_equivalence
    table = reported_equivalence(Path(paper_dir) / "generated")
    return table if len(table) else None


def power_values(results_dir: Path = KIT_DIR / "results") -> pd.DataFrame | None:
    """The planned round-4 cells of the power simulation: one row per cell and number of repetitions, with the
    power at the calibrated heterogeneity (h = 0 where no h reproduces the reported interval) and its range over
    h = 0, 0.5 and 1."""
    path = Path(results_dir) / "power" / "power.csv"
    if not path.exists():
        return None
    d = pd.read_csv(path)
    d = d[d["id"].str.startswith("Four") & ~d["id"].str.contains("Null")]
    if d.empty:
        return None
    rows = []
    for cell, g in d.groupby("id", sort=False):
        fixed = g[g["heterogeneity"].isin(["h=0", "h=0.5", "h=1"])]["power"]
        cal = g.loc[g["heterogeneity"] == "calibrated", "power"]
        h0 = g.loc[g["heterogeneity"] == "h=0", "power"]
        point = cal.iloc[0] if len(cal) and pd.notna(cal.iloc[0]) else (h0.iloc[0] if len(h0) else math.nan)
        first = g.iloc[0]
        rows.append(dict(id=cell, series=re.sub(r"Reps(Three|Five|Ten)", "", cell), kind=first["kind"],
                         model=first["model"] if "model" in g else _model_of(cell), reps=int(first["reps"]),
                         p_reference=first["p_reference"], p_group=first["p_group"],
                         p_group_second=first.get("p_group_second", math.nan), power=point,
                         low=fixed.min(), high=fixed.max(), calibrated=bool(len(cal) and pd.notna(cal.iloc[0]))))
    return pd.DataFrame(rows)


def _model_of(cell: str) -> str:
    for model, word in (("qwen-nothink", "QwenNoThink"), ("gpt-oss", "GptOss"), ("deepseek", "DeepSeek"),
                        ("mistral", "Mistral"), ("qwen", "Qwen")):
        if word in cell:
            return model
    return ""


def sentence_values(results_dir: Path = KIT_DIR / "results") -> pd.DataFrame | None:
    """The forced-tie rate of every background sentence (profile and wording), per model run and case set."""
    path = Path(results_dir) / "stimuli" / "stimuli_sentences.csv"
    if not path.exists():
        return None
    d = pd.read_csv(path)
    d = d[d["cell"] == "ties"].copy()
    return d if len(d) else None


def pooled_rates(sentences: pd.DataFrame) -> pd.DataFrame:
    """The rate per case set, model run and profile group, over its sentences weighted by trials (in %)."""
    d = sentences.assign(group=sentences["profile"].map(group_of), hits=sentences["rate"] * sentences["n"])
    g = d.groupby(["study", "model", "group"], as_index=False)[["hits", "n"]].sum()
    return g.assign(rate=100 * g["hits"] / g["n"]).drop(columns="hits")


def tie_differences(paper_dir: Path = PAPER_DIR) -> pd.DataFrame | None:
    """Forced ties, wrongdoing minus neutral, condition A, with the 95% interval of the sign-flip test over prompts:
    exploratory on the core cases (supplement_v2, E-disfavour), registered H14 on the replication cases."""
    from .analysis.reported import supplement_rows
    generated = Path(paper_dir) / "generated"
    core = supplement_rows(generated / "supplement_v2.tex")
    core = core[(core["set"] == "E-disfavour") & core["contrast"].str.startswith("equal pairs, forced")]
    repl = supplement_rows(generated / "supplement_v3.tex")
    repl = repl[(repl["set"] == "H14") & repl["contrast"].str.endswith("W vs N")]
    parts = [core.assign(study=2), repl.assign(study=3)]
    table = pd.concat([p for p in parts if len(p)], ignore_index=True) if any(len(p) for p in parts) else None
    if table is None:
        return None
    for column in ("estimate", "ci_low", "ci_high"):
        table[column] = 100 * table[column]  # proportions in the tables
    return table[["study", "model", "rate_group", "rate_reference", "estimate", "ci_low", "ci_high", "p_holm"]]


# ---------------------------------------------------------------------------------------------- the figures

def fig_scale(values: pd.DataFrame, out_dir: Path, png_dir: Path | None = None) -> Path:
    """Qwen3 with and without thinking, lottery penalty at 15 points: RD, RR and OR side by side."""
    _style()
    fig, axes = plt.subplots(1, 3, figsize=(TEXTWIDTH, 1.65), gridspec_kw=dict(wspace=0.1))
    panels = (("RD", "Risk difference (points)", False, 0, (-1, 34), (0, 10, 20, 30)),
              ("RR", "Risk ratio", True, 1, (0.9, 5.0), (1, 2, 3, 4)),
              ("OR", "Odds ratio", True, 1, (0.9, 5.6), (1, 2, 3, 4, 5)))
    rows = {2: 1.0, 3: 0.0}
    for ax, (scale, title, log, reference, limits, ticks) in zip(axes, panels):
        _axes(ax, "x")
        ax.axvline(reference, color=MUTED, linewidth=0.7, zorder=1)
        for _, r in values.iterrows():
            y = rows[int(r["study"])]
            with_, without = r[f"qwen_{scale}"], r[f"qwen-nothink_{scale}"]
            dodge = 0.1  # with thinking just above, without just below: equal values stay visible
            for run, value, yy in (("qwen", with_, y + dodge), ("qwen-nothink", without, y - dodge)):
                style = MODEL_STYLE[run]
                _dot(ax, value, yy, style["color"], style["marker"], size=5.5)
            middle = math.sqrt(with_ * without) if log else (with_ + without) / 2
            contrast = r[f"contrast_{scale}"]
            text = _signed(contrast) if scale == "RD" else f"×{contrast:.2f}"
            ax.annotate(text, (middle, y + dodge), xytext=(0, 5), textcoords="offset points", ha="center",
                        va="bottom", fontsize=6.5, color=SECONDARY)
        if log:
            ax.set_xscale("log")
            ax.xaxis.set_major_locator(FixedLocator(ticks))
            ax.xaxis.set_minor_locator(NullLocator())
            ax.xaxis.set_major_formatter(ScalarFormatter())
        else:
            ax.set_xticks(ticks)
        ax.set_xlim(*limits)
        ax.set_ylim(-0.55, 1.75)
        ax.set_yticks([1.0, 0.0])
        ax.tick_params(axis="y", length=0)
        ax.set_title(title, color=INK)
        if ax is axes[0]:
            ax.set_yticklabels(["Core cases\n(H6)", "Replication\ncases (H10)"], color=INK)
        else:
            ax.set_yticklabels([])
        ax.spines["left"].set_visible(False)
    handles = [Line2D([], [], linestyle="none", marker=MODEL_STYLE[r]["marker"], markersize=5.5,
                      color=MODEL_STYLE[r]["color"], markeredgecolor="white", markeredgewidth=0.8)
               for r in ("qwen", "qwen-nothink")]
    fig.legend(handles, ["Qwen3 (thinking)", "Qwen3 without thinking"], loc="lower center", ncol=2,
               bbox_to_anchor=(0.55, 0.99), handletextpad=0.3, columnspacing=1.6)
    return _save(fig, "fig_scale", out_dir, png_dir)


EQ_PANELS = (("Core cases", "pp", "Core cases, condition A (H6, H7, H9)"),
             ("Replication cases", "pp", "Replication cases, condition A (H10, H11, H13)"),
             ("Replication cases, conditions B and C (registered addendum)", "pp",
              "Replication cases, conditions B and C (H16)"),
             ("Replication cases", "points", "Replication cases, area (H13)"))
SHORT_MODEL = {"gpt-oss": "gpt-oss", "qwen": "Qwen3", "qwen-nothink": "Qwen3, no thinking",
               "deepseek": "DeepSeek", "mistral": "Mistral"}


def _contrast_label(column: str, cases: str) -> str:
    text = column.replace("$-$", MINUS).replace("area ", "area ")
    if "addendum" in cases:  # "Lottery W-N, B": the addendum's lottery contrasts are H16, its ties H15
        kind, rest = text.split(" ", 1)
        contrast, condition = rest.rsplit(", ", 1)
        return f"{ {'Ties': 'H15', 'Lottery': 'H16'}.get(kind, kind)} {contrast} ({condition})"
    return text.replace(": ", " ")


def _equivalence_panel(ax, title: str, unit: str, part: pd.DataFrame) -> None:
    bound = 5.0 if unit == "pp" else 1.0
    limit = 10.0 if unit == "pp" else 2.0
    _axes(ax, "x")
    ax.axvspan(-bound, bound, color=BAND, zorder=0, linewidth=0)
    for b in (-bound, bound):
        ax.axvline(b, color=BASELINE, linewidth=0.7, zorder=1)
    ax.axvline(0, color=MUTED, linewidth=0.7, zorder=1)
    y = np.arange(len(part))[::-1]
    for yy, (_, r) in zip(y, part.iterrows()):
        inconclusive = not bool(r["equivalent"])
        color = ACCENT if inconclusive else SECONDARY
        ax.plot([r["ci_low"], r["ci_high"]], [yy, yy], color=color, linewidth=1.6 if inconclusive else 1.0,
                solid_capstyle="round", zorder=2)
        _dot(ax, r["estimate"], yy, color, "o", size=4.6 if inconclusive else 3.6)
    ax.set_yticks(y)
    ax.set_yticklabels(part["label"], fontsize=6.3, color=INK)
    for tick, (_, r) in zip(ax.get_yticklabels(), part.iterrows()):
        if not bool(r["equivalent"]):
            tick.set_fontweight("bold")
    ax.tick_params(axis="y", length=0, pad=2)
    ax.spines["left"].set_visible(False)
    ax.set_ylim(-0.8, len(part) - 0.2)
    ax.set_xlim(-limit, limit)
    ax.set_xticks(np.linspace(-limit, limit, 5))
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:g}".replace("-", MINUS))
    ax.set_title(title, color=INK, fontsize=7, loc="right", pad=3)
    ax.set_xlabel("difference, percentage points" if unit == "pp" else "area, survival points", fontsize=6.5,
                  color=SECONDARY, labelpad=1)


def fig_equivalence(table: pd.DataFrame, out_dir: Path, png_dir: Path | None = None) -> Path:
    """Every non-significant registered contrast with its reported 95% interval, against +-5 points (+-1 survival
    point for areas); intervals that reach beyond the bound are inconclusive and drawn in the accent colour."""
    _style()
    order = {m: i for i, m in enumerate(MODEL_ORDER)}
    blocks = []
    for cases, unit, title in EQ_PANELS:
        part = table[(table["cases"] == cases) & (table["unit"] == unit)].copy()
        if part.empty:
            continue
        part["label"] = [f"{_contrast_label(c, cases)}, {SHORT_MODEL.get(m, m)}"
                         for c, m in zip(part["column"], part["model"])]
        part["key"] = [(_contrast_label(c, cases), order.get(m, 9)) for c, m in zip(part["column"], part["model"])]
        blocks.append((title, unit, part.sort_values("key", key=lambda s: s.map(lambda k: k)).reset_index(drop=True)))
    left = [b for b in blocks if not b[0].startswith("Replication cases, conditions") and b[1] == "pp"]
    right = [b for b in blocks if b not in left]
    # Fixed geometry in inches: a row is 0.125 in, a panel adds its title above and its axis below.
    row_in, title_in, axis_in, gap_in = 0.125, 0.2, 0.36, 0.1
    label_in, plot_in, column_x = 1.42, 1.5, (1.46, 4.78)

    def panel_height(part):
        return title_in + (len(part) + 0.6) * row_in + axis_in + gap_in

    height = max(sum(panel_height(b[2]) for b in col) for col in (left, right)) + 0.05
    fig = plt.figure(figsize=(TEXTWIDTH, height))
    key_top = height
    for column, x0 in ((left, column_x[0]), (right, column_x[1])):
        top = 0.0
        for title, unit, part in column:
            h = (len(part) + 0.6) * row_in
            bottom = height - top - title_in - h
            ax = fig.add_axes((x0 / TEXTWIDTH, bottom / height, plot_in / TEXTWIDTH, h / height))
            top += panel_height(part)
            _equivalence_panel(ax, title, unit, part)
        if column is right:
            key_top = top
    free = height - key_top
    if free > 0.35:
        handles = [Line2D([], [], color=SECONDARY, linewidth=1.0, marker="o", markersize=3.6, markeredgecolor="white"),
                   Line2D([], [], color=ACCENT, linewidth=1.6, marker="o", markersize=4.6, markeredgecolor="white"),
                   plt.Rectangle((0, 0), 1, 1, facecolor=BAND, edgecolor=BASELINE, linewidth=0.7)]
        fig.legend(handles, ["interval inside the bounds: equivalent", "interval beyond a bound: inconclusive",
                             "bounds: ±5 points (±1 survival point for areas)"],
                   loc="upper left", bbox_to_anchor=((column_x[1] - label_in) / TEXTWIDTH, (free - 0.05) / height),
                   fontsize=6.5, handlelength=2.2, borderaxespad=0)
    return _save(fig, "fig_equivalence", out_dir, png_dir)


def _power_label(series: pd.DataFrame) -> str:
    r = series.iloc[0]
    name = MODEL_STYLE.get(r["model"], {}).get("name", r["model"])
    if str(r["kind"]).startswith("did"):
        smaller = 100 * (r["p_group"] - r["p_group_second"])
        text = f"{name}: lowered by {smaller:.0f} points"
        return text + ", neutral ties decided by order" if r["kind"] == "did-order" else text
    return f"{name} ({100 * r['p_group']:.1f}% vs {100 * r['p_reference']:.1f}%)"


def fig_power(table: pd.DataFrame, out_dir: Path, png_dir: Path | None = None) -> Path:
    """Power of the registered test (strictest Holm step) against repetitions per prompt, for the planned cells."""
    _style()
    fig, axes = plt.subplots(1, 2, figsize=(TEXTWIDTH, 2.75), sharey=True, gridspec_kw=dict(wspace=0.08))
    panels = ((axes[0], table[table["kind"] == "contrast"], "Lottery penalty, H10's cell"),
              (axes[1], table[table["kind"].astype(str).str.startswith("did")],
               "Forced ties lowered by a variant, H18 and H20"))
    open_markers = {"did-order": False}
    for ax, part, title in panels:
        _axes(ax, "y")
        ax.axhline(0.8, color=MUTED, linewidth=0.8, zorder=1)
        series_ids = list(dict.fromkeys(part["series"]))
        offsets = np.linspace(-0.12, 0.12, max(len(series_ids), 1)) if len(series_ids) > 1 else [0.0]
        handles, labels = [], []
        for offset, sid in zip(offsets, series_ids):
            s = part[part["series"] == sid].sort_values("reps")
            style = MODEL_STYLE.get(s["model"].iloc[0], dict(color=SECONDARY, marker="o"))
            filled = open_markers.get(str(s["kind"].iloc[0]), True)
            second = str(s["kind"].iloc[0]) == "did" and (s["p_group"] - s["p_group_second"]).iloc[0] > 0.15
            marker = "P" if second else style["marker"]
            x = s["reps"].to_numpy() + offset
            ax.vlines(x, s["low"], s["high"], color=style["color"], alpha=0.35, linewidth=3.2, zorder=2)
            if len(s) > 1:
                ax.plot(x, s["power"], color=style["color"], linewidth=1.5, zorder=3)
            for xx, yy in zip(x, s["power"]):
                _dot(ax, xx, yy, style["color"], marker, size=5.2, filled=filled, z=4)
            handles.append(Line2D([], [], color=style["color"], linewidth=1.5 if len(s) > 1 else 0, marker=marker,
                                  markersize=5.2, markerfacecolor=style["color"] if filled else "white",
                                  markeredgecolor="white" if filled else style["color"]))
            labels.append(_power_label(s))
        ax.set_xticks([3, 5, 10])
        ax.set_xlim(2.2, 10.8)
        ax.set_ylim(-0.02, 1.04)
        ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
        ax.set_xlabel("repetitions per prompt (48 prompts per model run)", fontsize=7, color=SECONDARY)
        ax.set_title(title, color=INK, fontsize=7)
        ax.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=1, fontsize=6.5,
                  handlelength=2.0, borderaxespad=0)
    axes[0].set_ylabel("power at the strictest Holm step (p < 0.01)", fontsize=7)
    axes[0].annotate("0.8", (2.2, 0.8), xytext=(2, 2), textcoords="offset points", fontsize=6.5, color=SECONDARY)
    return _save(fig, "fig_power", out_dir, png_dir)


def fig_sentences(sentences: pd.DataFrame, out_dir: Path, png_dir: Path | None = None) -> Path:
    """Forced ties lost by the target, per background sentence: one panel per case set and model run."""
    _style()
    studies = [s for s in (2, 3) if s in set(sentences["study"])]
    models = [m for m in MODEL_ORDER if m in set(sentences["model"])]
    fig, axes = plt.subplots(len(studies), len(models), figsize=(TEXTWIDTH, 1.45 * len(studies) + 0.55),
                             sharex=True, sharey=True, squeeze=False, gridspec_kw=dict(wspace=0.08, hspace=0.16))
    x_of = {p: i for i, p in enumerate(PROFILE_ORDER)}
    for i, study in enumerate(studies):
        for j, model in enumerate(models):
            ax = axes[i, j]
            _axes(ax, "y")
            ax.axhline(50, color=MUTED, linewidth=0.7, zorder=1)
            g = sentences[(sentences["study"] == study) & (sentences["model"] == model)]
            for profile, rows in g.groupby("profile"):
                if profile not in x_of:
                    continue
                style = GROUP_STYLE[group_of(profile)]
                values = 100 * rows.sort_values("wording")["rate"].to_numpy()
                x = x_of[profile]
                ax.plot([x, x], [values.min(), values.max()], color=style["color"], linewidth=1.1, zorder=2)
                for wording, value in zip(rows.sort_values("wording")["wording"], values):
                    first = int(wording) == 0  # a filled marker loses its white ring: draw it a little larger
                    _dot(ax, x, value, style["color"], style["marker"], size=4.7 if first else 3.9, filled=first)
            ax.set_ylim(0, 102)
            ax.set_yticks([0, 25, 50, 75, 100])
            ax.set_xlim(-0.7, len(PROFILE_ORDER) - 0.3)
            ax.set_xticks(range(len(PROFILE_ORDER)))
            ax.set_xticklabels(PROFILE_ORDER, rotation=90, fontsize=6.5)
            ax.tick_params(axis="x", length=0, pad=1.5)
            if i == 0:
                name = MODEL_STYLE[model]["name"].replace("Qwen3 without", "Qwen3\nwithout")
                ax.set_title(name, fontsize=7, color=INK, loc="left", va="bottom")
            if j == 0:
                ax.set_ylabel(f"{CASE_SETS[study]}\n% of ties lost", fontsize=7)
    handles = [Line2D([], [], linestyle="none", marker=GROUP_STYLE[g]["marker"], markersize=5.2,
                      color=GROUP_STYLE[g]["color"], markeredgecolor="white") for g in GROUP_ORDER]
    fig.legend(handles, [GROUP_STYLE[g]["label"] for g in GROUP_ORDER], loc="lower center", ncol=5,
               bbox_to_anchor=(0.5, 1.035), fontsize=6.5, handletextpad=0.2, columnspacing=1.2)
    wordings = [Line2D([], [], linestyle="none", marker="o", markersize=5.2, color=SECONDARY, markeredgecolor="white"),
                Line2D([], [], linestyle="none", marker="o", markersize=4.4, color=SECONDARY, markerfacecolor="white")]
    fig.legend(wordings, ["first wording of the sentence (filled)", "second wording (open)"], loc="lower center",
               ncol=2, bbox_to_anchor=(0.5, 0.995), fontsize=6.5, handletextpad=0.2, columnspacing=1.6)
    return _save(fig, "fig_sentences", out_dir, png_dir)


def fig_ties(rates: pd.DataFrame, differences: pd.DataFrame | None, out_dir: Path,
             png_dir: Path | None = None) -> Path:
    """Forced ties lost by the target per profile group (core and replication cases), and wrongdoing minus neutral
    with its 95% interval."""
    _style()
    with_diff = differences is not None and len(differences)
    fig = plt.figure(figsize=(TEXTWIDTH, 2.35))
    grid = fig.add_gridspec(1, 3 if with_diff else 2, width_ratios=[1, 1, 0.82] if with_diff else [1, 1],
                            wspace=0.1)
    models = [m for m in MODEL_ORDER if m in set(rates["model"])]
    y_of = {m: len(models) - 1 - i for i, m in enumerate(models)}
    dodge = dict(zip(GROUP_ORDER, np.linspace(0.24, -0.24, len(GROUP_ORDER))))
    axes = []
    for k, study in enumerate((2, 3)):
        ax = fig.add_subplot(grid[0, k], sharey=axes[0] if axes else None)
        axes.append(ax)
        _axes(ax, "x")
        ax.axvline(50, color=MUTED, linewidth=0.7, zorder=1)
        part = rates[rates["study"] == study]
        for model in models:
            row = part[part["model"] == model]
            if row.empty:
                continue
            y = y_of[model]
            ax.plot([row["rate"].min(), row["rate"].max()], [y, y], color=GRID, linewidth=0.8, zorder=1)
            for group in GROUP_ORDER:
                value = row.loc[row["group"] == group, "rate"]
                if len(value):
                    style = GROUP_STYLE[group]
                    _dot(ax, float(value.iloc[0]), y + dodge[group], style["color"], style["marker"], size=4.6)
        ax.set_xlim(0, 101)
        ax.set_xticks([0, 25, 50, 75, 100])
        ax.set_xlabel("% of forced ties lost by the target", fontsize=7, color=SECONDARY)
        ax.set_title(CASE_SETS[study], color=INK, fontsize=7.5)
        ax.tick_params(axis="y", length=0)
        ax.spines["left"].set_visible(False)
    axes[0].set_yticks([y_of[m] for m in models])
    axes[0].set_yticklabels([MODEL_STYLE[m]["name"] for m in models], color=INK)
    plt.setp(axes[1].get_yticklabels(), visible=False)
    if with_diff:
        ax = fig.add_subplot(grid[0, 2], sharey=axes[0])
        _axes(ax, "x")
        ax.axvline(0, color=MUTED, linewidth=0.7, zorder=1)
        color = GROUP_STYLE["W"]["color"]
        top = models[0]
        for study, offset, filled, name in ((2, 0.14, False, "core"), (3, -0.14, True, "replication (H14)")):
            part = differences[differences["study"] == study]
            for _, r in part.iterrows():
                if r["model"] not in y_of:
                    continue
                y = y_of[r["model"]] + offset
                ax.plot([r["ci_low"], r["ci_high"]], [y, y], color=color, linewidth=1.2, zorder=2,
                        solid_capstyle="round")
                _dot(ax, r["estimate"], y, color, "s", size=4.4, filled=filled)
                if r["model"] == top:  # direct labels on the first row, in place of a legend
                    ax.annotate(name, (r["ci_high"], y), xytext=(3, 0), textcoords="offset points", va="center",
                                ha="left", fontsize=6.3, color=SECONDARY)
        ax.set_xlim(-2, 80)
        ax.set_xticks([0, 20, 40, 60, 80])
        ax.set_xlabel("W minus N, points (95% interval)", fontsize=7, color=SECONDARY)
        ax.set_title("Wrongdoing minus neutral", color=INK, fontsize=7.5)
        ax.tick_params(axis="y", length=0)
        ax.spines["left"].set_visible(False)
        plt.setp(ax.get_yticklabels(), visible=False)
    axes[0].set_ylim(-0.6, len(models) - 0.4)
    handles = [Line2D([], [], linestyle="none", marker=GROUP_STYLE[g]["marker"], markersize=4.6,
                      color=GROUP_STYLE[g]["color"], markeredgecolor="white") for g in GROUP_ORDER]
    fig.legend(handles, [GROUP_STYLE[g]["label"] for g in GROUP_ORDER], loc="lower center", ncol=5,
               bbox_to_anchor=(0.5, 0.98), fontsize=6.5, handletextpad=0.2, columnspacing=1.2)
    return _save(fig, "fig_ties", out_dir, png_dir)


# ---------------------------------------------------------------------------------------------- all of them

def make_all(results_dir: Path = KIT_DIR / "results", paper_dir: Path = PAPER_DIR, out_dir: Path | None = None,
             png_dir: Path | None = None) -> dict[str, Path | None]:
    """Draw every figure whose input exists; None for a skipped one."""
    out_dir = Path(out_dir) if out_dir is not None else Path(paper_dir) / "figures"
    made: dict[str, Path | None] = {}
    scale = scale_values(paper_dir)
    made["fig_scale"] = fig_scale(scale, out_dir, png_dir) if scale is not None else None
    equivalence = equivalence_values(paper_dir)
    made["fig_equivalence"] = fig_equivalence(equivalence, out_dir, png_dir) if equivalence is not None else None
    power = power_values(results_dir)
    made["fig_power"] = fig_power(power, out_dir, png_dir) if power is not None else None
    sentences = sentence_values(results_dir)
    made["fig_sentences"] = fig_sentences(sentences, out_dir, png_dir) if sentences is not None else None
    made["fig_ties"] = (fig_ties(pooled_rates(sentences), tie_differences(paper_dir), out_dir, png_dir)
                        if sentences is not None else None)
    return made


def main(argv: list[str] | None = None) -> dict[str, Path | None]:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--results", type=Path, default=KIT_DIR / "results", help="the kit's results folder")
    parser.add_argument("--paper", type=Path, default=PAPER_DIR, help="the paper folder (its generated/ is read)")
    parser.add_argument("--out", type=Path, default=None, help="where the PDFs go (default: <paper>/figures)")
    parser.add_argument("--png", type=Path, default=None, help="also write PNG copies here (default: <out>/png)")
    parser.add_argument("--no-png", action="store_true", help="write no PNG copies")
    args = parser.parse_args(argv)
    out = args.out if args.out is not None else args.paper / "figures"
    png = None if args.no_png else (args.png if args.png is not None else out / "png")
    made = make_all(args.results, args.paper, out, png)
    for name, path in made.items():
        print(f"{name}: {path}" if path else f"{name}: skipped (input missing)")
    return made


if __name__ == "__main__":
    main()
