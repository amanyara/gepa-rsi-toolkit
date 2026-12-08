# Verification — is run 2's gain real? Seed vs v4 on Sec C, three repetitions each

> Copied from the author's run records. File and directory names below refer to those records, which are not in this repository. Model gateway host names and local paths are removed.

Run 2026-12-04 13:27–14:08 UTC+8. **Run 2's +40 does not hold up. Re-measured three times each, the seed
averages 46.67 and v4 averages 60.00: a gain of 13.33 points that comes from one case and is not
statistically significant at this size.**

Purpose: run 2 reported 20.00 → 60.00 for v4, and run 3's seed then scored 60.00 on its own. This measures
both instructions again under the same conditions, with no GEPA search and no controller.

## Setup

- Arms: run 2's own snapshots of the Target `gepa_target_sec_c`.
  - `seed` = `snapshots/v1.tar.gz`, empty instruction (`e3b0c442…`).
  - `v4` = `snapshots/v4.tar.gz`, the 11 426-byte instruction run 2 admitted (`da878dd6…`).
  - The two States differ only in `instruction.md` and in the two version fields (`diff -rq`).
- Cases: the five Pareto cases of runs 2 and 3 (CASE-002, 004, 006, 008, 010).
- 3 repetitions per arm and case: **30 trials, all valid, none retried.**
- Each trial is one `harbor run` with the flags the GEPA workers used (`custom/DeepSeek-V4.1-Flash`, thinking
  medium, 10 min, 50 turns, `shared-network.yaml`, the 0.2.20 bundle), started in the PenguinHarness server's
  environment, with a State archive packed by the Skill's recipe.
- At most 4 trials at a time, the two arms interleaved so both see the same load.
- Launcher: `01-run.py`; summary script: `02-analyze.py`, output
  `02-analysis.txt`.
- Check before the full run: the v4 trial's Trace contains the instruction's text and the seed trial's does not.

## Result

| Case | Seed scores | Seed partial | v4 scores | v4 partial |
|---|---|---|---|---|
| CASE-002 sales-504 | 0, 0, 0 | 0.75, 0.75, 0.75 | 0, 0, 0 | 0.75, 0.75, 0.75 |
| CASE-004 operations-1323 | 100, 100, 100 | 1.00, 1.00, 1.00 | 100, 100, 100 | 1.00, 1.00, 1.00 |
| CASE-006 finance-4020 | 100, 100, 100 | 1.00, 1.00, 1.00 | 100, 100, 100 | 1.00, 1.00, 1.00 |
| CASE-008 marketing-1011 | 0, 0, 0 | 0.77, 0.77, 0.92 | 0, 0, 0 | 0.77, 0.92, 0.83 |
| CASE-010 operations-1386 | 0, 100, 0 | 0.92, 1.00, 0.92 | 100, 100, 100 | 1.00, 1.00, 1.00 |

| | Seed | v4 |
|---|---|---|
| Trials passed | 7 of 15 | 9 of 15 |
| 5-case average, repetitions 1 / 2 / 3 | 40 / 60 / 40 | 60 / 60 / 60 |
| Mean score | 46.67 | 60.00 |
| Mean partial credit | 0.903 | 0.918 |
| Mean agent time per trial | 186 s | 216 s |
| Input / output tokens | 6.03 M / 0.116 M | 7.09 M / 0.119 M |

Fisher's exact test on 7/15 against 9/15, two-sided: p = 0.72.

## What it shows

- **Most of run 2's +40 was the seed's bad draw.** Run 2 measured the seed once and got 20. Here the seed
  scored 40, 60 and 40. CASE-004, which the seed failed in run 2 and v4 passed, is passed by the seed 3 times
  out of 3.
- **The gain that remains is one case.** Four cases score the same in both arms on every repetition. CASE-010
  is the difference: seed 1 of 3, v4 3 of 3.
- **That one case has a plausible cause.** Both failing seed trials fail the same single assertion out of 24,
  `slack_message_not_exists` for the excluded shipment `SHP-810`: the agent posted about a shipment it should
  have left out. v4 carries a rule for exactly that ("Do not enumerate skipped items in your artifacts or your
  reply unless the request asks for an exclusion notice"), which the reflection wrote from the feedback
  cases' Traces.
- **v4 costs a little and breaks nothing.** No case got worse. v4 trials took 16% longer and used 18% more
  input tokens.
- **Two cases are out of reach of this instruction.** CASE-002 and CASE-008 failed 6 times out of 6 in each
  arm, at partial credit 0.75 to 0.92.

## With the earlier measurements

Both instructions were measured before under the GEPA workers: the seed once in run 2 and once in run 3 (a
fresh Target with the same empty instruction), v4 once in run 2. Adding them:

| | Seed | v4 |
|---|---|---|
| 5-case averages | 20 (run 2), 60 (run 3), 40, 60, 40 | 60 (run 2), 60, 60, 60 |
| Mean | 44.0 | 60.0 |
| CASE-010 | 2 of 5 | 4 of 4 |
| CASE-004 | 4 of 5 | 4 of 4 |

Run 2's v4 figure was the one GEPA selected on, so it is biased upwards; the three new repetitions are not.

## Limits

- 15 trials per arm cannot establish a 13-point difference. On CASE-010 alone the pooled counts (2 of 5
  against 4 of 4) give p = 0.17.
- The cases are the Pareto set GEPA selected v4 on. Nothing here is a held-out measurement.
- One model, one thinking level, one day.

## Files

| File | Content |
|---|---|
| `01-run.py` | The launcher: schedule, the `harbor run` command, validity rule, retry rule |
| `run-smoke.log`, `run.log` | The first two trials, then the other 28 |
| `trials.jsonl` | One line per trial: arm, case, repetition, job, reward, partial credit, outcome, tokens, times |
| `02-analyze.py`, `02-analysis.txt` | The summary above |
| `states/seed/`, `states/v4/` | The two States as extracted from run 2's snapshots |
| `jobs/` | The 30 Harbor trials with the Target's Traces and the verifier's assertions |
