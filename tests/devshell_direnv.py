#!/usr/bin/env python3
"""The dev shell loaded through direnv: complete, cached, and refreshed on change.

Needs nix and direnv, so `just test_tooling` does not pick it up; CI runs it in
the `devshell` job. Uses a private direnv data folder: it approves nothing for you.
"""

import os
import re
import signal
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
        cls.env["PODMAN_NO_SOCKET"] = "1"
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

    def test_environment_survives_starting_the_podman_service(self):
        # The hook's own EXIT trap once replaced direnv's, losing everything.
        r = self.run_in_shell("sh", "-c", "command -v just; echo $DOCKER_HOST", PODMAN_NO_SOCKET="")
        started = re.search(r"started detached API service \(pid (\d+)", r.stderr)
        if started:
            os.kill(int(started.group(1)), signal.SIGTERM)
        just, docker_host = r.stdout.split()
        self.assertTrue(just.startswith("/nix/store/"), just)
        self.assertTrue(docker_host.startswith("unix://"), docker_host)


if __name__ == "__main__":
    unittest.main()
