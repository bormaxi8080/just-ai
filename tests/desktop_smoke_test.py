"""Portable regression checks for native desktop session setup and teardown."""
import io
from pathlib import Path
import subprocess
import unittest
from unittest.mock import Mock, patch

from desktop_smoke import resolve_edge_driver, stop_driver, windows_environment, wait_for_webview, webview_version


class DesktopSmokeTests(unittest.TestCase):
    def test_windows_app_receives_debug_port_and_disposable_profile(self):
        original = {'JUST_AI_DATA_DIR': 'data', 'WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS': 'old'}
        environment = windows_environment(original, Path('project'), 12345)
        self.assertEqual(environment['JUST_AI_WEBDRIVER_PROFILE'], str(Path('project/webview2')))
        self.assertEqual(environment['JUST_AI_WEBDRIVER_PORT'], '12345')
        self.assertEqual(environment['WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS'], 'old')
        self.assertEqual(environment['JUST_AI_DATA_DIR'], 'data')
        self.assertEqual(original['WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS'], 'old')

    def test_webview_version_uses_edge_not_chromium(self):
        metadata = {"Browser": "Chrome/158.0.0.0", "User-Agent": "Chrome/158.0.0.0 Edg/158.0.4370.61"}
        self.assertEqual(webview_version(metadata), "158.0.4370.61")
        self.assertEqual(webview_version({"Browser": "Edg/159.0.1.2"}), "159.0.1.2")
        with self.assertRaises(RuntimeError):
            webview_version({"Browser": "Chrome/158.0.0.0"})

    def test_ignore_incompatible_preinstalled_edge_driver(self):
        manager = Mock()
        manager.binary_paths.return_value = {"driver_path": "matched.exe"}
        self.assertEqual(resolve_edge_driver(manager, "158.0.4370.61"), "matched.exe")
        manager.binary_paths.assert_called_once_with([
            "--browser", "webview2", "--driver-version", "158.0.4370.61", "--skip-driver-in-path",
        ])

    def test_app_exit_reports_application_log(self):
        process = Mock(returncode=7)
        process.poll.return_value = 7
        with self.assertRaisesRegex(RuntimeError, r'exited \(7\).*application.log'):
            wait_for_webview(process, 12345)

    @patch('desktop_smoke.build_opener')
    def test_webview_wait_checks_actual_devtools_endpoint(self, build_opener):
        process = Mock()
        process.poll.return_value = None
        response = build_opener.return_value.open.return_value.__enter__.return_value
        response.read.return_value = b'{"webSocketDebuggerUrl":"ws://127.0.0.1:12345/devtools/browser/test"}'
        wait_for_webview(process, 12345)
        build_opener.return_value.open.assert_called_once_with(
            'http://127.0.0.1:12345/json/version', timeout=1)

    @patch('desktop_smoke.time.monotonic', side_effect=[0, 31])
    @patch('desktop_smoke.build_opener')
    def test_incomplete_devtools_response_does_not_count_as_ready(self, build_opener, clock):
        process = Mock()
        process.poll.return_value = None
        response = build_opener.return_value.open.return_value.__enter__.return_value
        response.read.return_value = b'{}'
        with self.assertRaisesRegex(TimeoutError, 'application.log'):
            wait_for_webview(process, 12345)

    @patch('desktop_smoke.subprocess.run')
    def test_windows_failed_session_stops_entire_tree(self, run):
        process = Mock(pid=123)
        log = io.StringIO()
        stop_driver(process, True, log)
        run.assert_called_once_with(['taskkill', '/PID', '123', '/T', '/F'],
                                    stdout=log, stderr=subprocess.STDOUT, check=False)
        process.terminate.assert_not_called()
        process.wait.assert_called_once_with(timeout=10)

    def test_linux_escalates_when_proxy_does_not_exit(self):
        process = Mock()
        process.wait.side_effect = [subprocess.TimeoutExpired('tauri-driver', 10), None]
        stop_driver(process, False, io.StringIO())
        process.terminate.assert_called_once()
        process.kill.assert_called_once()
        self.assertEqual(process.wait.call_count, 2)


if __name__ == '__main__':
    unittest.main()
