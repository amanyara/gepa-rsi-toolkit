# Run 2 — GEPA on Sec C (AutomationBench), DeepSeek-V4.1-Flash

> Copied from the author's run records. File and directory names below refer to those records, which are not in this repository. Model gateway host names and local paths are removed.

Finished 2026-12-02 21:40 UTC+8. **GEPA improved the Target: Pareto average 20.00 → 60.00.**
This is the first run that shows an improvement; run 1 found none because Sec A was near the ceiling.

> Added later: this headline did not hold up. A 30-trial re-test of the same seed and winner
> ([verify-run2.md](verify-run2.md)) measured 46.67 against 60.00, a gain of 13.33 that is not significant
> (Fisher exact p = 0.72). Run 3 measured the same seed at 60.00.

## Setup

- Benchmark: `penguinharness-benchmark-sec-c` (AutomationBench 1.0.6 as Harbor tasks), split 5/5 by case
  number, the same rule as run 1.
  - Feedback: CASE-001 sales-501, CASE-003 marketing-1040, CASE-005 support-1511, CASE-007 hr-5066,
    CASE-009 operations-1271.
  - Pareto: CASE-002 sales-504, CASE-004 operations-1323, CASE-006 finance-4020, CASE-008 marketing-1011,
    CASE-010 operations-1386.
- Target: Agent `gepa_target_sec_c` (created for this run, memory off), `custom/DeepSeek-V4.1-Flash`,
  thinking medium, empty seed instruction.
- Reflection model: `custom/Opus 5.5` (see "Controller switch" — the run started on `Claude Sonnet 5.5`).
- Budget: smoke profile, B = 29 Target executions, R = 1, b = 3, seed 0. **34 spent** (the last iteration may
  overshoot B by up to `2b + P×R` = 11; it stayed inside).
- Trial caps from the case statements: 10 min, 50 turns; at most 4 trials at a time.

## Result

| | Pareto average | 002 | 004 | 006 | 008 | 010 |
|---|---|---|---|---|---|---|
| Seed (v1, empty instruction) | 20.00 | 0 | 0 | 100 | 0 | 0 |
| **Winner (v4)** | **60.00** | 0 | 100 | 100 | 0 | 100 |

The winner is version 4: a 11426-byte "AutomationBench workflow agent — operating instruction"
(sha256 `da878dd6…`), written by the reflection model in iteration 2, covering `ab` mechanics, a checklist read
of the request, cross-app fact gathering, conflict-resolution rules, exclusion vocabulary, artifact
formatting and per-endpoint mechanics (Gmail raw base64url, Salesforce `Closed Won`, Monday `column_values`,
Notion `markdown`, Twilio's unvalidated `AccountSid`). Text: `out/*/reflections/iter2-instruction.md`.

No held-out test ran (`test_benchmark_id` was not given), so 60.00 is a Pareto-set score, not a held-out one.

## Iterations

| iter | parent | minibatch | parent total | child | child total | outcome |
|---|---|---|---|---|---|---|
| 0 | 0 (v1) | 009, 005, 003 | 0 (0,0,0) | v2 | 0 (0,0,0) | rejected (0 ≯ 0) |
| 1 | 0 (v1) | 001, 007, 007 | 100 (100,0,0) | v3 | 100 (100,0,0) | rejected (100 ≯ 100) |
| 2 | 0 (v1) | 003, 001, 009 | 0 (0,0,0) | v4 | 100 (0,100,0) | **admitted (100 > 0)**; Pareto 60.00 |
| 3 | 1 (v4) | 005, 007, 007 | 0 (0,0,0) | v5 | 0 (0,0,0) | rejected (0 ≯ 0) |

Budget check before iteration 4: 34 spent ≥ 29 → stop. Freeze: winner candidate 1 (v4); the Target's live
State was restored from `snapshots/v4.tar.gz` and verified by `diff -r`.

## Two facts that matter when reading the number

1. **The Target is noisy at this scale.** CASE-001, on the unchanged v1 instruction, scored 100 in iteration 1
   and 0 in iteration 2. With `runs = 1` and a 5-case average, each such flip moves the score by 20 points.
   The 20 → 60 gain is therefore a real selection on these cases, but not a precise per-case competence claim.
2. **Reference scores.** The published Sec C result for DeepSeek-V4.1-Flash-1017 (thinking max, 3 attempts) is
   a mean of 30. This run's seed at thinking medium with one pass measured 20; the winner measured 60 on the
   Pareto half. The comparison is loose: different thinking level, different case split, single runs.

## Controller switch (declared adaptation)

- The run started at 15:53 on controller `custom/Claude Sonnet 5.5`.
- At 16:40 the gateway began answering that model with `overloaded_error` ("Upstream returned an empty
  response"); the controller failed six requests in a row and went idle at 16:42, mid–iteration 0 (parent and
  child trials had already run on disk; five workers died before reporting).
- At 18:42 the run resumed in a new controller Session on `custom/Opus 5.5` (the user's choice), continuing in
  the same OUT directory. Opus 5.5 is therefore the reflection model for iterations 1–3.
- Iteration 0's six cells were recovered by six recovery workers that rescored the already-finished trials;
  no Target execution was repeated and none counted against B. Iteration 0's reflection prompt, reply and
  instruction were recovered from the old reflection Session's Trace.
- The previous controller also ran two Harbor trials itself before switching to the worker protocol
  (`…075652Z`, failed before the Target started; `…075724Z-retry`, stopped). Neither counted.

## Cost

No USD figure is recorded anywhere (`cost_usd` null; models have no prices configured). Reflection Session
tokens: iteration 0 0.13M, iteration 1 1.18M, iteration 2 1.15M, iteration 3 1.96M. Per-worker token usage was
not summed; Target executions: 34 trials, 136–668 s each.

## Files in this directory

| File | Content |
|---|---|
| `01-infra-smoke.sh`, `01-infra-smoke-{2,3,4-v41}-harbor.log` | The smoke command and outputs of smokes 2–4 (smoke 1's job remains, its log was overwritten) |
| `02-gepa-request.md` | The request the first controller Session was given |
| `03-launch.sh`, `03-launch.out`, `controller-session.txt` | How the first controller was started |
| `03-controller-session-sonnet.log` | The first controller's rendered history (died 16:42) |
| `03-controller-session.log` | The resumed controller's rendered history |
| `04-final-report.md` | Not present: the first controller produced no final answer; the resumed controller's report is `out/*/report.md` |
| `05-resume-request.md`, `06-resume.sh`, `06-resume.out`, `controller-session-resume.txt` | How the run was resumed on Opus 5.5 |
| `operator-log.md` | Every operator intervention, in order |
| `out/<experiment_id>/` | The Skill's OUT records: `report.md`, `experiment.yaml`, `pool.json`, `draws.jsonl`, `log.jsonl`, `cells/`, `reflections/`, `repairs.md` |
| `scoreboard-sec-c.yaml` | The Benchmark's scoreboard (two evaluations: v1 20.00, v4 60.00) |
| `jobs/infra-smoke-*` | The four smoke jobs |
| `jobs/sec-c/` | Every Harbor trial of the run, with the Target's Traces |
| `session-shim.log` | Request lines of the localhost forwarder tried for Fable 5.2 |
| `snapshot.log` | Timestamps of the 5-minute snapshots |

Note: after the resume the 5-minute snapshotter mirrored the *new* controller Session's scratchpad, which is
empty; the experiment records were copied out by hand when the run finished. The controller logs and the
Harbor trials kept updating throughout.
