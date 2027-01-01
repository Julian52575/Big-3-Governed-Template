#!/usr/bin/env python3
"""The dev shell loaded through direnv: complete, cached, and refreshed on change.

Needs nix and direnv, so `just test_tooling` does not pick it up; CI runs it in
the `devshell` job. Uses a private direnv data folder: it approves nothing for you.
"""

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class Direnv(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.data.cleanup)
        # An outer dev shell would provide the tools even if direnv failed to.
        cls.env = {k: v for k, v in os.environ.items() if k != "IN_NIX_SHELL" and not k.startswith("DIRENV_")}
        cls.env["XDG_DATA_HOME"] = cls.data.name
        subprocess.run(["direnv", "allow", str(ROOT)], env=cls.env, check=True)
        cls.run_in_shell("true")  # fills the cache

    @classmethod
    def run_in_shell(cls, *cmd, **env):
        r = subprocess.run(["direnv", "exec", str(ROOT), *cmd], env={**cls.env, **env}, cwd=ROOT,
                           text=True, capture_output=True, timeout=600)
        if r.returncode != 0:
            raise AssertionError(f"{cmd} failed:\n{r.stdout}{r.stderr}")
        return r

    def test_second_entry_uses_the_cache(self):
        self.assertIn("Using cached dev shell", self.run_in_shell("true").stderr)

    def test_changed_tool_refreshes_the_cache(self):
        os.utime(ROOT / "nix/jq.nix")
        self.assertIn("Renewed cache", self.run_in_shell("true").stderr)

    def test_the_shell_is_complete(self):
        just = self.run_in_shell("sh", "-c", "command -v just").stdout
        self.assertTrue(just.startswith("/nix/store/"), just)

    def test_docker_settings_stay_those_of_the_host(self):
        r = self.run_in_shell("sh", "-c", "echo $DOCKER_HOST", DOCKER_HOST="unix:///host.sock")
        self.assertEqual(r.stdout.strip(), "unix:///host.sock")


if __name__ == "__main__":
    unittest.main()
