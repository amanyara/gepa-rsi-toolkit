# Run 4 — GEPA on Sec B (DeepSWE v1.1), Opus 5.5 controller

> Copied from the author's run records. File and directory names below refer to those records, which are not in this repository. Model gateway host names and local paths are removed.

Finished 2026-12-04 02:50 UTC+8. **No improvement: the seed won at 60.00. Six iterations ran; three were
skipped because the parent scored 100 on every minibatch case, and the three children written in the other
three were all rejected.**

Purpose: add the missing Sec B to the report. Same protocol as run 3: 5 feedback + 5 Pareto cases, fresh Target,
Opus 5.5 controller and reflection model throughout, smoke budget.

## Setup

- Benchmark: `penguinharness-benchmark-sec-b` (DeepSWE v1.1, real repositories, hidden tests on the committed
  diff), split 5/5 by case number.
  - Feedback: CASE-001 prometheus, CASE-003 dateutil, CASE-005 superjson, CASE-007 etree-xml, CASE-009 kysely.
  - Pareto: CASE-002 expr, CASE-004 httpx, CASE-006 katex, CASE-008 bandit, CASE-010 pest.
- Target: fresh Agent `gepa_target_sec_b`, `custom/DeepSeek-V4.1-Flash`, thinking medium, empty seed.
- Controller and reflection model: `custom/Opus 5.5`, unchanged for the whole run.
- Budget: smoke profile, B = 29, R = 1, b = 3, seed 0. **32 spent**: iteration 5 started at 26 (under B) and
  its parent and child minibatches took it to 32. The ceiling is B + 2b + P×R = 40.
- Caps from the statements: 30 min and 250 turns per trial; **two concurrent trials on this host** (each trial
  is 2 CPU / 8 GB and a verifier container runs beside it; the host is 8 CPU / 31 GB).
- Network: the agent phase is no-network except the model host, so no `shared-network.yaml`; every trial passes
  `--allow-agent-host <model gateway host>` and goes through Harbor's egress sidecar.
- Controller Session: `session-2026-12-03-17-36-06-1ed0a9a5`; experiment id
  `20261203T093808Z-gepa_target_sec_b`.
- Request: `02-gepa-request.md`; launcher: `03-launch.sh`.
- Wall time: 2026-12-03 17:36 to 2026-12-04 02:50, 9 h 14 min, including two pauses on gateway quota
  (17:48–17:59 and 20:03 to about 20:14).

## Preparation

| Step | Result |
|---|---|
| Task data | `Prism-Shadow/deepswe` @ `117b0bb2860fce7ee37b72d7802ea2ee879d3c5a` (local checkout) |
| Images | All 10 task images (`public.ecr.aws/d3j8x8q7/swe-bench-202605:<tag>-v1.1`, ~5 GB each) pulled. List: `images.txt`, log: `00-image-pull.log` |
| Infra smoke 1 (`jobs/infra-smoke-prometheus`) | Failed in 10 s: Harbor builds its egress sidecar with `docker buildx`, and no buildx plugin was installed (`unknown flag: --file`) |
| Infra smoke 2 (`jobs/infra-smoke-prometheus-2`) | Failed in 1 m 5 s: buildx present, but the sidecar's base image could not be resolved (`auth.docker.io` timeout inside buildx) |
| Fix | Pulled `gogost/gost@sha256:afc01377…` with `docker pull`, rebuilt the sidecar with the classic builder (a copy of Harbor's Dockerfile without `--chmod`, plus `RUN chmod`) and tagged it `harbor-prebuilt:harbor-docker-egress-control-sidecar--9af3dc172792cee8`, so Harbor finds the image and skips its build |
| Infra smoke 3 (`jobs/infra-smoke-prometheus-3`) | Passed: agent ran with the egress sidecar healthy, 10 m cap, reward 0 (`f2p 0/17`, `p2p 28/28`, `partial 0.62`), 2.79 M input / 50 k output tokens. The 10-minute cap is why no failing test flipped; real trials get 30 minutes |

## Result

| | Pareto average | 002 expr | 004 httpx | 006 katex | 008 bandit | 010 pest |
|---|---|---|---|---|---|---|
| **Seed (v1, empty instruction) — winner** | **60.00** | 100 | 0 | 100 | 100 | 0 |

No other pool member: no child was admitted, so none was measured on the Pareto set. No held-out test
(`test_benchmark_id` not given), so 60.00 is a selection-set score.

The two Pareto zeros are near-misses under a binary reward:

| Case | fail-to-pass | pass-to-pass | partial | reward |
|---|---|---|---|---|
| CASE-004 httpx | 108 / 108 | 1350 / 1404 | 0.964 | 0 |
| CASE-010 pest | 101 / 104 | 249 / 250 | 0.989 | 0 |

## Iterations

The parent is always the seed (v1).

| iter | minibatch | parent total | child | child total | outcome | spent after |
|---|---|---|---|---|---|---|
| 0 | 009, 005, 003 | 300 (100, 100, 100) | — | — | perfect parent, no reflection | 8 |
| 1 | 001, 007, 007 | 300 (100, 100, 100) | — | — | perfect parent, no reflection | 11 |
| 2 | 003, 001, 009 | 200 (0, 100, 100) | v2 | 200 (0, 100, 100) | rejected (tie) | 17 |
| 3 | 005, 007, 007 | 100 (0, 0, 100) | v3 | 0 (0, 0, 0) | rejected | 23 |
| 4 | 009, 007, 001 | 300 (100, 100, 100) | — | — | perfect parent, no reflection | 26 |
| 5 | 003, 005, 005 | 100 (0, 100, 0) | v4 | 0 (0, 0, 0) | rejected | 32 |

Budget check before iteration 6: 32 spent ≥ 29 → stop. Freeze: seed v1; the Target's live State was restored
from `snapshots/v1.tar.gz` and its digest matched the recorded one (`0454cd7e…a7d00`).

The three child instructions (none admitted):

- **v2** (`2096b184…`, 5.9 KB): facts about the environment — the branch is `master`, not `main`; there is no
  git identity, so commit with a one-off author; there is no network; do not rediscover the container.
- **v3** (`c6bdcdaa…`, 6.2 KB): a numbered work procedure — extract the literal requirements first, match the
  repository's conventions, give your own tests a unique name prefix so they cannot collide with the hidden
  tests, branch and commit before finishing.
- **v4** (`3708ea4f…`, 7.4 KB): two rules presented as the ones that decide the score, plus: do not look for
  upstream pull requests or the hidden tests, and the dependencies are already installed.

## Every scored cell of the 27 feedback executions

| Case | Seed (v1) | Children |
|---|---|---|
| CASE-001 prometheus | 100, 100, 100 | v2: 100 |
| CASE-003 dateutil | 100, 0 (65/67), 0 (timeout, 0/67) | v2: 0 (65/67); v4: 0 (65/67) |
| CASE-005 superjson | 100, 0 (79/80), 100, 0 (79/80) | v3: 0 (79/80); v4: 0 (79/80), 0 (78/80) |
| CASE-007 etree-xml | 100, 100, 0 (51/52), 100, 100 | v3: 0 (timeout, 0/52), 0 (timeout, 0/52) |
| CASE-009 kysely | 100, 100, 100 | v2: 100 |
| **Pass rate** | **13 of 18** | **2 of 9** |

The fraction in brackets is fail-to-pass tests passed; pass-to-pass was complete in every feedback cell.

## What the run shows

- **The feedback set is close to the ceiling for the empty seed.** Three of six iterations drew a minibatch the
  seed passed entirely, and GEPA skips reflection on a perfect parent. Those three iterations cost 9 of the 32
  executions and produced no candidate. This is the same pattern as run 1 on Sec A.
- **Every zero that was not a timeout was a near-miss.** Of the 32 executions, 14 scored 0. Three were
  30-minute timeouts. The other 11 had a partial score of 0.964 or higher: one to three hidden fail-to-pass
  tests short (CASE-010 also broke one existing test), or (CASE-004) all fail-to-pass tests passed with 54
  existing tests broken. The reward is binary, so these count the same as writing nothing.
- **The same empty instruction flips between 0 and 100.** CASE-005 scored 100, 0, 100, 0 on the seed;
  CASE-003 scored 100, 0, 0; CASE-007 scored 100, 100, 0, 100, 100. With `runs = 1` and a 3-case minibatch,
  one flip is 100 points of minibatch total, which is the size of the largest parent–child gap seen.
- **No child did better than its parent on any cell.** v2 reproduced the parent's three scores exactly. v3
  and v4 scored 0 on all three of their cells, against a parent total of 100 each time. v3's two CASE-007
  executions both hit the 30-minute cap with no fail-to-pass test passing; the seed never timed out on
  CASE-007 in five executions, though its last one finished 30 seconds under the cap. Nine child cells are too
  few to say the instructions hurt, but nothing here suggests they helped.

## Events

- **17:48 gateway billing interruption.** From 17:48 every model request answered `402 Insufficient balance
  for request` (`billing_error`). The two seed workers (CASE-002, CASE-004) died before their trials
  started; nothing was measured and nothing counted against B. The controller went idle at 17:49.
- **17:59 resumed.** The operator confirmed the gateway answered again and sent the same controller Session a
  steering message; it re-dispatched the seed's Pareto cells with fresh workers and job names and noted the
  interruption in `repairs.md`.
- **18:44 and 19:06–19:07 worker deaths on gateway 403.** Three workers died on `403 Service Error`. Two had a
  trial finished or still running (CASE-008 run 1, CASE-009 run 1); a recovery worker scored each from the
  finished trial without rerunning the Target. One (CASE-005 run 1) died before its trial started and was
  retried with a fresh worker; it is not a cell and does not count against B.
- **20:03 quota again.** The controller session's next request was refused with a 403 quota error, while a
  tiny direct probe to the same model still succeeded — the remaining balance covered small requests but not
  the controller's ~80k-token turns. The run paused at 11 executions spent and resumed at about 20:14 with one
  continuation message to the same session after the balance was topped up.
- **Reflection deviations**, both recorded in `repairs.md` and neither re-asked: the iteration 2 reflection
  Session made two `exec_command` calls its prompt did not allow, and one of them printed the tail of
  CASE-003's run-1 Trace; the iteration 3 reflection Session wrote a hand-off file although told to write none.
  Neither read a rubric, test, solution, verifier output or the pool.
- **Snapshot v2 repacked.** The first `v2.tar.gz` had `./` as its root instead of `agent_state/` and would not
  have restored; it was repacked from the preserved content and verified by extraction.
- **Three timeouts were scored as 0, not as evaluation failures**: CASE-007 runs 5 and 6 (v3) and CASE-003
  run 4 (seed). In each the agent hit the 30-minute cap and the verifier still ran on what was committed.
- No approval prompt stalled this run.

## Corrections to the controller's final answer

`04-final-report.md` is the controller's answer as it gave it. Its tables match the records. Three sentences
do not:

- "The one candidate that got as far as scoring (v4)". Three children were scored on their minibatches: v2
  at 200, v3 at 0, v4 at 0. None was scored on the Pareto set.
- "v2 and v4 were both rejected with three genuine zero-reward cells". v2 scored 0, 100, 100. The two children
  with three zeros are v3 (one near-miss and two timeouts) and v4 (three near-misses).
- "Iteration 5 was the last: B was already spent before it began". Before iteration 5 the count was 26, under
  B = 29, which is why it was allowed to start; it ended at 32. The freeze record in `iterations.jsonl` has
  this right.

The controller also rebuilt iteration 5's parent-cell ids from `cells.jsonl` after first writing them from
memory; the earlier file is kept as `iterations.jsonl.bak-iter5fix`. Scores and totals did not change. It wrote
no `report.md` into OUT.

## Cost

No USD figure is recorded (`cost` null in every cell, on the scoreboard and in the freeze record; the models
are unpriced). Harbor's `result.json` files give the Target's token use: **151.4 M input / 2.31 M output
tokens over the 32 trials**. The three reflection Sessions' Traces carry no usage block.

## Files in this directory

| File | Content |
|---|---|
| `00-image-pull.log`, `images.txt` | The ten task images and how they were pulled |
| `01-infra-smoke.sh`, `01-infra-smoke-harbor.log` | The infrastructure smoke trials |
| `02-gepa-request.md` | The request the controller was given |
| `03-launch.sh`, `03-launch.out`, `controller-session.txt` | How the run was launched |
| `03-controller-session.log` | The controller's rendered history |
| `04-final-report.md` | The controller's final answer, saved from the Session |
| `out/<experiment_id>/` | OUT records: `experiment.yaml`, `pool.json`, `cells.jsonl` (32 cells), `iterations.jsonl`, `draws.jsonl`, `repairs.md`, and the reflection prompt, reply and child instruction for iterations 2, 3 and 5 |
| `scoreboard-sec-b.yaml` | The Benchmark's scoreboard (one entry: the seed at 60.00) |
| `jobs/sec-b/` | All 32 Harbor trials of the run, with the Target's Traces (State archives excluded) |
| `jobs/infra-smoke-prometheus*` | The three infrastructure smoke jobs |
| `snapshot.log` | Timestamps of the 5-minute snapshots |
