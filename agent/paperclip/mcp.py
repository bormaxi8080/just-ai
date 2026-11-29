#!/usr/bin/env python3
"""Scope the private agent graph daemon to just-ai, using a short socket path."""
import os
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[2]
profile = Path(os.environ["JUST_AI_PAPERCLIP_PROFILE"]).resolve(strict=True)
if Path.cwd().resolve() != root:
    raise SystemExit("Codebase MCP requires the just-ai checkout")
runtime = Path(f"/private/tmp/just-ai-cbm-{os.getuid()}")
os.umask(0o077)
runtime.mkdir(mode=0o700, exist_ok=True)
if runtime.is_symlink() or runtime.stat().st_uid != os.getuid() or runtime.stat().st_mode & 0o077:
    raise SystemExit("Unsafe MCP runtime directory")
binary = "/Users/imaxi/.local/bin/codebase-memory-mcp"
os.execve(binary, [binary, *sys.argv[1:]], {
    "HOME": str(profile / "home"), "PATH": "/usr/bin:/bin",
    "CBM_RUNTIME_DIR": str(runtime), "CBM_ALLOWED_ROOT": str(root),
})
