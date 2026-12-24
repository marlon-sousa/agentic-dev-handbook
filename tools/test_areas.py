import subprocess
import tempfile
import unittest
from pathlib import Path, PurePosixPath

import areas


class Files(unittest.TestCase):
    def test_leave_out_the_ignored_and_the_deleted(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            subprocess.run(["git", "init", "--quiet"], cwd=root, check=True)
            for file in (".gitignore", "agents/apm.yml", "gone/apm.yml", "ignored/apm.yml"):
                (root / file).parent.mkdir(exist_ok=True)
                (root / file).write_text("ignored/\n", "utf-8")
            subprocess.run(["git", "add", "--all"], cwd=root, check=True)
            (root / "gone/apm.yml").unlink()
            found = [str(file) for file in areas.files(root)]
        self.assertEqual(found, [".gitignore", "agents/apm.yml"])


class Areas(unittest.TestCase):
    def test_are_the_folders_with_a_manifest_nested_ones_included(self):
        paths = [PurePosixPath(p) for p in ("agents/apm.yml", "languages/rust/apm.yml", "README.md")]
        self.assertEqual(
            areas.areas(paths), [PurePosixPath("agents"), PurePosixPath("languages/rust")]
        )


if __name__ == "__main__":
    unittest.main()
