"""Read-only delivery observer. GitHub remains authoritative; Telegram is best effort."""
from __future__ import annotations

import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener

REPO = "OXY7O/kaori-website"
API = "https://api.github.com"
WORKFLOWS = {
    "developer-check.yml": "Developer Check",
    "quality.yml": "Full Admission",
    "publish-staging-image.yml": "Release Candidate",
    "deploy-staging-host.yml": "Release Deployment",
    "release-production.yml": "Production Release",
}
OBSERVER = "telegram-github-actions.yml"
FAILURES = {"failure", "timed_out", "action_required", "startup_failure"}
MANDATORY = ("Promotion Policy", "Full Admission", "Container Admission", "Browser Quality Evidence")
WORK_BRANCH = re.compile(r"kaori/(?:story|bug|task|spike|chore|tech-debt|hotfix)-(\d+)-[a-z0-9-]+")
SHA = re.compile(r"[a-f0-9]{40}")
RC = re.compile(r"v\d+\.\d+\.\d+-rc\.[1-9]\d*")
STABLE = re.compile(r"v\d+\.\d+\.\d+")
DIGEST = re.compile(r"sha256:[a-f0-9]{64}")
MAX_AGE = timedelta(hours=2)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def request_json(url, *, token="", data=None):
    headers = {"Accept": "application/json"}
    if token:
        headers.update({"Authorization": "Bearer " + token, "X-GitHub-Api-Version": "2022-11-28"})
    if data is not None:
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    try:
        with build_opener(NoRedirect()).open(Request(url, headers=headers, data=data), timeout=12) as response:
            return json.loads(response.read(2_000_000))
    except (HTTPError, URLError, TimeoutError, OSError, ValueError):
        # Never surface request URLs, credentials, upstream body or exception details.
        raise RuntimeError("Remote delivery API request failed.") from None


def github(path):
    return request_json(API + "/repos/" + REPO + path, token=os.environ["GH_TOKEN"])


def time_of(value):
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return datetime.min.replace(tzinfo=timezone.utc)


def recent_runs(path):
    payload = github("/actions/workflows/" + path + "/runs?per_page=100")
    runs = payload["workflow_runs"]
    if len(runs) == 100 and time_of(runs[-1].get("updated_at")) >= datetime.now(timezone.utc) - MAX_AGE:
        raise RuntimeError("Observer window exceeds bounded run inventory.")
    return runs


def trusted_run(run, path):
    # The workflow-file endpoint and canonical path establish workflow identity.
    # GitHub may expose the run-name (including branch/SHA) as the name.
    name = str(run.get("name") or "")
    expected = WORKFLOWS[path]
    return (
        run.get("path") == ".github/workflows/" + path
        and (name == expected or name.startswith(expected + " · "))
        and run.get("status") == "completed"
        and (run.get("head_repository") or {}).get("full_name") == REPO
        and bool(SHA.fullmatch(str(run.get("head_sha", ""))))
        and isinstance(run.get("id"), int)
        and isinstance(run.get("run_attempt"), int)
        and run["run_attempt"] >= 1
    )


def governed_pr(run, path, pull):
    head = pull.get("head", {})
    base = pull.get("base", {})
    if (
        pull.get("state") != "open"
        or pull.get("draft") is not False
        or head.get("repo", {}).get("full_name") != REPO
        or base.get("repo", {}).get("full_name") != REPO
        or head.get("sha") != run.get("head_sha")
        or head.get("ref") != run.get("head_branch")
        or pull.get("user", {}).get("type") == "Bot"
    ):
        return False
    return (
        path == "developer-check.yml"
        and base.get("ref") == "kaori/staging"
        and bool(WORK_BRANCH.fullmatch(head.get("ref", "")))
    ) or (
        path == "quality.yml"
        and base.get("ref") == "main"
        and head.get("ref") == "kaori/staging"
    )


def classify(path, run, jobs, *, pull=None, release=None):
    """Return event, stage, testing guidance, next action. No mutation."""
    if not trusted_run(run, path):
        return None
    result = run.get("conclusion")
    if result not in FAILURES | {"success"}:
        return None
    failed = result in FAILURES
    event = run.get("event")
    branch = run.get("head_branch")
    if event == "pull_request":
        if not failed or not pull or not governed_pr(run, path, pull):
            return None
        if path == "developer-check.yml":
            return ("CANDIDATE_BLOCKED", "Ready PR Developer Check", "Do not test yet", "Repair the failed gate and rerun Developer Check.")
        return ("PROMOTION_BLOCKED", "Promotion Validation", "Do not promote", "Keep main unchanged and repair promotion validation.")
    if path == "quality.yml" and event == "push" and branch in {"main", "kaori/staging"}:
        stage = "Staging Delivery" if branch == "kaori/staging" else "Post-promotion Admission"
        if failed or any(jobs.get(name) != "success" for name in MANDATORY):
            return ("DELIVERY_FAILED", stage, "Do not test or promote yet", "Investigate the first failed or incomplete gate.")
        if branch == "main":
            return ("DELIVERY_COMPLETE", stage, "Source admission only; no new stable release implied", "Review the admitted source and release authority.")
        if jobs.get("Deploy Accepted Staging RC") == "success" and jobs.get("Publish Accepted Staging RC") == "success":
            if release:
                return ("UAT_REQUIRED", stage, "Ready for Human UAT; not accepted yet", "Verify the deployed candidate and record Human UAT.")
            return ("RC_DEPLOYED", stage, "Candidate identity not resolved; verify before UAT", "Inspect the signed candidate and deployment receipt.")
        if jobs.get("Staging Release Activation") == "success" and jobs.get("Publish Accepted Staging RC") == "skipped" and jobs.get("Deploy Accepted Staging RC") == "skipped":
            return ("ADMISSION_PASSED", stage, "Source admission only; no deployment", "Review whether a governed RC request is needed.")
        return ("DELIVERY_INCOMPLETE", stage, "Deployment evidence incomplete", "Inspect publication and deployment outcomes.")
    if event != "workflow_dispatch":
        return None
    if path == "publish-staging-image.yml" and branch == "kaori/staging":
        if failed or jobs.get("Publish Release Candidate") != "success":
            return ("RC_PUBLICATION_FAILED", "RC Publication", "Do not deploy", "Inspect the signed candidate publication gate.")
        return ("RC_PUBLISHED", "RC Publication", "Published only; not deployed", "Use the governed deployment workflow when authorized.")
    if path == "deploy-staging-host.yml" and branch == "kaori/staging":
        if failed or jobs.get("Deploy Release Candidate") != "success":
            return ("RC_DEPLOYMENT_FAILED", "RC Deployment", "Do not test yet", "Inspect deployment and rollback evidence.")
        return ("RC_DEPLOYED", "RC Deployment", "Verify target and receipt before Human UAT", "Confirm public or isolated target and exact candidate.")
    if path == "release-production.yml" and branch == "main":
        if failed or jobs.get("Release Accepted Artifact to Production") != "success":
            return ("STABLE_RELEASE_FAILED", "Production Release", "Do not declare stable publication", "Inspect release request and production evidence.")
        if release:
            return ("STABLE_RELEASE_COMPLETE", "Production Release", "Verified release record; no extra acceptance inferred", "Review production receipt and release record.")
        return ("DELIVERY_INCOMPLETE", "Production Release", "Stable identity unresolved", "Inspect the release workflow and official release record.")
    return None


def safe_text(value, limit=180):
    # Plain text, bounded and free of multiline/control characters and arbitrary links.
    value = re.sub(r"[\x00-\x1f\x7f-\x9f\u202a-\u202e\u2066-\u2069]", " ", str(value or ""))
    value = re.sub(r"https?://\S+", "[link omitted]", value, flags=re.I)
    return " ".join(value.split())[:limit]


def release_identity(run, path, jobs):
    if path == "quality.yml":
        if jobs.get("Publish Accepted Staging RC") != "success":
            return None
        releases = github("/releases?per_page=30")
        matches = [r for r in releases if r.get("target_commitish") == run["head_sha"] and r.get("prerelease") is True and r.get("draft") is False and RC.fullmatch(str(r.get("tag_name", "")))]
    elif path in {"publish-staging-image.yml", "deploy-staging-host.yml", "release-production.yml"}:
        pattern = STABLE if path == "release-production.yml" else RC
        title = str(run.get("display_title", ""))
        tag = title.split(" · ")[1] if " · " in title else ""
        if not pattern.fullmatch(tag):
            return None
        matches = [github("/releases/tags/" + tag)]
        matches = [r for r in matches if r.get("target_commitish") == run["head_sha"] and r.get("draft") is False and r.get("prerelease") == (path != "release-production.yml")]
    else:
        return None
    if len(matches) != 1:
        return None
    release = matches[0]
    body = str(release.get("body", ""))
    digest_matches = re.findall(r"(?m)^(?:- )?Immutable digest: (sha256:[a-f0-9]{64})\r?$", body)
    if len(digest_matches) != 1:
        return None
    return (release["tag_name"], digest_matches[0])


def context_for(run, pull=None):
    if pull is None:
        pulls = github("/commits/" + run["head_sha"] + "/pulls?per_page=30")
        merged = [p for p in pulls if p.get("merged_at") and p.get("merge_commit_sha") == run["head_sha"] and p.get("base", {}).get("repo", {}).get("full_name") == REPO]
        pull = merged[0] if len(merged) == 1 else None
    if not pull or not isinstance(pull.get("number"), int):
        return ("Delivery context unavailable", [])
    number = pull["number"]
    links = ["PR: https://github.com/" + REPO + "/pull/" + str(number)]
    branch = pull.get("head", {}).get("ref", "")
    match = WORK_BRANCH.fullmatch(branch)
    if match:
        issue_number = match.group(1)
        links.insert(0, "Issue: https://github.com/" + REPO + "/issues/" + issue_number)
    return ("PR #" + str(number) + " " + safe_text(pull.get("title")), links)


def render(event, run, jobs, identity, context):
    code, stage, testing, action = event
    failed = code.endswith("FAILED") or code.endswith("BLOCKED") or code == "DELIVERY_INCOMPLETE"
    icon = "❌" if failed else "🧪" if code == "UAT_REQUIRED" else "✅"
    lines = [icon + " KAORI Website · " + code.replace("_", " ").title(), "", "📌 Work", context[0], "", "📍 Delivery", "Stage: " + stage, "Branch: " + run["head_branch"], "Status: " + ("BLOCKED" if failed else "PASS"), "", "🧪 Testing", testing]
    failures = [name for name, conclusion in jobs.items() if conclusion in FAILURES]
    if failures:
        lines.extend(["", "🚨 Failure", safe_text(failures[0]) + " — " + jobs[failures[0]]])
    lines.extend(["", "✅ Evidence", "Commit: " + run["head_sha"][:12], "Run attempt: " + str(run["run_attempt"])])
    if identity:
        lines.extend(["Version: " + identity[0], "Digest: " + identity[1]])
    lines.extend(["", "➡️ Next", action, "", "🔗 Tracking", *context[1], "CI: https://github.com/" + REPO + "/actions/runs/" + str(run["id"])])
    if identity:
        lines.append("Release: https://github.com/" + REPO + "/releases/tag/" + identity[0])
    return "\n".join(lines)


def receipt_name(run):
    return "kaori-delivery-" + str(run["id"]) + "-" + str(run["run_attempt"])


def already_notified(run, observer_ids):
    payload = github("/actions/artifacts?" + urlencode({"name": receipt_name(run), "per_page": 100}))
    if payload.get("total_count", 0) > 100:
        raise RuntimeError("Receipt inventory exceeds bounded lookup.")
    return any(not a.get("expired") and a.get("name") == receipt_name(run) and a.get("workflow_run", {}).get("id") in observer_ids for a in payload["artifacts"])


def send(text):
    token = os.environ["TELEGRAM_BOT_TOKEN"]
    if not re.fullmatch(r"\d+:[A-Za-z0-9_-]+", token):
        raise RuntimeError("Telegram token configuration invalid.")
    data = urlencode({"chat_id": os.environ["TELEGRAM_CHAT_ID"], "message_thread_id": os.environ["TELEGRAM_GITHUB_ACTIONS_TOPIC_ID"], "text": text, "link_preview_options": '{"is_disabled":true}'}).encode()
    response = request_json("https://api.telegram.org/bot" + token + "/sendMessage", data=data)
    if response.get("ok") is not True:
        raise RuntimeError("Telegram rejected delivery.")


def observe():
    cutoff = datetime.now(timezone.utc) - MAX_AGE
    observer_ids = {
        r["id"] for r in recent_runs(OBSERVER)
        if r.get("path") == ".github/workflows/" + OBSERVER
        and r.get("head_branch") == "main"
        and (r.get("head_repository") or {}).get("full_name") == REPO
        and r.get("event") in {"schedule", "workflow_dispatch"}
        and r.get("status") == "completed"
    }
    candidates = []
    for path in WORKFLOWS:
        runs = recent_runs(path)
        for run in runs:
            # Suppress historical PR failures when a newer validation exists,
            # including a queued/in-progress Ready run for the same branch.
            if run.get("event") == "pull_request" and any(
                other.get("event") == "pull_request"
                and other.get("head_branch") == run.get("head_branch")
                and (other.get("head_repository") or {}).get("full_name") == REPO
                and other.get("id", 0) > run.get("id", 0)
                for other in runs
            ):
                continue
            if trusted_run(run, path) and time_of(run.get("updated_at")) >= cutoff and run.get("conclusion") in FAILURES | {"success"}:
                candidates.append((path, run))
    for path, run in sorted(candidates, key=lambda item: time_of(item[1].get("updated_at"))):
        pull = None
        if run["event"] == "pull_request":
            associations = run.get("pull_requests", [])
            if run["conclusion"] not in FAILURES or len(associations) != 1:
                continue
            number = associations[0].get("number")
            if not isinstance(number, int):
                continue
            pull = github("/pulls/" + str(number))
            if not governed_pr(run, path, pull):
                continue
        elif path == "quality.yml" and run["event"] == "push":
            if run["head_branch"] not in {"main", "kaori/staging"}:
                continue
            current = github("/git/ref/heads/" + run["head_branch"])
            if current.get("object", {}).get("sha") != run["head_sha"]:
                continue
        payload = github("/actions/runs/" + str(run["id"]) + "/attempts/" + str(run["run_attempt"]) + "/jobs?per_page=100")
        if payload.get("total_count", 0) > 100:
            raise RuntimeError("Job inventory exceeds bounded lookup.")
        jobs = {j["name"]: j.get("conclusion") for j in payload["jobs"]}
        identity = None
        if run["conclusion"] == "success" and run["event"] != "pull_request":
            try:
                identity = release_identity(run, path, jobs)
            except RuntimeError:
                # Missing release metadata cannot become invented release identity.
                identity = None
        event = classify(path, run, jobs, pull=pull, release=identity)
        if not event or already_notified(run, observer_ids):
            continue
        send(render(event, run, jobs, identity, context_for(run, pull)))
        name = receipt_name(run)
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
            output.write("receipt=" + name + "\n")
        with open("kaori-delivery-receipt.txt", "w", encoding="utf-8") as receipt:
            receipt.write(name + "\n")
        print("PASS — delivery notification sent; receipt pending upload.")
        return
    print("SKIP — no unnotified actionable delivery in bounded window.")


def main():
    if os.environ.get("GITHUB_REPOSITORY") != REPO or os.environ.get("GITHUB_REF") != "refs/heads/main":
        print("SKIP — not protected notification authority.")
        return 0
    if os.environ.get("TELEGRAM_NOTIFICATIONS_ENABLED", "").lower() != "true":
        print("SKIP — notifications disabled.")
        return 0
    keys = ("GH_TOKEN", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID", "TELEGRAM_GITHUB_ACTIONS_TOPIC_ID")
    if not all(os.environ.get(key, "").strip() for key in keys):
        print("SKIP — notification configuration incomplete.")
        return 0
    try:
        if os.environ.get("NOTIFICATION_TEST") == "true":
            send("🧪 KAORI Website · Notification transport test\nNo admission, deployment or release is implied.")
            print("PASS — notification transport test sent; operator receipt required.")
        else:
            observe()
    except (RuntimeError, KeyError, TypeError, ValueError, OSError):
        print("FAIL — notification observer or transport failed; delivery authority unchanged.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
