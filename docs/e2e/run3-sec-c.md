# Run 3 — GEPA on Sec C (AutomationBench), one controller model (Opus 5.5) throughout

> Copied from the author's run records. File and directory names below refer to those records, which are not in this repository. Model gateway host names and local paths are removed.

Finished 2026-12-03 16:31 UTC+8. **No improvement: the seed won at 60.00, and all four iterations were rejected.**

Purpose: a clean repeat of run 2 with one controller and reflection model from start to finish (run 2 switched
from Claude Sonnet 5.5 to Opus 5.5 mid-iteration-0). Same Benchmark, split, Target model and budget as run 2.

## Setup

- Benchmark: `penguinharness-benchmark-sec-c` (AutomationBench 1.0.6), split 5/5 by case number.
  - Feedback: CASE-001, 003, 005, 007, 009.
  - Pareto: CASE-002, 004, 006, 008, 010.
- Target: fresh Agent `gepa_target_sec_c3`, `custom/DeepSeek-V4.1-Flash`, thinking medium, empty seed.
- Controller and reflection model: `custom/Opus 5.5`, unchanged for the whole run.
- Budget: smoke profile, B = 29, R = 1, b = 3, seed 0. **29 spent exactly.**
- Controller Session: `session-2026-12-02-22-05-47-a17196b6`; experiment id
  `20261202T140844Z-gepa_target_sec_c3`.
- Wall time: started 2026-12-02 22:05, one hour of work, then blocked 15 h on an approval (see below), finished
  2026-12-03 16:31. About 3.5 h of actual run time.

## Result

| | Pareto average | 002 | 004 | 006 | 008 | 010 |
|---|---|---|---|---|---|---|
| **Seed (v1, empty instruction) — winner** | **60.00** | 0 | 100 | 100 | 0 | 100 |

No other pool member. No held-out test (`test_benchmark_id` not given).

## Iterations

| iter | parent | minibatch | parent total | child | child total | outcome |
|---|---|---|---|---|---|---|
| 0 | 0 (v1) | 009, 005, 003 | 0 (0,0,0) | v2 | 0 (0,0,0) | rejected (tie) |
| 1 | 0 (v1) | 001, 007, 007 | 100 (0,100,0) | v3 | 100 (100,0,0) | rejected (tie) |
| 2 | 0 (v1) | 003, 001, 009 | 100 (0,100,0) | v4 | 100 (0,100,0) | rejected (tie) |
| 3 | 0 (v1) | 005, 007, 007 | 0 (0,0,0) | v5 | 0 (0,0,0) | rejected (tie) |

Budget check before iteration 4: 29 spent ≥ 29 → stop. Freeze: seed v1; the Target's live State was restored
from `snapshots/v1.tar.gz` and verified.

## Comparison with run 2 — the same experiment, a different seed score

| | Run 2 (Sonnet→Opus) | Run 3 (Opus throughout) |
|---|---|---|
| Seed (empty instruction) on the Pareto half | 20.00 (only CASE-006 passed) | 60.00 (CASE-004, 006, 010 passed) |
| Best Pareto average | 60.00 (v4, written in iteration 2) | 60.00 (the seed itself) |
| Improvement over the seed | **+40** | **0** |

The two runs share the split, the Target model and the thinking level, so the 40-point seed difference is a
property of the Benchmark at `runs = 1`, not of GEPA: CASE-004 and CASE-010 each scored 0 and 100 on the same
empty instruction in the two runs. A case flip moves the 5-case average by 20 points, and GEPA admits a child
only when a 3-case minibatch total is strictly higher, so one flip decides the iteration.

Run 2's improvement is still real as a selection result: v4 passed CASE-004 and CASE-010 where that run's own
seed had failed both. Run 3 shows that this does not reliably reproduce, which is what the single-run noise
predicts.

## Events

- **15-hour stall.** At 2026-12-02 23:01 the controller, restoring the v1 snapshot for iteration 1, ran a
  command whose `rm -rf` stage cleanup hits the command policy's ask rule and waited for approval. The
  operator's watcher for the run had been started with `nohup` and had no notification path, so the stall was
  found only at 14:08 on 12-03. Approved at 14:08; the run resumed exactly where it stopped. Nothing was lost
  or re-run by the stall.
- After that, the operator told the controller in a steering message to stop using `rm -rf` and to leave its
  `mktemp` stages in place; two later approval prompts (snapshot inspections) were approved as they came.
- The controller's final answer (`04-final-report.md`) contains two inaccuracies, corrected here:
  - it says the Pareto set was "the same as the feedback set (no separate `pareto_benchmark_id` given)". The
    request did give `pareto_benchmark_id` and a disjoint Pareto case list, and the Pareto measurement on the
    scoreboard used exactly CASE-002/004/006/008/010. Only the sentence is wrong.
  - it says the GEPA source was "not verified in this run". The Skill pins
    `gepa-ai/gepa@8f287de942f41a6d1e0e7e5b2d576247c4bedee9`; the controller did not check it against the
    repository, which the skill's report format expects.
- The controller wrote no `report.md` into OUT; its final answer was saved from the Session as
  `04-final-report.md`.

## Cost

No USD figure is recorded (`cost_usd` null everywhere; models unpriced). Reflection Sessions ran on Opus 5.5,
one per iteration; per-Session token usage was not summed.

## Files in this directory

| File | Content |
|---|---|
| `01-gepa-request.md` | The request the controller was given |
| `02-launch.sh`, `02-launch.out`, `controller-session.txt` | How the run was launched |
| `03-controller-session.log` | The controller's rendered history |
| `04-final-report.md` | The controller's final answer, saved from the Session |
| `out/<experiment_id>/` | OUT records: `experiment.yaml`, `pool.json`, `iterations.jsonl`, `draws.jsonl`, reflection prompts/replies, proposed instructions |
| `scoreboard-sec-c.yaml` | The Benchmark's scoreboard (run 3's seed 60.00 entry is the last one) |
| `jobs/sec-c/` | Every Harbor trial of the run, with the Target's Traces |
| `snapshot.log` | Timestamps of the 5-minute snapshots |
