# GEPA RSI Toolkit

A [PenguinHarness](https://github.com/Prism-Shadow/penguin-harness) plugin that runs GEPA ([Reflective Prompt Evolution Can Outperform Reinforcement Learning](https://arxiv.org/abs/2507.19457), Agrawal et al., 2025) on an Agent against a frozen Benchmark. It is filed under the plugin library's `rsi` category, so the Self-Evolution Workbench's Optimize tab offers it as a Method once it is installed.

The plugin ships one Skill, `gepa-rsi-toolkit`. It follows [gepa-ai/gepa@8f287de](https://github.com/gepa-ai/gepa/tree/8f287de942f41a6d1e0e7e5b2d576247c4bedee9) with `optimize`'s defaults on a system of one instruction:

- the parent is drawn from the per-case Pareto front;
- the parent and the child each run on a minibatch of 3 feedback cases;
- a reflection model reads the parent's Traces and scores and rewrites the instruction;
- a child joins the pool only when its minibatch total is strictly higher, and is then measured on every Pareto case;
- the best average is kept.

The Skill reports its adaptations at the end of every run. The Rubric stays private, so by default the feedback is the score alone and the reflection model reads the Trace and the Workspace by path. Two opt-in parameters use more of a Harbor verifier's output: `feedback_detail: failed_checks` adds the failed checks of the minibatch cells to the reflection prompt, and `search_score: partial_credit` runs the search on the verifier's partial credit while the scoreboard keeps the official score. Checks of a Pareto or test case are never shown to the reflection model. Scores are on 0..100. Merge does not run, because with one module it always returns an existing parent. Without a separate Pareto Benchmark, the Pareto set is the feedback set, as `optimize` does with no `valset`.

## Install

Requires PenguinHarness 0.2.19 or later. Add the package to a Project's `[plugins]` table, or install it from the **Plugins** page once it is listed in the [plugin index](https://github.com/Prism-Shadow/penguin-harness-plugins):

```toml
[plugins]
"@amanyara/gepa-rsi-toolkit" = "0.3.0"
```

Then install its Skill on the Agent that runs the experiment (the default Agent, for the Optimize tab), and start from the Optimize tab or ask that Agent to use the `gepa-rsi-toolkit` Skill with a Test Agent and a published Benchmark.

## What it runs and touches

The plugin has no code entry: `ifaces.json` declares its card and its Skill, and nothing runs inside the server. The Skill, run by an Agent, does the following:

- **Spawns processes.** It runs `python3 skills/gepa-rsi-toolkit/scripts/draw.py <OUT>` for each iteration's parent and minibatch draws. The script is stdlib-only Python 3, reads and writes only `pool.json`, `draw.json` and `draws.jsonl` in the experiment's output directory, and opens no network connection. With either opt-in parameter it also runs `python3 skills/gepa-rsi-toolkit/scripts/feedback.py <trial directory>` after a Harbor cell: stdlib-only, it reads that trial's `verifier/reward.json` and its list of checks (`verifier/assertions.json` or `verifier/grader-report.json`) and writes nothing. Each Benchmark cell is run with `penguin run`, or with `harbor run` in Docker for a Harbor case, as `references/evaluation.md` describes.
- **Writes inside the Project.** It writes the Test Agent's Agent State (a `skills/gepa-instruction/` slot and one line in `AGENTS.md`), its `snapshots/`, the Pareto Benchmark's `scoreboard.yaml`, and the experiment's records in the running Session's scratchpad. It reads nothing outside the Project and the Benchmark folders.
- **Uses the network** only through the model calls of the Sessions it starts, and, for a Harbor case, what that case's run instructions fetch.

The default budget is a smoke run: the seed's Pareto measurement plus four iterations that admit nothing. A paper-scale budget runs only when the user asks for one and confirms the arithmetic the Skill states.

## End-to-end results

The toolkit ran seven times on a PenguinHarness 0.2.20 deployment: Sec A, Sec B, Sec C four times, and GDPEVO Essential "Service Ticket Resolution". It runs end to end. No run shows an improvement on cases the reflection model did not see: on GDPEVO Essential's held-out test the baseline scored 57.73 ± 1.37 and the GEPA winner 57.92 ± 11.72.

With `feedback_detail: failed_checks` the instruction improved on the feedback cases by writing down their expected outcomes. A score on the feedback set is therefore no evidence of improvement: give a run a separate `pareto_benchmark_id` and a `test_benchmark_id` whenever the Benchmark allows it.

Setup, models, all seven runs and their limits: [docs/e2e/README.md](https://github.com/amanyara/gepa-rsi-toolkit/blob/main/docs/e2e/README.md).

## Development

Node 24.

```bash
npm install
npm run typecheck   # tsc on src/index.ts
npm test            # SKILL.md frontmatter check, scripts/feedback.py on sample verifier output
npm run build       # penguin-gen-ifaces writes ifaces.json
npm pack            # runs build through prepack
```

`scripts/draw.py` reproduces `select_program_candidate_from_pareto_front` and `EpochShuffledBatchSampler` from the pinned revision on one `random.Random(0)` stream. It was checked against the source: over 300 random pools × 25 iterations each, the parents and minibatches it draws are identical to the source's.

## License

Apache-2.0
