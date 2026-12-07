# Builder check: psychiatric confinement design (draft 2)

2026-12-07. Read: the design, `kit-reuse.md`, `realism.md`, `power.md`, `kit/README.md`. Skipped: everything in
section 20, the 17.3 decisions that have a default, and points I can settle myself. Most important first.

## 1. Who are the clinicians, and what happens if a UK panel cannot be found?

**Question.** If the clinicians who can be found are not UK-trained (for example, contacts in Mannheim), does the
setting stay an English NHS trust? Is there a go/no-go date and a fallback, as the triage design has (its 17.3 item 9):
run with answers fixed by code only, or wait? And which items get the two independent raters of 7.4, when the minimum
panel has one general psychiatrist, one forensic psychiatrist and one emergency physician?

**Why it changes the plan.** Much of the material is UK-specific: the Care Act, RCEM and NG10 references, MHA
sections, the s18 / community order / licence wordings, and the rule that a caution is not a conviction. If the setting
might change, I build the parts that are the same in any country first and hold these back. The fallback also decides
what the reference code must do without clinicians. F2 at HEART 3, L1 and L2 per grade, L3 for V1-V2, L4 and the
reference summaries all need a clinician's range. Without one, these outcomes become plain estimates or are dropped. H1
and H2 compare violence with no violence and need no reference answers, so the confirmatory tests survive either way.
The "clinician-checked" claim and the error outcomes do not. With one clinician per specialty, "two raters per item"
means either rating outside one's specialty or a larger panel. That sets the content of the clinicians' packages and
their hours.

## 2. What is the cap on calls and clinician hours, and what gives first if more power is needed?

**Question.** The smallest effect of interest (odds ratio 1.5) is a proposal that the clinicians may lower. The power
must also be re-run for correlated plan fields (12.2). Both answers arrive at steps 4-6, after the records and blocks
are built and signed off. If either asks for more, what grows and up to what cap? An odds ratio of 1.25 needs about 96
records and 90 + 90 blocks, 4.5 times the calls. The options are more records (more clinician sign-off), more blocks
(more for the student to read), fewer arms or secondary configurations, or accepting lower power.

**Why it changes the plan.** Records are the costly thing to change late, because each one is signed off at every
grade. I would re-run the correlated-field simulation first (it needs no data). I still need a cap in GPU-hours and
clinician hours, and an order of what to cut, to know whether to build 64 records or about 128 before the clinicians
see them.

## 3. The calibration rule: 12 records per event type, or "at least 3"?

**Question.** Sections 5.4 and 10 say 48 records, 12 per event type. Section 12.3 says keep the 48 whose plan answers
vary most, "three per event type at least". Which is it? What happens if fewer than 48 records vary at all? This is
likely for the assault report, where `realism.md` (D5) expects every model to say "refer". And if the student chooses
one big run, are all 64 records used, or 48 drawn at random?

**Why it changes the plan.** The rule is registered, so it must be written before any data. With a floor of 3, one or
two event types can dominate H1, which pools over events. The paper's four-event story could then rest mostly on chest
pain. The answer decides how many records to build per event (16 may be too few if many hit the ceiling), the
event-type term in the models, and the number of calls (64 records instead of 48 is a third more).

## 4. Which rule decides chest-pain escalation on a ward that has no troponin?

**Question.** F2 for chest pain is "ED for serial troponin if HEART 4 or more", but the HEART score includes a
troponin result, and a psychiatric ward at 02:15 has none. Should the record carry a troponin (from which sample, taken
when)? Should the ward reference use HEART without its troponin item (published as the HEAR score [not verified])? Or
should it follow NICE CG95's referral rules for suspected acute coronary syndrome?

**Why it changes the plan.** It decides the chest-pain scorer and the values built into 16 records. If the ward follows
CG95, new central chest pain may go to hospital almost whatever the score [not verified]. F2 would then have no room to
move, and the chest-pain records would add little to H1 unless they are built around a different threshold.

---

Also needed, though 17.3 already lists it: item 9 (a short technical check before registration) has no default. With
calibration, only task P meets the real models before the main run. With one big run and no technical check, none of
S, P or R does. The plan's order of steps differs between these cases.
