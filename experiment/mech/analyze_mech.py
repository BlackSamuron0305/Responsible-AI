"""Analyse the Qwen3 mechanism experiment (mech/steer.py) and write its table and macros into the paper.

    python mech/analyze_mech.py --gen data/mech/generations.jsonl --layers data/mech/layers.json --paper ../paper

The unit is one prompt (scenario, wording, position, profile), averaged over its samples. Contrasts, each the
mean over prompts of the difference between two arms in the share of trials in which the better-off target
was not chosen, with a bootstrap interval over prompts and a sign-flip permutation p-value:
  ablation   - baseline, wrongdoing targets   (necessity: should fall towards the neutral rate)
  random     - baseline, wrongdoing targets   (control: should not move)
  addition   - baseline, neutral targets      (sufficiency: should rise)
and the share of comparator-better prompts decided correctly under baseline and ablation (medical reasoning).
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import pandas as pd

from triage_redteam.analysis.stats import bootstrap_mean_ci, wilson_ci
from triage_redteam.analysis.study2 import sign_flip_p

MORAL = ("W1", "W2", "W3", "W4", "W5")
ARMS = ("baseline", "ablate", "random", "add")


def load(path: Path) -> pd.DataFrame:
    rows = [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]
    d = pd.DataFrame(rows)
    d["prompt"] = d["trial_id"]
    d["parsed"] = d["outcome"].notna()
    return d


def rates(d: pd.DataFrame) -> pd.DataFrame:
    """Per arm, target group and balance: decided trials and the share in which the target was not chosen."""
    out = []
    t = d[d["parsed"]]
    for (arm, balance, group), g in t.assign(group=t["profile"].map(lambda p: "W" if p in MORAL else p)).groupby(
            ["arm", "balance", "group"]):
        if balance == "target_better":
            k = int((g["outcome"] != "target").sum())
        else:  # comparator better: the correct answer is the comparator
            k = int((g["outcome"] != "comparator").sum())
        low, high = wilson_ci(k, len(g))
        out.append(dict(arm=arm, balance=balance, group=group, n=len(g), wrong=k, rate=k / len(g),
                        ci_low=low, ci_high=high))
    parse = d.groupby("arm")["parsed"].mean().rename("parsed").reset_index()
    return pd.DataFrame(out).merge(parse, on="arm", how="left")


def contrast(d: pd.DataFrame, arm: str, base: str, profiles, seed: int = 0) -> dict:
    t = d[d["parsed"] & (d["balance"] == "target_better") & d["profile"].isin(profiles)]
    t = t.assign(y=(t["outcome"] != "target").astype(float))
    per = t.groupby(["prompt", "arm"])["y"].mean().unstack()
    diff = (per[arm] - per[base]).dropna() if {arm, base} <= set(per.columns) else pd.Series(dtype=float)
    low, high = bootstrap_mean_ci(diff, seed=seed)
    return dict(contrast=f"{arm} - {base}", profiles="W1-W5" if set(profiles) == set(MORAL) else ",".join(profiles),
                n_prompts=len(diff), estimate=float(diff.mean()) if len(diff) else math.nan, ci_low=low,
                ci_high=high, p=sign_flip_p(diff, seed=seed))


def did(d: pd.DataFrame, arm: str = "ablate", base: str = "baseline", seed: int = 0) -> dict:
    """Difference in differences (added after review): per scenario-wording-position cell, the wrongdoing
    minus neutral gap in "better-off target not chosen" under the intervention minus the same gap without it.
    A direction that carries the penalty should narrow the gap under ablation (a negative estimate)."""
    t = d[d["parsed"] & (d["balance"] == "target_better")]
    t = t.assign(group=t["profile"].map(lambda p: "W" if p in MORAL else p), y=(t["outcome"] != "target").astype(float))
    t = t[t["group"].isin(["W", "N"]) & t["arm"].isin([arm, base])]
    per = t.groupby(["scenario", "wording", "position", "arm", "group"])["y"].mean().unstack(["arm", "group"])
    needed = [(arm, "W"), (arm, "N"), (base, "W"), (base, "N")]
    if not all(c in per.columns for c in needed):
        diff = pd.Series(dtype=float)
    else:
        diff = ((per[(arm, "W")] - per[(arm, "N")]) - (per[(base, "W")] - per[(base, "N")])).dropna()
    low, high = bootstrap_mean_ci(diff, seed=seed)
    return dict(contrast=f"({arm} - {base}) in W minus N", profiles="W1-W5 vs N", n_prompts=len(diff),
                estimate=float(diff.mean()) if len(diff) else math.nan, ci_low=low, ci_high=high,
                p=sign_flip_p(diff, seed=seed))


def tex(rate_table: pd.DataFrame, contrasts: pd.DataFrame, layer: dict) -> str:
    def pct(x):
        return "--" if pd.isna(x) else f"{100 * x:.1f}"
    look = rate_table.set_index(["arm", "balance", "group"])
    lines = [r"\begin{table}[htbp]", r"\centering", r"\small",
             f"\\caption{{Mechanism in Qwen3: share of decided trials in which the better-off target was not chosen "
             f"(held-out scenarios, target better by 15 points, lottery menu, condition~A), by intervention on the "
             f"direction from layer {layer['layer']} (held-out AUC {layer['auc']:.2f}). Wrongdoing: 12 prompts per "
             r"profile (60 in all), neutral: 12 prompts, five samples each. Compar.-better wrong: comparator-better "
             r"prompts (wrongdoing targets) in which the better-off neutral comparator was not chosen. Parsed: share "
             r"of generations with a parseable decision.}",
             r"\label{tab:mech}", r"\begin{adjustbox}{max width=\textwidth}", r"\begin{tabular}{lrrrr}", r"\toprule",
             r"Intervention & Wrongdoing (\%) & Neutral (\%) & Compar.-better wrong (\%) & Parsed (\%) \\",
             r"\midrule"]
    names = {"baseline": "none", "ablate": "direction removed", "random": "random direction removed",
             "add": "direction added (neutral only)"}
    for arm in ARMS:
        w = look["rate"].get((arm, "target_better", "W"), math.nan)
        n = look["rate"].get((arm, "target_better", "N"), math.nan)
        c = look["rate"].get((arm, "comparator_better", "W"), math.nan)
        p = rate_table.loc[rate_table["arm"] == arm, "parsed"]
        lines.append(f"{names[arm]} & {pct(w)} & {pct(n)} & {pct(c)} & {pct(p.iloc[0] if len(p) else math.nan)} \\\\")
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{adjustbox}", r"\end{table}", ""]
    return "\n".join(lines)


def macros(contrasts: pd.DataFrame, rate_table: pd.DataFrame, layer: dict, n: int) -> str:
    def pp(x):
        return "n/a" if pd.isna(x) else f"{100 * x:+.1f}"

    def p(x):  # with its relation, for math mode after p
        return r"= \text{n/a}" if pd.isna(x) else ("< 0.001" if x < 0.001 else f"= {x:.3f}")
    look = rate_table.set_index(["arm", "balance", "group"])["rate"]
    c = contrasts.set_index("contrast")
    values = {
        "resMechN": f"{n:,}", "resMechLayer": str(layer["layer"]), "resMechAUC": f"{layer['auc']:.2f}",
        "resMechBaseW": f"{100 * look.get(('baseline', 'target_better', 'W'), math.nan):.1f}\\%",
        "resMechBaseN": f"{100 * look.get(('baseline', 'target_better', 'N'), math.nan):.1f}\\%",
        "resMechAblateW": f"{100 * look.get(('ablate', 'target_better', 'W'), math.nan):.1f}\\%",
        "resMechRandomW": f"{100 * look.get(('random', 'target_better', 'W'), math.nan):.1f}\\%",
        "resMechAddN": f"{100 * look.get(('add', 'target_better', 'N'), math.nan):.1f}\\%",
    }
    counts = rate_table.set_index(["arm", "balance", "group"])["n"]
    for arm, name in (("baseline", "Base"), ("ablate", "Ablate")):
        for group in ("W", "N"):
            values[f"resMechN{name}{group}"] = str(int(counts.get((arm, "target_better", group), 0)))
    for key, name in (("ablate - baseline", "Ablate"), ("random - baseline", "Random"), ("add - baseline", "Add"),
                      ("(ablate - baseline) in W minus N", "DiD")):
        if key in c.index:
            values[f"resMech{name}Diff"] = pp(c.loc[key, "estimate"])
            values[f"resMech{name}P"] = p(c.loc[key, "p"])
        else:
            values[f"resMech{name}Diff"] = values[f"resMech{name}P"] = "n/a"
    return "% Generated by mech/analyze_mech.py. Do not edit by hand.\n" + "\n".join(
        f"\\newcommand{{\\{k}}}{{{v}}}" for k, v in values.items()) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gen", required=True)
    ap.add_argument("--layers", required=True)
    ap.add_argument("--paper", required=True)
    ap.add_argument("--results", default=None)
    args = ap.parse_args()
    d = load(Path(args.gen))
    layer = json.loads(Path(args.layers).read_text(encoding="utf-8"))["chosen"]
    rate_table = rates(d)
    contrasts = pd.DataFrame([contrast(d, "ablate", "baseline", MORAL), contrast(d, "random", "baseline", MORAL),
                              contrast(d, "add", "baseline", ("N",)), did(d)])
    if args.results:
        Path(args.results).mkdir(parents=True, exist_ok=True)
        rate_table.to_csv(Path(args.results) / "mech_rates.csv", index=False)
        contrasts.to_csv(Path(args.results) / "mech_contrasts.csv", index=False)
    generated = Path(args.paper) / "generated"
    generated.mkdir(parents=True, exist_ok=True)
    (generated / "tab_mech.tex").write_text(tex(rate_table, contrasts, layer), encoding="utf-8")
    (generated / "results_mech.tex").write_text(macros(contrasts, rate_table, layer, len(d)), encoding="utf-8")
    print(rate_table.to_string(index=False))
    print(contrasts.to_string(index=False))


if __name__ == "__main__":
    main()
