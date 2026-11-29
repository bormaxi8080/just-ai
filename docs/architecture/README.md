# just-ai architecture

`just-ai` is an optional layer around the unmodified `just` task runner.
The project follows a core-first, ports-and-adapters architecture.

## Product boundaries

```text
justfile -> just CLI -> just-ai-core <- CLI
                                  <- Tauri GUI
                                  <- stdio MCP adapter
```

`just` owns parsing, dependency resolution, and recipe execution. `just-ai`
uses the public JSON dump and process interface; it must not add AI behavior to
the `just` crate or depend on private `just` modules.

The core owns project inspection, deterministic risk analysis, policy,
provider-neutral AI operations, validated change proposals, and run events.
Presentation adapters must never accept or execute arbitrary shell strings.

## Dependency rules

1. The root `just` package does not depend on any `just-ai` package.
2. Core code does not depend on Clap, Tauri, React, HTTP, or terminal output.
3. CLI and GUI depend inward on core contracts.
4. AI produces proposals. Local deterministic code validates and applies them.
5. Recipe execution is always delegated to the configured `just` binary.
   A `--` terminator separates just-ai-controlled options from the recipe name
   and every user-supplied recipe argument.
6. Reviewed root-file writes are validated and use an atomic rename with a
   cooperative writer lock and immediate content revalidation. Modularization
   validates all new files in staging, refuses existing destinations, and rolls
   back new files on returned errors. See ADR 0006 for crash/concurrency limits.
7. Secrets and excluded files never enter remote AI context.
8. Provider transport is native Rust behind `AiProvider`; model responses must
   pass operation-specific JSON Schema validation before deserialization.
9. Streaming cancellation terminates the recipe process tree through Unix
   process groups or Windows Job Objects.
10. MCP clients cannot select the `just` executable; that process boundary is
    controlled by the server environment.
11. Each MCP server is scoped to its process working directory; clients cannot
    redirect inspection or preparation to another project root.
12. MCP tool arguments are runtime-validated against explicit per-tool
    allowlists before any filesystem or process operation.
13. Preparation rejects structured function calls and `dotenv-command` before
    invoking dry-run, since upstream may evaluate them during preview.
14. Every captured `just` subprocess stream is capped at 8 MiB. Dump,
    validation, and dry-run use the shared capture adapter; recipe execution
    additionally uses a bounded event queue and terminates its process tree on
    overflow.
15. Allowlisted AI context uses bounded prefix reads. Exact proposal and atomic
    write paths reject non-UTF-8 or larger-than-1-MiB files instead of
    truncating content that will be compared or written.
16. JSONL history is capped at 500 records, 64 KiB per serialized record, and
    about 32 MiB per file. Only the newest retained lines are deserialized.

## Packages

The library exposes a small public API and a two-line binary. Adapter and core
modules are physically separate while the CLI contract stays stable.

```text
crates/just-ai/src/
  lib.rs             small public composition API
  bounded_file.rs    bounded prefix and exact UTF-8 file reads
  bounded_output.rs  bounded concurrent subprocess output capture
  cli.rs             Clap adapter and terminal rendering
  inspection.rs      just JSON dump boundary and project context
  just_dump.rs       shared non-evaluating JSON dump process boundary
  ai_responses.rs    typed model responses and JSON Schemas
  proposal.rs        validation, rendering, diff, guarded application
  provider.rs        native provider adapter
  application/       execution, history, scanner, patches, shared migrations
  domain/            risk and policy rules

apps/just-ai-gui/     separate Tauri/React adapter
apps/just-ai-mcp/     separate adapter with isolated stdio transport,
                     JSON-RPC protocol, catalog, and core tool modules
apps/just-ai-vscode/  trusted-workspace CLI adapter and contract tests
crates/just-ai-lsp/    core context adapter and UTF-16-safe document updates
agent/                canonical prompts and project-management commands
```

The MCP adapter publishes the canonical `agent/` sources through
`prompts/list` and `prompts/get`. Prompt files are embedded at build time, so
the CLI and MCP surfaces cannot drift while the installed binary is running.
The same source backs `just-ai agent verify` and the MCP `verify` prompt.
It also publishes this architecture guide, roadmap, and accepted ADRs through
a fixed `just-ai://docs/*` resource allowlist. No client-supplied path reaches
the filesystem. The protocol layer validates JSON-RPC envelopes before
classifying messages as notifications, so malformed notification-shaped input
receives a standard error while valid notifications remain silent. The stdio
transport bounds each input frame to 1 MiB and recovers at the next newline
after oversized or non-UTF-8 input.

## Verification gates

Every architecture increment must pass:

```sh
cargo fmt --check
cargo clippy --package just-ai --all-targets -- -D warnings
cargo test --package just-ai
cargo test --lib
cargo test --manifest-path apps/just-ai-mcp/Cargo.toml
```

The core suite includes versioned basic, rich, and Windows JSON-dump fixtures.
The Windows CI job additionally verifies native drive-letter path semantics and
Job Object cancellation.

The Codebase Memory MCP index is refreshed after structural changes. Graph
queries are used to verify that adapters depend on core and not vice versa.

## Maintenance synchronization (2026-11-29)

The fork includes upstream master `62784c2a6e169b8ca5f32bd69d5cfeb1d6b5e1fe`
(package version 1.59.0). Root `src/` matches upstream exactly.
Companion changes and upstream synchronization have separate commits.

Local Paperclip setup and its verified dedicated-agent workflow are documented
in [paperclip.md](paperclip.md).

CLI, MCP and desktop use the same modularization and exact-source deduplication plans.
Modularization currently refuses projects with existing imports/modules, before
changing any file. Desktop commands do not change process-global cwd. LSP uses
core project inspection and refreshes disk analysis on each request; unsaved
semantic analysis remains a future increment. The editor distinguishes `just`
and `just-ai` binaries and does not launch them in an untrusted workspace.

The MCP surface has grown beyond its initial read-only foundation. Inspection
and preparation are read-only. Recipe execution uses core confirmations, and
proposal/migration application requires explicit `write` input. It remains
scoped to the server cwd and uses a server-controlled runner. Catalog annotations
and schema validation must reflect each tool's actual side effects.

Resolve Codebase Memory MCP projects by the current checkout root. Verify source
availability and changed symbols, not only a ready status. Generated index
artifacts are stored locally under `.codebase-memory/` and must not be tracked
in Git or force-added. Dependency directories and editor build output are
ignored, while package lockfiles are tracked.

## Index quality gates

Codebase Memory MCP 0.11.0 or newer is required. The previous 0.7.0 index
included generated editor output and missed associated Rust calls. Run
`python3 tests/codebase_index_check.py --refresh` to rebuild only this checkout
and check the source and exact CLI/MCP/GUI template-plan callers. CI uses the
pinned official 0.11.0 binary with a verified archive checksum and isolated cache.
Explicit type imports and an associated RecipeExecutor preparation call avoid
ambiguous same-named method resolution in these verified adapter boundaries.

The gate verifies these contracts; it cannot certify every graph edge. Parser
diagnostics and other unresolved calls still require direct source inspection.
After upgrading a long-lived MCP process, reconnect it before subsequent edits
so its old watcher cannot overwrite the refreshed index.

One reviewed upstream file is excluded explicitly in `.cbmignore`:
`examples/rule124.just` uses recursive unstable functions unsupported by the
graph parser but accepted by upstream `just --dump`. The graph gate pins their
SHA-256 fingerprints, checks exclusion, and rejects all other parser/skipped
diagnostics. A changed excluded file must be reviewed before its fingerprint
is updated. The upstream source remains unchanged and available for direct inspection.
The fork's `release-plz-changelog.toml` uses valid git-cliff TOML and Tera templates
and remains indexed.

The desktop main-window capability grants event listen/unlisten for live recipe
output. The opt-in Docker `native-smoke` target exercises the embedded frontend
and real IPC under Xvfb; run it with `docker run --init` so Xvfb's readiness
signal reaches its parent. WebDriver is pinned to 2.0.6 for Rust 1.89 compatibility.
