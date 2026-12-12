import re
from pathlib import Path

from .archive import checksum_path


def list_archives(dest_dir, job_name):
    """Archives of one job, oldest first."""
    dest_dir = Path(dest_dir)
    if not dest_dir.is_dir():
        return []
    pattern = re.compile(rf"^{re.escape(job_name)}-\d{{8}}-\d{{6}}\.tar\.gz$")
    # timestamp is in the name, so sorting by name = sorting by date
    return sorted(p for p in dest_dir.iterdir() if pattern.match(p.name))


def rotate(dest_dir, job_name, keep):
    archives = list_archives(dest_dir, job_name)
    old = archives[:-keep] if keep > 0 else []
    for path in old:
        path.unlink()
        checksum_path(path).unlink(missing_ok=True)
    return old


def to_remove_after_new(dest_dir, job_name, keep):
    """What rotate() would delete after one more archive is added."""
    archives = list_archives(dest_dir, job_name)
    extra = len(archives) + 1 - keep
    return archives[:extra] if extra > 0 else []
