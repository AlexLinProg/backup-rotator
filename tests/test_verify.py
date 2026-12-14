import unittest

from backup_rotator.archive import checksum_path, make_archive, write_checksum
from backup_rotator.verify import verify_archive

from .helpers import TmpDirTest


class VerifyTest(TmpDirTest):
    def setUp(self):
        super().setUp()
        self.archive, _ = make_archive(self.src, self.out, "src")

    def test_ok(self):
        self.assertIsNone(verify_archive(self.archive))

    def test_missing_archive(self):
        self.archive.unlink()
        self.assertIn("missing", verify_archive(self.archive))

    def test_missing_checksum(self):
        checksum_path(self.archive).unlink()
        self.assertIn(".sha256", verify_archive(self.archive))

    def test_empty_checksum(self):
        checksum_path(self.archive).write_text("")
        self.assertIn("sha256", verify_archive(self.archive))

    def test_changed_archive(self):
        with open(self.archive, "ab") as f:
            f.write(b"junk")
        self.assertIn("does not match", verify_archive(self.archive))

    def test_broken_tar_with_fresh_checksum(self):
        # checksum fits, but the archive itself is cut in half
        data = self.archive.read_bytes()
        self.archive.write_bytes(data[: len(data) // 2])
        write_checksum(self.archive)
        self.assertIn("cannot read tar", verify_archive(self.archive))


if __name__ == "__main__":
    unittest.main()
