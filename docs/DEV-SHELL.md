# The dev shell

`nix develop` does the steps below on every entry. Without Nix (Windows
without WSL, or tools installed system-wide), run the command under each
step once from the repo root instead; they are plain bash (Git Bash on
Windows).

1. **Puts the pinned tools on `PATH`**: `just`, `jq`, `openssl`, `curl`, `actionlint`, `shellcheck`,
   `check-jsonschema`, `zizmor`, `pin-github-action` (see `flake.nix` and
   `nix/tools.nix`). Without Nix, install what you use with your package
   manager; to run the stack you only need `just` and Docker, which
   the shell never provides.

2. **Creates `.env`** from `.env.example`, adds variables that are new in
   `.env.example` to an existing `.env`, and replaces every `change-me-*`
   value with a random secret, once. `just` loads `.env` itself
   (`set dotenv-load`).

   ```bash
   [ -e .env ] || cp .env.example .env
   for key in $(sed -nE 's/^([A-Za-z_][A-Za-z0-9_]*)=.*/\1/p' .env.example); do
     grep -qE "^$key=" .env || grep -E "^$key=" .env.example >> .env
   done
   for key in $(sed -nE 's/^([A-Za-z_][A-Za-z0-9_]*)="?change-me-.*/\1/p' .env); do
     sed -i.bak "s|^$key=.*|$key=$(openssl rand -hex 32)|" .env && rm -f .env.bak
   done
   ```

3. **Enables the git hooks** in `.githooks/` (Conventional Commit, signed
   and signed-off commits, no shadow merges between open PRs — see [CONTRIBUTING.md](../CONTRIBUTING.md)):

   ```bash
   git config --local core.hooksPath .githooks
   ```

## Disk usage

The Nix store and Docker's images grow quietly and can reach tens of GB.
The shell warns when the Nix store exceeds 10 GiB. Check with `du -sh /nix/store`
and `docker system df`, reclaim with `nix-collect-garbage -d` and
`docker image prune -a` (it removes every image no container uses, in all projects). See the NixOS wiki's
[Storage optimization](https://wiki.nixos.org/wiki/Storage_optimization)
for more ways to shrink the Nix store.
