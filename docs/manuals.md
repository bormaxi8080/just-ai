# Checking the upstream manuals

The landing page links to `www/man/en` and `www/man/zh`. Git tracks the
relative links to `../../book/en/build/html/` and `../../book/zh/build/html/`.
A clean checkout has no generated HTML. Neither CLI needs these files.

`generate-book` reads README.md and README.中文.md, regenerates each
`book/<language>/src` tree and writes SUMMARY.md. The book.toml files select
the HTML and linkcheck backends. Keep both configurations, both links and the
generator under version control. Do not commit generated sources or HTML.

## Isolated verification on macOS or Linux

Use Python 3.9+, Cargo, mdBook 0.4.52 and mdbook-linkcheck 0.7.7, matching
the Workspace CI pages job. With the tools on PATH and the locked generator
dependencies already cached, run `just check-book` from the repository root.
The check uses Cargo offline. It copies the inputs and recreates the two verified
links in a temporary directory, builds both manuals, checks the linked indexes
and removes the temporary tree on exit. External web destinations are not probed.

For a one-off setup in a clean checkout, use a temporary tools directory and
prime Cargo before running the check.

```sh
(
  set -eu
  tools=$(mktemp -d)
  trap 'rm -rf "$tools"' EXIT
  export CARGO_TARGET_DIR="$tools/target"
  cargo install --locked --root "$tools" mdbook@0.4.52 mdbook-linkcheck@0.7.7
  cargo build --locked --package generate-book
  PATH="$tools/bin:$PATH" just check-book
)
```

## Maintainer build

Only use `just build-book` when intentionally generating the site in a
disposable checkout. The generator **deletes and recreates** both source
directories. The HTML remains there for site preview. No cargo-lrun wrapper is
required. Never replace the links with empty directories.
