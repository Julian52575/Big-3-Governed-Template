# The Nix store cache cannot be restored in CI

**Error:** the *Cache the Nix store* step of `setup-devshell` fails:

```
Parse error near line 244: table ValidPaths has 9 columns but 10 values were supplied
##[error]The process '/usr/bin/bash' failed with exit code 1
```

The first run has no cache and passes; the next one restores it and fails, with
no change to the repository.

**Occurrences:** 2026-12-10 (this template, Determinate Nix 3.25.0);
2026-12-26 (DokKodi, created from the template before the fix).

**Cause:** `cache-nix-action` merges the cached Nix database into the
installed one and expects the columns it knows. Determinate Nix 3.25.0 added
one. `nix-installer-action` downloads the latest installer even when the action
itself is pinned to a commit, so the new Nix arrived on its own. Open upstream:
[cache-nix-action#372](https://github.com/nix-community/cache-nix-action/issues/372).

**Solution:** `setup-devshell` no longer depends on the restore:

- it installs upstream Nix, whose version is pinned by `install-nix-action`;
- its own hash is in the cache key, so a new version never restores a database
  written by an older one;
- a failed restore is rolled back and the job continues without a cache;
- a PR that changes it runs `devshell-cache`, which restores the cache
  `devshell` has just saved and fails if it cannot.

**In a project created before this fix**, either:

- copy `.github/actions/setup-devshell/action.yml` from the template, and give
  the jobs that use it `actions: write`; or
- keep Determinate Nix and set `source-tag: v3.24.5` on `nix-installer-action`.
  Change the cache key too (`primary-key` and its prefixes), or the broken cache
  is restored again.

If a run still warns *the Nix store cache could not be restored*, delete the
cache (`gh cache list`, then `gh cache delete <key>`) and look for a new
`cache-nix-action` release.
