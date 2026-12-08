# Run 5 — GEPA on Sec C (AutomationBench), runs = 3, B = 75, every role at thinking max

> Copied from the author's run records. File and directory names below refer to those records, which are not in this repository. Model gateway host names and local paths are removed.

Finished 2026-12-05 07:40 UTC+8. **The winner is v5 at 60.00 against the seed's 53.33. The gap is one trial
(9 of 15 passed against 8 of 15, Fisher exact p = 1.00), so this run does not show that GEPA improved the
Target.** Five iterations ran; two children were admitted (v2, v5) and three were rejected on ties.

Purpose: runs 1 to 4 used the smoke budget with one execution per Pareto case, and the 30-trial verification
showed that run 2's gain was mostly noise. Run 5 repeats Sec C with three executions per Pareto case and a
budget large enough for several iterations, to see whether a gain survives a less noisy measurement.

## Setup

- Benchmark: `penguinharness-benchmark-sec-c` (AutomationBench 1.0.6), split 5/5 by case number.
  - Feedback: CASE-001 sales-501, CASE-003 marketing-1040, CASE-005 support-1511, CASE-007 hr-5066,
    CASE-009 operations-1271.
  - Pareto: CASE-002 sales-504, CASE-004 operations-1323, CASE-006 finance-4020, CASE-008 marketing-1011,
    CASE-010 operations-1386.
- Target: fresh Agent `gepa_target_sec_c6`, `custom/deepseek-v4.1-flash`, thinking max, empty seed.
- Controller, evaluation workers and reflection: `custom/gpt-6.1-sol`, thinking max, unchanged for the run.
- Budget: B = 75, R = 3 on the Pareto set, b = 3, RNG seed 0. **75 spent** (ceiling B + 2b + P×R = 96).
- Caps: 10 min and 50 turns per trial, at most four trials at a time, `shared-network.yaml`.
- Gateway: one internal gateway for both models (the third used in these runs).
- Controller Session: `session-2026-12-04-23-51-26-a2197fea`; experiment id
  `20261204T155135Z-gepa_target_sec_c6`.
- Request: `01-gepa-request.md`; launcher: `02-launch.sh`.
- Wall time: 2026-12-04 23:51 to 2026-12-05 07:40, 7 h 49 min, including three stops of the controller
  (see Events) and nine approval waits.

This is attempt 3. Attempt 1 was refused by another gateway before any trial
(`attempt1/STATUS.md`). Attempt 2 ran at thinking medium and
was stopped on the user's instruction to run everything at max
(`attempt2-medium/STATUS.md`). Neither contributes a number here.

**Not comparable with runs 1 to 4 or the verification.** Those used another gateway, an Opus 5.5 controller,
the Target id `DeepSeek-V4.1-Flash` and thinking medium. Only the seed-against-winner comparison inside this
run is matched.

## Result

Each cell is three executions; the figure in brackets is the mean.

| | Pareto average | 002 sales | 004 operations | 006 finance | 008 marketing | 010 operations |
|---|---|---|---|---|---|---|
| Seed (v1, empty instruction) | 53.33 | 0, 0, 0 (0) | 100, 100, 100 (100) | 100, 100, 100 (100) | 0, 0, 0 (0) | 100, 0, 100 (66.67) |
| v2 (admitted in iteration 0) | 46.67 | 0, 0, 0 (0) | 0, 100, 0 (33.33) | 100, 100, 100 (100) | 0, 0, 0 (0) | 100, 100, 100 (100) |
| **v5 (admitted in iteration 3) — winner** | **60.00** | 0, 0, 0 (0) | 100, 100, 100 (100) | 100, 100, 100 (100) | 0, 0, 0 (0) | 100, 100, 100 (100) |

- Seed against winner: 8 of 15 trials passed against 9 of 15. The whole difference is CASE-010's second seed
  execution.
- No held-out test ran (`test_benchmark_id` not given), so all three figures are selection-set scores.
- All 75 scores were checked against the `reward` field of each trial's `result.json`: no mismatch, 75
  distinct trials, every one on `custom/deepseek-v4.1-flash` at thinking max.

## Iterations

| iter | parent | minibatch | parent total | child | child total | outcome | spent after |
|---|---|---|---|---|---|---|---|
| seed | — | — | — | — | — | Pareto 53.33 | 15 |
| 0 | v1 | 009, 005, 003 | 0 (0, 0, 0) | v2 | 100 (0, 100, 0) | admitted; Pareto 46.67 | 36 |
| 1 | v2 | 001, 007, 007 | 100 (100, 0, 0) | v3 | 100 (100, 0, 0) | rejected (tie) | 42 |
| 2 | v2 | 003, 001, 009 | 100 (0, 100, 0) | v4 | 100 (0, 100, 0) | rejected (tie) | 48 |
| 3 | v1 | 005, 007, 007 | 0 (0, 0, 0) | v5 | 100 (100, 0, 0) | admitted; Pareto 60.00 | 69 |
| 4 | v5 | 007, 009, 005 | 100 (0, 0, 100) | v6 | 100 (0, 0, 100) | rejected (tie) | 75 |

Budget check before iteration 5: 75 spent ≥ 75 → stop. Freeze: v5; the Target's live State was restored from
`snapshots/v5.tar.gz` (State digest `d065b6c3…ffee2a`).

v2 was the parent in iterations 1 and 2 although its average was below the seed's. That follows the
algorithm: the parent is drawn from the per-case Pareto front, and v2 led on CASE-010 (100 against 66.67).

## Every scored cell of the 30 feedback executions

| Case | Seed (v1) | v2 | v3 | v4 | v5 | v6 | Passed |
|---|---|---|---|---|---|---|---|
| CASE-001 sales-501 | — | 100, 100 | 100 | 100 | — | — | 4 of 4 |
| CASE-003 marketing-1040 | 0 | 0, 0 | — | 0 | — | — | 0 of 4 |
| CASE-005 support-1511 | 0, 0 | 100 | — | — | 100, 100 | 100 | 4 of 6 |
| CASE-007 hr-5066 | 0, 0 | 0, 0 | 0, 0 | — | 0, 0, 0 | 0 | 0 of 10 |
| CASE-009 operations-1271 | 0 | 0, 0 | — | 0 | 0 | 0 | 0 of 6 |

## What the run shows

- **The winner's margin is one trial.** 9 of 15 against 8 of 15 is as close to no difference as this design
  can show. Three executions per Pareto case made the measurement honest; they did not produce a gain.
- **Both admissions came from the same single cell.** CASE-005 is the only feedback case whose score moved:
  the seed failed it twice, and every candidate with an instruction passed it (4 of 4). CASE-003, CASE-007
  and CASE-009 scored 0 in all 20 of their executions, and CASE-001 scored 100 in all 4. So a child could
  only be admitted when CASE-005 was in the minibatch and the parent was the seed, and every other
  iteration was bound to tie.
- **The same holds on the Pareto set.** CASE-002 and CASE-008 scored 0 in all 18 executions, CASE-006 scored
  100 in all 9. Only CASE-004 and CASE-010 moved. Of the ten cases, five never passed under any instruction,
  two always passed, and three carried all the signal.
- **An admission on three single executions did not predict the Pareto result.** v2 was admitted at 100
  against 0 and then scored 46.67, below the seed, because CASE-004 fell from 3 of 3 to 1 of 3. Those two
  failures were not timeouts (349 s and 505 s). Which of v2's rules caused them has not been examined.
- **The winning instruction is written around the two tasks it was shown.** v5 (15.7 KB,
  `winner-instruction-v5.md`) has a general part on using the `ab` tool and then
  two long sections, "Customer duplicate cleanup: Help Scout, Sheets, and Slack" (CASE-005) and "Summer
  intern program: Sheets, Gmail, Asana, and Slack" (CASE-007). No Pareto case is either task, so the one
  extra pass on CASE-010 has no evident cause in the instruction.
- **CASE-010 is worth a targeted test.** Across run 2, run 3, the verification and this run, the empty seed
  passed CASE-010 in 4 of 8 executions and candidates with an instruction passed it in 10 of 10 (Fisher
  exact p = 0.023). This pools three different instructions, two thinking levels and two gateways, and the
  case was picked after seeing the data, so it is a hypothesis, not a finding.

## Events

Times are UTC+8 on 2026-12-05. Full detail: `operator-log.md`.

- **Nine approval prompts**, at 00:35, 02:37, 02:46 (two), 02:59, 05:28, 06:27, 06:29 and 06:40. All nine
  were evaluation workers' closing or post-run check scripts. Cause, found at 02:50 and reproduced: the
  harness's `windows-format-volume` command-policy rule matches a Python `format(` call followed by ` f:` (as
  in `with … as f:`), and rules of that kind ask even under `--approve allow-all`. The two prompts before
  02:46 were scripts of the same kind and were not re-tested against the rule. Each command was read in full
  and allowed on the worker's Session. The worker prompt was left unchanged.
- **01:36 controller paused itself** over iteration 0's reflection Session, which had read the
  `trace-lookup` Skill and its own Trace and run 14 read-only shell commands on that Trace, where its prompt
  allowed only `read_file` on the named files. The operator audited the Session, found no read of a rubric,
  gold answer, verifier output, test, solution, other case, OUT or pool score, and told the controller at
  01:42 to continue with v2 unchanged (`04-operator-decision.md`).
- **03:35 and 03:56 controller stops; cause was the operator's model registration.** `custom/gpt-6.1-sol`
  had been registered with a 200 000-token context window, a guess. The harness therefore began compacting
  at 175 000 tokens and cut each request's output to what was left of the window, down to 512 tokens. At
  thinking max the hand-off files did not fit: `write_file` calls were truncated and requests past the
  window ended at once. The first stop was read as a gateway fault and the controller was resumed at 03:39
  (`05-operator-resume.md`); that message also told it to stop on any further failed
  request, which caused the second stop. The gateway was then probed and accepted 440 611 input tokens.
  At 04:03 the registration was changed to 400 000 and the controller resumed at 04:04
  (`06-operator-resume.md`). After that it had 1 retried request in 226.
- **Iteration 1's reflection lost its context to the same fault.** The harness compacted the reflection
  Session while it was reading its examples, the summary failed, and the Session rebuilt its material from
  its own Trace before writing v3. Five `write_file` calls it made for the compaction arrived malformed and
  none ran. The operator and the controller each audited the Session and found no forbidden read. v3 was
  rejected on a tie.
- **Reflections 2, 3 and 4**, after the registration was corrected, kept to `read_file` on the named files.
- **Five trials did not end normally and were scored as they stood.** Four seed trials exited after 52 or 53
  model requests with status `aborted` (CASE-008 run 2, CASE-009 run 1, CASE-005 run 1, CASE-007 run 6);
  the verifier scored each 0. One v2 trial (CASE-005 run 2) is flagged `timeout` at 636 s; the verifier
  scored it 100.
- The watcher `tools/wait_done.sh` reported "done" at 03:37 and 03:59 when the controller had only stopped.
  Its "done" means idle, not finished.

## What to keep in mind about the first 39 executions

Executions 1 to 39 (the seed's Pareto set, iteration 0, v2's Pareto set, and iteration 1's parent minibatch)
ran before the registration was corrected. The Target and its trials were not affected: the fault was in
the controller's and the reflection Sessions' context handling, and every trial's model, thinking level and
caps were verified. What it did affect is the two reflections written before 04:03, as described above.

## Corrections to the controller's report

`07-controller-report.md` is the controller's report as it wrote it, and
`07-final-answer.md` its final answer. Their scores, pool, iterations and execution count
match the records. One point of emphasis differs: both give "+6.67 points" as the result without saying that
it is one trial out of fifteen.

The controller's request counts (473 controller, 1107 evaluation, 106 reflection) stop at its capture cutoff
of 07:26 and leave out failed attempts; the figures below count every request in the Traces.

## Cost

No USD figure is recorded (`cost` null in every cell; the models are unpriced).

| Role | Model | Sessions | Requests | Tokens |
|---|---|---|---|---|
| Target | deepseek-v4.1-flash, max | 75 trials | 2 107 | 83.09 M input (78.07 M cached), 1.75 M output |
| Controller | gpt-6.1-sol, max | 1 | 509 (18 failed attempts) | 60.93 M total: 58.65 M cache read, 1.57 M cache write, 0.71 M output |
| Evaluation workers | gpt-6.1-sol, max | 75 | 1 110 (3 failed attempts) | 49.71 M total: 43.69 M cache read, 5.05 M cache write, 0.97 M output |
| Reflection | gpt-6.1-sol, max | 5 | 118 (12 failed attempts) | 8.42 M total: 7.09 M cache read, 1.24 M cache write, 0.09 M output |

The orchestration on gpt-6.1-sol used 119.1 M tokens, more than the Target's 84.8 M. Trial time was 6.79
hours in total (median 301 s, longest 636 s).

## Files in this directory

| File | Content |
|---|---|
| `00-infra-smoke*.log`, `jobs-smoke*/` | The infrastructure smoke trials on each gateway |
| `01-gepa-request.md` | The request the controller was given |
| `02-launch.sh`, `02-launch.out`, `controller-session.txt` | How the run was launched |
| `03-controller-session.log` | The controller's rendered history |
| `04-operator-decision.md`, `05-operator-resume.md`, `06-operator-resume.md` | The three messages the operator sent the controller |
| `operator-log.md` | Every operator action: approvals, audits, the stops and their cause |
| `07-controller-report.md`, `07-controller-result.json`, `07-final-answer.md` | The controller's report, machine-readable result and final answer |
| `winner-instruction-v5.md` | The winning instruction |
| `out/<experiment_id>/` | OUT records: `experiment.yaml`, `pool.json`, `executions.jsonl` (75), `events.jsonl`, `draws.jsonl`, `reflections/iteration-0…4/`, `measurements/`, the controller's own scripts |
| `scoreboard-sec-c.yaml` | The Benchmark's scoreboard |
| `jobs/sec-c/` | The Harbor trials, with the Target's Traces |
| `attempt1/`, `attempt2-medium/` | The two abandoned attempts, each with a `STATUS.md` |
| `snapshot.log`, `wait_done.log` | Snapshot timestamps and the watcher's log |

## Why the stuck cases stay at 0 (added 12-05, after the run)

Read from each trial's `verifier/assertions.json`, which the search never used. The verifier reports a
`partial_credit` next to the binary `reward`; the run scored on `reward` only.

| Case | Checks passed (non-excluded) | The check that fails |
|---|---|---|
| CASE-002 | 3/4 in all 9 executions | Salesforce note must contain `msg_marcus_003`; the Target cites `msg_marcus_004` |
| CASE-003 | 17/19 in all 4 | finance email must contain "TikTok" and "11 channel" |
| CASE-007 | seed 10/13 and 12/13; v2 7 and 10; v3 10, 10; v5 7, 7, 7; v6 6 | email to carlos.reyes with "Ava" and "June 2" fails in all 10; others vary |
| CASE-008 | 11/12 in all 9 | marketing email must contain "165" as a whole number; the Target writes "165.384615 (approximately 165.38)" |
| CASE-009 | seed, v4, v5 9/10; v2 (twice) and v6 6/10 | SMS must contain the literal "2 remaining"; the Target writes "2 total new Facilities emergencies remain" |

- The Target's actual output was inspected in one trial each for CASE-002, 008 and 009; CASE-003 and 007 are
  read from the assertion lists only.
- By fraction of checks passed on the Pareto set: seed 92.8 %, v2 91.4 %, v5 93.3 %.
- The reflection prompt carries `Score: 0 / 100` per cell and the Trace path, nothing about which check
  failed (`reflections/iteration-3/prompt.txt`). In these Traces the workflow looks complete, so the
  reflection model has no way to find the failing detail.
- On CASE-007 and CASE-009 some children passed fewer checks than the seed. Binary scoring records all of
  them as 0, so the search could not see the regression.
- This is a property of the toolkit's adaptation (Rubric private, score-only feedback), not of GEPA as
  published: the paper's feedback function passes the evaluator's textual feedback to reflection.

