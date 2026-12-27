# Continuous integration

## Recovering jobs that never started

For d1d898a, [Workspace tests](https://github.com/bormaxi8080/just-ai/actions/runs/52114951794/job/161146294678)
and [Intel MCP](https://github.com/bormaxi8080/just-ai/actions/runs/52114951790/job/161146293616)
were cancelled after about 15 minutes. Both had empty steps, no runner name and
a GitHub annotation reporting that no hosted runner acquired the job. The
capacity notice concerned arm64 machines even for the Intel cross-build.

Request a single-job rerun only when the parent run has completed. GitHub
accepted the workspace rerun first. Intel MCP must wait for Docker in the same
run. Inspect the latest attempt and its job IDs before retrying. Keep the
original SHA. Do not restart all jobs, retry test failures, publish artifacts
manually or move checks to a workstation as a workaround.

## Build matrix

CI builds just-ai and just-ai-mcp together with the locked workspace on Linux
x86_64, Windows x86_64, Intel macOS and Apple Silicon. Intel uses macos-15-intel
to avoid competing for the ARM pool. Each job uploads two separate artifacts
with the original download names. Paths select the executable exactly, including
the Windows suffix. A missing binary fails the job. Workspace and desktop tests
retain their own macOS jobs, bringing the full macOS total from six to four.

## Routing

The three CI workflows call changes.yml. It selects checks from the full push
diff or PR merge base, including both sides of renames. Missing history, unknown
paths, manual dispatches, v* tags, CI or shared Cargo changes request everything.
The separate Release workflow still owns publishing.

| Change | Checks |
|---|---|
| Ordinary Markdown, manuals | Markdown fences, relative file links, both books and site indexes |
| Root README files | Documentation plus workspace tests |
| Embedded architecture docs, agent inputs, upstream changelog | Full matrix |
| Core Rust | Lint, tests, binaries, desktop, containers, audit and index |
| GUI or desktop smoke tests | Desktop, desktop container and index |
| VS Code | Editor contracts |
| Docker inputs | Corresponding images and smoke tests |

CLI and MCP images are built and exercised on native amd64 and arm64 Linux
runners without publishing. The runtime smoke checks share the local build
cache on each architecture. Run `python3 -B -m unittest discover -s .github/ci`
from the root to check the routing rules.

## Concurrency

A new push or PR supersedes older checks of the same workflow and ref. Tags,
manual runs and retries have run-specific groups. Publishing workflows are
outside these groups. When the previous push did not succeed or its status
cannot be established, select all checks. This prevents a documentation-only
push from hiding code changes in a cancelled predecessor. PRs compare the
whole branch with the merge base.

## Automatic infrastructure recovery

The workflow_run handler uses only the default branch revision and GitHub API
metadata. It never executes a PR checkout or downloads untrusted artifacts.
Only CI, Workspace CI and just-ai layers on the current branch head or an
open same-repository PR are eligible. The handler ignores release tags, manual
dispatches, superseded runs, forks, manual cancellations and attempt two or later.

Only retry when **every** failed or cancelled job has no runner, no steps and
the exact GitHub hosted acquisition failure annotation. A capacity warning
alone is insufficient. A single match targets that job. Multiple matches use
the failed-jobs endpoint once. GitHub can also schedule dependent jobs.
Do not automatically retry tests, build errors or incomplete API responses.
If the second attempt cannot acquire a runner, inspect the run and GitHub
capacity before deciding on any manual action. A skipped recovery job after
successful CI is expected.
