import tarfile
from datetime import datetime
from pathlib import Path


def archive_name(job_name, now=None):
    now = now or datetime.now()
    return f"{job_name}-{now:%Y%m%d-%H%M%S}.tar.gz"


def make_archive(source, dest_dir, job_name, now=None):
    source = Path(source)
    dest_dir = Path(dest_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)

    target = dest_dir / archive_name(job_name, now)
    with tarfile.open(target, "w:gz") as tar:
        tar.add(source, arcname=source.name)
    return target
