# Run 6 — GEPA on Sec C with verifier feedback (toolkit 0.2.0), runs = 3, B = 75, thinking max

> Copied from the author's run records. File and directory names below refer to those records, which are not in this repository. Model gateway host names and local paths are removed.

Finished 2026-12-06 08:50 UTC+8. **The winner is v2 at 53.33 against the seed's 46.67 on the official score:
8 of 15 Pareto trials passed against 7 of 15 (Fisher exact p = 1.00). This run does not show that GEPA improved
the Target on the Pareto set.** On the feedback cases the change worked: every child solved every case of its
minibatch (9 of 9 trials, against 2 of 9 for the parents on the same cases, p = 0.002).

Purpose: run 5 showed that the cases stuck at 0 were each missing one or two literal checks, and that toolkit
0.1.0 told the reflection model only `Score: 0 / 100`. Run 6 repeats run 5 with toolkit 0.2.0 and its two opt-in
parameters, to see what happens when the reflection model is told which checks failed.

## Setup

Same as run 5 except for the lines marked *new*.

- *new* Plugin `@amanyara/gepa-rsi-toolkit` 0.2.0 (commit `694e9fa`, Skill `2026.12.05.1`), with
  `feedback_detail: failed_checks` (the failed verifier checks of each minibatch cell follow its `Score:` line
  in the reflection prompt) and `search_score: partial_credit` (the search, the pool and the selection use
  100 × the verifier's partial credit, held at 99 until the trial is solved). The scoreboard keeps the official
  reward × 100. Pareto cells are read with `feedback.py --score-only`.
- Benchmark: `penguinharness-benchmark-sec-c` (AutomationBench 1.0.6), split 5/5 by case number.
  - Feedback: CASE-001 sales-501, CASE-003 marketing-1040, CASE-005 support-1511, CASE-007 hr-5066,
    CASE-009 operations-1271.
  - Pareto: CASE-002 sales-504, CASE-004 operations-1323, CASE-006 finance-4020, CASE-008 marketing-1011,
    CASE-010 operations-1386.
- Target: fresh Agent `gepa_target_sec_c7`, `custom/deepseek-v4.1-flash` (served as
  `deepseek-v4-1-flash-261017`), thinking max, empty seed.
- Controller, evaluation workers and reflection: `custom/gpt-6.1-sol`, thinking max, unchanged for the run.
- Budget: B = 75, R = 3 on the Pareto set, b = 3, RNG seed 0. **81 spent** (ceiling B + 2b + P×R = 96): B is
  checked before an iteration starts, and the last iteration began at 60.
- Caps: 10 min and 50 turns per trial, at most four trials at a time, `shared-network.yaml`.
- Gateway: the same internal gateway as run 5, for both models.
- Controller Session: `session-2026-12-05-17-58-08-a941abba`; experiment id
  `20261205T095827Z-gepa_target_sec_c7`.
- Request: `01-gepa-request.md`; launcher: `02-launch.sh`.
- Wall time: 2026-12-05 17:58 to 2026-12-06 08:50, 14 h 52 min. Of that, 8 h 26 min were lost to a stop of the
  controller and a failed resume (see Events); the run itself took about 6 h 26 min.

## Result

Official score = reward × 100, as on the scoreboard. Search score = the partial-credit score the search used.
Each cell is three trials.

| Candidate | Parent | Official avg (trials passed) | Search avg | CASE-002 | CASE-004 | CASE-006 | CASE-008 | CASE-010 |
|---|---|---|---|---|---|---|---|---|
| v1, seed (empty) | — | 46.67 (7/15) | 90.45 | 0/3 | 1/3 | 3/3 | 0/3 | 3/3 |
| **v2, winner** | v1 | **53.33 (8/15)** | **92.78** | 0/3 | 3/3 | 3/3 | 0/3 | 2/3 |
| v3 | v2 | 53.33 (8/15) | 85.41 | 0/3 | 2/3 | 3/3 | 0/3 | 3/3 |
| v4 | v2 | 46.67 (7/15) | 91.43 | 0/3 | 1/3 | 3/3 | 0/3 | 3/3 |

- v2 leads on the search average, and wins on the official average too (it ties v3 and is the earlier).
- v2 against the seed: CASE-004 went from 1/3 to 3/3 and CASE-010 from 3/3 to 2/3. One trial net.
- CASE-002 and CASE-008 scored 0 in all 24 trials, under every instruction.
- The live State is v2 (`instruction.md` sha256 `0d8753a18875…`, 15 363 bytes):
  `winner-instruction-v2.md`.

## Iterations

| Iteration | Parent | Minibatch | Parent: official / search total | Child | Child: official / search total | Outcome | Executions after |
|---|---|---|---|---|---|---|---|
| seed | — | — | — | v1 | — | Pareto measured | 15 |
| 0 | v1 | CASE-009, 005, 003 | 0 / 179.47 | v2 | 300 / 300.00 | admitted | 36 |
| 1 | v2 | CASE-001, 007, 007 | 0 / 235.90 | v3 | 300 / 300.00 | admitted | 57 |
| 2 | v2 | CASE-009, 001, 003 | 300 / 300.00 | — | — | perfect parent, no reflection | 60 |
| 3 | v2 | CASE-007, 005, 005 | 200 / 276.92 | v4 | 300 / 300.00 | admitted | 81 |

Three reflections, three admissions, no rejection. In run 5 the same setup admitted two of five children, both
on CASE-005 alone.

## The feedback cases: the change works there

Checks passed / checks counted, per trial, for all 21 minibatch cells:

| Case | v1 | v2 | v3 | v4 |
|---|---|---|---|---|
| CASE-001 | — | 2/3, 3/3 | 3/3 | — |
| CASE-003 | 17/19 | 19/19, 19/19 | — | — |
| CASE-005 | 0/16 | 16/16 ×3 | — | 16/16 ×2 |
| CASE-007 | — | 12/13, 10/13, 10/13 | 13/13 ×2 | 13/13 |
| CASE-009 | 9/10 | 10/10, 10/10 | — | — |

- Every check that a reflection prompt listed as failed passed in the child's trial of the same case.
  - Iteration 0 listed "2 remaining" (CASE-009), "TikTok" and "11 channel" (CASE-003) and all 16 checks of
    CASE-005. v2 passed all of them, and passed them again as a parent in iterations 2 and 3.
  - Iterations 1 and 3 listed CASE-007's emails ("Ava" and "June 2", and others). v3 and v4 passed 13/13.
- CASE-003, 007 and 009 scored 0 in every execution of run 5 (4, 10 and 6 executions). Here they are solved
  after one reflection each.
- v2 never saw CASE-007 and scored 0 on it three times (10 to 12 of 13 checks). The fix arrived only with the
  children that were shown its checks.
- Caveat on CASE-005: the seed's 0/16 was a trial that hit the 10-minute cap (610 s, agent aborted), as in
  run 5. v2 and v4 finish it in time, five times out of five.

## The Pareto cases: nothing transferred

Checks passed / checks counted per trial, and the check that fails. These were read by the operator after the
run; the reflection model never saw them.

| Case | v1 | v2 | v3 | v4 | Failing check |
|---|---|---|---|---|---|
| CASE-002 | 3/4 ×3 | 3/4 ×3 | 3/4, 3/4, 0/4 | 3/4 ×3 | Salesforce note must contain `msg_marcus_003` (all 12) |
| CASE-004 | 6/7, 7/7, 6/7 | 7/7 ×3 | 7/7, 7/7, 6/7 | 6/7, 7/7, 6/7 | email to s.chen must contain "Finance" |
| CASE-006 | 9/9 ×3 | 9/9 ×3 | 9/9 ×3 | 9/9 ×3 | — |
| CASE-008 | 11/12, 11/12, 10/13 | 11/12 ×3 | 11/12, 10/13, 10/13 | 11/12 ×3 | marketing email must contain "165" (all 12) |
| CASE-010 | 11/11 ×3 | 11/11, 11/11, 11/12 | 11/11 ×3 | 11/11 ×3 | `slack_message_not_exists` for SHP-810 (v2, once) |

- CASE-002 and CASE-008 fail the same single check as in run 5, in every trial. No instruction touched it.
- CASE-004 moves between 1/3 and 3/3 across candidates on one check; run 5 saw 3/3, 1/3 and 3/3 on the same
  case. With three trials per cell this is within what repeated runs of one instruction give.
- v3 is the longest instruction (32 801 bytes, against 15 363 for v2 and 25 577 for v4) and the only candidate
  that lost partial credit: one CASE-002 trial at 0/4, two CASE-008 trials at 10/13 (one of them at the time
  cap).

## What the run shows

1. Giving the reflection model the failed checks fixes the cases whose checks it is given. This is the part of
   GEPA that toolkit 0.1.0 had left out, and it accounts for runs 1 to 5 admitting children only by chance.
2. What the reflection model writes is case-specific. The instructions contain the literal strings of the
   feedback checks ("2 remaining", "TikTok", "11 channel" in v2; "June 2" in v3 and v4). The source prompt asks
   for exactly that ("niche and domain specific factual information"). None of it applies to another task.
3. The feedback and the Pareto sets are ten different tasks, and each stuck Pareto case fails on a detail of
   its own. So the Pareto score did not move: 8/15 against 7/15, the same one-trial margin as run 5 (9/15
   against 8/15).
4. Partial credit did what it was added for: it separated candidates that the official score ties (v3 at 85.41
   against v2 at 92.78, both 53.33 official), and it made every admission a real difference instead of a tie
   break. It did not change which candidate won.
5. Not tested here: a setup where the feedback and the Pareto sets share tasks (for example repeated variants
   of one task), which is the setting of the paper's benchmarks and the one where case-specific rules can
   transfer.

## Checks made after the run

- All 81 executions were compared with their trial directories: the recorded official score equals the
  `reward` in `result.json` × 100, the recorded search score equals `feedback.py --score-only` rerun on the
  trial, every trial ran at thinking max, and every trial's usage names only `custom/deepseek-v4.1-flash`.
  No mismatch. 81 distinct trial directories.
- Executions by State: v1 15 Pareto + 3 minibatch, v2 15 + 12, v3 15 + 3, v4 15 + 3.
- The three reflection prompts (`out/…/reflections/iteration-{0,1,3}-prompt.txt`) were searched for the
  Pareto case ids, the Pareto task names, `msg_marcus`, `SHP-810`, `assertions.json`, `rubric/` and
  `pool.json`: no hit. Each has three `## Feedback` blocks, with 19, 5 and 3 failed-check lines.
- The live State's `version` is 2 and its `instruction.md` hashes to the winner's. Snapshots v1 to v4 exist.
- Four trials ended abnormally and are scored as the verifier scored them: seed CASE-008 run 3 (agent aborted,
  566 s, 10/13), iteration 0 parent CASE-005 (aborted at the cap, 0/16), iteration 1 parent CASE-001 (639 s,
  2/3), v3 CASE-008 run 2 (timeout, 10/13).

## Events

Details and times: `operator-log.md`.

- 12-05 19:07: one controller request was retried by the harness and completed. The controller stopped itself
  because the request told it to stop "if your own requests start failing with gateway errors". Operator
  error: that sentence had already caused a stop in run 5 and was copied into this request unchanged. Nobody
  was attending; the run sat idle from 19:12 to 03:28 with 12 of 15 seed cells done.
- 12-06 03:31: the first resume failed. A Session resumed after hours idle is rebuilt from disk and its input
  is estimated by character count: 532 836 tokens against a real 217 336, above the registered window of
  400 000, so every reply was capped at 512 tokens. Ten requests failed (seven cut off, three truncated tool
  calls). Fixed at 03:37 by registering `custom/gpt-6.1-sol` with a window of 1 050 000; the second resume at
  03:38 worked. The resume message and the controller's report say "six" failed requests; ten is the count in
  the Trace.
- Approvals (`windows-format-volume` false positive on workers' closing scripts): six. One at 18:35 went
  unanswered; the controller gave the worker up after 15 minutes and a recovery worker scored the existing
  trial, with no Target rerun. Five were read and allowed (04:33, 06:12, 06:23, 07:41, 08:17), each after
  about one minute. No command was denied except the stale one of 18:35, after its cell had been recovered.
- Controller requests: 394 completed, 12 retried (the ten above and two streams that ended early). Three
  context compactions (03:54, 06:51, 08:40).
- Deviation recorded by the controller and accepted: workers and reflections were launched with
  `agent_id: default_agent` named explicitly, because the harness rejected the empty field. Same Agent.

## Cost

No price is registered for either model on this gateway, so no USD figure exists.

- Target, 81 trials: 83 719 425 input tokens (78 365 184 of them cached) and 1 918 786 output tokens. Mean
  trial 313 s.
- Controller Session: 60 570 855 tokens in total (58 980 957 cache read, 1 091 677 cache write, 498 221
  output). Workers and reflections: 85 subagent Sessions, usage in their own Traces, not summed here.

## Files in this directory

- `01-gepa-request.md`, `02-launch.sh`, `02-launch.out`, `controller-session.txt`: the launch.
- `04-operator-resume.md`, `05-operator-resume.md` (and `.out`): the two resume messages.
- `operator-log.md`: every operator action. `wait_run.log`, `snapshot.log`: the watchers.
- `03-controller-session.log`: the controller Session rendered at the last snapshot.
- `07-controller-report.md`, `07-controller-report.stopped.md`, `07-controller-comparison.json`,
  `07-final-answer.md`: the controller's own report, its report at the stop, its matched comparison and its
  last reply.
- `winner-instruction-v2.md`: the winner's instruction.
- `out/20261205T095827Z-gepa_target_sec_c7/`: the experiment's records (`experiment.yaml`,
  `executions.jsonl`, `iterations.jsonl`, `pool.json`, `draws.jsonl`, `reflections/`, `proposals/`,
  `feedback/`).
- `jobs/sec-c/`: the Benchmark's Harbor job directories, this run's 81 trials among them.
- `scoreboard-sec-c.yaml`: the Benchmark's scoreboard after the run.
