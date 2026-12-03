from datetime import datetime, timezone
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import docker_image_cleanup as cleanup


def candidate(digit, labels=None, tags=()):
    return {"Id": "sha256:" + digit * 64, "Created": "2020-01-01T00:00:00Z",
            "Config": {"Labels": cleanup.LABELS if labels is None else labels},
            "RepoTags": list(tags)}


class DockerImageCleanupTests(unittest.TestCase):
    def test_requires_explicit_ownership_and_disposable_lifecycle(self):
        old = candidate("a")
        used = candidate("b")
        kept = candidate("c", {**cleanup.LABELS, f"{cleanup.PREFIX}.retention": "keep"})
        foreign = candidate("d", tags=["other:tag"])
        unlabeled = candidate("e", {})
        recent = {**candidate("f"), "Created": "2026-07-01T00:00:00Z"}
        chosen = cleanup.select([old, used, kept, foreign, unlabeled, recent], {used["Id"]},
                                datetime(2025, 1, 1, tzinfo=timezone.utc))
        self.assertEqual(set(chosen), {old["Id"]})

    def test_new_reference_blocks_removal(self):
        item = candidate("a")["Id"]
        with (
            patch.object(sys, "argv", ["cleanup", "--context", "fixture", "--delete", item]),
            patch.object(cleanup, "preview", side_effect=[{item: {}}, {}]),
            patch.object(cleanup, "docker") as daemon,
            self.assertRaises(SystemExit),
        ):
            cleanup.main()
        daemon.assert_not_called()

    def test_deletes_only_exact_reviewed_id_and_verifies_absence(self):
        item = candidate("a")["Id"]
        with (
            patch.object(sys, "argv", ["cleanup", "--context", "fixture", "--delete", item]),
            patch.object(cleanup, "preview", return_value={item: {}}),
            patch.object(cleanup, "docker", return_value="") as daemon,
            patch("builtins.print"),
        ):
            cleanup.main()
        self.assertEqual(daemon.call_args_list[0].args,
                         ("fixture", "image", "rm", "--no-prune", item))
        self.assertEqual(daemon.call_args_list[1].args,
                         ("fixture", "image", "ls", "--all", "--no-trunc", "--quiet"))
