import tarfile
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
    parts = sums.read_text().split()
    if not parts or sha256_file(archive) != parts[0]:
        return "sha256 does not match"

    # sha256 only says the file did not change since we made it,
    # so also read every member to be sure tar itself is fine
    try:
        with tarfile.open(archive, "r:gz") as tar:
            for member in tar:
                if member.isfile():
                    f = tar.extractfile(member)
                    while f.read(1024 * 1024):
                        pass
    except (tarfile.TarError, OSError, EOFError) as e:
        return f"cannot read tar: {e}"
    return None
