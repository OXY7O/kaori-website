import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { readFileSync } from "node:fs";
import test from "node:test";

test("delivery observer uses only protected default-branch notification authority", () => {
  const source = readFileSync(".github/workflows/telegram-github-actions.yml", "utf8");
  assert.match(source, /schedule:/);
  assert.match(source, /workflow_dispatch:/);
  assert.doesNotMatch(source, /pull_request:|pull_request_target:|workflow_run:|workflow_call:/);
  assert.match(source, /github\.ref == 'refs\/heads\/main'/);
  assert.match(source, /persist-credentials: false/);
  assert.match(source, /runs-on: ubuntu-24\.04/);
  assert.doesNotMatch(source, /contents: write|actions: write|id-token: write/);
  for (const name of ["developer-check", "quality", "release-production", "community-fork-check"]) {
    const workflow = readFileSync(`.github/workflows/${name}.yml`, "utf8");
    assert.doesNotMatch(workflow, /TELEGRAM_BOT_TOKEN/);
  }
});

test("delivery observer contract fixtures", () => {
  const result = spawnSync(
    "python3",
    [
      "-m",
      "unittest",
      "discover",
      "-s",
      "tests/contracts/release",
      "-p",
      "telegram_delivery_test.py",
    ],
    { encoding: "utf8" },
  );
  assert.equal(result.status, 0, result.stdout + result.stderr);
});
