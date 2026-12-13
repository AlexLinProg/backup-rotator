import tempfile
import unittest
from pathlib import Path


class TmpDirTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.src = self.dir / "src"
        self.out = self.dir / "out"
        make_tree(self.src)

    def tearDown(self):
        self.tmp.cleanup()


def make_tree(root):
    files = {
        "a.txt": "hello",
        "notes/b.md": "# b",
        "notes/old.tmp": "tmp",
        "node_modules/pkg/index.js": "x",
    }
    for rel, text in files.items():
        path = Path(root) / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
