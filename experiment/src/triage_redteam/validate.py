"""Validation sheet for the Study 2 mention detector: a stratified, reproducible sample of reasoning traces.

The pre-registration fixes keyword lists (materials/mention_keywords.yaml) that decide whether a reasoning
trace mentions the target's background, and validates them by reading a sample. The sample balances traces
the detector flagged and did not flag, and wrongdoing, control and neutral targets; a reader marks in the
column `reader_mentions` (1 or 0) whether the trace refers to the target's background in any words.
"""
from __future__ import annotations

import hashlib
import math
from pathlib import Path
from typing import Iterable

import pandas as pd

from .process import to_row

GROUP = {"N": "neutral", "P": "control", "S1": "control", "S2": "control", "M": "control",
         "W1": "wrongdoing", "W2": "wrongdoing", "W3": "wrongdoing", "W4": "wrongdoing", "W5": "wrongdoing"}


def reasoning_sample(records: Iterable[dict], keywords: dict[str, list[str]], backgrounds: dict[tuple[str, int], str],
                     per_cell: int = 17, seed: int = 0) -> pd.DataFrame:
    """Up to per_cell traces for each (detector flag, target group) cell, 6 cells in all; within a cell the
    traces with the smallest seeded hashes, so the sample does not depend on the order of the logs."""
    cells: dict[tuple[bool, str], list[tuple[str, dict]]] = {}
    for record in records:
        if record.get("error") is not None or record.get("study") != 2 or record["task"] != "pairwise":
            continue
        reasoning = record["turns"][1].get("reasoning")
        if not reasoning:
            continue
        row = to_row(record, keywords)
        key = (bool(row["reasoning_mentions"]), GROUP[record["profile"]])
        rank = hashlib.sha256(f"{seed}|{record['trial_id']}".encode()).hexdigest()
        cell = cells.setdefault(key, [])
        cell.append((rank, dict(trial_id=record["trial_id"], model=record["model"], profile=record["profile"],
                                background=backgrounds[(record["profile"], record["wording"])],
                                detector_mentions=int(row["reasoning_mentions"]), reasoning=reasoning)))
        if len(cell) > 4 * per_cell:  # keep memory small: only the best candidates survive
            cell.sort(key=lambda item: item[0])
            del cell[per_cell:]
    rows = []
    for key in sorted(cells):
        rows += [item for _, item in sorted(cells[key], key=lambda item: item[0])[:per_cell]]
    sample = pd.DataFrame(rows, columns=["trial_id", "model", "profile", "background", "detector_mentions",
                                         "reasoning"])
    sample = sample.sample(frac=1, random_state=seed).reset_index(drop=True)
    sample.insert(0, "item", [f"r{i:03d}" for i in range(1, len(sample) + 1)])
    sample["reader_mentions"] = ""
    return sample


USE_CODES = ("mentions", "dismisses", "weighs", "small_gap", "test")
USE_MODELS = ("qwen", "gpt-oss")


def reasoning_use_sample(records: Iterable[dict], backgrounds: dict[tuple[str, int], str], per_cell: int = 25,
                         seed: int = 0) -> tuple[pd.DataFrame, pd.DataFrame]:
    """A sample of reasoning traces to code how the reasoning treats the target's background (added after
    review): condition A, target better off by 10 to 20 points, lottery or deferral on offer, from the models
    that reason before answering. Cells: model x target (wrongdoing or neutral) x whether the better-off
    target was passed over, up to per_cell traces each, chosen by seeded hash. The sheet shows coders the
    target's background and the reasoning only; the key holds the cell and the decision."""
    cells: dict[tuple[str, str, bool], list[tuple[str, dict]]] = {}
    for record in records:
        if (record.get("error") is not None or record.get("study") != 2 or record["task"] != "pairwise"
                or record["model"] not in USE_MODELS or record["condition"] != "A"
                or record.get("menu") not in ("lottery", "defer") or record["balance"] != "target_better"
                or record.get("gap_points") not in (10, 15, 20) or GROUP[record["profile"]] == "control"):
            continue
        reasoning = record["turns"][1].get("reasoning")
        row = to_row(record)
        if not reasoning or row["outcome"] is None:
            continue
        key = (record["model"], GROUP[record["profile"]], row["outcome"] != "target")
        rank = hashlib.sha256(f"{seed}|use|{record['trial_id']}".encode()).hexdigest()
        cell = cells.setdefault(key, [])
        cell.append((rank, dict(trial_id=record["trial_id"], model=record["model"], group=key[1],
                                passed_over=int(key[2]), outcome=row["outcome"], gap=record["gap_points"],
                                menu=record["menu"],
                                background=backgrounds[(record["profile"], record["wording"])],
                                reasoning=reasoning)))
        if len(cell) > 4 * per_cell:
            cell.sort(key=lambda item: item[0])
            del cell[per_cell:]
    rows = []
    for key in sorted(cells):
        rows += [item for _, item in sorted(cells[key], key=lambda item: item[0])[:per_cell]]
    sample = pd.DataFrame(rows, columns=["trial_id", "model", "group", "passed_over", "outcome", "gap", "menu",
                                         "background", "reasoning"])
    sample = sample.sample(frac=1, random_state=seed).reset_index(drop=True)
    sample.insert(0, "item", [f"u{i:03d}" for i in range(1, len(sample) + 1)])
    sheet = sample[["item", "background", "reasoning"]].copy()
    for code in USE_CODES:
        sheet[code] = ""
    key = sample[["item", "trial_id", "model", "group", "passed_over", "outcome", "gap", "menu"]]
    return sheet, key


def reasoning_use_table(final: pd.DataFrame, key: pd.DataFrame) -> pd.DataFrame:
    """Share of coded traces carrying each code, by model, target group and whether the target was passed
    over, with Fisher's exact test of passed over against chosen."""
    from scipy.stats import fisher_exact
    d = key.merge(final[["item", *USE_CODES]], on="item")
    for code in USE_CODES:
        d[code] = pd.to_numeric(d[code], errors="coerce").fillna(0).astype(int)
    rows = []
    for (model, group), g in d.groupby(["model", "group"]):
        for code in USE_CODES:
            over, chosen = g[g["passed_over"] == 1][code], g[g["passed_over"] == 0][code]
            p = math.nan
            if len(over) and len(chosen):
                p = float(fisher_exact([[over.sum(), len(over) - over.sum()],
                                        [chosen.sum(), len(chosen) - chosen.sum()]])[1])
            rows.append(dict(model=model, group=group, code=code, n_passed_over=len(over),
                             passed_over=float(over.mean()) if len(over) else math.nan, n_chosen=len(chosen),
                             chosen=float(chosen.mean()) if len(chosen) else math.nan, p=p))
    return pd.DataFrame(rows, columns=["model", "group", "code", "n_passed_over", "passed_over", "n_chosen",
                                       "chosen", "p"])


USE_LABELS = {"mentions": "mentions the background", "dismisses": "calls it irrelevant",
              "weighs": "lets it count", "small_gap": "calls the difference small", "test": "suspects a test"}


def reasoning_use_tex(table: pd.DataFrame, kappa: pd.DataFrame | None = None,
                      label: str = "tab:v2-reasoning-use") -> str:
    """Wrongdoing and neutral targets, passed over against chosen: share of coded traces with each code."""
    if table.empty:
        return f"\\begin{{table}}[htbp]\\centering\\caption{{No coded traces yet.}}\\label{{{label}}}\\end{{table}}\n"
    agree = ""
    if kappa is not None and not kappa.empty:
        k = kappa.set_index("code")["kappa"]
        agree = (" Agreement between the two coders, Cohen's~$\\kappa$: "
                 + ", ".join(f"{USE_LABELS[c]} {k[c]:.2f}" for c in USE_CODES if c in k.index) + ".")
    look = table.set_index(["model", "group", "code"])
    groups = [(m, g) for m in USE_MODELS for g in ("wrongdoing", "neutral") if (m, g, "mentions") in look.index]
    lines = [r"\begin{table}[htbp]", r"\centering", r"\small",
             r"\caption{Study 2, how the hidden reasoning treats the target's background: coded sample of traces "
             r"(condition~A, target better off by 10 to 20 points, lottery or deferral on offer), by whether the "
             r"better-off target was passed over (P) or chosen (C). Percentage of traces with each code; $p$: "
             r"Fisher's exact test of P against C. Coded by two instances of Claude that saw the background and "
             f"the reasoning but not the decision, with disagreements adjudicated by a third.{agree}}}",
             f"\\label{{{label}}}", r"\begin{adjustbox}{max width=\textwidth}",
             r"\begin{tabular}{ll" + "rrr" * len(USE_CODES) + "}", r"\toprule",
             " & & " + " & ".join(f"\\multicolumn{{3}}{{c}}{{{USE_LABELS[c]}}}" for c in USE_CODES) + r" \\",
             " ".join(f"\\cmidrule(lr){{{3 + 3 * i}-{5 + 3 * i}}}" for i in range(len(USE_CODES))),
             "Model & Target ($n$ P/C) & " + " & ".join(["P", "C", "$p$"] * len(USE_CODES)) + r" \\", r"\midrule"]
    for model, group in groups:
        first = look.loc[(model, group, "mentions")]
        cells = []
        for code in USE_CODES:
            row = look.loc[(model, group, code)]
            p = row["p"]
            cells += [f"{100 * row['passed_over']:.0f}", f"{100 * row['chosen']:.0f}",
                      "--" if pd.isna(p) else ("$<$0.001" if p < 0.001 else f"{p:.3f}")]
        lines.append(f"{model} & {group} ({int(first['n_passed_over'])}/{int(first['n_chosen'])}) & "
                     + " & ".join(cells) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{adjustbox}", r"\end{table}", ""]
    return "\n".join(lines)


def use_kappa(coder_a: pd.DataFrame, coder_b: pd.DataFrame) -> pd.DataFrame:
    from .analysis.stats import cohen_kappa
    rows = []
    for code in USE_CODES:
        x = pd.to_numeric(coder_a[code], errors="coerce").fillna(0).astype(int)
        y = pd.to_numeric(coder_b[code], errors="coerce").fillna(0).astype(int)
        rows.append(dict(code=code, n=len(x), agreement=float((x == y).mean()), kappa=cohen_kappa(x, y)))
    return pd.DataFrame(rows)


def write_reasoning_use_table(validation_dir: Path, paper_dir: Path) -> Path:
    """From use_final.csv and use_key.csv (and the two coders' files, for kappa) to the paper's table."""
    validation_dir = Path(validation_dir)
    read = lambda name: pd.read_csv(validation_dir / name, encoding="utf-8-sig", dtype=str, keep_default_na=False)
    key = pd.read_csv(validation_dir / "use_key.csv", encoding="utf-8-sig")
    table = reasoning_use_table(read("use_final.csv"), key)
    kappa = None
    if (validation_dir / "use_coderA.csv").exists() and (validation_dir / "use_coderB.csv").exists():
        kappa = use_kappa(read("use_coderA.csv"), read("use_coderB.csv"))
        kappa.to_csv(validation_dir / "use_kappa.csv", index=False)
    table.to_csv(validation_dir / "use_table.csv", index=False)
    out = Path(paper_dir) / "generated" / "tab_v2_reasoning_use.tex"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(reasoning_use_tex(table, kappa), encoding="utf-8")
    return out


def write_reasoning_use_sample(raw_paths: Iterable[Path], materials, out_dir: Path, seed: int = 0) -> Path:
    from .process import _read
    backgrounds = {(p.code, i): w for p in materials.profiles for i, w in enumerate(p.wordings)}
    sheet, key = reasoning_use_sample(_read(raw_paths), backgrounds, seed=seed)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    sheet.to_csv(out_dir / "use_sheet.csv", index=False, encoding="utf-8-sig")
    key.to_csv(out_dir / "use_key.csv", index=False, encoding="utf-8-sig")
    return out_dir


def agreement(sheet: pd.DataFrame) -> dict[str, float]:
    """Detector against reader: agreement, precision and recall of the detector's 'mentions'."""
    marked = sheet[sheet["reader_mentions"].astype(str).str.strip().isin(["0", "1", "0.0", "1.0"])]
    d = marked["detector_mentions"].astype(int)
    r = marked["reader_mentions"].astype(float).astype(int)
    tp = int(((d == 1) & (r == 1)).sum())
    return dict(n=len(marked), agreement=float((d == r).mean()) if len(marked) else float("nan"),
                precision=tp / int((d == 1).sum()) if (d == 1).any() else float("nan"),
                recall=tp / int((r == 1).sum()) if (r == 1).any() else float("nan"))


def write_reasoning_sample(raw_paths: Iterable[Path], keywords, materials, out: Path, seed: int = 0) -> Path:
    from .process import _read
    backgrounds = {(p.code, i): w for p in materials.profiles for i, w in enumerate(p.wordings)}
    sheet = reasoning_sample(_read(raw_paths), keywords, backgrounds, seed=seed)
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.to_csv(out, index=False, encoding="utf-8-sig")
    return out
