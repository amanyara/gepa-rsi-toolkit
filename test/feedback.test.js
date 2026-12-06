// scripts/feedback.py turns one Harbor trial's verifier output into the search score and the
// feedback text. These run it on small verifier directories written to a temp folder.
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdirSync, mkdtempSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";
import { test } from "node:test";

const script = path.join(
  import.meta.dirname,
  "../skills/gepa-rsi-toolkit/scripts/feedback.py",
);

function trial(files) {
  const dir = mkdtempSync(path.join(tmpdir(), "gepa-feedback-"));
  mkdirSync(path.join(dir, "verifier"));
  for (const [name, value] of Object.entries(files)) {
    writeFileSync(path.join(dir, "verifier", name), JSON.stringify(value));
  }
  return dir;
}

function run(...args) {
  const result = spawnSync("python3", [script, ...args], { encoding: "utf8" });
  return { status: result.status, out: result.stdout.trim() ? JSON.parse(result.stdout) : null };
}

const sms = { type: "twilio_sms_sent", passed: false, params: { body_contains: "2 remaining" } };
const note = { type: "salesforce_note_exists", passed: true, params: { title: "Review" } };
const held = { type: "slack_message_not_exists", passed: false, excluded: true, params: { text_contains: "SHP-810" } };

test("an unsolved trial scores its partial credit and lists the failed check", () => {
  const dir = trial({
    "reward.json": { reward: 0, partial_credit: 0.5 },
    "assertions.json": { assertions: [sms, note] },
  });
  const { status, out } = run(dir);
  assert.equal(status, 0);
  assert.equal(out.reward, 0);
  assert.equal(out.search_score, 50);
  assert.deepEqual([out.passed, out.checks], [1, 2]);
  assert.match(out.feedback, /passed 1 of 2 checks/);
  assert.match(out.feedback, /twilio_sms_sent \{"body_contains": "2 remaining"\}/);
  assert.doesNotMatch(out.feedback, /salesforce_note_exists/);
});

test("a solved trial is the only one that reaches 100", () => {
  const solved = trial({
    "reward.json": { reward: 1, partial_credit: 1 },
    "assertions.json": { assertions: [note] },
  });
  assert.equal(run(solved).out.search_score, 100);
  assert.equal(run(solved).out.feedback, "The verifier passed all 1 checks.");
  // Full partial credit with a broken pre-existing condition: reward 0, so held at 99.
  const broken = trial({
    "reward.json": { reward: 0, partial_credit: 1 },
    "assertions.json": { assertions: [note, held] },
  });
  const { out } = run(broken);
  assert.equal(out.search_score, 99);
  assert.deepEqual([out.passed, out.checks], [1, 1]);
  assert.match(out.feedback, /\(held before the run and must stay true\) slack_message_not_exists/);
});

test("--score-only prints the score and no check", () => {
  const dir = trial({
    "reward.json": { reward: 0, partial_credit: 0.5 },
    "assertions.json": { assertions: [sms, note] },
  });
  const { status, out } = run("--score-only", dir);
  assert.equal(status, 0);
  assert.equal(out.search_score, 50);
  assert.equal(out.feedback, "");
});

test("without partial credit the score is the reward", () => {
  assert.equal(run(trial({ "reward.json": { reward: 1 } })).out.search_score, 100);
  const failed = run(trial({ "reward.json": { reward: 0 } })).out;
  assert.equal(failed.search_score, 0);
  assert.equal(failed.checks, null);
  assert.equal(failed.feedback, "");
});

test("a grader report's failed scoring points are the feedback when there are no assertions", () => {
  const points = [
    { id: "SP001", goal: "Both tickets are resolved correctly.", weight: 2, passed: true },
    { id: "SP002", goal: "Escalation teams are correct.", weight: 3, passed: false },
  ];
  const dir = trial({
    "reward.json": { reward: 0.4 },
    "grader-report.json": { score: 0.4, points },
  });
  const { status, out } = run(dir);
  assert.equal(status, 0);
  assert.equal(out.search_score, 40);
  assert.deepEqual([out.passed, out.checks], [1, 2]);
  assert.match(out.feedback, /passed 1 of 2 scoring points/);
  assert.match(out.feedback, /- SP002 \(weight 3\): Escalation teams are correct\./);
  assert.doesNotMatch(out.feedback, /SP001/);
  assert.equal(run("--score-only", dir).out.feedback, "");
  // A report of another shape gives the score alone.
  const other = run(trial({ "reward.json": { reward: 0.4 }, "grader-report.json": { total: 4 } })).out;
  assert.equal(other.checks, null);
  assert.equal(other.feedback, "");
});

test("a trial without a reward file is unavailable", () => {
  const { status, out } = run(trial({}));
  assert.equal(status, 1);
  assert.equal(out.available, false);
});
