# Run 1 — GEPA on Sec A (Data Analysis Bench), DeepSeek-V4-Flash

> Copied from the author's run records. File and directory names below refer to those records, which are not in this repository. Model gateway host names and local paths are removed.

- Date: 2026-12-01, 20:59–22:55 (UTC+8). Controller session `session-2026-12-01-20-59-53-1351adfc`.
- Target: `gepa_target`, `custom/DeepSeek-V4-Flash`, thinking medium. Controller + reflection: `custom/Opus 5.5`.
- Benchmark: `penguinharness-benchmark-sec-a`, split 5/5 by case number.
  Feedback: CASE-001, 003, 005, 007, 009. Pareto: CASE-002, 004, 006, 008, 010.
- Budget: smoke profile, B = 29 Target executions (5 seed Pareto + 8 × 3), R = 1, b = 3, seed 0. All 29 used.
- Trial caps: 15 min, 100 turns, at most 4 concurrent trials.

## Result: no improvement

| | Pareto average | 002 | 004 | 006 | 008 | 010 |
|---|---|---|---|---|---|---|
| Seed (v1, empty instruction) | 80.00 | 100 | 0 | 100 | 100 | 100 |
| Winner (= seed, v1) | 80.00 | 100 | 0 | 100 | 100 | 100 |

No held-out test ran (no test Benchmark was given). 80.00 is a Pareto-set score, not a held-out one.

| Iter | Minibatch | Parent v1 scores | Child | Child scores | Outcome |
|---|---|---|---|---|---|
| 0 | 009, 005, 003 | 100, 100, 0 = 200 | v2 | 100, 100, 0 = 200 | rejected (tie) |
| 1 | 001, 007, 007 | 0, 100, 100 = 200 | v3 | 0, 100, 100 = 200 | rejected (tie) |
| 2 | 003, 001, 009 | 0, 100, 100 = 200 | v4 | 0, 100, 100 = 200 | rejected (tie) |
| 3 | 005, 007, 007 | 300 | — | — | perfect, no reflection |
| 4 | 009, 007, 001 | 300 | — | — | perfect, no reflection |

## Every Target execution, by feedback case

| Case | Scores in order (version) |
|---|---|
| CASE-001 dabstep_real_fees_1681 | v1 0, v3 0, v1 100, v4 100, v1 100 |
| CASE-003 workspacebench_taobao_permissions | v1 0, v2 0, v1 0, v4 0 |
| CASE-005 prepbench_loyalty_tier_normalization | v1 100, v2 100, v1 100 |
| CASE-007 harveylab_reps_diligence_discrepancy | v1 100 ×5, v3 100 ×2 |
| CASE-009 longda_nscg_telework | v1 100 ×3, v2 100, v4 100 |

## Why nothing was admitted

1. Sec A is near the ceiling for this Target. Three of five feedback cases scored 100 in every run, and four
   of five Pareto cases scored 100. Only CASE-001 and CASE-003 left anything to gain.
2. Scores are 0 or 100 and they are noisy. The same empty instruction v1 scored 0, then 100, then 100 on
   CASE-001. GEPA admits a child only on a strictly higher minibatch total, so a child needs a case to flip
   from 0 to 100 inside its own three runs. All three children tied their parent at 200 vs 200.
3. The reflection model did its part. Its instructions addressed the failing cases: iterations 0 and 2 wrote
   rules for the Taobao permission matrix (CASE-003), iteration 1 wrote wildcard rules for the DABstep fee
   case (CASE-001). See `out/*/reflections/iter*-instruction.md`.
4. CASE-003 scored 0 in all four runs, two of them with a targeted instruction. Either the Target cannot do
   it within 15 minutes and 100 turns, or the failure reason is only in the Rubric, which the reflection
   model cannot read.

This run shows the plugin's whole flow works end to end. It does not show whether GEPA improves a Target,
because the Benchmark left too little room. Run 2 uses a harder Benchmark for that reason.

## Cost (tokens; no prices are configured, so no USD)

| Role | Tokens |
|---|---|
| Target, 29 trials | 35,149,675 input, 701,292 output |
| Reflection, 3 Sessions | 1,164,956 |
| Evaluation workers, 29 Sessions | 7,850,064 |
| Controller Session | 25,449,955 (559 requests) |

## Infrastructure problems met, and their fixes

- `docker compose build` ignored the env proxy: isolated `DOCKER_CONFIG` with `proxies`.
- Adapter pinned at 8a507af cannot read the 0.2.20 `projects/` layout: adapter at main b3e0653.
- Four concurrent seed trials failed `server_failed` (in-container server not ready within 30 s): local patch
  `agents/penguin_agent/run.sh` `wait-project` 30 → 180 s. The four trials were rerun and are not counted.
- A worker's `rm -rf` hit the command policy's `ask` rule: decided through
  `POST /api/sessions/<id>/approvals/<toolCallId>`.

## Files in this directory

| File | Content |
|---|---|
| `01-infra-smoke-harbor.log` | The one-trial Harbor smoke before the run (reward 1.0, 7m11s) |
| `02-gepa-request.md` | The exact request sent to the controller Session |
| `03-controller-session.log` | The controller Session's full rendered history (3.5 MB) |
| `04-final-report.md` | The controller's final answer |
| `out/20261201T130051Z-gepa_target/` | The Skill's OUT records: `report.md`, `experiment.yaml`, `pool.json`, `draws.jsonl`, `log.jsonl`, `repairs.md`, `cells/`, `reflections/` |
| `scoreboard-sec-a.yaml` | Copy of the Benchmark's scoreboard after the run |
| `jobs/infra-smoke-dabstep*/` | The four infra smoke jobs (1–3 failed, 4 passed) |
| `jobs/sec-a/` | Every Harbor trial of the run, copied from the Benchmark's `.jobs/` (Traces under `<trial>/agent/penguin/traces/`) |
| `snapshot.log` | Timestamps of the 5-minute log snapshots |
