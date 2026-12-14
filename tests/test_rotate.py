import unittest
from datetime import datetime, timedelta

from backup_rotator.archive import checksum_path, make_archive
from backup_rotator.rotate import list_archives, rotate, to_remove_after_new

from .helpers import TmpDirTest


class RotateTest(TmpDirTest):
    def make(self, count, job="src"):
        start = datetime(2026, 1, 1, 12, 0, 0)
        return [
            make_archive(self.src, self.out, job, now=start + timedelta(days=i))[0]
            for i in range(count)
        ]

    def test_list_is_oldest_first(self):
        made = self.make(3)
        self.assertEqual(list_archives(self.out, "src"), made)

    def test_list_ignores_other_files(self):
        self.make(1)
        self.make(1, job="src-old")
        (self.out / "src-notes.txt").write_text("x")
        (self.out / "src-20260101-120000.tar.gz.part").write_text("x")
        self.assertEqual(len(list_archives(self.out, "src")), 1)

    def test_list_missing_dir(self):
        self.assertEqual(list_archives(self.out / "nope", "src"), [])

    def test_rotate_keeps_newest(self):
        made = self.make(5)
        removed = rotate(self.out, "src", 2)
        self.assertEqual(removed, made[:3])
        self.assertEqual(list_archives(self.out, "src"), made[3:])
        for path in removed:
            self.assertFalse(checksum_path(path).exists())

    def test_rotate_nothing_to_do(self):
        self.make(2)
        self.assertEqual(rotate(self.out, "src", 5), [])

    def test_to_remove_after_new(self):
        made = self.make(3)
        self.assertEqual(to_remove_after_new(self.out, "src", 3), made[:1])
        self.assertEqual(to_remove_after_new(self.out, "src", 1), made)
        self.assertEqual(to_remove_after_new(self.out, "src", 10), [])


if __name__ == "__main__":
    unittest.main()
