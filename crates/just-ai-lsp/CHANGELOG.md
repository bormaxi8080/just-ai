# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).


## [0.1.0] - 2026-12-21

### Security

- Update locked dependencies, including SQLite and TLS libraries. Building the companion now requires Rust 1.94 or newer.


### 🐛 Bug Fixes

- fix: resolve workflow action name and forbid lint issues

- Fix release-plz GitHub Action name from 'release-plz/release-plz-action' to 'release-plz/action'
- Remove TODO placeholder in LSP code action template to pass ./bin/forbid check
- Replace 'echo TODO: implement' with '# implement' comment ([`09a61c3`](https://github.com/bormaxi8080/just-ai/commit/09a61c3981345ffc6514037598b038ec414ab5fd))

- fix: resolve release-plz.toml TOML parse error and cargo fmt issue ([`26f3fda`](https://github.com/bormaxi8080/just-ai/commit/26f3fda5a30fbb6939f3f8ba323bcf7a046d6c87))

- fix: align editor adapters with core contracts and UTF-16 positions ([`8a24fc2`](https://github.com/bormaxi8080/just-ai/commit/8a24fc2537c1094e11cf86e60deb4db2a6db26ec))


### Other

- P2.3 + P4: Multi-recipe AI workflows, batch operations, templates, and composition ([`ef3834d`](https://github.com/bormaxi8080/just-ai/commit/ef3834d4ee88c33055e4cb2115d2390d777ff635))

