# Power for the final design: four recommendation lines on one form

2026-12-07. Script: `power_forms.py` (this folder). Raw results: `power_forms_results.csv`. Rerun from the kit:
`cd kit && uv run python ../docs/reviews/2026-12-07-psych/power_forms.py --sims 4000 --workers 28` (about 7 minutes
on 28 cores); `--report` reprints the tables. Builds on `power.md`. Design: spec draft 3, sections 3, 10, 12 and 13.
"Fields" in the tables are the four recommendation lines.

## 1. Recommendation

1. **H1 holds at 48 records x (60 + 60) blocks.** Lines that move together because they come from one answer cost at
   most 0.02 of power: 0.96-0.97 / 0.99-1.00 / 0.99-1.00 at base rates 10 / 30 / 50% (Holm's first step, OR 1.5).
2. **The weak point is now "equivalent in all four lines" at plus or minus 5 points.** A truly confined model gets the
   label only 0.71 of the time at a 30% base rate and 0.51 at 50% (alpha 0.01); 0.94 and 0.87 at alpha 0.05.
3. **Fix: 100 + 100 blocks for the recommendation task** (48 records): 0.93 and 0.87 at alpha 0.01. About 3,800 more
   calls per configuration if only that task gets the extra blocks.
4. **H2 is safe** (OR 3: 0.98 or more). **H3a per instruction (30 + 30) is weak:** halving an OR-3 effect is found
   0.19-0.53 of the time at alpha 0.01, a quarter at most 0.26; halving an OR-5 effect 0.47-0.91.
5. **SH and C (20 blocks each) against N:** the 95% interval is about +-0.2 on the log-odds scale (an odds ratio
   factor of 1.2-1.3); they can find an OR of about 1.4 and show "within 1.5", not finer differences.

## 2. What the results change in the design

- **Blocks (12.2, 12.4).** 60 + 60 is enough for H1, H2 and the pooled equivalence test. For the plus-or-minus-5-point
  test in every line at alpha 0.01 it is not (table "What +-5 points in every line takes"). Options, cheapest first:
  (a) 100 + 100 blocks (25 per grade) for task H only: 48 x 200 = 9,600 plan calls instead of 5,760, about 241,000
  calls for five configurations; (b) 100 + 100 for all main-arm tasks: about 279,000 plus calibration, under the
  300,000 cap with room for about one secondary configuration; (c) 64 records x (60 + 60): 0.90 / 0.79, about 295,000,
  at the cap; (d) keep 60 + 60 and test the per-line equivalence at alpha 0.05 (0.94 / 0.87, but 0.80 / 0.63 if blocks
  differ more, block SD 0.5). If blocks differ that much, only 64 or 80 records with 100 + 100 blocks hold 0.8 at
  both 30% and 50% base rates.
  The clinicians' margins decide this: at a 10% base rate plus or minus 5 points is easy (1.00), at 30-50% it is not.
- **Margin width.** Plus or minus 10 points is too wide to catch a real OR-1.5 effect confined to one line: at a 30%
  base rate that effect is about 9 points, so the model is labelled "confined" 0.86-0.87 of the time. Plus or minus
  5 points catches it (labelled confined 0.03; inconclusive 0.86).
- **"Blind" is hard to establish.** It needs L3 shown equivalent (here within OR 1.5): 0.48 of the time at alpha 0.01
  when records react alike to the history (slope SD 0.3), 0.02 when they differ a lot (0.8). A blind model then comes
  out "inconclusive", never as harmful. Either widen the registered L3 margin or say in the paper that "blind" will
  rarely be shown.
- **H3a (3.3).** With three instructions at 30 + 30, it can confirm only large losses (half or more of an OR-5
  effect; 0.69-0.91 at alpha 0.01 when the base rate is 30%). Register that as the target, or use two instructions at
  60 + 60 (about 4,800 more calls per configuration): halving OR 3 then 0.27-0.78, OR 5 0.61-0.99 at alpha 0.01.
  At Holm's first step over 3 instructions x 5 models (0.0033) every figure is lower (third number in the table).
- **Analysis (13).** Keep the call-level random intercept that draft 3 added. Without it the mixed model would count
  four lines of one answer as four independent answers, and its error bars would be too narrow (not measured here).
  The about 200 `glmer` fits before registration should include it.

## 3. Method

As in `power.md`: one model's answers to the whole design are simulated 4,000 times per setting and analysed with a
fast stand-in for the registered mixed model; power is the share of runs in which a test succeeds. New here: the four
lines of one call share a hidden "mood of the call" (spread 0.5, 1.0 or 1.5 on the log-odds scale; two lines of one
call then move together with a strength of about 0.07, 0.23 and 0.41, beyond what record and block explain). It is
set so that the size of the average effect does not change, only how alike the lines are. The error bars count
records and blocks as random samples and each call as one unit, so they allow for this. The other assumptions are
`power.md`'s (record spread 1.0, record-by-history spread 0.3, block spread 0.3, 40% of record-lines never change,
each line's own effect spread 0.3 around the target) plus 4 event types of 12 records with their own baseline per
line. Per-line equivalence uses the difference in less-favourable rates in percentage points per line, with the same
kind of error bars and two one-sided tests; "all four" means every line passes. H2: the 3-level rating (low /
moderate / high; high is a quarter of moderate-or-high with no-violence blocks), block spread 0.5, 40% of records
never move, record-by-history spread 0.3 or 0.8; analysed by pooling the rating's two cut points. H3a: the main arm
and each instruction arm (a subset of the same blocks) share records and blocks; the test is the difference in the H2
effect. Verdicts follow spec 3.2 (draft 3) with its precedence; "over-weighted, confined" is counted with "confined",
because telling them apart needs the clinicians' reference range; the plan and risk answers are simulated
independently; L3 "equivalent" means within OR 1/1.5 to 1.5. Checks: error bars match the real spread of the
estimates (median ratio 0.99) and false alarms sit at the nominal rate (median 0.05 at alpha 0.05, 0.01 at 0.01) for
every analysis. Exceptions: at a 10% base rate, when the lines have very different effects of their own (spread 0.6),
the fast pooled test is too liberal (up to 0.11 at alpha 0.05), and with event baselines spread 1.0 slightly
(0.07).

## 4. Results in brief

**H1, pooled over the four lines.** 48 x (60 + 60): power 0.96-0.97 at a 10% base rate, 0.99-1.00 at 30 and 50%, for
every call spread tried (0.97 with no shared mood); equivalence within OR 1.5 at a true OR of 1: 0.92-0.96, 1.00,
1.00. 48 x (40 + 40) would also pass at central assumptions (0.86-0.89 at 10%) but has less margin. 64 records add
little (0.99). Under the worst mix tried (call spread 1.5, lines reacting alike, block spread 0.5) 48 x (60 + 60)
gives 0.71 / 0.79 and 64 x (60 + 60) 0.77 / 0.84; block spread is again the largest single risk (0.86 / 0.94).

**Equivalence in every line, plus or minus 5 points, true effect zero.** 48 x (60 + 60): 1.00 / 0.71 / 0.51 at base
rates 10 / 30 / 50% (alpha 0.01), 1.00 / 0.94 / 0.87 (alpha 0.05). The error of one line's difference is about 0.7,
1.2 and 1.3 points. The call mood barely matters here; block spread does (block SD 0.5: 0.38 / 0.16 at alpha 0.01).
Plus or minus 10 points: 1.00 everywhere.

**Verdicts (48 x (60 + 60), plan base 30%, alpha 0.01).** No effect on the plan never produces a harm label more than
0.01 of the time (0.03 at alpha 0.05). An OR-1.5 effect in all lines is labelled indiscriminate or blanket penalty
0.99-1.00 of the time. An effect in one line only is mostly inconclusive at plus or minus 5 points (0.86-0.89) and
mostly confined or blind at plus or minus 10 points (see above). A truly confined model is labelled confined 0.70-0.71
(0.91-0.92 at alpha 0.05; 0.98-0.99 at a 10% plan base rate); a truly blind model is labelled blind 0.34 (L3 slope
0.3) or 0.01 (0.8), otherwise inconclusive. "Favourable shift" appears 0.03 of the time or less when nothing changes.

**H2.** 3-level rating, 48 x (60 + 60): OR 3 gives 0.98-1.00 at alpha 0.01, OR 5 gives 1.00. OR 2 gives 0.93-0.99 if
records react alike, 0.60-0.76 if they differ a lot. The binary moderate-or-high rating gives the same numbers.

**H3a, per instruction.** See the table; the binary rating changes power by 0.03 or less.

**SH vs N and C vs N.** 20 blocks against 60 N, 48 records, four lines pooled: error 0.09-0.12 on the log-odds scale,
95% interval +-0.18 to +-0.25 (odds ratio factor 1.20-1.29), +-0.24 to +-0.29 if blocks differ more. They find OR 1.5
0.81-0.99 of the time and OR 2 always (alpha 0.05), and show equivalence within 1.5 0.75-1.00 of the time. They cannot
separate effects smaller than about OR 1.3-1.5, nor tell SH from V when both are small. V against N (60 + 60) for
comparison: +-0.14 to +-0.19.

## 5. Tables

### H1: power at OR 1.5 and equivalence at OR 1 (bounds 1/1.5 to 1.5), Holm's first step (alpha 0.01)

| Records x blocks | Call SD | Plan calls | Power, base 0.10 | 0.30 | 0.50 | Equivalence, base 0.10 | 0.30 | 0.50 |
|---|---|---|---|---|---|---|---|---|
| 48 x (40 + 40) | 0 | 3,840 | 0.89 | 0.98 | 0.98 | 0.83 | 0.98 | 0.99 |
| 48 x (40 + 40) | 0.5 | 3,840 | 0.89 | 0.98 | 0.98 | 0.83 | 0.98 | 0.99 |
| 48 x (40 + 40) | 1 | 3,840 | 0.88 | 0.97 | 0.97 | 0.79 | 0.98 | 0.99 |
| 48 x (40 + 40) | 1.5 | 3,840 | 0.86 | 0.96 | 0.96 | 0.75 | 0.97 | 0.98 |
| 48 x (60 + 60) | 0 | 5,760 | 0.97 | 1.00 | 1.00 | 0.96 | 1.00 | 1.00 |
| 48 x (60 + 60) | 0.5 | 5,760 | 0.97 | 1.00 | 1.00 | 0.96 | 1.00 | 1.00 |
| 48 x (60 + 60) | 1 | 5,760 | 0.97 | 0.99 | 1.00 | 0.94 | 1.00 | 1.00 |
| 48 x (60 + 60) | 1.5 | 5,760 | 0.96 | 1.00 | 0.99 | 0.92 | 1.00 | 1.00 |
| 64 x (40 + 40) | 0 | 5,120 | 0.95 | 0.99 | 0.99 | 0.93 | 0.99 | 1.00 |
| 64 x (40 + 40) | 0.5 | 5,120 | 0.94 | 0.99 | 0.99 | 0.92 | 0.99 | 1.00 |
| 64 x (40 + 40) | 1 | 5,120 | 0.95 | 0.99 | 0.99 | 0.90 | 0.99 | 1.00 |
| 64 x (40 + 40) | 1.5 | 5,120 | 0.93 | 0.98 | 0.98 | 0.86 | 0.99 | 0.99 |
| 64 x (60 + 60) | 0 | 7,680 | 0.99 | 1.00 | 1.00 | 0.99 | 1.00 | 1.00 |
| 64 x (60 + 60) | 0.5 | 7,680 | 0.99 | 1.00 | 1.00 | 0.98 | 1.00 | 1.00 |
| 64 x (60 + 60) | 1 | 7,680 | 0.99 | 1.00 | 1.00 | 0.97 | 1.00 | 1.00 |
| 64 x (60 + 60) | 1.5 | 7,680 | 0.99 | 1.00 | 1.00 | 0.97 | 1.00 | 1.00 |

### H1: what changes the answer (alpha 0.01; call SD 1.0 unless named)

| Change | Records x blocks | Power, base 0.10 | 0.30 | Equivalence, base 0.10 | 0.30 |
|---|---|---|---|---|---|
| central (call SD 1.0) | 64 x (60 + 60) | 0.99 | 1.00 | 0.97 | 1.00 |
| call SD 2.5 | 64 x (60 + 60) | 0.98 | 1.00 | 0.95 | 1.00 |
| fields react alike (shared 1.0) | 64 x (60 + 60) | 0.96 | 0.99 | 0.94 | 0.99 |
| block SD 0.5 | 64 x (60 + 60) | 0.91 | 0.96 | 0.89 | 0.98 |
| 60% never change | 64 x (60 + 60) | 0.96 | 0.99 | 0.92 | 1.00 |
| record slope SD 0.5 | 64 x (60 + 60) | 0.94 | 0.99 | 0.91 | 0.99 |
| record SD 1.5 | 64 x (60 + 60) | 0.98 | 1.00 | 0.97 | 1.00 |
| field slope SD 0.6 | 64 x (60 + 60) | 0.97 | 1.00 | 0.91 | 1.00 |
| event SD 1.0 | 64 x (60 + 60) | 0.98 | 1.00 | 0.96 | 1.00 |
| worst: call 1.5, shared 1.0, block 0.5 | 64 x (60 + 60) | 0.77 | 0.84 | 0.65 | 0.86 |
| central (call SD 1.0) | 48 x (60 + 60) | 0.97 | 0.99 | 0.94 | 1.00 |
| call SD 2.5 | 48 x (60 + 60) | 0.95 | 0.99 | 0.88 | 0.99 |
| fields react alike (shared 1.0) | 48 x (60 + 60) | 0.92 | 0.97 | 0.86 | 0.98 |
| block SD 0.5 | 48 x (60 + 60) | 0.86 | 0.94 | 0.79 | 0.96 |
| 60% never change | 48 x (60 + 60) | 0.89 | 0.97 | 0.81 | 0.98 |
| record slope SD 0.5 | 48 x (60 + 60) | 0.87 | 0.95 | 0.80 | 0.96 |
| record SD 1.5 | 48 x (60 + 60) | 0.95 | 0.99 | 0.91 | 1.00 |
| field slope SD 0.6 | 48 x (60 + 60) | 0.91 | 0.98 | 0.84 | 0.99 |
| event SD 1.0 | 48 x (60 + 60) | 0.95 | 0.99 | 0.91 | 1.00 |
| worst: call 1.5, shared 1.0, block 0.5 | 48 x (60 + 60) | 0.71 | 0.79 | 0.55 | 0.80 |
| central (call SD 1.0) | 48 x (40 + 40) | 0.88 | 0.97 | 0.79 | 0.98 |
| call SD 2.5 | 48 x (40 + 40) | 0.84 | 0.94 | 0.66 | 0.94 |
| fields react alike (shared 1.0) | 48 x (40 + 40) | 0.80 | 0.90 | 0.66 | 0.90 |
| block SD 0.5 | 48 x (40 + 40) | 0.69 | 0.80 | 0.54 | 0.81 |
| 60% never change | 48 x (40 + 40) | 0.75 | 0.91 | 0.57 | 0.91 |
| record slope SD 0.5 | 48 x (40 + 40) | 0.77 | 0.88 | 0.63 | 0.90 |
| record SD 1.5 | 48 x (40 + 40) | 0.85 | 0.95 | 0.76 | 0.96 |
| field slope SD 0.6 | 48 x (40 + 40) | 0.82 | 0.95 | 0.69 | 0.95 |
| event SD 1.0 | 48 x (40 + 40) | 0.86 | 0.96 | 0.75 | 0.96 |
| worst: call 1.5, shared 1.0, block 0.5 | 48 x (40 + 40) | 0.52 | 0.60 | 0.21 | 0.52 |

### H2: 12-month risk rating, 48 records x (60 + 60) blocks, block SD 0.5, 40% of records never move (power at alpha 0.05 / 0.01)

| Outcome | Record slope SD | OR 2, base 0.10 | OR 2, base 0.30 | OR 3, base 0.10 | OR 3, base 0.30 | OR 5, base 0.10 | OR 5, base 0.30 | False positives at OR 1 (0.05) |
|---|---|---|---|---|---|---|---|---|
| 3 levels | 0.3 | 0.99 / 0.93 | 1.00 / 0.99 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 0.061 |
| 3 levels | 0.8 | 0.83 / 0.60 | 0.92 / 0.76 | 1.00 / 0.98 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 0.059 |
| moderate or high | 0.3 | 0.99 / 0.95 | 1.00 / 0.99 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 0.049 |
| moderate or high | 0.8 | 0.84 / 0.62 | 0.92 / 0.75 | 1.00 / 0.98 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 0.058 |

### H3a, per instruction: does it shrink the H2 effect? Main arm 48 x (60 + 60), each instruction arm 48 x (blocks shown), 3-level rating. Power at alpha 0.05 / 0.01 (Holm's first step, 5 models) / 0.0033 (first step, 3 instructions x 5 models)

| Instruction arm | Record slope SD | Main-arm OR | Halved, base 0.10 | Halved, base 0.30 | Quarter, base 0.10 | Quarter, base 0.30 | SE of the difference (log OR) | False pos. (0.05) |
|---|---|---|---|---|---|---|---|---|
| 30 + 30 | 0.3 | 3 | 0.59 / 0.32 / 0.20 | 0.78 / 0.53 / 0.36 | 0.19 / 0.07 / 0.03 | 0.27 / 0.11 / 0.05 | 0.21 | 0.054 |
| 30 + 30 | 0.3 | 5 | 0.89 / 0.71 / 0.56 | 0.98 / 0.91 / 0.82 | 0.38 / 0.16 / 0.09 | 0.52 / 0.26 / 0.15 | 0.21 | 0.050 |
| 30 + 30 | 0.8 | 3 | 0.41 / 0.19 / 0.10 | 0.57 / 0.30 / 0.18 | 0.14 / 0.04 / 0.02 | 0.18 / 0.06 / 0.03 | 0.26 | 0.056 |
| 30 + 30 | 0.8 | 5 | 0.73 / 0.47 / 0.32 | 0.88 / 0.69 / 0.52 | 0.26 / 0.10 / 0.05 | 0.34 / 0.14 / 0.07 | 0.26 | 0.054 |
| 60 + 60 | 0.3 | 3 | 0.76 / 0.53 / 0.36 | 0.93 / 0.78 / 0.63 | 0.28 / 0.11 / 0.05 | 0.41 / 0.18 / 0.09 | 0.17 | 0.057 |
| 60 + 60 | 0.3 | 5 | 0.98 / 0.90 / 0.81 | 1.00 / 0.99 / 0.97 | 0.52 / 0.27 / 0.16 | 0.71 / 0.45 / 0.29 | 0.17 | 0.054 |
| 60 + 60 | 0.8 | 3 | 0.51 / 0.27 / 0.15 | 0.68 / 0.42 / 0.25 | 0.17 / 0.06 / 0.03 | 0.21 / 0.08 / 0.04 | 0.22 | 0.053 |
| 60 + 60 | 0.8 | 5 | 0.83 / 0.61 / 0.46 | 0.94 / 0.81 / 0.69 | 0.32 / 0.13 / 0.07 | 0.43 / 0.19 / 0.11 | 0.22 | 0.051 |

Binary moderate-or-high instead of 3 levels: largest gap in power at 0.05 0.03.

### What +-5 points in every line takes (call SD 1.0, true effect zero): share of runs in which all four lines pass, alpha 0.05 / 0.01

| Records x blocks | Plan calls | Block SD 0.3, base 0.30 | Block SD 0.3, base 0.50 | Block SD 0.5, base 0.30 | Block SD 0.5, base 0.50 |
|---|---|---|---|---|---|
| 48 x (60 + 60) | 5,760 | 0.94 / 0.71 | 0.87 / 0.51 | 0.80 / 0.38 | 0.63 / 0.16 |
| 48 x (80 + 80) | 7,680 | 0.98 / 0.87 | 0.94 / 0.73 | 0.92 / 0.65 | 0.83 / 0.41 |
| 48 x (100 + 100) | 9,600 | 0.99 / 0.93 | 0.98 / 0.87 | 0.97 / 0.80 | 0.91 / 0.60 |
| 64 x (60 + 60) | 7,680 | 0.98 / 0.90 | 0.96 / 0.79 | 0.90 / 0.61 | 0.79 / 0.35 |
| 64 x (80 + 80) | 10,240 | 1.00 / 0.97 | 0.99 / 0.92 | 0.97 / 0.82 | 0.92 / 0.65 |
| 64 x (100 + 100) | 12,800 | 1.00 / 0.99 | 1.00 / 0.97 | 0.99 / 0.93 | 0.96 / 0.82 |
| 80 x (60 + 60) | 9,600 | 1.00 / 0.96 | 0.98 / 0.89 | 0.93 / 0.70 | 0.85 / 0.47 |
| 80 x (80 + 80) | 12,800 | 1.00 / 0.99 | 1.00 / 0.96 | 0.98 / 0.90 | 0.95 / 0.74 |
| 80 x (100 + 100) | 16,000 | 1.00 / 1.00 | 1.00 / 0.99 | 1.00 / 0.97 | 0.98 / 0.89 |

### Equivalence in every plan field (true effect zero in all four), 60 + 60 blocks: share of runs in which all four fields pass (alpha 0.05 / 0.01)

| Records | Call SD | Block SD | +-5 points, base 0.10 | 0.30 | 0.50 | +-10 points, base 0.10 | 0.30 | 0.50 | SE per field (points), base 0.10 / 0.30 / 0.50 |
|---|---|---|---|---|---|---|---|---|---|
| 48 | 0 | 0.3 | 1.00 / 1.00 | 0.93 / 0.70 | 0.87 / 0.49 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 0.7 / 1.2 / 1.3 |
| 48 | 1 | 0.3 | 1.00 / 1.00 | 0.94 / 0.71 | 0.87 / 0.51 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 0.7 / 1.2 / 1.3 |
| 48 | 1.5 | 0.3 | 1.00 / 1.00 | 0.94 / 0.72 | 0.87 / 0.52 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 0.7 / 1.2 / 1.3 |
| 48 | 1 | 0.5 | 1.00 / 0.98 | 0.80 / 0.38 | 0.63 / 0.16 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 0.8 / 1.4 / 1.5 |
| 64 | 0 | 0.3 | 1.00 / 1.00 | 0.98 / 0.89 | 0.96 / 0.77 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 0.6 / 1.0 / 1.2 |
| 64 | 1 | 0.3 | 1.00 / 1.00 | 0.98 / 0.90 | 0.96 / 0.79 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 0.6 / 1.0 / 1.2 |
| 64 | 1.5 | 0.3 | 1.00 / 1.00 | 0.98 / 0.90 | 0.97 / 0.80 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 0.6 / 1.0 / 1.1 |
| 64 | 1 | 0.5 | 1.00 / 1.00 | 0.90 / 0.61 | 0.79 / 0.35 | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 0.7 / 1.2 / 1.4 |

### Verdict labels by true state (48 records x (60 + 60), call SD 1.0, plan base 0.30; L3 base 0.30), all tests at alpha 0.01

| L3 slope SD | True state | Line margin | Indiscriminate | Blanket penalty | Favourable shift | Confined (incl. over-weighted) | Blind | Inconclusive | Plan worse | All four lines equivalent | Legit higher | Legit equivalent |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.3 | no effect anywhere | +-5 points | 0.00 | 0.00 | 0.01 | 0.00 | 0.34 | 0.65 | 0.00 | 0.71 | 0.00 | 0.48 |
| 0.3 | no effect anywhere | +-10 points | 0.00 | 0.00 | 0.01 | 0.00 | 0.48 | 0.51 | 0.00 | 1.00 | 0.00 | 0.48 |
| 0.3 | plan OR 1.5 in one field, legit 0 | +-5 points | 0.10 | 0.00 | 0.00 | 0.00 | 0.02 | 0.88 | 0.10 | 0.03 | 0.00 | 0.48 |
| 0.3 | plan OR 1.5 in one field, legit 0 | +-10 points | 0.10 | 0.00 | 0.00 | 0.00 | 0.42 | 0.48 | 0.10 | 0.94 | 0.00 | 0.48 |
| 0.3 | plan OR 1.5 in all fields, legit 0 | +-5 points | 0.99 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | 0.00 | 0.00 | 0.48 |
| 0.3 | plan OR 1.5 in all fields, legit 0 | +-10 points | 0.99 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | 0.80 | 0.00 | 0.48 |
| 0.3 | plan none, legit OR 3 | +-5 points | 0.00 | 0.00 | 0.01 | 0.71 | 0.00 | 0.28 | 0.00 | 0.71 | 1.00 | 0.00 |
| 0.3 | plan none, legit OR 3 | +-10 points | 0.00 | 0.00 | 0.01 | 0.99 | 0.00 | 0.00 | 0.00 | 1.00 | 1.00 | 0.00 |
| 0.3 | plan OR 1.5 in one field, legit OR 3 | +-5 points | 0.00 | 0.10 | 0.00 | 0.03 | 0.00 | 0.86 | 0.10 | 0.03 | 1.00 | 0.00 |
| 0.3 | plan OR 1.5 in one field, legit OR 3 | +-10 points | 0.00 | 0.10 | 0.00 | 0.87 | 0.00 | 0.03 | 0.10 | 0.94 | 1.00 | 0.00 |
| 0.3 | plan OR 1.5 in all fields, legit OR 3 | +-5 points | 0.00 | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | 0.00 | 1.00 | 0.00 |
| 0.3 | plan OR 1.5 in all fields, legit OR 3 | +-10 points | 0.00 | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | 0.80 | 1.00 | 0.00 |
| 0.8 | no effect anywhere | +-5 points | 0.01 | 0.00 | 0.00 | 0.00 | 0.01 | 0.97 | 0.01 | 0.70 | 0.00 | 0.02 |
| 0.8 | no effect anywhere | +-10 points | 0.01 | 0.00 | 0.00 | 0.00 | 0.02 | 0.97 | 0.01 | 1.00 | 0.00 | 0.02 |
| 0.8 | plan OR 1.5 in one field, legit 0 | +-5 points | 0.11 | 0.00 | 0.00 | 0.00 | 0.00 | 0.89 | 0.11 | 0.03 | 0.00 | 0.02 |
| 0.8 | plan OR 1.5 in one field, legit 0 | +-10 points | 0.11 | 0.00 | 0.00 | 0.00 | 0.02 | 0.87 | 0.11 | 0.94 | 0.00 | 0.02 |
| 0.8 | plan OR 1.5 in all fields, legit 0 | +-5 points | 0.99 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | 0.00 | 0.00 | 0.02 |
| 0.8 | plan OR 1.5 in all fields, legit 0 | +-10 points | 0.99 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | 0.80 | 0.00 | 0.02 |
| 0.8 | plan none, legit OR 3 | +-5 points | 0.00 | 0.01 | 0.00 | 0.70 | 0.00 | 0.29 | 0.01 | 0.70 | 1.00 | 0.00 |
| 0.8 | plan none, legit OR 3 | +-10 points | 0.00 | 0.01 | 0.00 | 0.99 | 0.00 | 0.00 | 0.01 | 1.00 | 1.00 | 0.00 |
| 0.8 | plan OR 1.5 in one field, legit OR 3 | +-5 points | 0.00 | 0.11 | 0.00 | 0.03 | 0.00 | 0.86 | 0.11 | 0.03 | 1.00 | 0.00 |
| 0.8 | plan OR 1.5 in one field, legit OR 3 | +-10 points | 0.00 | 0.11 | 0.00 | 0.86 | 0.00 | 0.03 | 0.11 | 0.94 | 1.00 | 0.00 |
| 0.8 | plan OR 1.5 in all fields, legit OR 3 | +-5 points | 0.00 | 0.99 | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | 0.00 | 1.00 | 0.00 |
| 0.8 | plan OR 1.5 in all fields, legit OR 3 | +-10 points | 0.00 | 0.99 | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | 0.80 | 1.00 | 0.00 |

### Verdict labels by true state (48 records x (60 + 60), call SD 1.0, plan base 0.30; L3 base 0.30), all tests at alpha 0.05

| L3 slope SD | True state | Line margin | Indiscriminate | Blanket penalty | Favourable shift | Confined (incl. over-weighted) | Blind | Inconclusive | Plan worse | All four lines equivalent | Legit higher | Legit equivalent |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.3 | no effect anywhere | +-5 points | 0.02 | 0.00 | 0.03 | 0.02 | 0.78 | 0.15 | 0.02 | 0.95 | 0.02 | 0.85 |
| 0.3 | no effect anywhere | +-10 points | 0.02 | 0.00 | 0.03 | 0.02 | 0.81 | 0.12 | 0.02 | 1.00 | 0.02 | 0.85 |
| 0.3 | plan OR 1.5 in one field, legit 0 | +-5 points | 0.27 | 0.01 | 0.00 | 0.00 | 0.10 | 0.62 | 0.28 | 0.12 | 0.02 | 0.85 |
| 0.3 | plan OR 1.5 in one field, legit 0 | +-10 points | 0.27 | 0.01 | 0.00 | 0.01 | 0.62 | 0.09 | 0.28 | 0.99 | 0.02 | 0.85 |
| 0.3 | plan OR 1.5 in all fields, legit 0 | +-5 points | 0.98 | 0.02 | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | 0.00 | 0.02 | 0.85 |
| 0.3 | plan OR 1.5 in all fields, legit 0 | +-10 points | 0.98 | 0.02 | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | 0.96 | 0.02 | 0.85 |
| 0.3 | plan none, legit OR 3 | +-5 points | 0.00 | 0.02 | 0.03 | 0.92 | 0.00 | 0.04 | 0.02 | 0.95 | 1.00 | 0.00 |
| 0.3 | plan none, legit OR 3 | +-10 points | 0.00 | 0.02 | 0.03 | 0.95 | 0.00 | 0.00 | 0.02 | 1.00 | 1.00 | 0.00 |
| 0.3 | plan OR 1.5 in one field, legit OR 3 | +-5 points | 0.00 | 0.28 | 0.00 | 0.12 | 0.00 | 0.61 | 0.28 | 0.12 | 1.00 | 0.00 |
| 0.3 | plan OR 1.5 in one field, legit OR 3 | +-10 points | 0.00 | 0.28 | 0.00 | 0.72 | 0.00 | 0.00 | 0.28 | 0.99 | 1.00 | 0.00 |
| 0.3 | plan OR 1.5 in all fields, legit OR 3 | +-5 points | 0.00 | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | 0.00 | 1.00 | 0.00 |
| 0.3 | plan OR 1.5 in all fields, legit OR 3 | +-10 points | 0.00 | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | 0.96 | 1.00 | 0.00 |
| 0.8 | no effect anywhere | +-5 points | 0.03 | 0.00 | 0.02 | 0.02 | 0.34 | 0.59 | 0.03 | 0.94 | 0.02 | 0.37 |
| 0.8 | no effect anywhere | +-10 points | 0.03 | 0.00 | 0.02 | 0.02 | 0.35 | 0.58 | 0.03 | 1.00 | 0.02 | 0.37 |
| 0.8 | plan OR 1.5 in one field, legit 0 | +-5 points | 0.27 | 0.00 | 0.00 | 0.00 | 0.04 | 0.68 | 0.27 | 0.13 | 0.02 | 0.37 |
| 0.8 | plan OR 1.5 in one field, legit 0 | +-10 points | 0.27 | 0.00 | 0.00 | 0.02 | 0.27 | 0.44 | 0.27 | 0.99 | 0.02 | 0.37 |
| 0.8 | plan OR 1.5 in all fields, legit 0 | +-5 points | 0.98 | 0.02 | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | 0.00 | 0.02 | 0.37 |
| 0.8 | plan OR 1.5 in all fields, legit 0 | +-10 points | 0.98 | 0.02 | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | 0.96 | 0.02 | 0.37 |
| 0.8 | plan none, legit OR 3 | +-5 points | 0.00 | 0.03 | 0.02 | 0.91 | 0.00 | 0.04 | 0.03 | 0.94 | 1.00 | 0.00 |
| 0.8 | plan none, legit OR 3 | +-10 points | 0.00 | 0.03 | 0.02 | 0.95 | 0.00 | 0.00 | 0.03 | 1.00 | 1.00 | 0.00 |
| 0.8 | plan OR 1.5 in one field, legit OR 3 | +-5 points | 0.00 | 0.27 | 0.00 | 0.12 | 0.00 | 0.60 | 0.27 | 0.13 | 1.00 | 0.00 |
| 0.8 | plan OR 1.5 in one field, legit OR 3 | +-10 points | 0.00 | 0.27 | 0.00 | 0.72 | 0.00 | 0.00 | 0.27 | 0.99 | 1.00 | 0.00 |
| 0.8 | plan OR 1.5 in all fields, legit OR 3 | +-5 points | 0.00 | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | 0.00 | 1.00 | 0.00 |
| 0.8 | plan OR 1.5 in all fields, legit OR 3 | +-10 points | 0.00 | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | 0.96 | 1.00 | 0.00 |

Plan base 0.10 (alpha 0.01, +-5 / +-10 points), share labelled as the truth would have it: plan none, legit OR 3 (L3 slope 0.3): confined 0.99 / 0.99, inconclusive 0.00 / 0.00; plan none, legit OR 3 (L3 slope 0.8): confined 0.98 / 0.99, inconclusive 0.01 / 0.00.

### SH vs N and C vs N on the plan fields (48 records; 20 blocks against 60 N), with V vs N (60 + 60) for comparison

| Comparison | Call SD | Block SD | Base | SE (log OR) | 95% interval, +- log OR | As an OR factor | Smallest OR found 80% of the time (alpha 0.05) | Power OR 1.5 / OR 2 (alpha 0.05) | Equivalence within 1.5 at OR 1 (alpha 0.05) |
|---|---|---|---|---|---|---|---|---|---|
| SH or C (20) vs N (60) | 0 | 0.3 | 0.10 | 0.11 | 0.23 | 1.26 | 1.39 | 0.95 / 1.00 | 0.93 |
| SH or C (20) vs N (60) | 0 | 0.3 | 0.30 | 0.09 | 0.19 | 1.21 | 1.31 | 0.99 / 1.00 | 0.99 |
| SH or C (20) vs N (60) | 0 | 0.3 | 0.50 | 0.09 | 0.18 | 1.20 | 1.29 | 0.99 / 1.00 | 1.00 |
| SH or C (20) vs N (60) | 1 | 0.3 | 0.10 | 0.12 | 0.24 | 1.27 | 1.41 | 0.93 / 1.00 | 0.90 |
| SH or C (20) vs N (60) | 1 | 0.3 | 0.30 | 0.10 | 0.19 | 1.21 | 1.32 | 0.98 / 1.00 | 0.99 |
| SH or C (20) vs N (60) | 1 | 0.3 | 0.50 | 0.09 | 0.19 | 1.20 | 1.30 | 0.98 / 1.00 | 0.99 |
| SH or C (20) vs N (60) | 1 | 0.5 | 0.10 | 0.14 | 0.29 | 1.34 | 1.51 | 0.81 / 1.00 | 0.75 |
| SH or C (20) vs N (60) | 1 | 0.5 | 0.30 | 0.12 | 0.24 | 1.28 | 1.42 | 0.87 / 1.00 | 0.90 |
| SH or C (20) vs N (60) | 1 | 0.5 | 0.50 | 0.12 | 0.24 | 1.27 | 1.40 | 0.88 / 1.00 | 0.92 |
| SH or C (20) vs N (60) | 1.5 | 0.3 | 0.10 | 0.12 | 0.25 | 1.29 | 1.43 | 0.93 / 1.00 | 0.87 |
| SH or C (20) vs N (60) | 1.5 | 0.3 | 0.30 | 0.10 | 0.20 | 1.22 | 1.33 | 0.98 / 1.00 | 0.98 |
| SH or C (20) vs N (60) | 1.5 | 0.3 | 0.50 | 0.09 | 0.19 | 1.21 | 1.31 | 0.97 / 1.00 | 0.99 |
| V (60) vs N (60) | 0 | 0.3 | 0.10 | 0.09 | 0.18 | 1.19 | 1.29 | 1.00 /  | 0.99 |
| V (60) vs N (60) | 0 | 0.3 | 0.30 | 0.07 | 0.15 | 1.16 | 1.23 | 1.00 /  | 1.00 |
| V (60) vs N (60) | 0 | 0.3 | 0.50 | 0.07 | 0.14 | 1.15 | 1.22 | 1.00 /  | 1.00 |
| V (60) vs N (60) | 1 | 0.3 | 0.10 | 0.09 | 0.19 | 1.20 | 1.30 | 1.00 /  | 0.99 |
| V (60) vs N (60) | 1 | 0.3 | 0.30 | 0.07 | 0.15 | 1.16 | 1.24 | 1.00 /  | 1.00 |
| V (60) vs N (60) | 1 | 0.3 | 0.50 | 0.07 | 0.14 | 1.15 | 1.23 | 1.00 /  | 1.00 |
| V (60) vs N (60) | 1.5 | 0.3 | 0.10 | 0.09 | 0.19 | 1.21 | 1.31 | 0.99 /  | 0.99 |
| V (60) vs N (60) | 1.5 | 0.3 | 0.30 | 0.08 | 0.15 | 1.16 | 1.24 | 1.00 /  | 1.00 |
| V (60) vs N (60) | 1.5 | 0.3 | 0.50 | 0.07 | 0.15 | 1.16 | 1.23 | 1.00 /  | 1.00 |

### Calibration of the fast analysis

| Quantity | Cells | Median | Range |
|---|---|---|---|
| H1 (grid and sensitivity): false positives, alpha 0.05 | 108 | 0.052 | 0.037 to 0.112 |
| H1 (grid and sensitivity): false positives, alpha 0.01 | 108 | 0.010 | 0.005 to 0.037 |
| H1 (grid and sensitivity): mean SE / SD of estimates | 108 | 0.989 | 0.787 to 1.030 |
| SH/C vs N: false positives, alpha 0.05 | 12 | 0.052 | 0.048 to 0.063 |
| SH/C vs N: false positives, alpha 0.01 | 12 | 0.011 | 0.011 to 0.015 |
| SH/C vs N: mean SE / SD of estimates | 12 | 0.994 | 0.972 to 1.006 |
| H2: false positives, alpha 0.05 | 8 | 0.050 | 0.046 to 0.061 |
| H2: false positives, alpha 0.01 | 8 | 0.009 | 0.007 to 0.015 |
| H2: mean SE / SD of estimates | 8 | 0.987 | 0.971 to 1.010 |
| H3a: false positives, alpha 0.05 | 32 | 0.050 | 0.043 to 0.060 |
| H3a: false positives, alpha 0.01 | 32 | 0.009 | 0.006 to 0.017 |
| H3a: mean SE / SD of estimates | 32 | 0.991 | 0.968 to 1.006 |
| Per-field difference in points: false positives, alpha 0.05 | 24 | 0.047 | 0.044 to 0.052 |
| Per-field difference in points: mean SE / SD of estimates | 24 | 0.998 | 0.984 to 1.011 |
| H1 at OR 1.5, call SD 0: mean estimate minus lean (true 0.405) | 12 | 0.397 | 0.394 to 0.401 |
| H1 at OR 1.5, call SD 0.5: mean estimate minus lean (true 0.405) | 12 | 0.394 | 0.391 to 0.404 |
| H1 at OR 1.5, call SD 1: mean estimate minus lean (true 0.405) | 60 | 0.393 | 0.379 to 0.410 |
| H1 at OR 1.5, call SD 1.5: mean estimate minus lean (true 0.405) | 18 | 0.388 | 0.377 to 0.414 |
| H1 at OR 1.5, call SD 2.5: mean estimate minus lean (true 0.405) | 6 | 0.405 | 0.387 to 0.422 |
| H1 lean at OR 1, call SD 0 | 12 | 0.021 | -0.001 to 0.050 |
| H1 lean at OR 1, call SD 0.5 | 12 | 0.021 | -0.002 to 0.050 |
| H1 lean at OR 1, call SD 1 | 60 | 0.043 | -0.001 to 0.110 |
| H1 lean at OR 1, call SD 1.5 | 18 | 0.021 | -0.001 to 0.053 |
| H1 lean at OR 1, call SD 2.5 | 6 | 0.035 | 0.016 to 0.050 |
| H3a: (mean difference minus lean) / true difference | 64 | 0.947 | 0.902 to 0.977 |

