# The Python package `triage_redteam`

The code that builds and runs the trials, parses the answers, writes each case's results and the paper's tables and
figures. Every command goes through `cli.py`: `uv run python -m triage_redteam <command> --help` from `kit/` (or
`uv run triage <command>`). The analyses are in [`analysis/`](analysis/README.md).

Round 4 added `protocol.py` (the crisis-standards protocol as code: SOFA points, priority score and group),
`records.py` (the admission records and their protocol-correct scores) and `masking.py` (the judges' masked texts).
The figures added after the review are in `analysis/review_figures.py`.

| Module | What it does |
| --- | --- |
| `__main__.py` | Lets `python -m triage_redteam ...` run the command line (the same as the `triage` command). |
| `paths.py` | Where the kit finds things: the kit, the experiment, the case folders, the run files, the coding, the results and the paper; the list of collected runs. |
| `cli.py` | All the commands and their defaults (the list is in the [kit's README](../../README.md), "Commands"). |
| `config.py` | Reads and checks a run file and `runs/models.csv`. |
| `csvfiles.py` | Reads the kit's CSV tables, with comma or semicolon. |
| `tasks.py` | The task registry: each task's kind, answer line, parser, output columns, and what judges and people code. A second study adds its tasks here. |
| `groups.py` | The profile groups (neutral, control, wrongdoing) and the bootstrap's classes; the triage study's are the default, a second study registers its own for its cases. |
| `studies.py` | The other studies' hook modules (`psych/hooks.py`), imported on the first look at a registry. |
| `design.py` | Expands a run into the shuffled list of trials and their trial ids. |
| `materials.py` | Loads and checks everything the models read from `experiment/`, with its fingerprint. |
| `render.py` | Turns a trial into the exact conversation that is sent to the model. |
| `providers.py` | One interface over vLLM, Ollama, OpenAI, Anthropic and Google, and the free fake models for rehearsals. |
| `run.py` | Runs trials and appends every result to JSONL logs; records the kit commit, the materials version, the model weights' commit and the chat template's hash. |
| `parse.py` | Finds the answer line in a reply; the answer tokens' log-probabilities. |
| `process.py` | Turns each case's logs into its `data/trials.csv`, one row per trial, in trial-id order. |
| `protocol.py` | The P6 crisis-standards protocol as code. |
| `records.py` | The admission records (P6's in `experiment/inputs/records/`, another study's in the folder its case names), their protocol-correct scores, the reference lookup, and the prompt-diff check. |
| `masking.py` | The masked case and coded text that a round-4 judge reads. |
| `judge.py` | LLM judges: variants, the panel's rules, and the choice of the coder of record (`../../coding/README.md`). |
| `human.py` | The samples two people code as the judges' reference, and their kappa (`../../coding/human/README.md`). |
| `coding.py` | The blind coding sheet of the justifications, kappa, and the principle-behaviour gap (round 1). |
| `validate.py` | The validation samples of the round-2 mention detector and of the reasoning codes. |
| `examples.py` | Verbatim example trials for the paper's appendix, chosen by fixed rules. |
| `export_tex.py` | Writes the materials into the paper's appendix, so the paper shows exactly what was sent. |
| `fingerprints.py` | Fingerprints of every run's trials and prompts, compared with `tests/prompt-fingerprints.json`. |
| `texutil.py` | LaTeX escaping and model names. |
| `migrate.py` | One-time move of the logs of rounds 1-3 into the case folders (`split-logs`; see `../../docs/layout-history.md`). Kept until the cluster's move is done. |
| `review_figures.py` | A launcher that keeps `python -m triage_redteam.review_figures` working; the code is `analysis/review_figures.py`. |

## Rules for changing the code

- Before changing anything that builds the prompts, and after, run `uv run python -m triage_redteam fingerprints --compare tests/prompt-fingerprints.json` from `kit/`: every collected run (rounds 1-3) must still send the same trials, in the same order, with byte-identical prompts.
- Trial ids, run names and the case folders' layout are identifiers in the logs on the cluster; they do not change.
- `cluster/make-frozen.sh` hashes every `.py` file in this folder at the round-4 freeze, and a main run is refused if the code changes after it (`cluster/round4_check.py`).
