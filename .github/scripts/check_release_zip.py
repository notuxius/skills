"""Verify the downloadable release ZIP against the checked-out tagged skill."""

import sys
from pathlib import Path
from zipfile import BadZipFile, ZipFile


def check_release_zip(archive_path, skill_path):
    member = "skills-upkeep/SKILL.md"
    with ZipFile(archive_path) as archive:
        entries = sorted(archive.namelist())
        if entries not in ([member], ["skills-upkeep/", member]):
            raise ValueError(f"Unexpected release ZIP contents: {entries!r}")
        expected = Path(skill_path).read_bytes()
        if archive.getinfo(member).file_size != len(expected) or archive.read(member) != expected:
            raise ValueError(f"{member} differs from the tagged source")


if __name__ == "__main__":
    try:
        check_release_zip(*sys.argv[1:])
    except (BadZipFile, OSError, ValueError) as error:
        sys.exit(str(error))
