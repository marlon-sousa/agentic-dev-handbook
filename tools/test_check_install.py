import unittest
from pathlib import PurePosixPath

import check_install

READY = ["agents/apm.yml", "agents/.apm/instructions/handbook-a.instructions.md"]


def paths(*names):
    return [PurePosixPath(name) for name in names]


class Plan(unittest.TestCase):
    def test_every_kind_of_file_has_its_place_in_a_project(self):
        files = {
            "agents/.apm/instructions/handbook-a.instructions.md": ".claude/rules/handbook-a.md",
            "agents/.apm/agents/handbook-b.agent.md": ".claude/agents/handbook-b.md",
            "languages/rust/.apm/skills/handbook-c/SKILL.md": ".claude/skills/handbook-c/SKILL.md",
            "agents/.apm/skills/handbook-c/references/d.md": ".claude/skills/handbook-c/references/d.md",
        }
        planned = check_install.plan(paths("README.md", *files))
        self.assertEqual({str(path): target for path, target in planned.items()}, files)


class SourceProblems(unittest.TestCase):
    def test_a_ready_area_has_none(self):
        self.assertEqual(check_install.source_problems(paths(*READY)), [])

    def test_a_repository_without_areas_is_named(self):
        self.assertEqual(
            check_install.source_problems(paths("README.md")), ["No area has an apm.yml."]
        )

    def test_are_all_reported_together(self):
        files = paths(
            *READY,
            "agents/.apm/instructions/handbook-lost.md",
            "agents/.apm/prompts/handbook-p.prompt.md",
            "agents/.apm/skills/SKILL.md",
            "quality/apm.yml",
            "quality/.apm/instructions/handbook-a.instructions.md",
            "quality/.apm/instructions/other.instructions.md",
            "languages/rust/.apm/instructions/handbook-r.instructions.md",
            "writing/apm.yml",
            "writing/apm/instructions/handbook-w.instructions.md",
        )
        self.assertEqual(
            check_install.source_problems(files),
            [
                "languages/rust has no apm.yml.",
                "writing has nothing to install.",
                "APM does not install agents/.apm/instructions/handbook-lost.md.",
                "APM does not install agents/.apm/prompts/handbook-p.prompt.md.",
                "APM does not install agents/.apm/skills/SKILL.md.",
                ".claude/rules/handbook-a.md comes from 2 files.",
                ".claude/rules/other.md does not start with handbook-.",
            ],
        )


if __name__ == "__main__":
    unittest.main()
