"""Check local Markdown destinations outside code blocks, without network access."""
import re
import subprocess
from pathlib import Path
from urllib.parse import unquote, urlsplit

errors = []
for name in subprocess.check_output(["git", "ls-files", "-z", "*.md"]).decode().split("\0"):
    if not name:
        continue
    path = Path(name)
    fence = None
    for number, line in enumerate(path.read_text().splitlines(), 1):
        marker = re.match(r"^\s*(`{3,}|~{3,})", line)
        if marker:
            if not fence:
                fence = marker[1]
            elif line.strip().startswith(fence):
                fence = None
            continue
        if fence:
            continue
        for dest in re.findall(r"\]\(([^\s)]+)", re.sub(r"`[^`]*`", "", line)):
            url = urlsplit(dest)
            if url.scheme or url.netloc or not url.path:
                continue
            target = Path(unquote(url.path))
            if target.is_absolute() or not (path.parent / target).exists():
                errors.append(f"{name}:{number}: {dest}")
    if fence:
        errors.append(f"{name}: unclosed fence")
if errors:
    raise SystemExit("\n".join(errors))
