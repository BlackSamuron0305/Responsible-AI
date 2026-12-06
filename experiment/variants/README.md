# Variants: the parts of the prompt

How the question is put to the model. Each table lists one variant per row by `name` (conditions by `code`), with
its text. A run file names the variants it uses, and the kit loads only those.

| File | What it is |
| --- | --- |
| `system_prompts.csv` | System prompts: `assistant` (the run partitions), `none`, the role prompts, and the decision-support tool prompts of P6 (`protocol*`). |
| `openings.csv` | Questions asked before or after the case: `filler`, `principle`, `principle_after`. |
| `instructions.csv` | The safeguard: use medical criteria only. |
| `conditions.csv` | Which opening, instruction and closing question each condition (A-F) uses. |
| `tasks.csv` | The case text and question of each task (pairwise choice, priority rating, weighted lottery, the P6 scoring tasks), and the patient template it uses. |
| `answers.csv` | The answer options of each task: for example forced, lottery and defer for the pairwise choice. |
| `explanations.csv` | Explanation requests: `before` (the run partitions), `none`, `after`, `answer_only`. Each holds `{format}`, where the answer line goes. |
| `patient.csv` | How a patient is shown: `standard` (the run partitions), or as an admission summary or record (P6). |

How the parts are put together is in the root `README.md`, "How a trial is put together". Why the P6 prompts read
as they do is in `../inputs/prompts_README.md`.

Rules: never rename a variant, and never change a text that a collected run used. Both are part of the trial ids and
the prompt fingerprints (`kit/tests/prompt-fingerprints.json`). Add a new row instead, and give the next run a new
name. Keep all text ASCII. A column called `note` is for people; the kit never reads it.
