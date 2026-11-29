"""Launcher regressions without starting Codex or using provider credentials."""
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location(
    "paperclip_launch", Path(__file__).resolve().parents[1] / "agent/paperclip/launch.py")
launcher = importlib.util.module_from_spec(spec)
spec.loader.exec_module(launcher)


class ProfileTest(unittest.TestCase):
    def run_launcher(self, args, cwd):
        with tempfile.TemporaryDirectory() as profile, \
                patch.dict(launcher.os.environ, {
                    "JUST_AI_PAPERCLIP_PROFILE": profile,
                    "UNRELATED_PROVIDER_SECRET": "must-not-inherit",
                    "PAPERCLIP_TASK_ID": "smoke",
                }, clear=True), \
                patch.object(launcher.sys, "argv", ["launch.py", *args]), \
                patch.object(launcher.Path, "cwd", return_value=cwd), \
                patch.object(launcher.subprocess, "check_output", return_value=str(launcher.ROOT)), \
                patch.object(launcher.subprocess, "run", return_value=subprocess.CompletedProcess([], 1, "", "")), \
                patch.object(launcher.os, "execve") as execute:
            launcher.main()
            return execute.call_args

    def test_service_version_probe_without_git_author(self):
        call = self.run_launcher(["--version"], Path("/private/tmp"))
        self.assertEqual(call.args[1][-1], "--version")

    def test_execution_rejects_other_checkout(self):
        with self.assertRaisesRegex(SystemExit, "canonical checkout"):
            self.run_launcher(["exec", "--cd=/private/tmp", "hello"], launcher.ROOT)

    def test_execution_filters_unrelated_provider_environment(self):
        call = self.run_launcher(["exec", "hello"], launcher.ROOT)
        self.assertNotIn("UNRELATED_PROVIDER_SECRET", call.args[2])
        self.assertEqual(call.args[2]["PAPERCLIP_TASK_ID"], "smoke")

    def test_permission_bypass_is_rejected(self):
        with self.assertRaisesRegex(SystemExit, "bypass"):
            self.run_launcher(["exec", "--yolo", "hello"], launcher.ROOT)

    def test_child_shell_uses_same_filtered_profile_environment(self):
        call = self.run_launcher([
            "-c", 'shell_environment_policy.include_only=["UNRELATED_PROVIDER_SECRET"]',
            "exec", "hello",
        ], launcher.ROOT)
        settings = [arg for arg in call.args[1]
                    if arg.startswith("shell_environment_policy.include_only=")]
        self.assertEqual(len(settings), 1)
        self.assertEqual(json.loads(settings[0].split("=", 1)[1]), sorted(call.args[2]))


if __name__ == "__main__":
    unittest.main()
