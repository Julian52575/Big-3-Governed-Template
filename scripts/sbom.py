#!/usr/bin/env python3
"""Write the project's software bill of materials (SBOM) as CycloneDX JSON.

Syft lists the packages of every lockfile and the GitHub Actions. It does not
read the rest of the supply chain, so this adds the container images, the
dev-shell tools (nix/*.nix) and the flake inputs.

Usually run as `just doc_sbom`. Standard library only; Python 3.9+.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import quote

# syft v1.58.0. Keep in sync with nix/syft.nix.
IMAGE = "docker.io/anchore/syft@sha256:1be4f32a53fdf0e20751603b88a26853044648089a017cc5cad7f5778a9fda03"
EXCLUDE = ["./**/node_modules/**", "./.containers/**", "./.direnv/**", "./docs/external/**"]
SYFT_ENV = {
    "SYFT_JAVASCRIPT_INCLUDE_DEV_DEPENDENCIES": "true",  # left out by default
    "SYFT_FILE_METADATA_SELECTION": "none",  # the lockfiles themselves are not dependencies
    "SYFT_CHECK_FOR_APP_UPDATE": "false",
}
# `image:` in compose, `FROM` in Dockerfiles, and images pinned by digest anywhere else.
COMPOSE_IMAGE = re.compile(r"^\s*image:\s*[\"']?([^\s\"'#]+)", re.M)
FROM = re.compile(r"^FROM\s+(?:--\S+\s+)*(\S+)(?:\s+AS\s+(\S+))?", re.M | re.I)
PINNED_IMAGE = re.compile(r"\b((?:docker\.io|ghcr\.io|quay\.io)/[\w./-]+@sha256:[0-9a-f]{64})")
NIX_NAME = re.compile(r'\bpname = "([^"]+)"')
NIX_VERSION = re.compile(r'\bversion = "([^"]+)"')


def syft(root: Path, tool: str) -> dict:
    args = ["-q", "-o", "cyclonedx-json"] + [a for e in EXCLUDE for a in ("--exclude", e)]
    if shutil.which("syft"):
        cmd = ["syft", "scan", f"dir:{root}", *args]
    else:
        env = [a for k, v in SYFT_ENV.items() for a in ("-e", f"{k}={v}")]
        # label=disable: read the repository under SELinux without relabelling it
        cmd = [tool, "run", "--rm", "--security-opt", "label=disable", *env,
               "-v", f"{root}:/src:ro", IMAGE, "scan", "dir:/src", *args]
    r = subprocess.run(cmd, text=True, capture_output=True, env={**os.environ, **SYFT_ENV})
    if r.returncode != 0:
        sys.exit(f"syft failed (exit {r.returncode}):\n{r.stderr.strip()}")
    return json.loads(r.stdout)


def tracked(root: Path) -> list[Path]:
    out = subprocess.run(["git", "ls-files", "-z"], cwd=root, check=True, capture_output=True, text=True).stdout
    return [root / name for name in out.split("\0") if name and (root / name).is_file()]


def image_component(ref: str) -> dict:
    """`docker.io/library/node:24-slim` or `name@sha256:...` as a component."""
    name, _, digest = ref.partition("@")
    tag = ""
    if ":" in name.rsplit("/", 1)[-1]:
        name, tag = name.rsplit(":", 1)
    version = digest or tag or "latest"
    purl = f"pkg:oci/{quote(name.rsplit('/', 1)[-1])}"
    if digest:
        purl += f"@{quote(digest, safe='')}"
    purl += f"?repository_url={quote(name, safe='/')}"
    if tag:
        purl += f"&tag={quote(tag)}"
    return {"type": "container", "name": name, "version": version, "purl": purl}


def images(files: list[Path]) -> list[dict]:
    refs = set()
    for path in files:
        if re.search(r"(Dockerfile|Containerfile)", path.name):
            stages = set()
            for ref, stage in FROM.findall(path.read_text(encoding="utf-8")):
                if ref not in stages and ref != "scratch":
                    refs.add(ref)
                stages.add(stage)
        elif re.fullmatch(r"(docker-)?compose.*\.ya?ml", path.name):
            refs.update(COMPOSE_IMAGE.findall(path.read_text(encoding="utf-8")))
        elif path.suffix in (".py", ".yml", ".yaml", ".sh"):
            refs.update(PINNED_IMAGE.findall(path.read_text(encoding="utf-8")))
    return [image_component(r) for r in sorted(refs)]


def nix_tools(root: Path) -> list[dict]:
    found = []
    for path in sorted((root / "nix").glob("*.nix")):
        text = path.read_text(encoding="utf-8")
        version = NIX_VERSION.search(text)
        if version:
            name = NIX_NAME.search(text)
            name = name.group(1) if name else path.stem
            found.append({"type": "application", "name": name, "version": version.group(1),
                          "purl": f"pkg:nix/{quote(name)}@{quote(version.group(1))}"})
    return found


def flake_inputs(root: Path) -> list[dict]:
    lock = root / "flake.lock"
    if not lock.exists():
        return []
    found = []
    for name, node in sorted(json.loads(lock.read_text(encoding="utf-8"))["nodes"].items()):
        locked = node.get("locked", {})
        if locked.get("type") == "github":
            purl = f"pkg:github/{locked['owner'].lower()}/{locked['repo'].lower()}@{locked['rev']}"
            found.append({"type": "library", "name": name, "version": locked["rev"], "purl": purl})
    return found


def group(component: dict) -> str:
    return next((p["value"] for p in component.get("properties", []) if p["name"] == "syft:package:type"), "other")


def tag(components: list[dict], kind: str) -> list[dict]:
    return [{"bom-ref": c["purl"], **c, "properties": [{"name": "syft:package:type", "value": kind}]}
            for c in components]


def build(root: Path, bom: dict) -> dict:
    # a local action (`uses: ./...`) is part of this repository
    components = [c for c in bom.get("components", []) if not c["name"].startswith("./")]
    components += tag(images(tracked(root)), "container-image")
    components += tag(nix_tools(root), "dev-shell-tool")
    components += tag(flake_inputs(root), "flake-input")
    kept = {c["bom-ref"] for c in components} | {bom.get("metadata", {}).get("component", {}).get("bom-ref")}
    deps = [{**d, "dependsOn": [r for r in d.get("dependsOn", []) if r in kept]}
            for d in bom.get("dependencies", []) if d["ref"] in kept]
    return {**bom, "components": components, "dependencies": deps}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--tool", default="docker", help="container tool that runs syft when it is not installed")
    parser.add_argument("--out", default="sbom.cdx.json", help="output file (default: %(default)s)")
    parser.add_argument("--list", action="store_true", help="print every component, not only the totals")
    args = parser.parse_args()

    root = Path(__file__).resolve().parent.parent
    bom = build(root, syft(root, args.tool))
    bom["metadata"]["component"] = {**bom["metadata"].get("component", {}), "type": "application", "name": root.name}
    (root / args.out).write_text(json.dumps(bom, indent=2) + "\n", encoding="utf-8")

    if args.list:
        for c in sorted(bom["components"], key=lambda c: (group(c), c["name"])):
            print(f"{group(c):16} {c['name']} {c.get('version', '')}")
        print()
    for kind, count in sorted(Counter(map(group, bom["components"])).items()):
        print(f"{count:5}  {kind}")
    print(f"{len(bom['components']):5}  in total, saved in {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
