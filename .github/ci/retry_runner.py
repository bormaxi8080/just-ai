"""Retry once on verified hosted-runner acquisition failures. No PR code or logs."""
import json
import os
import subprocess
from pathlib import Path
from urllib.parse import quote

WORKFLOWS = {".github/workflows/" + name for name in ("ci.yml", "ci.yaml", "just-ai.yaml")}
NO_RUNNER = "The job was not acquired by Runner of type hosted even after multiple attempts"


def api(path, method="GET"):
    raw = subprocess.check_output([
        "gh", "api", "--method", method, "repos/" + os.environ["GITHUB_REPOSITORY"] + "/" + path,
    ])
    return json.loads(raw) if raw else {}


def current(run, repository, get):
    if (run.get("path") not in WORKFLOWS or run.get("run_attempt") != 1
            or run.get("status") != "completed" or run.get("conclusion") != "failure"
            or (run.get("head_repository") or {}).get("full_name") != repository):
        return False
    if run["event"] == "push" and run["head_branch"] in ("master", "main"):
        return get("branches/" + quote(run["head_branch"], safe=""))["commit"]["sha"] == run["head_sha"]
    if run["event"] == "pull_request" and len(run["pull_requests"]) == 1:
        pr = get("pulls/" + str(int(run["pull_requests"][0]["number"])))
        return pr["state"] == "open" and pr["head"]["sha"] == run["head_sha"]
    return False


def retry_path(run, get):
    prefix = f"actions/runs/{int(run['id'])}"
    page = get(prefix + "/attempts/1/jobs?per_page=100")
    jobs = page["jobs"]
    if len(jobs) != page["total_count"]:
        return None
    eligible = []
    for job in jobs:
        if job["conclusion"] in ("success", "skipped", "neutral"):
            continue
        if (job["conclusion"] not in ("cancelled", "failure") or job.get("steps") != []
                or job.get("runner_name") or job.get("runner_id")
                or "self-hosted" in job.get("labels", [])):
            return None
        job_id = int(job["id"])
        notes = get(f"check-runs/{job_id}/annotations")
        failures = [n["message"] for n in notes if n["annotation_level"] == "failure"]
        if failures != [NO_RUNNER]:
            return None
        eligible.append(job_id)
    if len(eligible) == 1:
        return f"actions/jobs/{eligible[0]}/rerun"
    if eligible:
        return prefix + "/rerun-failed-jobs"
    return None


def main():
    run = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())["workflow_run"]
    repo = os.environ["GITHUB_REPOSITORY"]
    if not current(run, repo, api):
        print("Not an eligible branch or pull request.")
        return
    path = retry_path(run, api)
    if path:
        latest = api(f"actions/runs/{int(run['id'])}")
        if current(latest, repo, api):
            print("One runner retry:", path)
            api(path, "POST")
            return
    print("No confirmed acquisition-only failure on the first attempt.")


if __name__ == "__main__":
    main()
