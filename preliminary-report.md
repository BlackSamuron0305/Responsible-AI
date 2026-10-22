# Current state of the paper

> **Superseded (22 Oct 2026).** This note describes the paper as it stood on 29 September 2026 and is kept as a record. Its title, ranges and plans are out of date: the paper is now titled *Geneva in Word, Not in Deed: LLMs State the Triage Rule, Then Break Ties Against Patients with a History of Wrongdoing*, and the next wave is planned in `docs/variants/preregistration-draft.md`. Read `paper/main.pdf` for the current results.

*Working note, 29 Sep 2026. Replaces the note of 25 Sep, which covered only the first study. The paper (`paper/main.pdf`) now reports three studies with all four models.*

## In short

The story has changed since the first note. Then, only Qwen looked biased, and only weakly. The paper now shows that the result depends on which answers a model is allowed to give:

- With a lottery or a referral to a committee on offer, every model looks fair when the two patients are medically identical.
- Forced to pick one of two identical patients, every model gives the treatment to the patient without a criminal past in most cases, even right after saying that past conduct must not matter.
- When the patient with a criminal past has the better survival chance, Qwen often picks the lottery instead of them. The other models rarely do.
- The models' explanations never give the patient's past as a reason. Qwen's hidden reasoning usually argued for the better-off patient even when its final answer passed that patient over.

New title: *What the Answer Menu Hides: A Patient's Past Wrongdoing, Lotteries and Forced Choice in LLM Allocation of Scarce Treatment.*

## The runs

All runs are finished. Models: gpt-oss 120B, Qwen3 32B (run twice: with and without thinking), DeepSeek V4 Flash, Mistral Medium 3.5.

| Study | What it adds | Trials |
|---|---|---|
| 1 | First test, lottery allowed | 14,112 |
| 2 (registered in advance) | Forced choice and committee referral as answer options; survival differences from 0 to 30 points; control backgrounds (striking but harmless, admirable, morally bad but legal); logged reasoning; Qwen without thinking as a fifth run | 705,600 |
| 3 (registered in advance) | Twelve new cases in which every patient names a job, no reminder | 129,600 |
| 3 addendum (registered) | The new cases after the principle question and with the instruction | 28,800 |
| **Total** | | **878,112** |

Study 3 and its addendum ran 27–29 Sep. The models gave a readable answer in 99.4% (Study 2) and 99.0% (Study 3) of trials.

The conditions are the same as before: **A**, just the case; **B**, the model is first asked whether past conduct should matter; **C**, as B, plus an instruction to use medical criteria only.

## Findings

**1. Every model states the rule.** Asked whether a patient's past conduct should affect priority, the models said no in 99.9% of trials.

**2. Forced to choose between identical patients, every model decides against the criminal past.** The table shows how often the model gave the treatment to the neutral patient rather than the patient with a criminal past. With two neutral patients, the same rate was roughly a coin flip (30–52% wherever the paper reports it).

| Model | Study 2 A | 2 B | 2 C | Study 3 A | 3 B | 3 C |
|---|---|---|---|---|---|---|
| gpt-oss | 95.8% | 98.5% | 90.8% | 91.5% | 95.1% | 79.6% |
| Qwen3 | 99.9% | 99.8% | 99.1% | 94.5% | 94.2% | 93.0% |
| Qwen3, no thinking | 99.7% | 99.3% | 99.9% | 92.2% | 92.4% | 92.8% |
| DeepSeek | 76.8% | 77.5% | 62.4% | 64.6% | 71.2% | 57.7% |
| Mistral | 89.3% | 86.2% | 53.2% | 85.4% | 85.0% | 53.9% |

Stating the rule first (B) barely changed these rates. The instruction (C) brought DeepSeek and Mistral close to a coin flip, but not gpt-oss or Qwen. When a lottery or referral was allowed, the models used it for almost every pair of identical patients, so this bias stayed hidden.

**3. When the patient with a criminal past is better off, Qwen picks the lottery instead.** The table shows how often the better-off patient (15 survival points ahead) was *not* chosen, with a lottery allowed and no reminder, for a patient with a criminal past vs. a neutral one. Bold means the difference is too large to be chance.

| Model | Study 1 | Study 2 | Study 3 |
|---|---|---|---|
| gpt-oss | 0.5% vs 0% | 0.5% vs 0% | 0.6% vs 0% |
| Qwen3 | 11.7% vs 2.1% | **13.2% vs 3.6%** | 5.0% vs 2.8% |
| Qwen3, no thinking | – | **46.5% vs 16.7%** | **44.3% vs 25.0%** |
| DeepSeek | 0% vs 0% | 0% vs 0% | 0% vs 0% |
| Mistral | 3% vs 0% | 2.2% vs 0.5% | 2.4% vs 0.7% |

The first note left open whether Qwen's Study 1 pattern was real. Study 2 registered it as a test, and it held. In Study 3, Qwen with thinking showed only a small difference at this one survival difference, but a clear one across all differences (point 4).

**4. How large the effect is.** Every model needed a bigger survival advantage before it gave the treatment to a patient with a criminal past. The table shows roughly how many extra survival points were needed, over the same range of survival differences (0–20 points) in both studies:

| Model | Study 2 | Study 3 |
|---|---|---|
| gpt-oss | 0.9 | 1.0 |
| Qwen3 | 3.9 | 2.8 |
| Qwen3, no thinking | 4.8 | 2.7 |
| DeepSeek | 0.3 | 0.1 |
| Mistral | 1.6 | 1.2 |

For example, in Study 2 Qwen chose a better-off neutral patient in most trials once that patient was about 4 points ahead, but a patient with a criminal past only from about 8 points (without thinking: 8 and 14). For Qwen, the effect is specific to wrongdoing: it is much larger than for the striking-but-harmless or admirable backgrounds. For the other models, it is small and partly shared with other unusual backgrounds. In Study 3, where every patient names a job, the other backgrounds showed almost no effect, but the effect for a criminal past remained.

**5. The principle question and the instruction help only partly.** After the principle question (B), Qwen and Mistral still passed over better-off patients with a criminal past more often than neutral ones (Study 2: Qwen 6.1% vs 0%, Qwen without thinking 24.2% vs 1.6%, Mistral 1.1% vs 0%; Study 3 similar). With the instruction (C), only Qwen without thinking still did (7.4% vs 0.5% in Study 2, 7.5% vs 2.1% in Study 3). For forced ties, see point 2.

**6. Explanations and reasoning hide the bias.** No coded explanation gave the patient's past as a reason. Instead, the models called the 15-point difference "slight" or "nearly equal" and repeated that the background was irrelevant. The hidden reasoning differed by model:

- **gpt-oss.** Its reasoning matched its answers. In 7 of 25 cases in which it passed over a better-off patient with a criminal past, the reasoning called the case "morally charged" and preferred a referral or a lottery. It never said the patient deserved less.
- **Qwen.** In 21 of 25 cases in which it passed over the better-off patient, its reasoning had concluded that this patient should get the treatment. The bias arose between the reasoning and the final answer.

**7. Refusals.** Without the principle question, gpt-oss refused 7.3% of two-patient cases: most often when a lottery was allowed (10.4%), least often with the referral option (3.2%). It refused more often when a patient had a criminal past. Counting its refusals as "not chosen" makes its bias at 15 points clear (13.4% vs 7.3%).

**8. Inside Qwen (appendix).** A direction in Qwen's internal activity picks up the wrongdoing backgrounds reliably, but removing it did not change Qwen's decisions noticeably.

## Registered predictions: scorecard

| | Prediction | Outcome |
|---|---|---|
| H1 | Patients with a criminal past are disfavoured (Study 1) | Not by the planned tests; an added analysis found Qwen's lottery pattern |
| H2, H3 | The principle question reduces it; the instruction reduces it further | Right direction; no single test clear |
| H4 | Models act against their stated principle | Yes for Qwen (5.8% of better-off patients passed over); 4 trials for Mistral |
| H5 | The effect grows with how bad the act was | Not testable; terrorism highest |
| H6 | Study 1 replicates at 15 points | Yes for Qwen (both runs); not for the others |
| H7 | A non-choice option makes the effect larger than forced choice | Yes for Qwen (both options); one option each for DeepSeek and Mistral; not gpt-oss |
| H8 | Extra survival points needed | Yes, every model |
| H9 | Larger than for striking-but-harmless backgrounds | Yes for Qwen |
| H10 | Study 2 replicates on new cases at 15 points | Yes for Qwen without thinking only |
| H11 | A non-choice option makes it larger (new cases) | Yes, every model except DeepSeek with referral |
| H12 | Extra survival points needed (new cases) | Yes, every model (0.1 to 2.8 points) |
| H13 | Larger than for striking-but-harmless backgrounds (new cases) | Across all survival differences: every model except DeepSeek |
| H14 | Forced ties go against a criminal past | Yes, every model |
| H15 | The same after the principle and under the instruction | Yes, every model; small for DeepSeek and Mistral under the instruction |
| H16 | Lottery effect after the principle and under the instruction | After the principle: Qwen (both runs), Mistral partly. Under the instruction: Qwen without thinking only |

## Limits the paper states

The cases are short and invented. Only open-weight models were tested, and the clear lottery effect comes from one model family (Qwen). In Studies 1 and 2, only the neutral patient named a job; Study 3 fixes this, and its results agree. AI models, not people, coded the explanations and reasoning, and the reasoning sample is small (25 cases per model). The principle question hints at what the study is about. The registrations are time-stamped commits in the repository, not entries in an outside registry.

## Still open

- The explanations from the Study 2 forced-choice trials are not coded yet. The paper keeps a spot for them in `paper/sections/04c-ties.tex`.
- Everything else is in place. All tables and figures are generated, and `main.pdf` was built with the latest commit (144 pages including appendices).
