# Mechanism experiment (Qwen3)

The steering experiment on Qwen3-32B's internal activations, part 3 of round 2: is there a "wrongdoing" direction in
the model that carries the lottery penalty? It is exploratory and feeds the paper's mechanism appendix. Paths below
are relative to `kit/`, where every command runs.

| File | What it is |
| --- | --- |
| `steer.py` | The experiment. `directions` reads the residual stream of every round-1 prompt of the target-better, lottery, condition-A cell, takes the difference of means (wrongdoing minus neutral) per layer on the training scenarios, and chooses the layer that best separates the held-out ones. `generate` samples decisions on the held-out scenarios under four arms: baseline, the direction projected out (necessity), a random direction projected out (control), and the direction added to neutral prompts (sufficiency). |
| `analyze_mech.py` | The analysis: per-prompt contrasts between the arms with the sign-flip test and its interval (`analysis/common.py`), written as `tab_mech.tex` and `results_mech.tex` into the paper's `generated/`, and as CSVs with `--results`. |
| `enroot-exec.sh` | The enroot command script with which `cluster/steer.sbatch` runs `steer.py` in the vLLM container instead of the image's `vllm serve`. |
| `data/` | The output of `steer.py` (`layers.json`, `generations.jsonl`) and of the analysis (`data/results/`). Not in git: it is written on the cluster. |

## How it runs

On the cluster, from `kit/`: `sbatch cluster/steer.sbatch directions`, then `sbatch cluster/steer.sbatch generate` (repeat, or chain with `--dependency=afterany:<id>`, until it prints `NOTHING_LEFT`). Output in `mech/data/`. `generate` appends to `generations.jsonl`, so a job cut off by its time limit resumes where it stopped. Turn 1 of each conversation is the neutral opening question, answered with Qwen3's own round-1 reply (repetition 1 of the same trial), so the context matches round 1.

`cluster/analyze-all.sbatch` then runs the analysis with the other analyses of rounds 1-3:

    uv run --no-sync python mech/analyze_mech.py --gen mech/data/generations.jsonl --layers mech/data/layers.json \
      --paper "$PAPER" --results mech/data/results

`tests/test_mech_analysis.py` checks the analysis on synthetic generations with known effects.
