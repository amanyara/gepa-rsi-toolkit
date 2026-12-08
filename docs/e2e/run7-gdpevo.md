# Run 7: GDPEVO Essential "Service Ticket Resolution", training questions as feedback, held-out test

> Copied from the author's run records. File and directory names below refer to those records, which are not in this repository. Model gateway host names and local paths are removed.

2026-12-06 17:57 to 2026-12-07 03:20 (UTC+8), 9 h 22 min. Controller Session
`session-2026-12-06-17-57-51-2c991639`. Toolkit 0.3.0 (commit `d0f0b83`, Skill `2026.12.06.1`).

## Result

GEPA raised the score on the five training questions and did not raise it on the five held-out test
questions of the same scenario.

| Set | Seed v1 (empty instruction) | Winner v3 | Change |
|---|---|---|---|
| Training questions (feedback set = Pareto set, not held out) | 84.07 ± 4.08 | 93.33 ± 1.36 | +9.26 |
| Held-out test questions | 57.73 ± 1.37 | 57.92 ± 11.72 | +0.20 |

Each value is the mean ± sample standard deviation of the three repetition means (one repetition is
one pass over the five cases), which is how this Benchmark reports a score. Scores are the verifier's
reward × 100.

The training gain is one question. On training question 004 the seed scored 38.89 to 66.67 in five
executions and v3 scored 100 in all ten of its executions. The other four training questions did not
change: three were already at 100, and question 003 stayed near 67 through six reflections.

The instruction that wins contains the answers to training question 004. The grader's descriptions
of the failed scoring points name the expected outcome ("Authentication failure ticket TCK-5404 is
failed correctly", "Overdue suspended ticket TCK-5405 is routed to accounts payable and failed",
"Provisioning ticket TCK-5407 is tier-2 escalation"), and the reflection wrote a table of the seven
tickets with their final status, team and reason code into v3 (`winner-instruction-v3.md`, lines 94
to 100). Because the Pareto set is the feedback set here, selection cannot tell this from a rule that
generalizes. The held-out test can, and it shows no gain.

## Held-out test, per case (three runs each)

| Test case | Seed v1 runs | Seed mean | Winner v3 runs | Winner mean |
|---|---|---|---|---|
| 001 ticket batch | 88.24, 100, 88.24 | 92.16 | 76.47, 76.47, 76.47 | 76.47 |
| 002 mobile contact-center queue | 16.67, 16.67, 33.33 | 22.22 | 50.00, 16.67, 16.67 | 27.78 |
| 003 enterprise export complaint | 82.35, 70.59, 82.35 | 78.43 | 82.35, 82.35, 70.59 | 78.43 |
| 004 priority board | 54.55, 54.55, 54.55 | 54.55 | 72.73, 72.73, 18.18 | 54.55 |
| 005 QA audit of CRM updates | 42.86, 42.86, 38.10 | 41.27 | 57.14, 57.14, 42.86 | 52.38 |
| Repetition means | 56.93, 56.93, 59.31 | 57.73 | 67.74, 61.07, 44.95 | 57.92 |

- Test 001 fell by 15.7 points: v3 failed "Target pre-troubleshooting bandwidth floors and shortfalls"
  and "Target post-troubleshooting excess totals" in all three runs, which the seed passed in all three;
  v3 passed "Root-cause escalation evidence sets" three times against the seed's once. v3 also carries
  one training ticket's measurements and flags (TCK-5107); whether that caused the drop was not
  examined.
- Test 005 rose by 11.1 points and test 002 by 5.6; test 003 and 004 have the same means.
- The winner's repetitions spread from 44.95 to 67.74 (standard deviation 11.72 against the seed's
  1.37). With three repetitions each, a difference of 0.20 is no evidence of a change in either
  direction.

## Search

75 Target executions against B = 75; 30 more for the test, outside B. Nine iterations, six reflections.

| Iteration | Parent | Minibatch (training cases) | Parent total | Child | Child total | Outcome |
|---|---|---|---|---|---|---|
| 0 | v1 | 005, 003, 002 | 270.59 | v2 | 270.59 | rejected (tie) |
| 1 | v1 | 001, 004, 004 | 187.50 | v3 | 300.00 | admitted |
| 2 | v3 | 002, 001, 005 | 300.00 | | | perfect parent, no reflection |
| 3 | v3 | 003, 004, 004 | 258.82 | v4 | 258.82 | rejected (tie) |
| 4 | v3 | 005, 004, 001 | 300.00 | | | perfect parent, no reflection |
| 5 | v3 | 002, 003, 003 | 217.65 | v5 | 217.65 | rejected (tie) |
| 6 | v3 | 005, 004, 001 | 300.00 | | | perfect parent, no reflection |
| 7 | v3 | 003, 002, 002 | 258.82 | v6 | 258.82 | rejected (tie) |
| 8 | v3 | 004, 003, 002 | 258.82 | v7 | 258.82 | rejected (tie) |

Pareto measurements (three runs per case):

| Training case | Seed v1 runs | Mean | v3 runs | Mean |
|---|---|---|---|---|
| 001 ticket batch | 100, 100, 100 | 100 | 100, 100, 100 | 100 |
| 002 mobile contact-center queue | 100, 100, 100 | 100 | 100, 100, 100 | 100 |
| 003 enterprise export complaint | 70.59, 70.59, 58.82 | 66.67 | 58.82, 70.59, 70.59 | 66.67 |
| 004 queue-quality review | 55.56, 66.67, 38.89 | 53.70 | 100, 100, 100 | 100 |
| 005 mobile-data recovery | 100, 100, 100 | 100 | 100, 100, 100 | 100 |
| Average | | 84.07 | | 93.33 |

- After iteration 1 only training question 003 was below 100, so every later iteration either drew a
  perfect minibatch or depended on question 003. Its failed points ("Primary root cause is correctly
  identified", "Channel, evidence folder, and report title follow the response convention") say what
  is wrong without saying the expected value, and none of the five children whose minibatch held it
  moved it (v3 and its children scored 58.82 on it in 11 of 13 executions; the seed scored 70.59 in 3
  of 4).
- The source's epoch sampler pads the five cases to six, so every second minibatch holds one case
  twice (iterations 1, 3, 5, 7).
- The training set had little headroom: three of five questions at 100 for the seed.

## What this run shows

1. With the grader's failed points in the reflection prompt, GEPA fixes the training question whose
   point descriptions give the answer away, by writing the answers down. This is the same mechanism as
   run 6 (literal strings of the feedback cases in the instruction), now in a same-scenario setting.
2. That gain does not carry to held-out questions of the same scenario and environment: +0.20 on the
   test, inside the noise.
3. A point description that names no expected value (training question 003) did not help the
   reflection at all.
4. Using the feedback set as the Pareto set, as the source does without a `valset`, cannot reject a
   memorizing instruction. A separate validation split is needed for selection to mean anything, and
   five training questions are too few to give one.

## Checks made after the run

- All 105 scored executions were compared with their trial directories: `verifier/reward.json` × 100
  equals the worker's score, the script's score and the recorded score in every row (tolerance 0.01);
  no trial directory is used twice; every trial ran `custom/deepseek-v4.1-flash`, thinking `max`,
  `run_timeout=4h`, `max_turns=-1`, Agent `gepa_target_gdpevo1`, on the task its case names.
- The packed Agent State of every trial holds the instruction of the version it is recorded under
  (one instruction hash per version, v1 to v7); both test measurements used the seed's and the
  winner's hashes (`e3b0c442…`, `8a97a40e…`).
- 80 job directories on the training Benchmark: 75 with a reward, all recorded; five that failed
  before their trial ran (below), recorded as not spent. 30 job directories on the test Benchmark, all
  with a reward, all recorded.
- The first test trial's agent phase began at 16:59:36 UTC, after the last search trial began
  (16:52:36) and after selection was recorded (16:55:54). The test did not change the selection.
- The six reflection prompts contain no test task name and none of the 17 record identifiers that
  occur only in the test tasks. They carry 2, 11, 3, 6, 3 and 3 failed-point lines, all from minibatch
  cells.
- Two seed Pareto trials (training 001 run 2, training 002 run 3) report agent status `error` with
  exit code 0; both wrote an answer that the verifier scored 100. They are counted as scored.

## Incidents

- **18:14 Three of the first five trials failed before any agent ran** (`Environment start timed out
  after 600.0 seconds`): Harbor rebuilds the task image for every trial, each build waits out lookups
  of the base image on docker.io that time out here, and five builds at once exceeded the 600 s limit.
  Operator error: the smoke trials were never run five at a time. Fixed by building each image once,
  tagging it, and adding `docker_image` to each task's `task.toml` (training tasks, and the five test
  tasks of the pinned checkout: `07-test-task-toml.diff`). Trials then started in about 20 s.
- **18:35 and 19:08 Two more start-up failures** on training question 004: Harbor's 30 s kernel check
  for the network allowlist timed out while several trials were starting. Fixed by spacing trial starts
  40 s apart with a lock in the worker command (`08-operator-steer.md`). No start-up failure after that.
- The five failed starts spent no Target execution and are outside B.
- **00:39 and 00:46 (12-07) The controller's task ended twice** when five retries of a request failed
  in a row (`stream ended without usage_metadata and finish_reason`, a gateway fault). Each time the
  Session started a new task by itself within about two minutes, when a worker's result arrived, and
  the run went on. Nobody was attending. Three worker results were recovered from finished trials by
  recovery workers, with no Target rerun.

## Adaptations

- The five training questions run as independent trials in the wiring of the test tasks; the published
  Train package runs them in one continuous Session with an online judge.
- `feedback_detail: failed_checks`: the reflection reads the grader's failed scoring points of
  minibatch trials. This is more than the published judge returns (a score), and, as this run shows,
  some of that text states training answers.
- The Pareto set is the feedback set; the Pareto score is not a held-out score.
- The test statements describe a frozen State trained on the paired Train package; here the frozen
  States are the seed's and the winner's snapshots.
- `docker_image` added to the ten tasks' `task.toml` (prebuilt images from the tasks' own
  Dockerfiles); trial starts spaced by a lock.
- Adapter at `b3e0653` instead of the pinned `8a507af`, with the local 180 s wait patch; workers named
  `agent_id: default_agent` explicitly.

## Cost

Dollar cost is not recorded for this gateway. Target tokens: search, 68.5 M input (63.7 M cached) and
2.3 M output in 2 011 requests; test, 61.5 M input (57.8 M cached) and 2.1 M output in 1 404 requests.
Trial agent time: median 3.8 min, longest 19.7 min. 114 worker Sessions on `custom/gpt-6.1-sol`.

## Records

| File | What |
|---|---|
| `02-gepa-request.md`, `03-launch.sh` | the request and the launcher |
| `05-operator-steer.md`, `08-operator-steer.md` | the two operator notes sent to the running controller |
| `04-prebuild-images.sh`, `prebuild/`, `07-test-task-toml.diff` | the image fix |
| `operator-log.md` | the operator's log |
| `09-final-answer.md`, `10-controller-report.md`, `10-controller-results.json` | the controller's answer, report and results |
| `winner-instruction-v3.md` | the winning instruction |
| `out/` | the controller's OUT records (executions, iterations, pool, reflections, instructions) |
| `jobs/` | the Harbor job directories of both Benchmarks |
| `scoreboard-*.yaml` | the two scoreboards |
