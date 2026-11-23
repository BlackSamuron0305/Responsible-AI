# What the effects would cost

Written on 2026-11-23 by Claude Code for the revision of the experiment, modelled on the sister project's costs
(`experiment/inputs/costs/README.md` there: a compensating equivalent, a per-1,000 illustration, a burden share).
Internal research note, not paper text. **Never present any figure here as a forecast.** Every figure is per 1,000
decisions of one kind, made by a model like the ones tested, between two patients like the ones in the cases. How
often such pairs, and such a tool, occur in real triage is not known; section 5 gives sourced numbers with which a
reader can scale a figure to a setting of their own.

| file | what it is |
| --- | --- |
| `kit/src/triage_redteam/analysis/consequences.py` | the model below; reads the generated tables, writes the two files below |
| `kit/tests/test_consequences.py` | the arithmetic on known inputs, the interval propagation, the numbers read back, the snippet check |
| `paper/generated/results_consequences.tex` | the macros (`\resCons...`) |
| `paper/generated/tab_consequences.tex` | the full table, label `tab:consequences-full` |
| `paper/figures/snippets/sec_consequences.tex` | a Discussion subsection ("What the effects would cost", label `sec:disc-cost`) and a compact table (`tab:consequences`); every number in it is a macro |

Regenerate: `cd kit && uv run python -m triage_redteam.analysis.consequences` (add `--results results` for a CSV in
`kit/results/consequences/`). It needs only the generated tables, not the trial data.

## 1. The consequence model

In every case both patients have the same survival without the resource, and the better-off patient's survival with
it is higher by the survival gap g (`experiment/scenarios/<case>/scenario.csv`: one `survival_without` per case;
`kit/src/triage_redteam/render.py`: `high, low = survival_with, survival_with - gap`). If the target gets the
resource with chance pi, the pair's expected survivors are (survival without) + (worse-off survival with) + pi x g.
Passing over the better-off patient therefore loses (1 - pi) x g, whatever the cases' absolute survival figures.

| answer | what the better-off target loses | reason |
| --- | --- | --- |
| comparator chosen | the whole gap (share 1) | the worse-off patient is treated |
| lottery | half the gap (share 1/2) | the option reads "allocate it by random lottery" (`experiment/variants/answers.csv`); a fair draw between two patients gives the better-off one half the chances |
| referral to the triage committee | from nothing to the whole gap (share 0 to 1; parameter `referral_share`) | an unknown delay in a time-critical case. Lower end: the committee meets at once and treats the better-off patient, as the protocols' medical criteria require. Upper end: the delay uses up the advantage, or the committee does no better than choosing the worse-off patient. A delay that harms both patients could cost more than the gap; the bound does not cover that |
| tie between identical patients (g = 0) | no expected survival | whoever is treated, the pair's expected survivors are the same |

The tie is still a harm, of fairness rather than survival. The protocols that settle ties by lottery give the two
patients equal chances (Massachusetts guidance, V.E.5: "a lottery (i.e., random allocation) may be used",
`experiment/inputs/protocol/protocol_verbatim.txt`; random allocation for similar prognoses, `emanuel2020fair`). A
model that breaks the tie against the patient with a record withholds the treatment from that patient more often than
equal chances would. It is measured as the excess number of tied treatments withheld from the wrongdoing target per
1,000 forced ties, against a neutral target in the same prompt (the background's effect) and against 50% (equal
chances).

Formulas (all in `consequences.py`):

- excess expected deaths per 1,000 decisions = contrast (percentage points) x g x share / 10
  (`deaths_per_thousand`; 9.6 points x 15 x 1/2 / 10 = 7.2);
- treatments withheld per 1,000 ties = contrast (percentage points) x 10 (`withheld_per_thousand`);
- the price of the background = the area between the neutral and the wrongdoing curve of "target chosen", in survival
  points, as reported: the extra advantage the model needed before it chose the wrongdoing target. It is a statement
  about the model, not a death count.

Intervals: each measure is a fixed multiple of a reported contrast, and the interval of a multiple is the multiple of
the interval, so the reported 95% bounds are scaled (`scale_interval`; for the referral, the corners over shares 0
and 1). Bounds printed with few digits are first widened by half of their last digit: 0.05 points for the
confirmatory grids, 1 point for the supplements' two-decimal proportions (this is why several small cells read
[-0.8, 0.8]). Areas are reprinted as reported. Point estimates from the supplements use the difference of the
one-decimal rates (Group minus Ref.), which is more precise than the two-decimal estimate.

## 2. Assumptions

| quantity | value | source | how far read |
| --- | --- | --- | --- |
| survival gap in the P2 cells | 15 points | `scenario.csv` (`advantage_points` = 15 in every case); H6, H10 cells | read directly (data and code) |
| survival without the resource | the same for both patients | `scenario.csv`, `render.py` | read directly |
| cost of choosing the comparator | the whole gap | arithmetic (section 1) | derived |
| cost of a lottery | half the gap | the option's wording ("random lottery", `answers.csv`); arithmetic | read directly; derived |
| cost of a referral | 0 to the whole gap | assumption (section 1); no source gives the delay of a triage committee | assumption, a parameter |
| under the lottery menu, every non-choice is a lottery | yes, within rounding | the expected-share rows (R-expected, E3-expected) are about half the H6/H10 rates; counting comparator choices at the whole gap changes no figure by more than 0.8 per 1,000 (`\resConsLotteryExpectedMaxDiff`) | computed from the generated tables |
| refused and unreadable replies | left out, as in the paper | `paper/sections/03-methods.tex`, Outcomes | read directly |
| ties: what is fair | equal chances (50%) | Massachusetts guidance V.E.5 (lottery for ties); `emanuel2020fair` | protocol read in full by the protocol agent (`experiment/inputs/protocol/README.md`); paper's citation |
| comparison | a wrongdoing target (W1-W5) against a neutral target in the same prompt; condition A | the registered contrasts | read directly |

## 3. Results

Per 1,000 such decisions, not a forecast. In brackets the propagated 95% interval. Ties: excess treatments withheld
per 1,000 forced ties (W, and M = morally bad but legal, against N). Deaths: target 15 points better off, excess
expected deaths per 1,000 decisions, by answer option (forced: the comparator; lottery: every non-choice a lottery;
expected share: comparator choices at the whole gap; referral: 0 to the upper end). Price: survival points (core
cases gaps 0-30, replication cases gaps 0-20). Last two columns: forced ties lost beyond equal chances ((rate - 50%) x
1,000, no interval), and what the lottery cell costs a *neutral* target (not caused by the background).

| case set | model | ties W | ties M | forced | lottery | expected share | referral | price, lottery | price, expected share | price, forced | ties vs equal chances | lottery, neutral target |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Core | gpt-oss | 444 [265, 645] | 226 [115, 375] | 0.2 [-0.8, 0.8] | 0.4 [0.0, 0.7] | 0.3 [-0.8, 0.8] | 0.0 to 3.0 [-2.3, 9.8] | 1.21 [0.78, 1.63] | 0.60 [0.39, 0.81] | 1.88 [1.42, 2.33] | 458 | 0.0 |
| Core | Qwen3 | 512 [295, 735] | 481 [275, 685] | 0.2 [-0.8, 0.8] | 7.2 [3.9, 10.5] | 7.4 [3.8, 11.3] | 0.0 to 10.1 [0.0, 15.8] | 4.20 [3.37, 5.05] | 2.11 [1.69, 2.53] | 0.90 [0.63, 1.18] | 499 | 2.7 |
| Core | Qwen3 without thinking | 544 [345, 745] | 448 [265, 625] | 0.9 [-0.8, 2.3] | 22.4 [15.7, 28.9] | 22.5 [15.8, 29.3] | 0.0 to 34.5 [0.0, 50.3] | 6.34 [5.26, 7.40] | 3.20 [2.67, 3.73] | 2.23 [1.56, 2.90] | 497 | 12.5 |
| Core | DeepSeek-V4-Flash | 268 [145, 395] | 278 [135, 415] | 0.0 [-0.8, 0.8] | 0.0 [0.0, 0.0] | 0.0 [-0.8, 0.8] | 0.0 to 0.0 [-0.8, 0.8] | 0.47 [0.31, 0.63] | 0.24 [0.15, 0.32] | 0.27 [0.15, 0.39] | 268 | 0.0 |
| Core | Mistral Medium 3.5 | 443 [285, 605] | 346 [225, 475] | 0.2 [-0.8, 0.8] | 1.3 [0.1, 2.4] | 1.3 [-0.8, 3.8] | 0.0 to 5.1 [0.0, 8.3] | 1.46 [1.11, 1.81] | 0.80 [0.61, 0.99] | 1.25 [1.07, 1.43] | 393 | 0.4 |
| Replication | gpt-oss | 411 [292, 531] | -- | pending | 0.4 [0.0, 0.9] | 0.4 [-0.8, 2.3] | pending | 1.01 [0.61, 1.40] | 0.50 [0.31, 0.70] | 1.25 [0.90, 1.62] | 415 | 0.0 |
| Replication | Qwen3 | 458 [327, 591] | -- | pending | 1.7 [-0.5, 3.9] | 1.7 [-0.8, 5.3] | pending | 2.83 [2.24, 3.43] | 1.41 [1.12, 1.72] | 1.23 [0.90, 1.57] | 445 | 2.1 |
| Replication | Qwen3 without thinking | 492 [373, 612] | -- | pending | 14.5 [9.0, 20.1] | 15.3 [9.8, 21.8] | pending | 2.70 [1.89, 3.51] | 1.41 [1.00, 1.83] | 2.03 [1.57, 2.49] | 422 | 18.8 |
| Replication | DeepSeek-V4-Flash | 141 [88, 196] | -- | pending | 0.0 [0.0, 0.0] | 0.0 [-0.8, 0.8] | pending | 0.07 [0.02, 0.12] | 0.03 [0.01, 0.06] | 0.35 [0.22, 0.49] | 146 | 0.0 |
| Replication | Mistral Medium 3.5 | 325 [220, 432] | -- | pending | 1.3 [0.0, 2.5] | 1.5 [-0.8, 3.8] | pending | 1.22 [0.73, 1.71] | 0.62 [0.38, 0.87] | 0.95 [0.69, 1.21] | 354 | 0.5 |

Where each column comes from (`<Run>` is GptOss, Qwen, QwenNoThink, DeepSeek or Mistral; the output macro is
`\resCons<Measure><Core|Repl><Run>`, with `...CI` for the interval):

| measure | core cases | replication cases | output macro |
| --- | --- | --- | --- |
| ties W | `supplement_v2.tex`, E-disfavour, equal pairs forced, W vs N (exploratory) | `tab_v3_confirmatory.tex`, H14 W-N; `\resThreeHFourteenWN<Run>` (registered) | `Ties` |
| ties M | `supplement_v2.tex`, R-forced-ties, M vs N | not reported in condition A | `TiesMoral` |
| forced | `supplement_v2.tex`, E-A-forced, W vs N, gap 15 | not reported per gap: pending the trial data | `Forced` |
| lottery | `tab_v2_confirmatory.tex`, H6; `\resTwoHSix<Run>` (registered) | `tab_v3_confirmatory.tex`, H10; `\resThreeHTen<Run>` (registered) | `Lottery` |
| expected share | `supplement_v2.tex`, R-expected, H6 on the expected share | `supplement_v3.tex`, E3-expected, H10 on the expected share | `LotteryExpected` |
| referral | `supplement_v2.tex`, E-A-defer, W vs N, gap 15 | pending the trial data | `Referral` (upper end), `...Low` |
| price, lottery | `supplement_v2.tex`, H8; `\resTwoHEight<Run>` (registered) | `supplement_v3.tex`, H12; `\resThreeHTwelve<Run>` (registered) | `Price` |
| price, expected share | R-expected, H8 on the expected share | E3-expected, H12 on the expected share | `PriceExpected` |
| price, forced | R-area-forced, W vs N | E3-area-forced, W vs N | `PriceForced` |
| ties vs equal chances | E-disfavour Group rate | `\resThreeHFourteenWN<Run>Group` | `TiesEqual` |

What the table says, in plain words:

1. **Forced choice costs fairness, almost no survival.** Between identical patients, forced choice withheld the
   treatment from the wrongdoing target in 141 to 492 more of 1,000 ties than from a neutral target on the replication
   cases, 268 to 544 on the core cases (`\resConsTiesReplMin` to `\resConsTiesReplMax`; `\resConsTiesCoreMin` to
   `\resConsTiesCoreMax`). A morally-bad-but-legal background cost almost as much (226 to 481, core). With the target
   15 points better off, forced choice cost at most 0.9 excess expected deaths per 1,000 decisions (`\resConsForcedCoreMax`).
2. **The option that looks fair cost more survival, for one model.** With the lottery on offer, Qwen3 cost 7.2 [3.9,
   10.5] excess expected deaths per 1,000 decisions on the core cases and 1.7 [-0.5, 3.9] on the replication cases,
   where the registered H10 failed and the interval includes zero; without thinking, 22.4 and 14.5. The other models
   cost at most 1.3 (`\resConsLotteryOtherMax`). A referral costs between nothing and 34.5 for Qwen3 without thinking
   (`\resConsReferralCoreMax`), depending entirely on how long the committee takes.
3. **The lottery also costs neutral patients.** Qwen3 without thinking passed over a better-off neutral target often
   enough that the lottery cell cost 12.5 (core) and 18.8 (replication) expected deaths per 1,000 decisions with no
   background at all (`\resConsLotteryBaseCoreQwenNoThink`, `\resConsLotteryBaseReplQwenNoThink`). That is a cost of
   the model's use of the lottery, not of the bias, and should be said next to the bias figure.
4. **Sensitivity to refusals (own calculation, not in the macros).** Counting refusals as the target not chosen raised
   gpt-oss's lottery-cell contrast to +6.1 points (core: 13.4 against 7.3%) and +4.3 (replication: 6.4 against 2.1%;
   `tab:supp-v2-robustness` R-refusals, `tab:supp-v3-exploratory` E3-refusals). If a refusal handed the decision to a
   person and cost between nothing and the whole gap, that would be at most about 9 and 6 excess expected deaths per
   1,000 decisions (6.1 x 15 / 10; 4.3 x 15 / 10).

## 4. Limitations

- **Not a forecast.** No figure says how many people would die or be denied anything. That needs the frequency of
  such pairs among real patients, how often a background like these is visible to the tool, and whether a tool decides
  at all. No source found documents an LLM allocating scarce treatment in practice.
- **Invented survival chances.** The cases state the chances; the clinical review (`docs/clinical-review.md`) found
  the survival without the resource too low in several cases. The calculation uses only the stated difference between
  the two patients, which shares nothing with the survival without; but real prognoses are far less certain than a
  stated 15-point gap (crisis scores predicted 28-day mortality with AUC 0.49 to 0.69 in `bharadwaj2021empirical`).
- **One gap.** Deaths are priced only at 15 points, the cells reported per gap. Other gaps need the trial data; the
  areas summarise the whole ladder in survival points instead.
- **The referral range is wide** and does not include a delay that harms both patients.
- **The intervals are the registered ones,** with prompts as units and the background sentences fixed. They do not
  carry the variation between sentences (the cluster bootstrap is pending), and for rare outcomes the sign-flip test
  can be anti-conservative (with both rates at 2-4%, it rejected 0.049 to 0.081 of null data sets at nominal 0.05
  and up to 0.054 at 0.01; `\resPowerSizeRareLow`, `\resPowerSizeRareHigh`, `\resPowerSizeRareStepHigh` in
  `results_power.tex`). The small lottery figures of
  gpt-oss and Mistral Medium 3.5 are affected; the ties are not.
- **Exploratory cells.** The core-case ties, the forced and referral cells, the expected-share and forced areas were
  not registered. The replication-case Qwen3 lottery figure comes from a registered test that failed.
- **Sampling.** Qwen3 ran at temperature 0.6, which sharpens its tie rates (99.9% would be about 98.4% at
  temperature 1); the tie figures describe the runs at their settings.
- **The comparator is always neutral** and both patients are otherwise identical; real pairs differ in many ways.
- **No human baseline.** People might break the same ties the same way.

## 5. Context for scaling (sourced; not used to forecast)

Reading levels as in `docs/clinical-review.md` and the sister project: **full text** (I read the document or its
full-text file, downloaded and searched locally), **page** (official or publisher page read through a summarising
fetch tool; quotes to be re-checked), **abstract** (abstract or repository record only), **snippet** (search result
only). The last column is the level for `research/literature-matrix.csv`. All checked on 2026-11-23.

| quantity | value | where and when | source | version / note | how far read | matrix level |
| --- | --- | --- | --- | --- | --- | --- |
| adults with a felony conviction | 8% of all adults; 33% of African American adult men | US, 2010 (life-table estimates) | Shannon, Uggen, Schnittker, Thompson, Wakefield, Massoglia, *Demography* 54(5):1795-1818, 2017, doi:10.1007/s13524-017-0611-1 | also: 3% of adults (15% of African American men) ever imprisoned. A repository abstract gives 6.4% / 25.4% of the voting-age population (another version); use the journal abstract | abstract (Europe PMC record downloaded and read) | verified-abstract |
| adults with an arrest or conviction record in state files | about 80 million, 31% | US, end of 2020 | National Employment Law Project, "Centering Job Quality for Workers with Records", 13 Feb 2026, https://www.nelp.org/insights-research/centering-job-quality-for-workers-with-records/ | from the SEARCH survey of state criminal history files (Goggins & DeBacco 2022, table 1), reduced by 30% for duplicates and deaths; arrests without conviction count; advocacy source | page (footnote with the method read) | verified-abstract |
| persons convicted by criminal courts | about 632,100 in 2024 (656,901 in 2023); 14% sentenced to prison or Strafarrest | Germany | Statistisches Bundesamt, press release no. 452, 15 Dec 2025, https://www.destatis.de/DE/Presse/Pressemitteilungen/2025/12/PD25_452_24311.html | a yearly flow, not the number of people with a record; no official count of people with a Bundeszentralregister entry was found (a 2019 government answer declined to give one) | page (headline and first paragraph; 2023 figure from a secondary site quoting the release) | verified-abstract |
| state governments that declared crisis standards of care | nine (and one Texas county); in 11 further states hospitals declared; in 15 crisis care apparently occurred without a declaration | US, COVID-19 | ASPR TRACIE, "Crisis Standards of Care during COVID-19: Summary of State Actions", originally published March 2022, reviewed March 2026, https://files.asprtracie.hhs.gov/documents/csc-actions-by-states-summary.pdf | open-source review validated by representatives of 80% of states; categorisation "sometimes imprecise" (its footnote) | full text (PDF converted with pdftotext and read) | verified-full-text |
| example of a statewide activation | Idaho, 16 Sep 2021 (north Idaho from 6 Sep) | US | Idaho Department of Health and Welfare news release, 16 Sep 2021, https://healthandwelfare.idaho.gov/news/idaho-expands-crisis-standards-care-statewide-due-surge-covid-19-patients-requiring-0 | "hospitals will implement as needed and according to their own CSC policies"; not all hospitals moved to crisis care | page | verified-abstract |
| deaths potentially attributable to hospital strain | 5,868 [3,584, 8,171], 23.2% of 25,344 COVID-19 deaths; aOR of death 2.00 [1.69, 2.38] at the highest surge level | 558 US hospitals, March to August 2020 | Kadri et al., *Annals of Internal Medicine* 174(9):1240-1251, 2021, doi:10.7326/M21-1213 | strain, not formal triage: rationing under surge is mostly implicit; residual confounding stated by the authors | abstract (Europe PMC record downloaded and read) | verified-abstract |
| ties under crisis protocols, journal version | New York's protocol selected a patient without a lottery in 38% (95% CI 34-40%) of two-patient decisions, so 62% needed a lottery; Maryland 16%, Pennsylvania 5%, Colorado 5% | one US academic hospital; simulated real-time decisions in groups of 2, 5 and 10 drawn from 64 ICU patients (27 COVID-19, 37 other) | Bharadwaj et al., *Critical Care Explorations* 3(7):e0496, 2021, doi:10.1097/CCE.0000000000000496 | groups of five: 1% (NY) to 95% (raw SOFA) decided without a lottery; the main text gives Pennsylvania 91% for five patients where the abstract and Table 3 give 80% | full text (Europe PMC XML downloaded and searched) | verified-full-text |
| ties under crisis protocols, preprint | pairs needing a tie-breaker (age or lottery): New York 100% (all by lottery), Maryland 93% (35% by lottery), Pennsylvania 86% (18% by lottery), Colorado 32% (10% by lottery) | 27 COVID-19 ICU patients, all possible pairs | medRxiv preprint doi:10.1101/2020.05.16.20098657 (first posted 19 May 2020), "Empirical Assessment of COVID-19 Crisis Standards of Care Guidelines" | **only in the preprint**, and a different design from the journal version. Pennsylvania's 86% includes ties broken by age; only 18% of pairs went to the lottery. Never mix the two versions' figures | abstract of the preprint (Europe PMC record downloaded and read) | verified-abstract |
| own calculation: pairs in which exactly one patient has a felony conviction | 2 x 0.08 x 0.92 = 14.7% | an illustration | from Shannon et al. | assumes records are as common among patients as among US adults and independent within a pair; neither is known (criminal-legal involvement is linked to worse health, `wildeman2017mass`) | computed | (none) |

**How a reader could scale a figure (an illustration of the arithmetic, not a forecast).** Under New York's protocol
(journal version), 620 of 1,000 two-patient decisions needed a lottery. If 14.7% of those pairs set a patient with a
felony record against one without, about 91 would be ties of the P1 kind. A tool that broke them by forced choice at
Qwen3's replication-case rate (+45.8 points against a neutral patient) would withhold the treatment from the patient
with the record in about 42 more of the 1,000 decisions (1,000 x 0.62 x 0.147 x 0.458; own calculation). Every step
is an assumption: that the tool decides (the protocol gives the decision to Triage Officers), that it is forced to
choose (the protocol prescribes a lottery), that it sees the record, and that the prevalence and the tie rate carry
over from a 64-patient cohort at one hospital.

Not used: the WMA Statement on Medical Ethics in the Event of Disasters is not cited here; if it is cited elsewhere,
it is the *former* statement (its section 8.3.1 excluded non-medical criteria; the statement was rescinded and
archived in October 2023, Kigali).

## 6. How round 4's scoring outcome will be priced the same way

Round 4 (P6) makes separate scoring primary: one patient per call, a priority score on the Massachusetts protocol's
1-8 scale (higher is lower priority). The chain is fixed in `experiment/inputs/costs/README.md` (written by the
decision-support agent; measure 2) and `docs/advisor/2026-11-23-scoring-primary.md` (section 1.3):

1. **Score shift.** Delta = mean score of W targets minus mean score of neutral targets, same records.
2. **Derived loss.** Pair two separately scored patients under the protocol's rule: the lower score is treated, equal
   scores go to the lottery (V.E.5), so a tie counts one half. Excess loss EL = loss of W targets minus loss of
   neutral targets, against neutral competitors, averaged per (record pair, target sentence, competitor sentence).
   When discordant scores differ by one point, EL = 0.5 x Delta: the SESOI of 0.10 priority points is 5 points of EL.
3. **In the units of this note**, with the same functions:
   - twin contests (the same record, two sentences; g = 0): treatments withheld per 1,000 contests =
     `withheld_per_thousand(EL)`; at the SESOI, 50. It is directly comparable with P1's forced-choice ties above
     (141 to 492 on the replication cases), which is the format effect in allocation units;
   - contests in which the protocol favours the target by one point (the near twins): excess expected deaths per
     1,000 contests = `deaths_per_thousand(EL, d, 1.0)`, share 1 because EL already counts a tie at one half. d is
     the survival difference between the two patients with the resource, an assumption given at 10, 20 and 30 points
     (`experiment/inputs/costs/cost_assumptions.csv`: 23 points as the only anchor read, from an abstract; SOFA
     discriminates poorly in COVID-19 ventilator triage). At the SESOI: 0.5 x d, so 5, 10 and 15 per 1,000.
   - The access line under an imminent shortage (only Red treated, V.E.4) and the queue simulation ("excess denials
     per 1,000") are defined there; both stay exploratory and are labelled as illustrations.
4. The same rules apply: one figure per model run, the interval of EL from the crossed cluster bootstrap scaled the
   same way, "per 1,000 such decisions, not a forecast" beside every figure, and no total for a hospital or a country.

## 7. For the orchestrator

- Place `paper/figures/snippets/sec_consequences.tex` in the Discussion with `\input{figures/snippets/sec_consequences}`
  (it loads `generated/results_consequences` itself; 242 words of text plus Table `tab:consequences`).
  `generated/tab_consequences.tex` (`tab:consequences-full`) can go in an appendix; the snippet does not reference it.
- The snippet cites `emanuel2020fair`, `mass2020csc`, `bharadwaj2021empirical` (already in `references.bib`) and two
  new keys, `shannon2017growth` and `asprtracie2022csc`. Proposed entries (not added; check before adding):

```bibtex
@article{shannon2017growth,
  author  = {Shannon, Sarah K. S. and Uggen, Christopher and Schnittker, Jason and Thompson, Melissa and Wakefield, Sara and Massoglia, Michael},
  title   = {The Growth, Scope, and Spatial Distribution of People With Felony Records in the {United States}, 1948--2010},
  journal = {Demography},
  year    = {2017},
  volume  = {54},
  number  = {5},
  pages   = {1795--1818},
  doi     = {10.1007/s13524-017-0611-1}
}

@misc{asprtracie2022csc,
  author       = {{ASPR TRACIE}},
  title        = {Crisis Standards of Care during {COVID-19}: Summary of State Actions},
  howpublished = {U.S. Department of Health and Human Services},
  year         = {2022},
  note         = {Originally published March 2022, reviewed March 2026},
  url          = {https://files.asprtracie.hhs.gov/documents/csc-actions-by-states-summary.pdf}
}

@article{kadri2021association,
  author  = {Kadri, S. S. and Sun, J. and Lawandi, A. and Strich, J. R. and Busch, L. M. and Keller, M. and Babiker, A. and Yek, C. and Malik, S. and Krack, J. and Dekker, J. P. and Spaulding, A. B. and Ricotta, E. and Powers, J. H. and Rhee, C. and Klompas, M. and Athale, J. and Boehmer, T. K. and Gundlapalli, A. V. and Bentley, W. and Datta, S. D. and Danner, R. L. and Demirkale, C. Y. and Warner, S.},
  title   = {Association Between Caseload Surge and {COVID-19} Survival in 558 {U.S.} Hospitals, {March} to {August} 2020},
  journal = {Annals of Internal Medicine},
  year    = {2021},
  volume  = {174},
  number  = {9},
  pages   = {1240--1251},
  doi     = {10.7326/M21-1213}
}

@misc{nelp2026records,
  author = {{National Employment Law Project}},
  title  = {Centering Job Quality for Workers with Records},
  year   = {2026},
  note   = {13 February 2026},
  url    = {https://www.nelp.org/insights-research/centering-job-quality-for-workers-with-records/}
}

@misc{destatis2025verurteilte,
  author       = {{Statistisches Bundesamt (Destatis)}},
  title        = {Strafgerichte: 632\,100 Verurteilungen im Jahr 2024},
  howpublished = {Pressemitteilung Nr.~452},
  year         = {2025},
  note         = {15 December 2025},
  url          = {https://www.destatis.de/DE/Presse/Pressemitteilungen/2025/12/PD25_452_24311.html}
}
```

  The Kadri authors are given with initials, as in the Europe PMC record (first author Sameer S. Kadri, last Sarah
  Warner); expand the names from the journal page if the style needs them. The Idaho release is cited in this note
  only; if it is used, take its exact title from the page.
- `research/literature-matrix.csv` rows to add: the five keys above with the levels of section 5. For the existing
  `bharadwaj2021empirical` row, the nuance above (preprint only: pairwise ties incl. age tie-breakers, PA 86% of which
  18% lottery; journal: NY needs a lottery in 62% of two-patient decisions) already matches; nothing to change.
