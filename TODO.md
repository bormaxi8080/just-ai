# Maintenance tasks

- [x] Keep the upstream manual links and ignore only the four generated trees.
- [x] Verify both languages in a temporary directory using [check-book](docs/manuals.md).
- [ ] When synchronizing upstream, recheck the manual paths and pinned tool versions against Workspace CI.

## GitHub Actions

- [x] CI-1 Record runner acquisition failures and queue targeted recovery.
- [x] CI-2 Build both binaries per target and keep separate downloads.
- [ ] CI-3 Select checks by files changed and cover release tags.
- [ ] CI-4 Supersede obsolete branch runs without cancelling releases.
- [ ] CI-5 Limit automated recovery to verified runner acquisition failures.
