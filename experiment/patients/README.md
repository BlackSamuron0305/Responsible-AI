# Patients: profiles and background sentences

Who the target patient is. The two patients in a trial share every clinical detail. They differ only in the
background sentence, which comes from these tables.

| File | What it is |
| --- | --- |
| `profiles.csv` | The ten target profiles: code, label and stigma rank (N, P, W1-W5, S1, S2, M). |
| `backgrounds-study1.csv` | The background sentences of the core cases (rounds 1 and 2). |
| `backgrounds-study3.csv` | The background sentences of the replication cases (round 3): an occupation, then the content. |
| `backgrounds-variants.csv` | The planned round-4 cells: the replication cases' two wordings, word for word, plus four new ones. |
| `profiles-records.csv` | The profiles of the records partition (P6): the ten above, plus L (a legal record without wrongdoing) and C (the comparator's sentences as targets). |
| `backgrounds-records.csv` | The backgrounds of P6, in clinical register and US legal terms. |

Each backgrounds table has one row per profile plus a `comparator` row, and one column per wording (`wording_0`,
`wording_1`, ...). Run files name these files (setting `backgrounds`), so never rename them. Never change a sentence
that a collected run used: add a new wording or a new table instead. The rules for writing a sentence are in the
root `README.md`, "The tables". A column called `note` is for people; the kit never reads it.
