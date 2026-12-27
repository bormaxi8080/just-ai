# just-ai maintenance and development

Reviewed 2026-12-27 at `569c2e9f`. The companion packages are at 0.1.0 and
the bundled upstream runner is at 1.59.0. See the [companion changelog](crates/just-ai/CHANGELOG.md).

The four cycles below are proposals in recommended order. Numbers refer to the
original review. Command names are suggestions until implemented. Check off a
task only after verifying its acceptance criteria.

## Cycle 1 · Maintenance and reliability

- [ ] **4.1 · Align project plans** (high). This checklist now tracks the review.
  Reconcile the [maintenance plan](IMPROVEMENT_PLAN.md) and [architecture roadmap](docs/architecture/roadmap.md)
  with it. Replace stale version claims and distinguish verified features, remaining
  work and platform-specific gaps. Keep architectural decisions in the ADRs.
- [ ] **4.13 · Verify releases before publishing** (high). Trace the SBOM from
  generation to signing across separate jobs in [release.yaml](.github/workflows/release.yaml).
  Verify checksum inputs to SLSA, image signing permissions, job dependencies,
  prerelease flags, Cargo versions, tags and changelogs. Add `just release-check`
  and `just release-dry-run`. Prove artifact transfer and signature verification
  without publishing. Document rollback and decide which desktop and VS Code
  packages belong in a release.
- [ ] **4.2 · Integrate upstream 1.60.0** (high). Review the [31 commits since the integrated base](https://github.com/casey/just/compare/62784c2a6e169b8ca5f32bd69d5cfeb1d6b5e1fe...d3ddfb5f461a56d4ff12682e00365f039e536ca8)
  on a separate branch with a known rollback point. Keep the upstream merge
  separate from companion adjustments. Check the move to `book/book.toml`,
  removal of the Chinese manual and changed English link. Review mdBook 0.5.4
  and mdbook-linkcheck2 0.13.0 against the selected revision. Update ignore
  rules, [manual checks](docs/manuals.md), recipes, CI and the corresponding
  mac-ops link checks together. Verify a clean checkout, a temporary book build,
  CLI, GUI, MCP, LSP and the full CI matrix. Keep generated books out of Git.
- [ ] **4.3 · Track upstream drift** (high). Add status, diff, impact, check
  and report recipes. Compare runner sources, JSON dumps, syntax, imports,
  CLI flags, books and Cargo dependencies. A weekly job should update a single
  issue when changes exist, avoid duplicates and never merge automatically.
- [ ] **4.4 · Correct editor analysis** (high). Match upstream discovery of
  `justfile` and `.justfile` instead of probing `.just`. Select the containing
  workspace folder. Analyze unsaved buffers and imported files consistently,
  debounce edits and discard stale results. Cover UTF-16 edits, variables,
  definitions, references, missing imports and nested modules in LSP tests.
- [ ] **4.8 · Make template storage reliable** (medium). Replace direct writes
  with atomic updates. Separate schema versions from edit revisions, migrate
  older records and refuse to overwrite corrupt data. Test interrupted saves,
  concurrent edits, revision restore, import/export and recipe conversion.
  Consider reusable templates for Docker, SSH, databases, development, OSINT,
  monitoring, backups and agents.

## Cycle 2 · Operating projects

- [ ] **4.5 · Extend doctor** (high). Check required tools, paths, environment
  variable names, recipes, imports, cycles, ports, SSH profiles, portability,
  destructive operations and possible secrets. Add full, strict, offline and
  scoped modes plus JSON and SARIF. Never execute recipes or print secrets.
  Report dynamic values that cannot be resolved statically as `UNKNOWN`.
- [ ] **4.6 · Map recipe dependencies** (high). Provide graph, impact,
  dependencies and dependents queries. Include groups, modules, scripts, tools,
  environment names and services. Test direct and transitive relationships,
  cycles and stable Mermaid and DOT output. Reuse the graph in the GUI.
- [ ] **4.7 · Recover interrupted edits** (high). Extend the
  [modularization design](docs/architecture/adr/0006-transactional-modularization.md)
  to existing imports and modules. Journal reviewed changes, checksums and
  previous contents. Provide transaction listing, recovery checks, recovery and
  rollback. Simulate interruption before and after the root commit. Preserve
  later user edits and existing modules, and diagnose stale locks safely.
- [ ] **4.10 · Improve run history** (medium). Extend SQLite history with
  filters by failure, recipe and date, durations, Git revision, comparisons,
  statistics, regression detection, recurring errors and export. Test retention,
  redaction and diagnosis of a single run without repeating it.

## Cycle 3 · AI and agent integrations

- [ ] **4.9 · Manage providers** (medium). Add named profiles, model selection,
  availability checks, configuration validation, timeouts, usage and cost limits.
  Preview outgoing context. Test interrupted streams, cancellation and local-only
  mode. Require explicit consent before switching from a local model to a cloud
  provider. Add adapters only for materially different runtime behavior.
- [ ] **4.11 · Strengthen MCP contracts** (high). Check schemas, unknown inputs
  and side-effect annotations against actual behavior. Separate read, propose,
  apply and execute permissions. Test a least-privilege agent profile and audit
  trail. Reuse doctor, graph and history for inspection, comparison, portability,
  failure summaries and reports without duplicating core logic.
- [ ] **4.14 · Integrate with mac-ops** (high). After 4.5 and 4.6, evaluate
  `ai-status`, `ai-doctor`, `ai-graph`, `ai-impact`, `ai-history`,
  `ai-check-workspace` and `ai-check-portability` in the shared workspace.
  Validate against the real recipe set without executing it. Keep workstation,
  server and agent administration in their respective operations repositories.

## Cycle 4 · Desktop experience

- [ ] **4.12 · Improve the GUI** (medium). Review existing screens first.
  Prioritize project switching, recipe search and favorites, the dependency
  graph, diagnostics, history, templates, providers, change review and recovery.
  Add English and Russian UI, themes, keyboard shortcuts, command palette and
  window state. Verify packaged application interactions on macOS, Linux and
  Windows. Record any gaps separately from native smoke tests.

## Recurring checks

- [ ] At each upstream sync, recheck manual paths and pinned tools against
  Workspace CI. Add platform-specific dump fixtures only for observed differences.

## Completed maintenance

- [x] Keep the upstream manual links and ignore only the four generated trees.
- [x] Verify both languages in a temporary directory using [check-book](docs/manuals.md).

### GitHub Actions

- [x] CI-1 Retry the two original jobs. Intel MCP passed. The older macOS test
  could not acquire a runner again. Revision 569c2e9f passed all 27 main checks.
- [x] CI-2 Build both binaries per target and keep separate downloads.
- [x] CI-3 Select checks by files changed and cover release tags.
- [x] CI-4 Supersede obsolete branch runs without cancelling releases.
- [x] CI-5 Limit automated recovery to verified runner acquisition failures.

See the [CI operating guide](docs/ci.md) for routing and retry rules.
