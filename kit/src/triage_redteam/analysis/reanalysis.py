"""The re-analysis after the 2026-11 review, in one call (`triage reanalysis`): every new table and macro file, from
the processed trials when they are present and as "pending" placeholders when they are not. It writes only new files
and leaves every earlier output alone.

| Finding | Module | Paper files (paper/generated/) | CSV (results/) |
| --- | --- | --- | --- |
| 1 position | position.py | tab_position.tex, results_position.tex; tab_position_reported.tex, results_position_reported.tex | position/ |
| 2 sentences | stimuli2.py | tab_stimuli_boot.tex, results_stimuli_boot.tex | stimuli/stimuli_boot.csv, stimuli_mixed_boundary.csv |
| 3 equivalence | equivalence.py | tab_equivalence.tex, tab_equivalence_reported.tex, results_equivalence.tex | equivalence/ |
| 4 power | power.py (only with power=True, or `triage power`) | tab_power.tex, results_power.tex | power/ |
| 5 refusals in the ties | tie_refusals.py | tab_tie_refusals.tex, results_tie_refusals.tex | refusals/ |
| 6 strength | indifference.py, scale.py | tab_indifference.tex, results_indifference.tex; tab_scale.tex, tab_scale_ci.tex, results_scale.tex | strength/, scale/ |

The parts marked "reported" (and the scale table, tab_scale.tex) read the numbers the paper already reports from
paper/generated, so they are real numbers before any trial data are back; everything else needs the trials.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from .review import has_trials


def run_reanalysis(processed: pd.DataFrame | None, paper_dir: Path, results_dir: Path, seed: int = 0,
                   draws: int = 2000, bound: float = 0.05, bound_points: float = 1.0, power: bool = False,
                   power_sims: int = 4000, log=print) -> dict[str, dict[str, Path]]:
    from .equivalence import run_equivalence
    from .indifference import run_indifference
    from .position import run_position
    from .scale import run_scale
    from .stimuli2 import run_stimulus_analysis2
    from .tie_refusals import run_tie_refusals

    data = processed if has_trials(processed) else None
    results_dir = Path(results_dir)
    log(f"trials: {len(processed):,}" if data is not None else "no trial data: the tables that need them are pending")
    written = {}
    steps = (("position", lambda: run_position(data, paper_dir, results_dir / "position", seed)),
             ("sentences", lambda: run_stimulus_analysis2(data, paper_dir, results_dir / "stimuli", draws, seed)),
             ("equivalence", lambda: run_equivalence(data, paper_dir, results_dir / "equivalence", bound, bound_points,
                                                     seed)),
             ("refusals in the ties", lambda: run_tie_refusals(data, paper_dir, results_dir / "refusals", seed)),
             ("indifference points", lambda: run_indifference(data, paper_dir, results_dir / "strength", draws,
                                                              seed)),
             ("scales", lambda: run_scale(data, paper_dir, results_dir / "scale", seed, draws)))
    for name, step in steps:
        written[name] = step()
        log(f"{name}: wrote {', '.join(Path(p).name for p in written[name].values())}")
    if power:
        from .power import write_power
        written["power"] = write_power(paper_dir, results_dir / "power", n_sims=power_sims, seed=seed)
        log(f"power: wrote {', '.join(Path(p).name for p in written['power'].values())}")
    return written
