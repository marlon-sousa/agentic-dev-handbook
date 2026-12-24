import unittest

import release

REPOSITORY = "owner/handbook"
CHANGELOG = """# Changelog

## Unreleased

- Later. ([#9](https://github.com/owner/handbook/issues/9))

## v0.1.1

- Newer. ([#4](https://github.com/owner/handbook/issues/4))

## v0.1.0

- One. ([#3](https://github.com/owner/handbook/issues/3))
- Two. ([#2](https://github.com/owner/handbook/issues/2),
  [#3](https://github.com/owner/handbook/issues/3))
"""
ENTRY = "- One. ([#3](https://github.com/owner/handbook/issues/3))"
DONE = ("closed", "completed")


class ManifestVersion(unittest.TestCase):
    def test_is_read_with_quotes_or_a_comment(self):
        for line in ("version: 0.1.0", 'version: "0.1.0"', "version: 0.1.0 # note"):
            with self.subTest(line):
                self.assertEqual(release.manifest_version(f"name: x\n{line}\n"), "0.1.0")


class Section(unittest.TestCase):
    def test_holds_only_the_text_of_its_version(self):
        self.assertEqual(
            release.section(CHANGELOG, "v0.1.1"),
            "- Newer. ([#4](https://github.com/owner/handbook/issues/4))",
        )

    def test_of_the_oldest_version_ends_with_the_file(self):
        self.assertTrue(release.section(CHANGELOG, "v0.1.0").startswith("- One."))

    def test_is_empty_when_the_version_is_missing_or_only_similar(self):
        for tag in ("v0.2.0", "v0.1", "v0x1.0"):
            with self.subTest(tag):
                self.assertEqual(release.section(CHANGELOG, tag), "")


class LinkedIssues(unittest.TestCase):
    def test_are_each_named_once_in_order(self):
        notes = release.section(CHANGELOG, "v0.1.0")
        self.assertEqual(release.linked_issues(notes, REPOSITORY), [2, 3])

    def test_are_found_whatever_the_case_of_the_repository(self):
        text = "https://github.com/Owner/Handbook/issues/4"
        self.assertEqual(release.linked_issues(text, REPOSITORY), [4])


class Problems(unittest.TestCase):
    def found(self, tag="v0.1.0", versions=None, notes=ENTRY, issues=None):
        versions = {"agents": "0.1.0"} if versions is None else versions
        return release.problems(tag, versions, notes, issues or {}, REPOSITORY)

    def test_a_ready_release_has_none(self):
        self.assertEqual(self.found(issues={3: DONE}), [])

    def test_are_all_reported_together(self):
        issues = {2: ("open", None), 3: DONE, 4: ("closed", "not_planned"), 5: None}
        self.assertEqual(
            self.found(versions={"agents": "0.1.0", "quality": "0.0.0"}, issues=issues),
            [
                "The area quality has version 0.0.0, and the tag is v0.1.0.",
                "Issue 2 is not closed as completed.",
                "Issue 4 is not closed as completed.",
                "Issue 5 could not be read.",
            ],
        )

    def test_name_a_missing_section_an_empty_repository_and_a_strange_tag(self):
        self.assertEqual(
            self.found(tag="latest", versions={}, notes=""),
            [
                "The tag latest is not a version such as v0.1.0.",
                "No area has an apm.yml.",
                "CHANGELOG.md has no entries under the heading latest.",
            ],
        )

    def test_name_every_entry_without_an_issue_of_the_repository(self):
        without = [
            "- No link.",
            "- A pull request. https://github.com/owner/handbook/pull/5",
            "- Elsewhere. https://github.com/other/handbook/issues/7",
            "- Relative. [#5](../../issues/5)",
        ]
        self.assertEqual(
            self.found(notes="\n".join([ENTRY, *without])),
            [
                f"This entry of CHANGELOG.md links to no issue of {REPOSITORY}: {entry}"
                for entry in without
            ]
            + [
                f"CHANGELOG.md names issue {number} without a full link to it in {REPOSITORY}."
                for number in (5, 7)
            ],
        )

    def test_name_an_issue_beside_a_good_link_that_is_not_fully_linked(self):
        for entry in (
            f"{ENTRY} [#5](../../issues/5)",
            f"{ENTRY} #5",
            f"{ENTRY}\n  - Nested. [#5](../../issues/5)",
            "- One. ([#5](https://github.com/owner/handbook/issues/3))",
        ):
            with self.subTest(entry):
                self.assertEqual(
                    self.found(notes=entry),
                    [f"CHANGELOG.md names issue 5 without a full link to it in {REPOSITORY}."],
                )

    def test_name_every_line_outside_an_entry(self):
        notes = f"Before.\n\n### Rules\n\n{ENTRY}\n  More of it.\n - Two\n1. Three\n"
        self.assertEqual(
            self.found(notes=notes),
            [
                f"This line of CHANGELOG.md is not part of an entry: {line}"
                for line in ("Before.", "- Two", "1. Three")
            ],
        )

    def test_refuse_a_tag_that_is_not_a_plain_version(self):
        for tag in ("v0.1", "v0.1.0-rc.1", "v01.1.0", "0.1.0"):
            with self.subTest(tag):
                self.assertIn(
                    f"The tag {tag} is not a version such as v0.1.0.", self.found(tag=tag)
                )


if __name__ == "__main__":
    unittest.main()
