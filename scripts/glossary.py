#!/usr/bin/env python3
"""Search docs/GLOSSARY.md: print the entries matching a term, or list them all."""

import re
import sys
from pathlib import Path

GLOSSARY = Path(__file__).resolve().parent.parent / "docs" / "GLOSSARY.md"


def main() -> int:
    entries = re.findall(r"^### (.+)\n((?:(?!### ).*\n?)*)", GLOSSARY.read_text(encoding="utf-8"), re.M)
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
    return 0 if found else 1


if __name__ == "__main__":
    sys.exit(main())
