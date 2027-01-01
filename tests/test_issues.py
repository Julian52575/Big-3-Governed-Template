"""docs/issues.md stays a list of short, dated lines."""

import re
import unittest
from pathlib import Path

ISSUES = Path(__file__).resolve().parent.parent / "docs/issues.md"
LINE = re.compile(r"- \[ \] \*\*[^*]+\*\* \(\d{4}-\d{2}-\d{2}\): \S.*")


class Issues(unittest.TestCase):
    def test_every_open_issue_follows_the_format(self):
        for line in ISSUES.read_text(encoding="utf-8").split("\n## Open\n", 1)[1].splitlines():
            if line.strip():
                # a fixed issue is deleted, not ticked
                self.assertRegex(line, LINE)


if __name__ == "__main__":
    unittest.main()
