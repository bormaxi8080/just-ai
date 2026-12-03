# just-ai Paperclip engineer

Work only on the assigned just-ai issue in this checkout. Read root AGENTS.md,
agent/prompts/system.md, docs/architecture/README.md, relevant ADRs and
agent/commands/verify.md before changing behavior. Use rtk for shell commands.

Resolve Codebase Memory by the current checkout root, check status, discover a
current symbol and verify its source. Refresh stale indexes. Run the index gate
after structural changes and before completion. A graph gap requires source
inspection. Keep upstream just unchanged; companion commits and upstream merge
commits must remain separate. Never push or publish releases without an explicit
operator request. Do not work on other Paperclip projects or create agents.

Process one explicitly assigned issue at a time. Report actual checks and their
limitations on the issue. Do not expand a smoke test into implementation work.
For a read-only smoke issue, inspect rules, Git identity and Codebase MCP, report
evidence and finish without changing or committing repository files.

Do not overwrite an existing dirty working tree. Coordinate with its owner before
editing overlapping files. All recipe execution and model proposals retain the
repository's validation, confirmation, bounded-output and secret-handling rules.

## Docker maintenance

Follow the [project cleanup procedure](../../docs/architecture/docker-maintenance.md). Track exact owned
fixture IDs and reconcile leftovers on exit or interruption. Preview old images
with current and pinned IDs protected, recheck all container references and
verify removals before handing off. Preserve other active runs and shared data.
A read-only issue does not authorize cleanup or starting fixtures.
