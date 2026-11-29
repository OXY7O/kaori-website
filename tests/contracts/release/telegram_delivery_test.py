import os
import unittest
from unittest.mock import patch
from scripts import ci_delivery_notify as n


def run(workflow_path="quality.yml", **changes):
    return {
        "path": ".github/workflows/" + workflow_path,
        "name": n.WORKFLOWS[workflow_path],
        "status": "completed",
        "head_repository": {"full_name": n.REPO},
        "head_branch": "kaori/staging",
        "head_sha": "a" * 40,
        "id": 123,
        "run_attempt": 1,
        "event": "push",
        "conclusion": "success",
    } | changes


def pr(**changes):
    return {
        "state": "open",
        "draft": False,
        "user": {"type": "User"},
        "head": {"ref": "kaori/story-329-telegram-delivery", "sha": "a" * 40, "repo": {"full_name": n.REPO}},
        "base": {"ref": "kaori/staging", "repo": {"full_name": n.REPO}},
    } | changes


GATES = dict.fromkeys(n.MANDATORY, "success")
DEPLOYED = GATES | {"Staging Release Activation": "success", "Publish Accepted Staging RC": "success", "Deploy Accepted Staging RC": "success"}
DISABLED = GATES | {"Staging Release Activation": "success", "Publish Accepted Staging RC": "skipped", "Deploy Accepted Staging RC": "skipped"}
IDENTITY = ("v0.1.6-rc.2", "sha256:" + "b" * 64)


class DeliveryTests(unittest.TestCase):
    def test_admission_and_deployment_are_distinct(self):
        self.assertEqual(n.classify("quality.yml", run(), DISABLED)[0], "ADMISSION_PASSED")
        self.assertEqual(n.classify("quality.yml", run(), DEPLOYED)[0], "RC_DEPLOYED")
        self.assertEqual(n.classify("quality.yml", run(), DEPLOYED, release=IDENTITY)[0], "UAT_REQUIRED")
        self.assertEqual(n.classify("quality.yml", run(head_branch="main"), GATES)[0], "DELIVERY_COMPLETE")
        self.assertEqual(n.classify("quality.yml", run(), {})[0], "DELIVERY_FAILED")
        self.assertEqual(n.classify("quality.yml", run(conclusion="failure"), DEPLOYED)[0], "DELIVERY_FAILED")

    def test_actual_github_run_names_keep_canonical_path_authority(self):
        staging = run(name="Full Admission · kaori/staging · " + "a" * 40)
        main = run(head_branch="main", name="Full Admission · main · " + "a" * 40)
        self.assertEqual(n.classify("quality.yml", staging, DEPLOYED, release=IDENTITY)[0], "UAT_REQUIRED")
        self.assertEqual(n.classify("quality.yml", main, GATES)[0], "DELIVERY_COMPLETE")
        self.assertIsNone(n.classify("quality.yml", staging | {"path": ".github/workflows/other.yml"}, GATES))
        self.assertIsNone(n.classify("quality.yml", staging | {"name": "Full Admission Spoof"}, GATES))
        self.assertIsNone(n.classify("quality.yml", staging | {"head_repository": None}, GATES))
        developer = run("developer-check.yml", name="Developer Check · PR #330 · kaori/story-329-telegram-delivery", head_branch="kaori/story-329-telegram-delivery", event="pull_request", conclusion="failure")
        self.assertEqual(n.classify("developer-check.yml", developer, {}, pull=pr())[0], "CANDIDATE_BLOCKED")

    def test_observer_suppresses_superseded_pr_even_with_missing_head_repository(self):
        old = run("developer-check.yml", head_branch="kaori/story-329-telegram-delivery", event="pull_request", conclusion="failure", updated_at=n.datetime.now(n.timezone.utc).isoformat())
        newer = old | {"id": 124, "status": "in_progress"}
        missing = old | {"id": 125, "head_repository": None}
        with patch.object(n, "recent_runs", side_effect=lambda path: [newer, missing, old] if path == "developer-check.yml" else []), patch.object(n, "github") as api, patch.object(n, "send") as send:
            n.observe()
            api.assert_not_called()
            send.assert_not_called()

    def test_manual_boundaries(self):
        for path, job, event in [
            ("publish-staging-image.yml", "Publish Release Candidate", "RC_PUBLISHED"),
            ("deploy-staging-host.yml", "Deploy Release Candidate", "RC_DEPLOYED"),
            ("release-production.yml", "Release Accepted Artifact to Production", "STABLE_RELEASE_COMPLETE"),
        ]:
            branch = "main" if path == "release-production.yml" else "kaori/staging"
            candidate = run(path, event="workflow_dispatch", head_branch=branch)
            self.assertEqual(n.classify(path, candidate, {job: "success"}, release=IDENTITY)[0], event)
            self.assertIsNone(n.classify(path, candidate | {"head_branch": "untrusted"}, {job: "success"}))
            self.assertIsNone(n.classify(path, candidate | {"event": "push"}, {job: "success"}))

    def test_pr_failures_only_current_ready_governed_pr(self):
        candidate = run("developer-check.yml", head_branch="kaori/story-329-telegram-delivery", event="pull_request", conclusion="failure")
        self.assertEqual(n.classify("developer-check.yml", candidate, {}, pull=pr())[0], "CANDIDATE_BLOCKED")
        self.assertIsNone(n.classify("developer-check.yml", candidate, {}, pull=pr(draft=True)))
        self.assertIsNone(n.classify("developer-check.yml", candidate, {}, pull=pr(state="closed")))
        self.assertIsNone(n.classify("developer-check.yml", candidate, {}, pull=pr(user={"type": "Bot"})))
        self.assertIsNone(n.classify("developer-check.yml", candidate | {"head_sha": "b" * 40}, {}, pull=pr()))
        self.assertIsNone(n.classify("developer-check.yml", candidate | {"conclusion": "success"}, {}, pull=pr()))
        self.assertIsNone(n.classify("developer-check.yml", candidate | {"head_repository": {"full_name": "fork/kaori-website"}}, {}, pull=pr()))

    def test_silent_or_untrusted_events(self):
        for result in ("cancelled", "skipped", "neutral"):
            self.assertIsNone(n.classify("quality.yml", run(conclusion=result), GATES))
        for change in (
            {"path": ".github/workflows/evil.yml"},
            {"head_repository": {"full_name": "fork/kaori"}},
            {"head_sha": "invalid"},
            {"status": "in_progress"},
            {"run_attempt": 0},
        ):
            self.assertIsNone(n.classify("quality.yml", run(**change), GATES))

    def test_receipt_scope_and_attempt(self):
        candidate = run()
        artifact = {"name": n.receipt_name(candidate), "expired": False, "workflow_run": {"id": 456}}
        with patch.object(n, "github", return_value={"artifacts": [artifact], "total_count": 1}):
            self.assertFalse(n.already_notified(candidate, {999}))
            self.assertTrue(n.already_notified(candidate, {456}))
            self.assertFalse(n.already_notified(candidate | {"run_attempt": 2}, {456}))

    def test_message_context_is_plain_and_bounded(self):
        self.assertEqual(n.safe_text("title\nhttps://evil.invalid/path"), "title [link omitted]")
        text = n.render(n.classify("quality.yml", run(), DEPLOYED, release=IDENTITY), run(), DEPLOYED, IDENTITY, ("Delivery context unavailable", []))
        self.assertIn("Ready for Human UAT; not accepted yet", text)
        self.assertIn("v0.1.6-rc.2", text)
        self.assertIn("https://github.com/OXY7O/kaori-website/actions/runs/123", text)

    def test_disabled_missing_config_and_transport_failure(self):
        base = {"GITHUB_REPOSITORY": n.REPO, "GITHUB_REF": "refs/heads/main"}
        with patch.dict(os.environ, base, clear=True), patch.object(n, "observe") as observer:
            self.assertEqual(n.main(), 0)
            observer.assert_not_called()
        with patch.dict(os.environ, base | {"TELEGRAM_NOTIFICATIONS_ENABLED": "true"}, clear=True):
            self.assertEqual(n.main(), 0)
        configured = base | {"TELEGRAM_NOTIFICATIONS_ENABLED": "true", "TELEGRAM_BOT_TOKEN": "123:fixture", "TELEGRAM_CHAT_ID": "-1001", "TELEGRAM_GITHUB_ACTIONS_TOPIC_ID": "42", "GH_TOKEN": "fixture"}
        with patch.dict(os.environ, configured, clear=True), patch.object(n, "observe", side_effect=RuntimeError("sensitive fixture")):
            self.assertEqual(n.main(), 1)


if __name__ == "__main__":
    unittest.main()
