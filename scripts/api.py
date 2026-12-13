#!/usr/bin/env python3
"""Print the API's operations from backend/openapi.json.

With a term, print the matching operations in full as JSON, referenced schemas
included, so a person or an agent gets everything about them at once.
"""

import json
import sys
from pathlib import Path

SPEC = Path(__file__).resolve().parent.parent / "backend" / "openapi.json"
METHODS = {"get", "put", "post", "delete", "patch", "options", "head"}


def resolve(node, spec, seen=()):
    if isinstance(node, list):
        return [resolve(item, spec, seen) for item in node]
    if not isinstance(node, dict):
        return node
    ref = node.get("$ref", "")
    if ref.startswith("#/") and ref not in seen:
        target = spec
        for part in ref[2:].split("/"):
            target = target[part]
        return resolve(target, spec, (*seen, ref))
    return {key: resolve(value, spec, seen) for key, value in node.items()}


def main() -> int:
    spec = json.loads(SPEC.read_text(encoding="utf-8"))
    term = " ".join(sys.argv[1:]).lower()
    operations = [(method.upper(), path, operation)
                  for path, item in spec["paths"].items()
                  for method, operation in item.items() if method in METHODS]
    found = [o for o in operations if term in f"{o[0]} {o[1]} {o[2].get('summary', '')}".lower()]
    if not term:
        for method, path, operation in found:
            print(f"{method:7} {path:30} {operation.get('summary', '')}")
    elif found:
        print(json.dumps({f"{m} {p}": resolve(o, spec) for m, p, o in found}, indent=2))
    else:
        print(f"no operation matches '{term}'", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
