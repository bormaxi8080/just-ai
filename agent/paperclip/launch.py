#!/usr/bin/env python3
"""Private Paperclip Codex profile, restricted to this canonical checkout."""
import os
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]


def main():
    args = sys.argv[1:]
    profile = Path(os.environ["JUST_AI_PAPERCLIP_PROFILE"]).resolve(strict=True)
    actual = Path.cwd().resolve()
    # Paperclip probes version/auth from its service cwd before task execution.
    if args in (["--version"], ["-V"], ["login", "status"]):
        actual = ROOT
    for i, arg in enumerate(args):
        if arg == "--":
            break
        if arg in ("-C", "--cd") and i + 1 < len(args):
            actual = Path(args[i + 1]).expanduser().resolve()
        elif arg.startswith("--cd="):
            actual = Path(arg.split("=", 1)[1]).expanduser().resolve()
    if actual != ROOT:
        raise SystemExit("just-ai agent requires the canonical checkout")
    top = subprocess.check_output(
        ["/usr/bin/git", "-C", str(actual), "rev-parse", "--show-toplevel"], text=True
    ).strip()
    if Path(top).resolve() != ROOT:
        raise SystemExit("just-ai Git identity mismatch")
    if any("danger" in arg or arg == "--yolo" for arg in args):
        raise SystemExit("Permission bypass is disabled")
    env = {k: v for k, v in os.environ.items()
           if k.startswith("PAPERCLIP_") or k in ("TMPDIR", "LANG", "TERM")}
    env.update(HOME=str(profile / "home"), CODEX_HOME=str(profile / "codex"),
               JUST_AI_PAPERCLIP_PROFILE=str(profile),
               RUSTUP_HOME="/Users/imaxi/.rustup",
               PATH=f"{profile}/bin:/Users/imaxi/.cargo/bin:/opt/homebrew/bin:/Users/imaxi/.local/bin:/usr/bin:/bin:/usr/sbin:/sbin")
    for key, suffix in (("user.name", "NAME"), ("user.email", "EMAIL")):
        result = subprocess.run(
            ["/usr/bin/git", "-C", str(ROOT), "config", key],
            text=True, capture_output=True,
        )
        if result.returncode == 0 and result.stdout.strip():
            env["GIT_AUTHOR_" + suffix] = result.stdout.strip()
            env["GIT_COMMITTER_" + suffix] = result.stdout.strip()
    os.umask(0o077)
    # The adapter supplies an include_only list before this wrapper adds its
    # private environment. Keep the child shells on this same filtered profile.
    clean_args = []
    i = 0
    while i < len(args):
        if args[i] in ("-c", "--config") and i + 1 < len(args) and args[i + 1].startswith("shell_environment_policy.include_only="):
            i += 2
            continue
        if not args[i].startswith("--config=shell_environment_policy.include_only="):
            clean_args.append(args[i])
        i += 1
    args = ["-c", "shell_environment_policy.include_only=" + json.dumps(sorted(env)), *clean_args]
    command = "/opt/homebrew/bin/codex"
    os.execve(command, [command, *args], env)


if __name__ == "__main__":
    main()
