import io
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime
from unittest import mock

from backup_rotator.archive import make_archive
from backup_rotator.cli import main
from backup_rotator.rotate import list_archives

from .helpers import TmpDirTest


class CliTest(TmpDirTest):
    def setUp(self):
        super().setUp()
        self.report = self.out / "report.txt"
        self.config = self.dir / "config.toml"
        self.config.write_text(f"""
dest = "{self.out}"
keep = 2
report_file = "{self.report}"

[[job]]
name = "src"
source = "{self.src}"
exclude = ["*.tmp"]

[[job]]
name = "gone"
source = "{self.dir / 'gone'}"
""")

    def run_cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main(["-c", str(self.config), *args])
        return code, out.getvalue() + err.getvalue()

    def old_archives(self, count):
        return [
            make_archive(self.src, self.out / "src", "src", now=datetime(2025, 1, day))[0]
            for day in range(1, count + 1)
        ]

    def test_run_one_job(self):
        code, text = self.run_cli("run", "--job", "src")
        self.assertEqual(code, 0)
        self.assertIn("1 ok, 0 failed", text)
        self.assertEqual(len(list_archives(self.out / "src", "src")), 1)
        self.assertEqual(self.report.read_text(), text)

    def test_failed_job_does_not_stop_others(self):
        code, text = self.run_cli("run")
        self.assertEqual(code, 1)
        self.assertIn("source folder not found", text)
        self.assertIn("1 ok, 1 failed", text)
        self.assertEqual(len(list_archives(self.out / "src", "src")), 1)

    def test_run_rotates(self):
        old = self.old_archives(3)
        code, _ = self.run_cli("run", "-j", "src")
        self.assertEqual(code, 0)
        left = list_archives(self.out / "src", "src")
        self.assertEqual(len(left), 2)
        self.assertEqual(left[0], old[-1])

    def test_bad_new_archive_keeps_old_ones(self):
        old = self.old_archives(3)
        with mock.patch("backup_rotator.cli.verify_archive", return_value="broken"):
            code, text = self.run_cli("run", "-j", "src")
        self.assertEqual(code, 1)
        self.assertIn("old copies kept", text)
        self.assertEqual(list_archives(self.out / "src", "src")[:3], old)

    def test_dry_run_changes_nothing(self):
        self.old_archives(2)
        code, text = self.run_cli("run", "-n", "-j", "src")
        self.assertEqual(code, 0)
        self.assertIn("would archive 3 files", text)
        self.assertIn("would remove src-20250101", text)
        self.assertEqual(len(list_archives(self.out / "src", "src")), 2)
        self.assertFalse(self.report.exists())

    def test_verify(self):
        archive = self.old_archives(1)[0]
        code, text = self.run_cli("verify", "-j", "src")
        self.assertEqual((code, text.split()[0]), (0, "ok"))
        archive.write_bytes(b"junk")
        code, text = self.run_cli("verify", "-j", "src")
        self.assertEqual(code, 1)
        self.assertIn("BAD", text)

    def test_list(self):
        self.old_archives(2)
        code, text = self.run_cli("list", "-j", "src")
        self.assertEqual(code, 0)
        self.assertIn("src (2/2)", text)

    def test_unknown_job(self):
        code, text = self.run_cli("run", "-j", "nope")
        self.assertEqual(code, 2)
        self.assertIn("unknown job", text)

    def test_bad_config(self):
        self.config.write_text("dest = 1\n")
        code, text = self.run_cli("list")
        self.assertEqual(code, 2)
        self.assertIn("dest", text)


if __name__ == "__main__":
    unittest.main()
