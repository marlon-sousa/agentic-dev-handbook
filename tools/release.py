"""Check that a release tag is ready, and print its notes.

Usage: python3 tools/release.py <tag>

The notes go to standard output. Every problem found goes to standard error,
and the exit code is then 1. GITHUB_REPOSITORY names the repository whose
issues are read, through the `gh` command.
"""

import json
import os
import re
import subprocess
import sys

from areas import ROOT, areas, files


def manifest_version(text):
    found = re.search(r"""^version:\s*["']?([^\s"'#]+)""", text, re.MULTILINE)
    return found.group(1) if found else None


def section(changelog, tag):
    """The text under the tag's heading, or an empty string."""
    found = re.search(
        rf"^## {re.escape(tag)}[ \t]*\n(.*?)(?=^## |\Z)", changelog, re.MULTILINE | re.DOTALL
    )
    return found.group(1).strip() if found else ""


def entries(notes):
    """The changelog entries of a section, each with the lines that continue it."""
    return [entry.strip() for entry in re.split(r"^(?=[-*+] )", notes, flags=re.MULTILINE)[1:]]


def stray_lines(notes):
    """The lines that are neither an entry, nor what continues one, nor a subheading."""
    return [line for line in notes.splitlines() if not re.match(r"[-*+] |  |### |\s*$", line)]


def mentioned_issues(text):
    """The numbers of every issue the text names, with a link of any form or without one."""
    return {int(number) for number in re.findall(r"(?:#|/issues/)(\d+)", text)}


def linked_issues(text, repository):
    """The numbers of the repository's issues that the text links to, in order."""
    link = rf"https://github\.com/{re.escape(repository)}/issues/(\d+)"
    return sorted({int(number) for number in re.findall(link, text, re.IGNORECASE)})


def problems(tag, versions, notes, issues, repository):
    """What keeps the tag from being released, as sentences.

    `issues` maps the number of each linked issue to its state and the reason
    it was closed, or to None when it could not be read.
    """
    found = []
    if not re.fullmatch(r"v(0|[1-9][0-9]*)(\.(0|[1-9][0-9]*)){2}", tag):
        found.append(f"The tag {tag} is not a version such as v0.1.0.")
    if not versions:
        found.append("No area has an apm.yml.")
    found += [
        f"The area {area} has version {version}, and the tag is {tag}."
        for area, version in versions.items()
        if f"v{version}" != tag
    ]
    if not entries(notes):
        found.append(f"CHANGELOG.md has no entries under the heading {tag}.")
    found += [
        f"This entry of CHANGELOG.md links to no issue of {repository}: {entry}"
        for entry in entries(notes)
        if not linked_issues(entry, repository)
    ]
    found += [
        f"This line of CHANGELOG.md is not part of an entry: {line.strip()}"
        for line in stray_lines(notes)
    ]
    found += [
        f"CHANGELOG.md names issue {number} without a full link to it in {repository}."
        for number in sorted(mentioned_issues(notes) - set(linked_issues(notes, repository)))
    ]
    found += [
        f"Issue {number} could not be read."
        if state is None
        else f"Issue {number} is not closed as completed."
        for number, state in issues.items()
        if state != ("closed", "completed")
    ]
    return found


def read_issue(repository, number):
    answer = subprocess.run(
        ["gh", "api", f"repos/{repository}/issues/{number}"], stdout=subprocess.PIPE, text=True
    )
    if answer.returncode != 0:
        return None
    issue = json.loads(answer.stdout)
    return issue["state"], issue["state_reason"]


def main(tag):
    repository = os.environ["GITHUB_REPOSITORY"]
    notes = section((ROOT / "CHANGELOG.md").read_text("utf-8"), tag)
    versions = {
        str(area): manifest_version((ROOT / area / "apm.yml").read_text("utf-8"))
        for area in areas(files(ROOT))
    }
    issues = {
        number: read_issue(repository, number) for number in linked_issues(notes, repository)
    }
    found = problems(tag, versions, notes, issues, repository)
    for problem in found:
        print(problem, file=sys.stderr)
    if found:
        return 1
    print(notes)
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1]))
