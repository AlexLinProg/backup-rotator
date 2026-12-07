from pathlib import Path

from .archive import checksum_path, sha256_file


def verify_archive(archive):
    """Returns None if archive is ok, otherwise a short reason."""
    archive = Path(archive)
    if not archive.is_file():
        return "archive is missing"

    sums = checksum_path(archive)
    if not sums.is_file():
        return "no .sha256 file"
    expected = sums.read_text().split()[0] if sums.read_text().strip() else ""
    if sha256_file(archive) != expected:
        return "sha256 does not match"
    return None
