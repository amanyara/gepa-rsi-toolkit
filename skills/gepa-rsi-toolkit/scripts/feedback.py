"""Read one Harbor trial's verifier output: the search score and the feedback text GEPA's
reflection gets under `search_score: partial_credit` and `feedback_detail: failed_checks`.

    python3 feedback.py <trial directory> [--score-only]

reads <trial>/verifier/reward.json ({"reward": 0..1, "partial_credit": 0..1}; the second field
is optional) and, when present, the verifier's list of checks, in one of two shapes:

- <trial>/verifier/assertions.json: {"assertions": [{"type", "passed", "excluded", "params"}, ...]}
- <trial>/verifier/grader-report.json: {"points": [{"id", "goal", "weight", "passed"}, ...]},
  read only when there is no assertions file

and prints one JSON line:

    {"available": true, "reward": 0.0, "partial_credit": 0.9, "search_score": 90.0,
     "checks": 10, "passed": 9, "feedback": "<text>"}

- search_score is 100 x partial_credit, or 100 x reward when the verifier wrote no
  partial_credit. A trial whose reward is below 1 is held at 99, so only a solved trial is perfect.
- checks and passed count the assertions that are not `excluded`, or the grader's scoring
  points; they are null when the verifier wrote neither list. An excluded assertion is a
  condition that already held before the agent ran: it earns no credit, and breaking it fails the
  trial, so a broken one is listed as failed.
- feedback is the text that follows the `Score:` line of a reflection example: the count of
  checks passed, then one line per failed check (an assertion's type and parameters, or a scoring
  point's id, weight and goal). It is empty when the verifier wrote neither list, and always
  empty with --score-only, which is how a Pareto or test cell is read: its checks must not reach
  the reflection model.

Without a readable reward.json the line is {"available": false, "reason": "<why>"} and the exit
status is 1. Python standard library only; reads those files and writes nothing.
"""

import json
import os
import sys

MAX_CHECK_CHARS = 600


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def check_line(item):
    params = json.dumps(item.get("params", {}), ensure_ascii=False)
    if len(params) > MAX_CHECK_CHARS:
        params = params[:MAX_CHECK_CHARS] + "…"
    held = "(held before the run and must stay true) " if item.get("excluded") else ""
    return f"- {held}{item.get('type', 'check')} {params}"


def point_line(item):
    goal = str(item.get("goal", "")).strip() or "(no description)"
    if len(goal) > MAX_CHECK_CHARS:
        goal = goal[:MAX_CHECK_CHARS] + "…"
    weight = item.get("weight")
    weight = f" (weight {weight:g})" if number(weight) else ""
    return f"- {item.get('id', 'point')}{weight}: {goal}"


def assertion_checks(verifier):
    """(counted, passed, text) from assertions.json, or None without a usable file."""
    try:
        items = load(os.path.join(verifier, "assertions.json"))["assertions"]
    except (OSError, ValueError, KeyError, TypeError):
        return None
    if not isinstance(items, list) or not all(isinstance(item, dict) for item in items):
        return None
    counted = [item for item in items if not item.get("excluded")]
    failed = [item for item in items if not item.get("passed")]
    passed = sum(1 for item in counted if item.get("passed"))
    if not failed:
        return len(counted), passed, f"The verifier passed all {len(counted)} checks."
    lines = [
        f"The verifier passed {passed} of {len(counted)} checks. "
        "The task counts as solved only when every check passes.",
        "Failed checks:",
    ]
    lines.extend(check_line(item) for item in failed)
    return len(counted), passed, "\n".join(lines)


def point_checks(verifier):
    """(counted, passed, text) from grader-report.json's scoring points, or None."""
    try:
        items = load(os.path.join(verifier, "grader-report.json"))["points"]
    except (OSError, ValueError, KeyError, TypeError):
        return None
    if not isinstance(items, list) or not items:
        return None
    if not all(isinstance(item, dict) and isinstance(item.get("passed"), bool) for item in items):
        return None
    failed = [item for item in items if not item["passed"]]
    passed = len(items) - len(failed)
    if not failed:
        return len(items), passed, f"The grader passed all {len(items)} scoring points."
    lines = [
        f"The grader passed {passed} of {len(items)} scoring points. "
        "Each line below is a point the answer did not meet, with the grader's description of it.",
        "Failed scoring points:",
    ]
    lines.extend(point_line(item) for item in failed)
    return len(items), passed, "\n".join(lines)


def read_trial(trial, score_only=False):
    verifier = os.path.join(trial, "verifier")
    try:
        rewards = load(os.path.join(verifier, "reward.json"))
    except (OSError, ValueError) as error:
        return {"available": False, "reason": f"no readable verifier/reward.json: {error}"}
    reward = rewards.get("reward") if isinstance(rewards, dict) else None
    if not number(reward):
        return {"available": False, "reason": "verifier/reward.json holds no numeric reward"}
    partial = rewards.get("partial_credit")
    if not number(partial):
        partial = None
    score = 100.0 * (reward if partial is None else partial)
    if reward < 1:
        score = min(score, 99.0)
    result = {
        "available": True,
        "reward": float(reward),
        "partial_credit": None if partial is None else float(partial),
        "search_score": round(max(0.0, min(score, 100.0)), 2),
        "checks": None,
        "passed": None,
        "feedback": "",
    }
    checks = assertion_checks(verifier) or point_checks(verifier)
    if checks is None:
        return result
    result["checks"], result["passed"], text = checks
    if not score_only:
        result["feedback"] = text
    return result


def main():
    args = [arg for arg in sys.argv[1:] if arg != "--score-only"]
    if len(args) != 1 or args[0].startswith("-"):
        sys.exit("usage: feedback.py <trial directory> [--score-only]")
    result = read_trial(args[0], score_only=len(args) != len(sys.argv) - 1)
    print(json.dumps(result, ensure_ascii=False))
    if not result["available"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
