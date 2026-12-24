"""The areas of the handbook: every folder with an apm.yml."""

import subprocess
from pathlib import Path, PurePosixPath


def files(root):
    """Every file of the repository, except the ignored ones, as paths from its root."""
    listed = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        cwd=root,
        check=True,
        stdout=subprocess.PIPE,
        text=True,
    ).stdout.split("\0")
    return sorted(PurePosixPath(file) for file in set(listed) if file and (root / file).is_file())


def areas(paths):
    """The folder of each area, from the repository's files."""
    return [path.parent for path in paths if path.name == "apm.yml"]


ROOT = Path(__file__).resolve().parent.parent
