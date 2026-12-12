import fnmatch
import hashlib
import os
import tarfile
from datetime import datetime
from pathlib import Path


def archive_name(job_name, now=None):
    now = now or datetime.now()
    return f"{job_name}-{now:%Y%m%d-%H%M%S}.tar.gz"


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def checksum_path(archive):
    return Path(archive).with_name(Path(archive).name + ".sha256")


def write_checksum(archive):
    digest = sha256_file(archive)
    # same format as sha256sum, so `sha256sum -c` works too
    checksum_path(archive).write_text(f"{digest}  {Path(archive).name}\n")
    return digest


def _excluded(name, patterns):
    # check every part of the path, so "cache" also skips "a/cache/b.txt"
    parts = Path(name).parts
    for pat in patterns:
        if fnmatch.fnmatch(name, pat):
            return True
        if any(fnmatch.fnmatch(part, pat) for part in parts):
            return True
    return False


def count_files(source, exclude=()):
    # same rules as make_archive, used for --dry-run
    source = Path(source)
    total = 0
    for root, dirs, files in os.walk(source):
        rel_root = Path(root).relative_to(source)
        dirs[:] = [d for d in dirs if not _excluded(str(rel_root / d), exclude)]
        total += sum(1 for f in files if not _excluded(str(rel_root / f), exclude))
    return total


def make_archive(source, dest_dir, job_name, exclude=(), now=None):
    source = Path(source)
    dest_dir = Path(dest_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)

    files = 0

    def tar_filter(info):
        nonlocal files
        rel = info.name.split("/", 1)[1] if "/" in info.name else ""
        if rel and _excluded(rel, exclude):
            return None
        if info.isfile():
            files += 1
        return info

    target = dest_dir / archive_name(job_name, now)
    if target.exists():
        # two runs in the same second, dont overwrite the first one
        raise FileExistsError(f"{target.name} already exists")
    # write to .part first, so a crash never leaves a half archive with a normal name
    tmp = target.with_name(target.name + ".part")
    try:
        with tarfile.open(tmp, "w:gz") as tar:
            tar.add(source, arcname=source.name, filter=tar_filter)
        tmp.replace(target)
    finally:
        tmp.unlink(missing_ok=True)
    write_checksum(target)
    return target, files
