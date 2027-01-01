# Known small issues

Problems worth fixing but too small for a GitHub issue. Anything found while
working on something else goes here instead of being fixed on the spot or
forgotten. Agents: read this list before working on an area, and add to it.

- **Here:** a fix of minutes, in one place, that needs no discussion.
- **A [GitHub issue](https://docs.github.com/en/issues):** anything bigger, a
  decision to take, or a bug users meet.
- **Never here:** a vulnerability. See [SECURITY.md](../SECURITY.md).

One line per issue: `- [ ] **area** (YYYY-MM-DD): what is wrong, where, and the
fix if known`. Delete the line in the commit that fixes it; git keeps the history.
When it turns out to be bigger, open a GitHub issue and delete the line.

## Open

- [ ] **dev shell** (2027-01-01): `nix develop --command <cmd>` replaces the shell, so the hook's exit trap never runs and the Podman API service it started keeps running (`flake.nix`).
- [ ] **dev shell** (2027-01-01): `~/.config/containers/policy.json` links to the first project that entered its shell; once that folder is moved or deleted, Podman fails everywhere with `no policy.json file found`. The hook skips an existing link even when it is broken: replace it then (`flake.nix`).
- [ ] **dev shell** (2027-01-01): images and containers land in `~/.local/share/containers/storage`, not in `./.containers/` as documented; `podman info` reads the generated `storage.conf` but ignores its `graphroot` (Podman 5.4.1, cause not investigated).
