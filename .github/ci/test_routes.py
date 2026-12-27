import unittest
from types import SimpleNamespace
from unittest.mock import patch

from routes import ALL, groups, select


class Routes(unittest.TestCase):
    def test_categories(self):
        self.assertEqual(groups("docs/manuals.md"), {"docs"})
        self.assertEqual(groups("crates/just-ai/CHANGELOG.md"), {"docs"})
        self.assertEqual(groups("README.md"), {"docs", "tests"})
        for path in ("CHANGELOG.md", "agent/prompts/system.md", "docs/architecture/README.md",
                     "Cargo.lock", ".github/workflows/ci.yml", "unknown"):
            self.assertEqual(groups(path), ALL)
        self.assertIn("gui", groups("apps/just-ai-gui/src/App.tsx"))
        self.assertIn("editor", groups("apps/just-ai-vscode/src/main.ts"))
        self.assertIn("docker", groups("Dockerfile.cli"))
        self.assertIn("rust", groups("crates/just-ai/src/lib.rs"))
        self.assertEqual(select("push", "refs/tags/v1.2.3", {}), ALL)

    @patch("routes.subprocess.run")
    def test_union_and_fallback(self, git):
        git.return_value = SimpleNamespace(returncode=0, stdout=b"docs/a.md\0Dockerfile.cli\0")
        paths = select("pull_request", "refs/pull/1/merge",
                       {"pull_request": {"base": {"sha": "a"}, "head": {"sha": "b"}}})
        self.assertIn("a...b", git.call_args.args[0])
        self.assertEqual(paths, {"docs", "docker", "container"})
        git.return_value = SimpleNamespace(returncode=1)
        self.assertEqual(select("push", "refs/heads/master", {"before":"a","after":"b"}), ALL)

    @patch("routes.subprocess.run")
    def test_cancelled_predecessor(self, git):
        data = {"before": "a", "after": "b"}
        git.return_value = SimpleNamespace(returncode=0, stdout=b"docs/a.md\0")
        with patch.dict("os.environ", PREVIOUS_GREEN=""):
            self.assertEqual(select("push", "refs/heads/master", data), ALL)
            git.assert_not_called()
        with patch.dict("os.environ", PREVIOUS_GREEN="true"):
            self.assertEqual(select("push", "refs/heads/master", data), {"docs"})
