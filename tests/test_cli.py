from __future__ import annotations

import subprocess
import sys
import unittest


class CliTests(unittest.TestCase):
    def run_stoa(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-m", "stoa", *args],
            check=False,
            capture_output=True,
            text=True,
        )

    def test_quotes_command_reports_source(self) -> None:
        result = self.run_stoa(
            "quotes", "--philosopher", "epictetus", "--query", "control"
        )
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn("reported by Arrian", result.stdout)
        self.assertIn("Source:", result.stdout)

    def test_validate_command(self) -> None:
        result = self.run_stoa("validate")
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("validation passed", result.stdout)


if __name__ == "__main__":
    unittest.main()
