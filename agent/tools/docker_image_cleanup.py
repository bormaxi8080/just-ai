#!/usr/bin/env python3
"""Preview and remove exact, explicitly disposable project image IDs."""
import argparse
from datetime import datetime, timedelta, timezone
import json
import re
import subprocess

PROJECT = "just-ai"
PREFIX = "org.just-ai"
REPOSITORY = re.compile(r"just-ai(?:-[a-z0-9_.-]+)?")
FULL_ID = re.compile(r"sha256:[a-f0-9]{64}")
LABELS = {f"{PREFIX}.project": PROJECT, f"{PREFIX}.lifecycle": "ephemeral"}


def docker(context, *args):
    return subprocess.run(
        ["docker", "--context", context, *args], capture_output=True, text=True,
        check=True, timeout=30,
    ).stdout


def select(images, protected, cutoff):
    candidates = {}
    for image in images:
        identifier = image["Id"]
        labels = (image.get("Config") or {}).get("Labels") or {}
        tags = image.get("RepoTags") or []
        digests = image.get("RepoDigests") or []
        if (
            not FULL_ID.fullmatch(identifier) or identifier in protected
            or any(labels.get(key) != value for key, value in LABELS.items())
            or labels.get(f"{PREFIX}.retention") == "keep" or len(tags) > 1
            or any(not REPOSITORY.fullmatch(tag.rsplit(":", 1)[0]) for tag in tags)
            or any(not REPOSITORY.fullmatch(alias.split("@", 1)[0]) for alias in digests)
        ):
            continue
        if datetime.fromisoformat(image["Created"]) < cutoff:
            candidates[identifier] = {"tags": tags, "created": image["Created"]}
    return candidates


def preview(context, pins, cutoff):
    def inspect(ids):
        return json.loads(docker(context, "image", "inspect", *ids)) if ids else []

    ids = set(docker(
        context, "image", "ls", "--all", "--no-trunc", "--quiet",
        *(f"--filter=label={key}={value}" for key, value in LABELS.items()),
    ).split())
    containers = docker(context, "container", "ls", "--all", "--no-trunc", "--quiet").split()
    protected = {item["Id"] for item in inspect(pins)}
    if containers:
        protected.update(docker(context, "container", "inspect", "--format", "{{.Image}}", *containers).split())
    return select(inspect(sorted(ids)), protected, cutoff)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--context", required=True)
    parser.add_argument("--keep", action="append", default=[], help="Protect a local image tag or full ID")
    parser.add_argument("--min-age-hours", type=int, default=48)
    parser.add_argument("--delete", action="append", default=[], metavar="SHA256:ID")
    args = parser.parse_args()
    if args.min_age_hours < 0 or any(not FULL_ID.fullmatch(item) for item in args.delete):
        parser.error("Use a nonnegative age and full sha256 image IDs")
    try:
        cutoff = datetime.now(timezone.utc) - timedelta(hours=args.min_age_hours)
        candidates = preview(args.context, args.keep, cutoff)
        if not args.delete:
            print(json.dumps({"context": args.context, "pins": args.keep, "candidates": candidates}, indent=2))
            return
        requested = list(dict.fromkeys(args.delete))
        if any(item not in candidates for item in requested):
            raise ValueError("Requested image is protected or ineligible. Preview again.")
        for item in requested:
            if item not in preview(args.context, args.keep, cutoff):
                raise ValueError(f"Eligibility changed for {item}. Preview again.")
            docker(args.context, "image", "rm", "--no-prune", item)
            if item in docker(args.context, "image", "ls", "--all", "--no-trunc", "--quiet").split():
                raise RuntimeError(f"Image remains: {item}")
            print(f"Removed {item}")
    except (OSError, subprocess.SubprocessError, ValueError, TypeError, KeyError, RuntimeError, OverflowError) as error:
        parser.exit(1, f"Cleanup stopped: {(getattr(error, 'stderr', None) or str(error)).strip()}\n")


if __name__ == "__main__":
    main()
