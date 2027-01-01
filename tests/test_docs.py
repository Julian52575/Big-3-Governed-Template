"""Links between documents resolve, and the workflow documentation is complete."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ["README.md", "README-ADOPT.md", "CONTRIBUTING.md", "AGENTS.md", "docs/DEV-SHELL.md", ".github/workflows/README.md"]
WORKFLOWS = ROOT / ".github/workflows"


def anchors(text: str) -> set[str]:
    """GitHub's anchor for each heading."""
    text = re.sub(r"(?ms)^```.*?^```", "", text)
    return {re.sub(r"[^\w\- ]", "", h.lower()).strip().replace(" ", "-") for h in re.findall(r"(?m)^#+ (.+)$", text)}


class Docs(unittest.TestCase):
    def test_relative_links_resolve(self):
        for doc in DOCS:
            text = re.sub(r"(?ms)^```.*?^```", "", (ROOT / doc).read_text(encoding="utf-8"))
            for link in re.findall(r"\]\(([^)\s]+)\)", text):
                if re.match(r"https?:|\.\./\.\./(releases|issues|graphs)", link):
                    continue
                with self.subTest(doc=doc, link=link):
                    path, _, anchor = link.partition("#")
                    target = (ROOT / doc).parent / path if path else ROOT / doc
                    self.assertTrue(target.exists())
                    if anchor:
                        self.assertIn(anchor, anchors(target.read_text(encoding="utf-8")))

    def test_every_workflow_is_described(self):
        text = (WORKFLOWS / "README.md").read_text(encoding="utf-8")
        for workflow in WORKFLOWS.glob("*.yml"):
            self.assertIn(f"`{workflow.name}`", text)

    def test_every_secret_and_variable_is_described(self):
        text = (WORKFLOWS / "README.md").read_text(encoding="utf-8")
        used = set()
        for workflow in WORKFLOWS.glob("*.yml"):
            used |= set(re.findall(r"\b(?:secrets|vars)\.([A-Z_]+)", workflow.read_text(encoding="utf-8")))
        for name in used:
            self.assertIn(f"`{name}`", text)


if __name__ == "__main__":
    unittest.main()
