# GEPA RSI Toolkit: end-to-end runs on a real PenguinHarness deployment

Follow-up to [Prism-Shadow/penguin-harness#1277](https://github.com/Prism-Shadow/penguin-harness/pull/1277), which asked for a matched baseline vs. GEPA run on a real deployment, with the model version noted.

## Summary

- The plugin (`@amanyara/gepa-rsi-toolkit`) was installed into a PenguinHarness 0.2.20 deployment the way a user installs it, and ran GEPA seven times through a model API: Sec A once, Sec B once, Sec C four times, and GDPEVO Essential "Service Ticket Resolution" once. That is 385 Target executions, plus 30 for a re-test of one result.
- The toolkit works end to end. Every run finished with a selected winner, a scoreboard and complete records.
- **No run shows an improvement that holds on cases the reflection model did not see.** The one run with a held-out test (run 7, GDPEVO Essential) scored 57.73 ± 1.37 for the baseline and 57.92 ± 11.72 for the GEPA winner.
- With the opt-in parameter `feedback_detail: failed_checks`, the instruction does improve on the feedback cases, and it does so by memorizing them. In run 7 the winning instruction contains a table of one training question's seven tickets and their expected outcomes, copied from the grader's descriptions of the failed scoring points. The parameter is off by default.

## Setup

| Item | Value |
|---|---|
| PenguinHarness | `@prismshadow/penguin-cli` 0.2.20, its own data root, server mode |
| Plugin | `@amanyara/gepa-rsi-toolkit` 0.1.0 (runs 1–5), 0.2.0 (run 6), 0.3.0 (run 7), installed with `penguin plugin install`; its Skill installed on the default Agent |
| How a run starts | `penguin run` on the default Agent with a written request to use the `gepa-rsi-toolkit` Skill. The Optimize tab was not used |
| Method | GEPA, [arXiv 2507.19457 v2](https://arxiv.org/abs/2507.19457v2), following [gepa-ai/gepa@8f287de](https://github.com/gepa-ai/gepa/tree/8f287de942f41a6d1e0e7e5b2d576247c4bedee9) with `optimize`'s defaults on one instruction: Pareto parent selection, minibatch of 3, strict improvement, no Merge |
| Cases | Harbor 0.23.0 trials in Docker, `penguin-harness-benchmark` adapter at `b3e0653`, the 0.2.20 install bundle |
| Roles | One controller Session runs the Skill; one worker Session per Target execution; one fresh reflection Session per iteration. The Target is a separate Test Agent created for each run |
| Baseline | The seed, an empty instruction, measured by the same run on the same cases, model, thinking level and caps as the winner |

Models, as the gateways reported them:

| Runs | Target | Controller, workers, reflection |
|---|---|---|
| 1 | Gateway id `DeepSeek-V4-Flash`, thinking medium. The reply's `model` field named an ERNIE 5.5 Flash endpoint, so the model behind this id is uncertain | Opus 5.5 |
| 2–4 | Gateway id `DeepSeek-V4.1-Flash`, thinking medium | Opus 5.5 (run 2 started on Claude Sonnet 5.5 and moved to Opus 5.5 during iteration 0, after the gateway failed) |
| 5–7 | `deepseek-v4.1-flash`, served as `deepseek-v4-1-flash-261017`, thinking max | `gpt-6.1-sol`, served as `gpt-6.1-sol-2026-09-29`, thinking max |

Runs 1–4 and runs 5–7 used different gateways, controller models and thinking levels. Scores are comparable inside a run, not across these two groups.

## Results

Scores are on 0–100. "Baseline" and "GEPA" are the seed's and the winner's averages on the Pareto set, the set GEPA selects on. B is the budget in Target executions and R the number of executions per Pareto case.

| Run | Date | Benchmark (feedback / Pareto cases) | B, R (spent) | Baseline | GEPA | Reading |
|---|---|---|---|---|---|---|
| 1 | 12-01 | Sec A, Data Analysis Bench (5 / 5) | 29, 1 (29) | 80.00 | 80.00 | Seed won. Three children tied their parent, two iterations had a perfect parent |
| 2 | 12-02 | Sec C, AutomationBench (5 / 5) | 29, 1 (34) | 20.00 | 60.00 | One child admitted. The re-test below reduces the gain to +13.33, not significant |
| 3 | 12-02 – 12-03 | Sec C, same split | 29, 1 (29) | 60.00 | 60.00 | Seed won. Four children tied. The same seed scored 20.00 in run 2 |
| 4 | 12-03 – 12-04 | Sec B, DeepSWE v1.1 (5 / 5) | 29, 1 (32) | 60.00 | 60.00 | Seed won. Three children rejected, three iterations had a perfect parent |
| 5 | 12-04 – 12-05 | Sec C, same split | 75, 3 (75) | 53.33 | 60.00 | 9 of 15 trials against 8 of 15, Fisher exact p = 1.00 |
| 6 | 12-05 – 12-06 | Sec C, same split, `failed_checks` and `partial_credit` | 75, 3 (81) | 46.67 | 53.33 | 8 of 15 against 7 of 15, p = 1.00. On the feedback cases the children passed 9 of 9 trials against the parents' 2 of 9 |
| 7 | 12-06 – 12-07 | GDPEVO Essential "Service Ticket Resolution": 5 training questions as feedback and Pareto set, 5 held-out test questions, `failed_checks` | 75, 3 (75), plus 30 test | 84.07 (training) | 93.33 (training) | Held-out test: 57.73 ± 1.37 against 57.92 ± 11.72. No gain |

All dates are 2026, UTC+8. The split in runs 1–6 is by case number: odd cases are the feedback set, even cases the Pareto set.

Re-test of run 2 (2026-12-04, no search): run 2's seed and its winner, each on the five Pareto cases three times, 30 trials. The seed passed 7 of 15 (46.67) and the winner 9 of 15 (60.00), Fisher exact p = 0.72. Run 2's 20.00 for the seed was one low draw.

## Run 7 in detail

Run 7 is the run on GDPEVO Essential that the review suggested, and the only one with a held-out test.

- Feedback set and Pareto set: the five training questions of the scenario, each run as an independent Harbor trial. There is no separate validation split, so the two sets are the same, as `optimize` does without a `valset`.
- Held-out test: the published Test Benchmark `penguinharness-benchmark-gdpevo-essential-service-ticket-resolution-test` (data at `Prism-Shadow/gdpevo-essential@cf7e729`), five cases. It was measured only after selection, three passes for the seed and three for the winner.
- Plugin 0.3.0 with `feedback_detail: failed_checks`; B = 75, R = 3; nine iterations, six reflections.

| Set | Baseline (empty instruction) | GEPA winner (v3) | Change |
|---|---|---|---|
| Training questions (feedback set = Pareto set, not held out) | 84.07 ± 4.08 | 93.33 ± 1.36 | +9.26 |
| Held-out test questions | 57.73 ± 1.37 | 57.92 ± 11.72 | +0.20 |

Each value is the mean ± sample standard deviation of three repetition means, where one repetition is one pass over the five cases.

Held-out test per case, three runs each:

| Test case | Baseline runs | Mean | Winner runs | Mean |
|---|---|---|---|---|
| 001 | 88.24, 100, 88.24 | 92.16 | 76.47, 76.47, 76.47 | 76.47 |
| 002 | 16.67, 16.67, 33.33 | 22.22 | 50.00, 16.67, 16.67 | 27.78 |
| 003 | 82.35, 70.59, 82.35 | 78.43 | 82.35, 82.35, 70.59 | 78.43 |
| 004 | 54.55, 54.55, 54.55 | 54.55 | 72.73, 72.73, 18.18 | 54.55 |
| 005 | 42.86, 42.86, 38.10 | 41.27 | 57.14, 57.14, 42.86 | 52.38 |
| Repetition means | 56.93, 56.93, 59.31 | 57.73 | 67.74, 61.07, 44.95 | 57.92 |

What happened:

- The whole training gain is training question 004, which went from 53.70 to 100. Three of the other four questions were already at 100 for the seed, and question 003 stayed at 66.67.
- The grader's descriptions of question 004's failed scoring points state the expected outcome, for example "Overdue suspended ticket TCK-5405 is routed to accounts payable and failed". The reflection model wrote a table of that question's seven tickets, with final status, team and reason code, into the instruction. That is memorization.
- Selection could not reject it, because the Pareto set is the feedback set.
- Where a description names no expected value (question 003, "Primary root cause is correctly identified"), five reflections changed nothing.
- On the held-out test the difference is +0.20, with the winner's three repetitions spread from 44.95 to 67.74. That is no evidence of a change in either direction.

Checks made after the run: all 105 scored executions match `verifier/reward.json` × 100 in their trial directories; every trial ran the instruction of the version it is recorded under (checked by hash); the first test trial started after selection was recorded; the six reflection prompts contain no test task name and none of the 17 record identifiers that occur only in the test tasks.

## What the seven runs show

1. The search loop runs on a real deployment as the Skill specifies: Pareto parent draws, minibatch admission, perfect-parent skips, budget accounting, selection, snapshots, scoreboard entries and the held-out test after selection. In runs 5, 6 and 7 every recorded score (261 executions) was checked against the verifier's output. The runs were not hands-off. An operator had to answer approval prompts, resume the controller after gateway failures and context-window faults, and fix image builds. Three reflection Sessions (two in run 4, one in run 5) went outside what their prompt allowed: two ran shell commands on a Trace and one wrote a hand-off file. None read a rubric, a solution, verifier output or the pool.
2. With the default feedback (the score alone), runs 1–5 admitted three children in total, and none on a gain that held up. The Sec C cases that stayed at 0 each missed one or two literal checks that the reflection model was never told about.
3. With `feedback_detail: failed_checks` (runs 6 and 7), the reflection model fixed the cases whose failed checks it was shown, by writing those cases' specifics into the instruction. The gain stayed on those cases: none on Sec C's five Pareto cases, which are different tasks, and none on GDPEVO's held-out questions, which share the scenario and the environment.
4. A score on the feedback set is therefore not evidence that an instruction is better. Selection needs a validation set separate from the feedback set (`pareto_benchmark_id`), and a held-out test (`test_benchmark_id`) is what shows whether a gain is real. No run here had both a separate validation set and a held-out test; GDPEVO's five training questions are too few to split.

## The two opt-in parameters

Both are off by default. With the defaults, no verifier detail reaches the reflection model.

- `feedback_detail: failed_checks` adds the failed verifier checks of minibatch cells to the reflection prompt. This is closer to the paper's feedback function. It also means the feedback cases' checks are no longer private to the instruction, and when a check's text states the expected answer, the reflection can copy it (run 7). Checks of a Pareto case or a test case are never shown.
- `search_score: partial_credit` runs the search on the verifier's partial credit while the scoreboard keeps the official score. In run 6 it separated candidates that the official score tied; it did not change the winner.

When either is on, the Skill's end-of-run report says so.

## Declared adaptations

- The instruction lives in a Skill slot owned by the Target and is read before every task, not in a DSPy predictor's signature. The system has one evolvable module, so Merge does not run.
- Scores are on 0–100, so `perfect_score` is 100.
- The default feedback is the score alone, because the Rubric is private. The reflection model reads the Target's Trace and Workspace by path.
- Reflection runs in a fresh subagent Session at the provider's sampling defaults.
- Adapter at `b3e0653` instead of the `8a507af` the case statements pin, because `8a507af` cannot read the 0.2.20 `projects/` layout. One local patch: the adapter waits 180 s instead of 30 s for the in-container server, which four concurrent trials needed on this host.
- Run 2 changed the controller model during iteration 0. No Target execution was repeated.
- Run 7: the published Train package runs its questions in one continuous Session with an online judge; here they run as five independent trials wired like the test tasks. One line, `docker_image`, was added to each of the ten tasks' `task.toml`, pointing at an image prebuilt from the task's own Dockerfile, because this host could not build five images at once inside Harbor's 600 s limit. Trial starts were spaced 40 s apart.

## Limits

- Small samples: five Pareto cases per run, one execution per case in runs 1–4 and three in runs 5–7. The same empty instruction scored 20.00 and 60.00 on Sec C in two consecutive runs.
- One Target model in runs 2–7 (DeepSeek V4.1 Flash). Budgets are far below the paper's.
- Run 1's Target model is uncertain (see the models table).
- Runs 1–6 have no held-out test. Their scores are selection-set scores.
- Dollar cost was not recorded, because the gateways expose no prices. Run 7's Target used 130.0 M input tokens (121.5 M cached) and 4.4 M output tokens over 105 trials.
- Five trial start-ups in run 7 failed before any agent ran (the image builds and a Harbor kernel check under concurrency). They spent no Target execution and are outside B.

## Records

The results file of each run, as written when the run ended:

- [Run 1, Sec A](run1-sec-a.md)
- [Run 2, Sec C](run2-sec-c.md), and [its re-test](verify-run2.md)
- [Run 3, Sec C](run3-sec-c.md)
- [Run 4, Sec B](run4-sec-b.md)
- [Run 5, Sec C](run5-sec-c.md)
- [Run 6, Sec C](run6-sec-c.md)
- [Run 7, GDPEVO Essential](run7-gdpevo.md)

The author also keeps, for each run, the exact request, the controller's report, the Skill's output records (executions, iterations, pool, reflection prompts and instructions), the scoreboards and the Harbor job directories with the Target's Traces. They are not in this repository.
