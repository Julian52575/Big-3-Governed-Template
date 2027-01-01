"""The required check must cover every job, or a failing one would not block a merge."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORKFLOWS = {"ci.yml": "ci-required", "ci-sast.yml": "ci-sast-required"}


def jobs(text: str) -> dict[str, str]:
    """Job name -> body. Enough YAML for these files, without a dependency."""
    parts = re.split(r"(?m)^  ([\w-]+):\n", text.split("\njobs:\n", 1)[1])
    return dict(zip(parts[1::2], parts[2::2]))


def needs(body: str) -> set[str]:
    inline = re.search(r"(?m)^    needs: \[?([^\]\n]+)", body)
    if inline:
        return set(re.split(r",\s*", inline.group(1).strip()))
    listed = re.search(r"(?m)^    needs:\n((?:      - .+\n)+)", body)
    return set(re.findall(r"- ([\w-]+)", listed.group(1))) if listed else set()


class RequiredChecks(unittest.TestCase):
    def test_every_job_is_required(self):
        for file, gate in WORKFLOWS.items():
            with self.subTest(file):
                found = jobs((ROOT / ".github/workflows" / file).read_text(encoding="utf-8"))
                self.assertEqual(needs(found[gate]), set(found) - {gate})

    def test_gates_skip_drafts(self):
        for file, gate in WORKFLOWS.items():
            with self.subTest(file):
                found = jobs((ROOT / ".github/workflows" / file).read_text(encoding="utf-8"))
                self.assertIn("draft != true", found[gate])


if __name__ == "__main__":
    unittest.main()
