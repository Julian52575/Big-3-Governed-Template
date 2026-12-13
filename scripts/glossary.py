#!/usr/bin/env python3
"""Search docs/GLOSSARY.md: print the entries matching a term, or list them all."""

import re
import sys
from pathlib import Path

GLOSSARY = Path(__file__).resolve().parent.parent / "docs" / "GLOSSARY.md"
MAX_TYPOS = 2


def distance(a: str, b: str) -> int:
    """Levenshtein distance; two swapped letters count as two."""
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        previous, row[0] = row[0], i
        for j, y in enumerate(b, 1):
            previous, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, previous + (x != y))
    return row[-1]


def suggestions(term: str, names: list[str]) -> list[str]:
    """Names within MAX_TYPOS of the term, closest first."""
    scored = []
    for name in names:
        best = min(distance(term, word) for word in [name.lower(), *name.lower().split()])
        # A short term must still share a letter's worth of the name.
        if best <= MAX_TYPOS and best < len(term):
            scored.append((best, name))
    return [name for _, name in sorted(scored, key=lambda s: s[0])]


def main() -> int:
    entries = re.findall(r"^### (.+)\n((?:(?!##).*\n?)*)", GLOSSARY.read_text(encoding="utf-8"), re.M)
    term = " ".join(sys.argv[1:]).lower()
    if not term:
        print("\n".join(name for name, _ in entries))
        return 0
    # Name matches win over mentions in a definition.
    found = [e for e in entries if term in e[0].lower()] or [e for e in entries if term in e[1].lower()]
    for name, body in found:
        print(f"{name}\n{body.strip()}\n")
    if not found:
        print(f"no entry for '{term}'", file=sys.stderr)
        close = suggestions(term, [name for name, _ in entries])
        if close:
            print(f"did you mean: {', '.join(close)}?", file=sys.stderr)
    return 0 if found else 1


if __name__ == "__main__":
    sys.exit(main())
