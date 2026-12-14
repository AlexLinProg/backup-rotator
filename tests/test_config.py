import tempfile
import unittest
from pathlib import Path

from backup_rotator.config import ConfigError, load_config


class ConfigTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, text):
        path = self.dir / "config.toml"
        path.write_text(text)
        return path

    def test_basic(self):
        cfg = load_config(self.write("""
dest = "/backups"
keep = 3
report_file = "/backups/report.txt"

[[job]]
name = "notes"
source = "/home/user/notes"
exclude = ["*.tmp"]

[[job]]
name = "photos"
source = "/home/user/photos"
keep = 10
"""))
        self.assertEqual(cfg.dest, Path("/backups"))
        self.assertEqual(cfg.report_file, Path("/backups/report.txt"))
        notes, photos = cfg.jobs
        self.assertEqual(notes.keep, 3)
        self.assertEqual(notes.exclude, ["*.tmp"])
        self.assertEqual(photos.keep, 10)

    def test_defaults(self):
        cfg = load_config(self.write('dest = "/b"\n[[job]]\nname = "a"\nsource = "/a"\n'))
        self.assertEqual(cfg.keep, 7)
        self.assertEqual(cfg.jobs[0].keep, 7)
        self.assertIsNone(cfg.report_file)

    def test_tilde_is_expanded(self):
        cfg = load_config(self.write('dest = "~/b"\n[[job]]\nname = "a"\nsource = "~/a"\n'))
        self.assertNotIn("~", str(cfg.dest))
        self.assertNotIn("~", str(cfg.jobs[0].source))

    def test_errors(self):
        bad = {
            "no dest": '[[job]]\nname = "a"\nsource = "/a"\n',
            "no jobs": 'dest = "/b"\n',
            "keep zero": 'dest = "/b"\nkeep = 0\n[[job]]\nname = "a"\nsource = "/a"\n',
            "keep text": 'dest = "/b"\n[[job]]\nname = "a"\nsource = "/a"\nkeep = "5"\n',
            "no source": 'dest = "/b"\n[[job]]\nname = "a"\n',
            "bad name": 'dest = "/b"\n[[job]]\nname = "a/b"\nsource = "/a"\n',
            "same name": 'dest = "/b"\n[[job]]\nname = "a"\nsource = "/a"\n[[job]]\nname = "a"\nsource = "/c"\n',
            "broken toml": 'dest = \n',
            "dest number": 'dest = 1\n[[job]]\nname = "a"\nsource = "/a"\n',
            "source number": 'dest = "/b"\n[[job]]\nname = "a"\nsource = 5\n',
            "exclude string": 'dest = "/b"\n[[job]]\nname = "a"\nsource = "/a"\nexclude = "*.tmp"\n',
        }
        for case, text in bad.items():
            with self.subTest(case):
                with self.assertRaises(ConfigError):
                    load_config(self.write(text))

    def test_missing_file(self):
        with self.assertRaises(ConfigError):
            load_config(self.dir / "nope.toml")


if __name__ == "__main__":
    unittest.main()
