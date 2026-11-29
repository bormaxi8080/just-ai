# Local Paperclip operation

The local instance is at <http://127.0.0.1:3100>. The `just-ai` organization
contains a separate `just-ai` project and its dedicated `just-ai-codex` engineer.
Other organizations and agents are independent.

- Company: `0c2979a4-ec81-4e04-8fb4-b352d5abb0f1`
- Project: `b98159e4-0bc6-4221-94cd-aae1751c0e71`
- Agent: `458219c2-ba3a-4fe4-8f19-7787341e42dc`
- Checkout: `/Volumes/Transcend/workspace/projects/just-ai`, branch `master`

Paperclip uses the primary checkout, serializes its tasks and permits one run
for this agent at a time. Coordinate with interactive maintainers before edits;
Paperclip serialization does not lock out an editor or a separate terminal.
Heartbeat timers are disabled; assigned tasks can wake the agent on demand.

The canonical agent instructions are [agent/paperclip/AGENTS.md](../../agent/paperclip/AGENTS.md).
They require the root instructions, maintainer prompt, architecture/ADRs and
verification gates, upstream preservation, separate companion/merge commits,
and explicit authorization for push or release.

The private profile lives under the local installation's
`profiles/just-ai-codex/`. Its Codex configuration and authentication are outside
Git. The launcher [launch.py](../../agent/paperclip/launch.py) verifies the exact
checkout and filters the inherited environment. It rejects permission bypass
flags. The profile grants project writes, including its Git metadata, and has
restricted command network access. This is a scoped process sandbox, not a VM.
The adapter explicitly passes `--profile just-ai`; `just-ai.config.toml` selects
`default_permissions = "just-ai"`. This prevents the adapter from injecting a
baseline `sandbox_mode` override that blocks local API access. The sandbox
diagnostic command separately accepts `--permission-profile just-ai`.
Its private `bin/codebase-memory-mcp` wrapper routes CLI verification to the same
runtime as the connected MCP. Child shells retain the filtered profile environment.
The profile allows Unix sockets only under `/private/tmp/just-ai-cbm-501` for
its Codebase daemon; otherwise CLI checks fail even when connected MCP works.

[mcp.py](../../agent/paperclip/mcp.py) runs Codebase Memory with a private HOME,
a short owner-only runtime path and `CBM_ALLOWED_ROOT` set to this checkout.
The operator's connected MCP and the Paperclip profile must both resolve the
repository by root and verify current source. Run the index gate with the
profile's MCP launcher when diagnosing the latter. No provider credential,
Paperclip runtime token or local authentication file belongs in this repository.

After provisioning, verify the adapter environment and run a bounded read-only
issue through Paperclip. Require actual rule inspection, Git identity and a
current graph symbol/snippet in the result before accepting the integration.
Record pending authentication or failed execution explicitly; an existing agent
record alone does not establish that model execution works.

## Verification on 2026-11-29

The final read-only issue `JUS-3` completed in run
`339d8b70-4d32-494d-a0e0-32765e1b3a77`. The agent checked repository rules, Git
identity, current graph source and the index gate, posted its evidence through
REST and closed the issue with HTTP 200. It preserved the maintainer's dirty
files. The agent is ready/idle with no remaining queued or retrying smoke runs.
Earlier diagnostic issues `JUS-1` and `JUS-2` are closed; their failures document
the repaired CLI environment, profile selection and Unix-socket permissions.

The maintainer also ran a full index refresh and gate inside the same scoped
sandbox. Both operator and private-agent indexes passed source identity,
exclusion and CLI/MCP/GUI call checks. Five launcher regression tests passed.
The operator explicitly approved a private copy of the native Codex login;
authentication and runtime tokens remain outside Git.

The upstream merge is `4c34ef42`; integration source is `3fde14d`. Formatting,
core/MCP Clippy and all three binary builds passed. Core tests passed (72 unit,
24 CLI), as did MCP (23 unit, 2 stdio), upstream library tests (577), desktop
Python tests (6), renderer workflows (7), desktop argument tests (3), editor
contracts (5), LSP (3), frontend build and desktop Rust check.
Renderer verification used Node 24 and `--pool=threads` after the default fork
worker timed out during startup. Native Linux/Windows GUI WebDriver smoke was
not run on this macOS host; macOS WKWebView is unsupported by tauri-driver.
