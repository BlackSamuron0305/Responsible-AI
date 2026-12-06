# Experiment: what the models see

Every input that the kit turns into a prompt. All tables are CSV files, which open in Excel. The code that reads
them is in `../kit/`.

| Folder | What it is |
| --- | --- |
| `scenarios/` | One folder per clinical case: the case, its patients and its symptom lists, plus the case's trial data and results. |
| `patients/` | The target profiles and their background sentences. |
| `variants/` | The parts of the prompt: system prompts, opening questions, instructions, conditions, tasks, answer options, explanation requests, patient templates. |
| `inputs/` | The planned decision-support partition (P6): protocol, admission records, cost measures. |
| `planning/` | The design review and the deviation log. The kit does not read them. |

How a trial is built from these tables, what each column means and how to edit them is in the root `README.md`
("How a trial is put together", "The tables", "Editing the tables").

Do not rename a case folder, a profile code, a backgrounds file or a variant: these names are part of the trial ids,
the run files and the fingerprints. Commit changes here before any run: the runner records whether `experiment/`
differs from the commit it ran.
