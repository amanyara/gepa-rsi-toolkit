// Every shipped Skill's SKILL.md opens with YAML frontmatter the harness can read: a `name`
// equal to its directory, a string `description` and a dated `version`.
import assert from "node:assert/strict";
import { readdirSync, readFileSync } from "node:fs";
import path from "node:path";
import { test } from "node:test";
import { parse } from "yaml";

const skills = path.join(import.meta.dirname, "../skills");

for (const name of readdirSync(skills)) {
  test(`${name}/SKILL.md frontmatter`, () => {
    const text = readFileSync(path.join(skills, name, "SKILL.md"), "utf8");
    const match = /^---\r?\n([\s\S]*?)\r?\n---\r?\n/.exec(text);
    assert.ok(match, "SKILL.md opens with a --- fenced frontmatter block");
    const data = parse(match[1]);
    assert.equal(data.name, name);
    assert.equal(typeof data.description, "string");
    assert.ok(data.description.length > 0 && data.description.length <= 1024);
    assert.match(String(data.version), /^\d{4}\.\d{2}\.\d{2}\.\d+$/);
  });
}
