import tarfile
import unittest
from datetime import datetime

from backup_rotator.archive import (
    archive_name, checksum_path, count_files, make_archive, sha256_file,
)

from .helpers import TmpDirTest

NOW = datetime(2026, 1, 2, 3, 4, 5)


class ArchiveTest(TmpDirTest):
    def names(self, path):
        with tarfile.open(path) as tar:
            return set(tar.getnames())

    def test_name(self):
        self.assertEqual(archive_name("notes", NOW), "notes-20260102-030405.tar.gz")

    def test_make_archive(self):
        path, files = make_archive(self.src, self.out, "src", now=NOW)
        self.assertEqual(path.name, "src-20260102-030405.tar.gz")
        self.assertEqual(files, 4)
        self.assertIn("src/notes/b.md", self.names(path))
        self.assertFalse(list(self.out.glob("*.part")))

    def test_exclude(self):
        path, files = make_archive(self.src, self.out, "src", ["*.tmp", "node_modules"], now=NOW)
        names = self.names(path)
        self.assertEqual(files, 2)
        self.assertIn("src/a.txt", names)
        self.assertNotIn("src/notes/old.tmp", names)
        self.assertFalse(any("node_modules" in n for n in names))

    def test_count_files_matches_archive(self):
        exclude = ["*.tmp", "node_modules"]
        _, files = make_archive(self.src, self.out, "src", exclude, now=NOW)
        self.assertEqual(count_files(self.src, exclude), files)

    def test_checksum_file(self):
        path, _ = make_archive(self.src, self.out, "src", now=NOW)
        digest, name = checksum_path(path).read_text().split()
        self.assertEqual(digest, sha256_file(path))
        self.assertEqual(name, path.name)

    def test_same_second_is_not_overwritten(self):
        make_archive(self.src, self.out, "src", now=NOW)
        with self.assertRaises(FileExistsError):
            make_archive(self.src, self.out, "src", now=NOW)


if __name__ == "__main__":
    unittest.main()
