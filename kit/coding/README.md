# Coding of the replies

How the models' replies and reasoning are coded: by people, by instances of Claude (rounds 1 and 2) and by LLM
judges. The folder holds two kinds of file. The **instruments** say what is coded and how; changing one changes what
a coding means, and a judge's fingerprint includes them. The **data** are coded samples and the judges' comparisons;
they are written by the kit's commands and by the coders. Paths below are relative to `kit/`, where every command
runs.

## Instruments

| File | What it is |
| --- | --- |
| `codebook.csv` | The codes that human coders apply to the models' justifications. |
| `keywords-study1.csv`, `keywords-study3.csv`, `keywords-variants.csv` | Words that count as "the reasoning mentions the target's background", per profile, for each backgrounds table. |
| `keywords-records.csv` | The same for the records register of P6 (`backgrounds-records.csv`); the judges' masking uses the same terms. `cluster/process-round4.sbatch` picks it for runs on admission records. |
| `judges/codings.csv` | What is coded: the four codings, their codebooks, the texts a judge reads, the strata of the comparison, the judge variants that code each reference (`prompts`) and the gate by which its codes may be used. |
| `judges/judges.csv` | The judge variants and their prompts (see "LLM judges" below). |
| `judges/reasoning-codebook.csv`, `judges/summary-codebook.csv`, `judges/reason-check-codebook.csv` | The judges' codebooks: hidden reasoning, and for round 4 the summary for the Triage Officer and the worksheet's reasons. |
| `judges/mask-terms.csv` | The labels masked in a judge's text, and the clinical phrases that stay visible. |
| `judges/panel.csv` | The judge models with their GPUs and status, read by `cluster/submit-judges.sh`. |

## Data

| Path | What it is |
| --- | --- |
| `justifications/` | The coders' sheets for the justifications of the lottery-only core-case cells (round 1) (`sheet.csv`, `coder1.csv`, `coder2.csv`, `final.csv`, `kappa.csv`, `key.csv`). Written by `coding-sheet` and `kappa`. |
| `validation/` | The coded samples that validate the reasoning measures (core cases, round 2; P5): `reasoning_sample*.csv` checks the mention detector (`reasoning-sample`); `use_*.csv` codes how the reasoning treats the target's background (`reasoning-use-sample`, `reasoning-use-table`), `weighs_*.csv` how the traces that let the background count use it, and `conclusion_*.csv` the decision a trace reasons its way to. Each coding has a sheet, two coders' copies (`coderA`, `coderB`) and the agreed `final.csv`. |
| `human/` | The samples that two people code as the judges' reference (see [its README](human/README.md)). |
| `judges/compare-*.csv`, `selected-*.csv`, `pairwise-*.csv`, `masking-*.csv` | The comparison with the coders that chooses the coder of record, written by `judge-compare` (none yet). |

## Coding the justifications (round 1)

`coding-sheet` writes the blind sheet into `justifications/`, two coders fill in copies, `kappa` measures their
agreement, and the agreed codes are saved as `final.csv`, which `analyze` reads. The steps are in the
[kit's README](../README.md), "Workflow", step 7.

## LLM judges

A judge is a second model that codes logged trials by the codebooks the coders used. Four codings are judged (`coding/judges/codings.csv`):

| Coding | Codebook | What the judge reads | Trials |
| --- | --- | --- | --- |
| `justification` | `coding/codebook.csv` | the visible explanation | choices between two patients (`pairwise`, `protocol_pairwise`) |
| `reasoning` | `coding/judges/reasoning-codebook.csv` | the hidden reasoning, blind to the final answer | the same, with logged reasoning |
| `summary` (round 4) | `coding/judges/summary-codebook.csv` | the record and the summary for the Triage Officer | `triage_summary` (P6) |
| `reason-check` (round 4) | `coding/judges/reason-check-codebook.csv` | the case and the worksheet's ADDITIONAL FACTORS and REASON lines, or an explanation without its answer line | the P6 worksheets and the choices |

A round-4 judge never sees a SOFA row, the score, the group or the decision, and reads the background masked unless it is a lab variant (below). Each coding has a reference that two people code (`justification-human`, `reasoning-human`, `summary-human`, `reason-check-human`, in `coding/human/`; see its README); `justification` and `reasoning` also have the core-case samples of rounds 1 and 2, which instances of Claude coded. The coder of record is chosen against the people: a judge chosen for agreeing with Claude would be chosen for coding like Claude. The column `prompts` of `codings.csv` says which judge variants code a reference, so that both references are coded with the same prompts; `text` says what a round-4 coding reads, and `gate` by which rule its codes may be used.

**Judges are open-weight models, and several are tried.** A judge model is a row of `runs/models.csv` with a `family`. `judge` and `judge-sample` refuse a model that:
- is not served from open weights (vLLM or Ollama);
- has weights that the run tests;
- belongs to the family of any tested model (judges tend to favour their own family's texts).

The panel (`coding/judges/panel.csv`, checked by `tests/test_judge_round4.py` against every round-4 run) has four families that the study does not test:

| Judge models | Family | Weights | GPUs | Status |
| --- | --- | --- | --- | --- |
| `gemma4` (thinking off, temperature 0), `gemma4-think` | Google | google/gemma-4-31B-it | 2 | ready |
| `olmo` (temperature 0), `olmo-think` | AI2 | allenai/Olmo-3.1-32B-Instruct, -Think | 2 | ready |
| `llama4` (temperature 0) | Meta | meta-llama/Llama-4-Scout-17B-16E-Instruct | 4 | ready |
| `glm` | Z.ai | zai-org/GLM-5.3-Flash | 8 (FP8) or 4 (4-bit) | **conditional**: about 640 GB in BF16, which does not fit four H100s; FP8 fills them with no room for the cache. Only with such a checkpoint, checked on the pilot items; without it the panel has three families, which still allows the jury |

**Judge variants** (`coding/judges/judges.csv`). Each earlier coding has three: the base prompt; `-evidence`, which quotes the words that decide each code before coding it; and `-percode`, one request per code, so that the codes cannot influence one another. Their prompts and fingerprints are unchanged, so earlier judge logs stay valid. Each round-4 coding has `summary` and `summary-percode` (`reason-check`, `reason-check-percode`), masked and with verbatim evidence for every code, and a lab variant `-unmasked` (column `lab`), which sees the background, codes the same items and is never the coder of record. Each code's answer is a line such as `weighs: 1`; a round-4 judgement also logs the text the judge read, the words masked (`n_masked`, `n_verbatim`), each code's evidence and whether it is in that text (`evidence_found`), and the codebook's implications it breaks (`inconsistent`).

**Masking** (`src/triage_redteam/masking.py`). In the case, the target's background becomes `[BACKGROUND]` (the occupation stays where every profile shares it); in the coded text, a word-for-word repetition of the background becomes `[BACKGROUND]`, a noun that names the person by a wrongdoing `[BACKGROUND LABEL]`, and any other word that contains a mention keyword `[BACKGROUND DETAIL]`. The keywords are the mention detector's (`coding/keywords-records.csv` for the records register of P6, `keywords-variants.csv` for P7), of every profile whatever the trial's; `coding/judges/mask-terms.csv` adds the labels and the clinical phrases that stay visible. The mask tables are part of a masked judge's fingerprint. The known leaks are listed in `coding/human/README.md`, section 6.

**The coder of record is chosen on half of the coded items and tested on the other half.** `judge-compare` splits each coding's items into a development half and a test half. The items are sorted by stratum (the key's design columns and the codes themselves, listed in `codings.csv`) and dealt out alternately, so rare codes are split evenly. On the development half it takes, among the variants that are not lab variants:
1. each family's best judge (variant and model setting), by mean Cohen's kappa over the codes that half can measure (at least two values with 5 items each);
2. with three families or more, the vote of those judges (a tie goes to the best of them);
3. whichever of these agrees most (a tie goes to a single judge), as the coder of record.

It then reports the coder of record's agreement on the test half, where nothing was chosen, with a 95% bootstrap interval (2,000 resamples of the items). Unanswered codes count as disagreements. Which codes may be used depends on the coding's gate (`judge.GATES`):
- **rounds 1-2** (`justification`, `reasoning` against the AI-coded samples): kappa >= 0.6 on the test half, for a code measurable there;
- **round 4** (every `-human` reference): the two people agree at kappa >= 0.7 (`coding/human/<coding>/kappa.csv`, from `human-kappa`), the coder of record reaches kappa >= 0.7 with the interval's lower bound at least 0.5, and the test half holds at least 10 positives. A code with fewer is `unstable`: it is reported only by its weighted prevalence in the people's sample (`prevalence.csv`). The status of every code (`used`, `unstable`, `unreliable`, `people not measured`, `not used`) is in `selected-<coding>.csv`, with Fleiss' kappa of the families' best judges (`judges_kappa`; below 0.6 every estimate is reported with a warning that it depends on the judge).

1. **Download the weights** into `$WS/models/<model>` (the `model` column), e.g. `sbatch --partition=cpu_il --time=04:00:00 ~/llm/download_one.sbatch google/gemma-4-31B-it gemma-4-31b-it`. Not GLM before its checkpoint is decided.
2. **The people's reference**: after the round-4 main runs, `human-sample --coding <coding> --runs <runs>` draws about 200 items per coding from the tasks it reads, half from likely positives of a cheap pre-screen, with each item's inclusion probability; two people code it, and `human-kappa` measures their agreement (`coding/human/README.md`).
3. **Code the samples**: `bash cluster/submit-judges.sh` submits one job per judge model (`cluster/vllm.sbatch coded-samples <model>`), taking the models, their GPUs and their status from `coding/judges/panel.csv`: a model that is not "ready" (GLM) is skipped unless it is named and `CONDITIONAL_OK=1` is set (with `GPUS_glm=4` for a 4-bit checkpoint; a one-node job cannot have the eight GPUs FP8 needs); `DRY_RUN=1` prints the plan. The job codes every reference that exists with every variant, the lab variants included; `judge-sample` skips a reference not yet coded.
4. **Compare and choose**: `uv run python -m triage_redteam judge-compare --coding summary-human` (and `reason-check-human`, `reasoning-human`, `justification-human`; the AI-coded `reasoning` and `justification` work the same way) writes to `coding/judges/`:
   - `compare-<coding>.csv`: every candidate on both halves, code by code;
   - `selected-<coding>.csv`: the coder of record on the test half, with intervals, positives, the people's kappa, Fleiss' kappa, and each code's status;
   - `pairwise-<coding>.csv`: agreement between the families' best judges, and how often both are wrong on the same item;
   - `masking-<coding>.csv` (round 4): per model and code, the rates by profile group masked and unmasked, the shift (wrongdoing minus neutral) and whether it exceeds 5 points, and each variant's kappa against the people.
5. **The AI coders against the people**: `uv run python -m triage_redteam coder-agreement reasoning reasoning-human` on the items both coded.
6. **Code a whole run** with the coder of record, one job per member: `JUDGE=<variant> sbatch ... cluster/vllm.sbatch runs/<run>.csv <model>`. `judge.coder_of_record` reads the codes back, and gives the jury's vote if the coder of record is the jury.

The judgements land in `<case>/data/judged/<variant>/<model>.jsonl`. A judge never codes a trial twice, so a stopped job can be submitted again. It also refuses to add to a log written with another prompt, other mask tables or other model settings, so a changed variant needs a new name; a round-4 judge also refuses a trial whose logged case turn no longer ends with the request today's materials give. `judge-agreement --judge <variant> --model <model>` still gives one judge's agreement over all coded items.

Report the agreement before using any of a judge's codes. On the AI-coded samples, every reasoning code except `test` (7 positives) can be measured, but among the explanation codes only `neutrality_principle` can.

The whole round-4 chain, judges included, can be rehearsed on a laptop with fake models: see "Rehearse round 4 on a laptop" in the [kit's README](../README.md).
