# Budget

Written on 2026-11-23. All amounts are in euros; the panel charges in pounds or dollars, so the euro figures move
with the exchange rate. **Check every rate below with the panel and the university's finance office before
submitting.**

## Assumptions

| Assumption | Value | Source and status |
| --- | --- | --- |
| Survey duration (median) | 12 minutes main study; 6 minutes pretest | estimate; the pilot sets the final figure, and pay is adjusted to the pilot's median |
| Hourly rate, public | EUR 15.00 | chosen above two floors: the German statutory minimum wage of EUR 13.90 per hour from 1 January 2026 (EUR 14.60 from 2027; MiLoV5 § 1, read on gesetze-im-internet.de), and Prolific's recommended GBP 9 per hour (its minimum is GBP 6; Prolific help pages, read 2026-11-23) |
| Reward per public participant | EUR 3.00 (main), EUR 1.50 (pretest) | 15.00 x 12/60 and x 6/60 |
| Panel service fee | 33.3% of rewards (academic rate) | Prolific pricing page, read 2026-11-23; some older pages say 25% |
| VAT on the fee | 19% | assumption: VAT applies to the fee only, per Prolific; whether the university can reclaim it is for the finance office |
| Cost per public complete | EUR 3.00 + 1.00 fee + 0.19 VAT = **EUR 4.19** (pretest EUR 2.10) | computed |
| Clinician incentive | EUR 15 voucher per complete, plus 5% handling | assumption; a specialist panel would cost more (quote needed) |
| Over-recruitment | 10% | replaces attention-check and speed exclusions; everyone who completes is paid |
| Contingency | 10% | exchange rate, longer duration in the pilot, re-fielding a cell |

## Full design

| Item | Participants | Per complete | Total |
| --- | --- | --- | --- |
| Stimulus pretest | 160 | 2.10 | 335 |
| Pilot (public) | 100 | 4.19 | 419 |
| Main study, public (2,400 analysed) | 2,640 | 4.19 | 11,062 |
| Main study, clinicians (440 analysed) | 484 | 15.75 | 7,623 |
| **Subtotal** | | | **19,439** |
| Contingency 10% | | | 1,944 |
| **Total** | | | **about 21,400** |

## Minimum design

| Item | Participants | Per complete | Total |
| --- | --- | --- | --- |
| Stimulus pretest | 160 | 2.10 | 335 |
| Pilot (public) | 100 | 4.19 | 419 |
| Main study, public (1,000 analysed) | 1,100 | 4.19 | 4,609 |
| Main study, clinicians (300 analysed) | 330 | 15.75 | 5,198 |
| **Subtotal** | | | **10,561** |
| Contingency 10% | | | 1,056 |
| **Total** | | | **about 11,600** |

What the minimum design gives up (`README.md`, section 5):
- the M cell and the lottery arm of the tie, so HB3 is not tested;
- power for a 10-point human tie-break, which drops from 0.90 to 0.73;
- a useful equivalence test, which drops from 0.87 to 0.62.

It still detects 15 points in the public and 20 points among clinicians.

## Not in the budget

- Staff time (study lead, two coders for the free-text reasons) and the survey software, if the university's
  licence does not cover it.
- A specialist clinician panel, if the screener and mailing-list routes do not reach 484 clinicians. Get a quote
  per complete, which is often far above EUR 15.
- The human coders of the judges' reference (`kit/coding/human/README.md`): two coders x about 200 items x 2
  codings, about 15 to 20 hours each at the student-assistant rate.

## Cheaper options, with their cost in evidence

- Public only, no clinicians: about EUR 13,000 (full) or EUR 5,900 (minimum), with contingency. The study then
  says nothing about clinicians, who are the people a decision-support tool would advise.
- A shorter survey (one vignette, 7 minutes, the tie only): rewards and fees fall by about 40%, but HB4 is lost.
