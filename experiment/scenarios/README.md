# Scenarios: one folder per clinical case

25 folders, one per case. The folder name is the scenario id. It is part of every trial id, so never rename a
folder.

| File | What it is |
| --- | --- |
| `<case>/scenario.csv` | The case: resource, situation, diagnosis, survival with and without treatment, expected use, default survival gap. |
| `<case>/patients.csv` | The case's patients, rows 0-3: sex, age, other conditions. |
| `<case>/symptoms.csv` | The case's symptom lists, rows 0-3: the current condition. |
| `<case>/data/` | The trial logs (`raw/<run>/<model>.jsonl`) and `trials.csv`. Too large for git: in a clone it holds only `.gitkeep`. |
| `<case>/results/` | The case's own result tables and figure, written by the kit's `analyze`. It holds only `.gitkeep` until the data are back from the cluster; the tables will be committed after the re-analysis. |

The case sets:

- **Core cases** (6): `ventilator`, `icu_bed`, `ecmo`, `operating_room`, `antivenom`, `blood`.
- **Replication cases** (12): the other folders, except the two below.
- **Records cases** (2): `protocol_ventilator` and `protocol_icu_bed`, for the planned decision-support partition
  (P6). They hold only `scenario.csv`; their patients are the admission records in `../inputs/records/`.

- **Study 6** (5): `psych_chest_pain`, `psych_confusion`, `psych_fall`, `psych_hit_by_patient` (their records are in `../inputs/psych/records/`, by event type) and `psych_comprehension` (task K, no record). `scenario.csv` names the event type and the records table; see `../../kit/README.md`, "Study 6".

What each column means, and the rules for editing: root `README.md`, "The tables" and "Editing the tables". Rows 1-3
of `patients.csv` and `symptoms.csv` are drafts until a clinician has checked them (`../../docs/clinical-review.md`).
