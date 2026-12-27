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
