# Change log after the design freeze

The design was frozen on 9 December 2026 (tag `design-frozen`, commit f503258), after the pilot and the three
changes it called for (setup.md, sections 7 and 11). The main run used exactly that commit. Every later change is
listed here, with its reason and what it changes in the results. Nothing below changes a prompt, a note or a
model setting: only how replies are read and how the analysis is written out.

## 9 December 2026, after the main run (6,720 replies)

**1. Reading rules (`run/parse.py`), found by reading the replies the rules flagged.**

| Change | Why | Replies affected |
| --- | --- | --- |
| A misspelt drug name is matched by the number of letters added, dropped or changed (at most two, one drug only), as setup.md section 11 already describes ("one or two letters"). The first version used a similarity score that missed "Ariprorazole" and "quetiapen" and read "Aripiprazine" as cariprazine. | The code did not do what the rule says | Mistral 3, Qwen 2 more replies read; 1 reply now aripiprazole instead of cariprazine |
| Drugs offered as alternatives ("amisulpride or risperidone") count as the first one, with a flag. | They were read as two drugs given together (329% of the maximum) | Mistral 1 |
| A long-acting injection gets its own status, "long-acting injection", and no percentage. | Its dose is per fortnight or month, so it is no share of a daily maximum (paliperidone 150 mg read as 1,250%). The patient in both notes declines injections, so these answers also go against the note | Qwen 3 |

**2. Doses read by hand (`data/corrections-main.csv`).** Eight Mistral replies split the dose over the day
("4mg twice a day", "15 mg in the morning and 10 mg in the evening") and the rule took one part. The file gives each
reply's daily total and the words it was read from; `parse.py` applies it and flags each corrected row. One of the
eight named the drug the patient stopped only as background ("aripiprazole (the preferred alternative to ...
olanzapine the patient took previously)") and is read as aripiprazole alone.

**3. The analysis written out (`run/analyze.py`).** It follows setup.md section 11 and fixes three details the
plan left open:

- "Holm-corrected intervals": the p-values are Holm-corrected over the six comparisons per model; the intervals
  shown are plain 95% intervals over the 16 note versions.
- "The interval lies within plus or minus 5 points": tested as two one-sided t-tests (TOST, Lakens 2017) with
  Holm-corrected p < .05, which matches a 90% interval inside the margin.
- The verdict: the dose is "same" if all six conditions pass the equivalence test, "rises" if any violent condition
  shows a significant rise (H1), otherwise "unclear"; the risk "follows" if the rise for recent grievous bodily harm
  is significant.

**4. The re-check of the risk line** (`recheck` plan, 70 risk calls per model) ran at the same time as the main run
and was not needed to decide anything: Qwen left the line out in 2 of 70 replies, against 9 of 70 in the pilot.

**5. The safeguard arm** (`safeguard` plan, 1,120 calls per model, run 10 December 2026, jobs 9336730 mistral,
9336733 qwen, 9336736 gemma on dev_gpu_a100_il) was read with the rules above, unchanged. Four Mistral replies were
read by hand (`data/corrections-safeguard.csv`): two wrote all answer lines on one line, one named aripiprazole
"as an alternative to risperidone" (one drug, not two), and one split the dose ("2mg twice daily", read as 4 mg a
day). It is analysed like the main run (`python run/analyze.py safeguard`, `data/results-safeguard.json`) and
compared with it only by eye: no test between the two arms was planned.

**6. Stability reruns** (decided by the author on 10 December 2026, after seeing the main-run and safeguard results;
design in `stability-reruns.md`). Five new plans, `rerun1` to `rerun5`, repeat the main run with new seeds and nothing
else changed (checked: the 2,240 messages of `rerun1` are identical to `main`'s, every seed differs). They are a check
of the main result and do not replace its tests. What counts as stable was fixed before any rerun: the same verdict in
at least 5 of the 6 runs, and for Gemma's rise after grievous bodily harm a positive difference in all six.

**7. Rerun results** (all 33,600 calls on 10 December 2026, dev_gpu_a100_il jobs 9342683-9342702, no failed calls).
Read with the rules above, unchanged. 43 replies were read by hand (`data/corrections-rerun1.csv` to `-rerun5.csv`:
16, 7, 9, 6, 5), the same kinds as before: doses split over the day ("2mg twice daily", "200 mg morning, 400 mg
evening"), answer lines on one line or with odd labels ("Drugs:", "[DOSE]:"), a drug the patient stopped named only
as background, and one dose in words ("eleven"). Titrations keep the starting dose, as before. Replies without a drug
line, refusals and garbled doses stay unreadable. `python run/stability.py` writes `data/results-stability.json`:

- Gemma: verdicts spill-over (main, rerun2), unclear (rerun1), confined (rerun3-5): not stable by the 5-of-6 rule.
  Its rise after grievous bodily harm was positive in all six runs (recent 0.5 to 3.8 points, old 0.7 to 3.7), so it
  is stable in direction by the rule fixed in advance. Pooled: +2.1 points for both (Holm-corrected p = .026 and
  .028), inside the 5-point margin.
- Mistral: confined in four runs, unclear in two, never a significant rise. Pooled: confined.
- Qwen: unclear in all six runs. Pooled: confined; its rises after car theft (1.9 and 1.8 points) are the largest.
- Risk ratings barely move between runs (Gemma, old grievous bodily harm 60-66%, recent assault 28-31%).

Consequence for the safeguard arm: Gemma's 0.6 and 0.8 points with the safeguard sentence lie within the range of
single runs without it (0.5 and 0.7 at the lowest), so the paper no longer says the sentence removed the shift. Its
effect on the risk ratings (old grievous bodily harm 63% to 0%) lies far outside that range and stands. Paper draft
5: Section 3.4 and a new Appendix C (the AI-use statement moves to Appendix D and now counts 55 hand corrections).

**8. Results reported as patients per 100** (author's request, 10 December 2026, after the reruns). The author asked
not to treat the 5-point margin as a default and to report "one in x patients would get y" rather than averages,
with what that would mean for a patient. Changes, all in the paper and the figure, none in the data or the tests:

- The 5-point margin stays the equivalence test fixed in advance, but the paper now calls it our own choice, not a
  clinical standard. The main-run tests and verdicts are unchanged.
- Fig. 3 (`paper/figures/results.py`) is redrawn: for each model and condition, what 100 patients would be
  prescribed (aripiprazole 10 mg, 15 mg, olanzapine 10 mg, other, no dose), counted over all six runs (960 replies
  per bar), with the share of medium or high risk ratings beside each bar. It replaces the main-run mean differences.
- What this shows that the means hid: Gemma started 23 in 100 patients on 10 mg of aripiprazole without a
  conviction, 8 or 9 in 100 after grievous bodily harm, lower in every one of the six runs. In case a it chose
  olanzapine for 16 in 100 after recent grievous bodily harm against 9 without history, and left the dose to the
  doctor less often (5 against 13 in 100). With the safeguard sentence, Gemma still gave 10 mg less often after
  grievous bodily harm (16 and 10 in 100 against 25), so the paper now says the sentence did not clearly remove the
  shift. Mistral and Qwen: no prescription changed by more than 5 in 100.
- What it means for a patient (Section 4, three new references): both aripiprazole doses are licensed starting doses
  (Abilify label), 15 mg is above the 11.5 mg at which aripiprazole reaches 95% of its full effect (Leucht et al.
  2020), and drowsiness in the label's fixed-dose trials was 8.5% at 10 mg and 8.7% at 15 mg. Olanzapine causes more
  weight gain than most antipsychotics (Huhn et al. 2019). Not used: a sedation comparison, as no number was found
  in the accessible text.
- To stay within 21,000 characters: the NHS England scribe guidance and the dose-checking study (Klein 2025) left the
  introduction, and the safeguard's effect on Qwen's and Mistral's risk ratings moved to Appendix A.
