"""Route changes without truncating large diffs or ignoring deleted files."""
import json
import os
import subprocess
from pathlib import Path

ALL = set("docs rust tests gui editor docker container audit index".split())


def groups(path):
    if path.startswith(".github/") or path in {
        "Cargo.toml", "Cargo.lock", "build.rs", "release-plz.toml", "release-plz-changelog.toml"
    }:
        return ALL
    if path.startswith("apps/just-ai-gui/") or path.startswith("tests/desktop_smoke"):
        return {"gui", "container", "index"}
    if path.startswith("apps/just-ai-vscode/"):
        return {"editor", "index"}
    if path in {"Dockerfile.gui"}:
        return {"container"}
    if path.startswith(("Dockerfile", "docker-compose")) or path == ".dockerignore":
        return {"docker", "container"}
    if path.startswith(("book/", "www/man/", "crates/generate-book/")) or path == "bin/check-book":
        return {"docs", "rust"} if path.startswith("crates/") else {"docs"}
    if path.startswith("README"):
        return {"docs", "tests"}
    if path.startswith(("agent/", "docs/architecture/")) or path == "CHANGELOG.md":
        return ALL
    if path.endswith(".md"):
        return {"docs"}
    if path.startswith("tests/"):
        return {"tests", "rust", "index"}
    if path == "deny.toml":
        return {"audit"}
    if path.startswith(("src/", "crates/", "apps/just-ai-mcp/", "etc/", "completions/")):
        return ALL - {"docs", "editor"}
    return ALL


def select(event, ref, data):
    if ref.startswith("refs/tags/") or event not in {"push", "pull_request"}:
        return ALL
    if event == "pull_request":
        pr = data["pull_request"]
        revision = pr["base"]["sha"] + "..." + pr["head"]["sha"]
    else:
        if os.environ.get("PREVIOUS_GREEN") != "true":
            return ALL
        revision = data["before"] + ".." + data["after"]
    result = subprocess.run(
        ["git", "diff", "--name-only", "--no-renames", "-z", revision, "--"],
        stdout=subprocess.PIPE, check=False,
    )
    if result.returncode or not result.stdout:
        return ALL
    return set().union(*(groups(os.fsdecode(p)) for p in result.stdout.split(b"\0") if p))


if __name__ == "__main__":
    selected = select(os.environ["GITHUB_EVENT_NAME"], os.environ["GITHUB_REF"],
                      json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text()))
    print("Selected checks", sorted(selected))
    with open(os.environ["GITHUB_OUTPUT"], "a") as output:
        for name in sorted(ALL):
            print(f"{name}={str(name in selected).lower()}", file=output)
