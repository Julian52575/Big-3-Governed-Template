{
  description = "Dev environment template: Nix + Just + Docker + Traefik";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-25.05";
  # Newest prebuilt packages, for the tools with no official binary release
  # (see nix/openssl.nix, nix/curl.nix).
  inputs.nixpkgs-unstable.url = "github:NixOS/nixpkgs/nixpkgs-unstable";

  outputs = { self, nixpkgs, nixpkgs-unstable }:
    let
      systems = [ "x86_64-linux" "aarch64-linux" "x86_64-darwin" "aarch64-darwin" ];
      forAllSystems = f:
        nixpkgs.lib.genAttrs systems (system:
          f nixpkgs.legacyPackages.${system}
            # unstable no longer supports Intel Macs; nix/ falls back to stable there
            (if system == "x86_64-darwin" then null else nixpkgs-unstable.legacyPackages.${system}));
    in
    {
      devShells = forAllSystems (pkgs: unstable: {
        default = pkgs.mkShellNoCC {
          # Add project tooling here. Docker comes from the host: its daemon
          # cannot run from a shell.
          packages = import ./nix/tools.nix { inherit pkgs unstable; };

          shellHook = ''
            # --- .env ----------------------------------------------------
            if [ ! -e .env ] && [ -f .env.example ]; then
              cp .env.example .env && echo "env: created .env from .env.example"
            fi
            # Carry over variables added to .env.example since .env was made.
            if [ -f .env ] && [ -f .env.example ]; then
              for key in $(sed -nE 's/^([A-Za-z_][A-Za-z0-9_]*)=.*/\1/p' .env.example); do
                if ! grep -qE "^$key=" .env; then
                  grep -E "^$key=" .env.example >> .env
                  echo "env: added $key from .env.example"
                fi
              done
            fi
            # Any value starting with `change-me-` is a placeholder secret:
            # replace it once, so re-entering the shell never rotates it.
            if [ -f .env ] && command -v openssl >/dev/null 2>&1; then
              for key in $(sed -nE 's/^([A-Za-z_][A-Za-z0-9_]*)="?change-me-.*/\1/p' .env); do
                # -i.bak: works with both GNU and BSD (macOS) sed
                sed -i.bak "s|^$key=.*|$key=$(openssl rand -hex 32)|" .env && rm -f .env.bak
                echo "env: generated $key (openssl rand -hex 32)"
              done
            fi
            if [ -f .env ]; then
              set -a
              . ./.env
              set +a
            fi

            if ! docker compose version >/dev/null 2>&1; then
              echo "docker: not found, or without its compose plugin -- see 'Requirements' in README.md" >&2
            fi

            # --- disk usage ----------------------------------------------
            # Once a day: measuring takes longer than the rest of this hook.
            mkdir -p .direnv
            if [ -z "$(find .direnv/nix-usage-checked -mmin -1440 2>/dev/null)" ]; then
              touch .direnv/nix-usage-checked
              # Sum the sizes Nix already recorded (~3s); `du` walks every file (~30s on WSL2).
              nix_bytes=$(nix path-info --all --json 2>/dev/null | jq '(.info // .) | [.[].narSize] | add' 2>/dev/null)
              if [ "''${nix_bytes:-0}" -ge 10737418240 ] 2>/dev/null; then
                echo "nix: warning -- /nix/store is $((nix_bytes / 1073741824)) GiB; reclaim with 'nix-collect-garbage -d'" >&2
              fi
            fi

            # --- Conventional Commits hook ------------------------------
            # Point git at the in-repo hooks so `.githooks/commit-msg` runs
            # (git's default .git/hooks/ is not version-controlled); it execs
            # `.githooks/check-conventional-commit-msg`. Local feedback only --
            # the enforced gate is the PR-title check in
            # .github/workflows/check-conventional-commit-pr-title.yml.
            if git rev-parse --is-inside-work-tree >/dev/null 2>&1 \
               && [ "$(git config --local core.hooksPath 2>/dev/null || true)" != ".githooks" ]; then
              git config --local core.hooksPath .githooks
              echo "git: commit-msg hook enabled (.githooks -- Conventional Commits)"
            fi

            echo "dev shell ready -- run 'just' to see available commands. Using $(docker --version 2>/dev/null || echo 'no docker')" | lolcat
          '';
        };
      });
    };
}
