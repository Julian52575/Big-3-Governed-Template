"""scripts/sbom.py: what it adds to syft's own findings."""

import importlib.util
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("sbom", ROOT / "scripts/sbom.py")
sbom = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sbom)


class Sbom(unittest.TestCase):
    def setUp(self):
        self.bom = sbom.build(ROOT, {"components": [
            {"bom-ref": "a", "name": "express", "version": "5"},
            {"bom-ref": "b", "name": "./.github/actions/setup-devshell", "version": "UNKNOWN"},
        ], "dependencies": [{"ref": "a", "dependsOn": ["b"]}, {"ref": "b"}]})
        self.names = {c["name"] for c in self.bom["components"]}

    def test_every_compose_image_is_listed(self):
        text = (ROOT / "docker-compose.yml").read_text(encoding="utf-8")
        for ref in re.findall(r"image: (\S+)", text):
            self.assertIn(re.split(r"[:@]", ref)[0], self.names)

    def test_every_pinned_tool_is_listed(self):
        tools = re.findall(r"\./([\w-]+)\.nix", (ROOT / "nix/tools.nix").read_text(encoding="utf-8"))
        self.assertEqual(set(tools) - self.names, set())

    def test_base_images_and_flake_inputs(self):
        self.assertIn("docker.io/library/node", self.names)
        self.assertNotIn("build", self.names)  # a build stage, not an image
        self.assertIn("nixpkgs", self.names)

    def test_local_actions_are_dropped_with_their_references(self):
        self.assertIn("express", self.names)
        self.assertNotIn("./.github/actions/setup-devshell", self.names)
        self.assertEqual(self.bom["dependencies"], [{"ref": "a", "dependsOn": []}])

    def test_references_are_unique(self):
        refs = [c["bom-ref"] for c in self.bom["components"]]
        self.assertEqual(len(refs), len(set(refs)))

    def test_image_references(self):
        image = sbom.image_component("localhost:5000/team/app:1.2")
        self.assertEqual((image["name"], image["version"]), ("localhost:5000/team/app", "1.2"))
        self.assertEqual(sbom.image_component("ghcr.io/a/b@sha256:ff")["version"], "sha256:ff")

    def test_same_syft_everywhere(self):
        version = sbom.NIX_VERSION.search((ROOT / "nix/syft.nix").read_text(encoding="utf-8")).group(1)
        self.assertIn(f"# syft v{version}.", (ROOT / "scripts/sbom.py").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
