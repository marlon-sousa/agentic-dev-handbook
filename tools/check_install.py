"""Install every area with APM in an empty project, and check what arrives.

Usage: python3 tools/check_install.py [<tag>]

Without a tag, the areas are installed from this checkout. With one, they are
installed from GitHub at that tag, as a project does, and GITHUB_REPOSITORY
names the repository. Every problem found goes to standard error, and the exit
code is then 1.
"""

import os
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

from areas import ROOT, areas, files


def installed_path(source):
    """Where a project finds a file of an area's .apm folder, or None if it is not installed."""
    kind, *inner = source.parts
    if kind == "skills" and len(inner) > 1:
        return f".claude/{source}"
    if len(inner) == 1:
        for folder, suffix, target in (
            ("instructions", ".instructions.md", "rules"),
            ("agents", ".agent.md", "agents"),
        ):
            if kind == folder and source.name.endswith(suffix):
                return f".claude/{target}/{source.name.removesuffix(suffix)}.md"
    return None


def apm_folder(path):
    """The .apm folder that holds the file, or None."""
    return next((parent for parent in path.parents if parent.name == ".apm"), None)


def plan(paths):
    """Where each file of an .apm folder goes, by its path in the repository."""
    return {
        path: installed_path(path.relative_to(folder))
        for path in paths
        if (folder := apm_folder(path))
    }


def source_problems(paths):
    """What is wrong with the areas before they are installed, as sentences."""
    found = [] if areas(paths) else ["No area has an apm.yml."]
    planned = plan(paths)
    owners = {apm_folder(path).parent for path in planned}
    found += [f"{owner} has no apm.yml." for owner in sorted(owners - set(areas(paths)))]
    found += [f"{area} has nothing to install." for area in areas(paths) if area not in owners]
    found += [f"APM does not install {path}." for path, target in planned.items() if target is None]
    targets = [target for target in planned.values() if target]
    found += [
        f"{target} comes from {count} files."
        for target, count in Counter(targets).items()
        if count > 1
    ]
    found += [
        f"{target} does not start with handbook-."
        for target in sorted(set(targets))
        if not target.split("/")[2].startswith("handbook-")
    ]
    return found


def manifest(dependencies):
    lines = ["name: empty-project", "version: 0.0.0", "targets: [claude]", "dependencies:", "  apm:"]
    return "\n".join(lines + [f"    - {dependency}" for dependency in dependencies]) + "\n"


def dependency(area, tag):
    if tag is None:
        return f"path: {ROOT / area}"
    return f"{os.environ['GITHUB_REPOSITORY']}/{area}#{tag}"


def install_problems(paths, tag):
    """What goes wrong when a new project installs the areas, as sentences."""
    with tempfile.TemporaryDirectory() as folder:
        project = Path(folder)
        text = manifest(dependency(area, tag) for area in areas(paths))
        (project / "apm.yml").write_text(text, "utf-8")
        subprocess.run(["git", "init", "--quiet"], cwd=project, check=True)
        for command in (["apm", "install"], ["apm", "audit", "--ci"]):
            if subprocess.run(command, cwd=project).returncode != 0:
                return [f"{' '.join(command)} failed, as its output says."]
        targets = sorted({target for target in plan(paths).values() if target})
        return [f"{target} was not installed." for target in targets if not (project / target).is_file()]


def main(tag):
    paths = files(ROOT)
    found = source_problems(paths)
    if areas(paths):
        found += install_problems(paths, tag)
    for problem in found:
        print(problem, file=sys.stderr)
    if found:
        return 1
    print(f"{len(areas(paths))} areas installed, {len(plan(paths))} files.")
    return 0


if __name__ == "__main__":
    if len(sys.argv) > 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1] if len(sys.argv) == 2 else None))
