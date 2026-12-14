#!/usr/bin/env python3
"""Print the API's endpoints from backend/openapi.json.

With an endpoint, print it in full as JSON, referenced schemas included, so a
person or an agent gets everything about it at once.
"""

import json
import sys
from pathlib import Path

SPEC = Path(__file__).resolve().parent.parent / "backend" / "openapi.json"
METHODS = {"get", "put", "post", "delete", "patch", "options", "head"}
USAGE = """usage: just doc_api [METHOD] [ENDPOINT]
  just doc_api                list every endpoint
  just doc_api post           list the POST endpoints
  just doc_api /items         details of every method on /items
  just doc_api get /items     details of GET /items
METHOD is get, put, post, delete, patch, options or head.
ENDPOINT is the full path as listed, such as /items."""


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
    args = sys.argv[1:]
    if args in (["-h"], ["--help"], ["help"]):
        print(USAGE)
        return 0
    method = args.pop(0).upper() if args and args[0].lower() in METHODS else None
    endpoint = "/" + args.pop(0).strip("/") if args else None
    if args or (endpoint and endpoint.startswith("/-")):
        print(f"unrecognised arguments: {' '.join(sys.argv[1:])}\n{USAGE}", file=sys.stderr)
        return 2

    spec = json.loads(SPEC.read_text(encoding="utf-8"))
    found = [(verb.upper(), path, operation)
             for path, item in spec["paths"].items()
             for verb, operation in item.items()
             if verb in METHODS and method in (None, verb.upper()) and endpoint in (None, path)]
    if not found:
        print(f"no such endpoint: {' '.join(sys.argv[1:])}\n{USAGE}", file=sys.stderr)
        return 1
    if endpoint:
        print(json.dumps({f"{m} {p}": resolve(o, spec) for m, p, o in found}, indent=2))
    else:
        for verb, path, operation in found:
            print(f"{verb:7} {path:30} {operation.get('summary', '')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
