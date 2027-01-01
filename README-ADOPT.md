# Adopting this template

Everything to do after **Use this template** so the dev shell, CI, releases
and governance work in your repository. **`adopt.py`** does most of it in one
pass; this page says what each step changes, and what is left to do by hand.

`adopt.py` uses only the Python standard library (3.9+) and is not part of
the dev shell. Without a host `python3`, run it as
`nix shell nixpkgs#python3 -c ./adopt.py`. The GitHub steps need
[`gh`](https://cli.github.com/) authenticated as a repo admin; without it they
are skipped and the rest still runs.

**Prefer to be walked through it?** A local AI coding agent (Claude Code,
Codex, Copilot, …) opened in this repository can guide you: ask it to *"follow
README-ADOPT.md to set up this repository"*. `AGENTS.md` tells it to do so;
it explains each step, runs `adopt.py` with you, and shows every command
before running it. Secret values are still yours to type into `adopt.py` —
never paste them into the agent's chat.

## Pick how much it asks

| You are… | Run | It asks | Commands |
| -------- | --- | ------- | -------- |
| **trusting**: provide only what it cannot find | `./adopt.py --trust` | only what it cannot detect: the conduct contact and secret values | run without asking |
| **laid-back**: guided through everything | `./adopt.py` | every question, with the detected value as default | each one shown, runs only on `y` |
| **doubtful**: see the commands, run the ones you want | `./adopt.py --print-cmd` (add `--dry-run` to edit no file either) | every question | none run; all printed again at the end, ready to copy |
| **short on time**: everything in one pass | `./adopt.py --accept-cmd` | every question | run without asking |

Every mode runs the local steps, then the GitHub steps, then the final check.
**Already-adopted fields are detected and skipped** — the owner/repo is
replaced, the version is not `0.0.0`, the contact or SonarQube keys are
filled, signing is configured, a secret is set, the ruleset is in place — so
re-running is safe and only asks about what is left. Then review the file
changes with `git diff` and commit them (`git commit -s`).

Other options: a single step flag (`--rename`, `--gh-vars`, …) runs only that
step; `--yes` never asks and prints commands unless `--accept-cmd`;
`--workflow` only checks. `./adopt.py --help` lists them all.

**Commands that change something** (`git config`, `ssh-keygen`, `gh … set`,
`apply-governance.sh`) are always printed before they run. Secret values are
read without echo, passed to `gh` on stdin, and never printed. Read-only
queries (`git remote`, `gh … list`, `gh api` reads) run on their own.

## 1. Local setup (every contributor)

1. Install Nix with flakes ([Determinate installer](https://install.determinate.systems/))
   and, on Linux, `uidmap` for rootless Podman. On macOS, install Podman
   Desktop (or `brew install podman`) and start a machine
   (`podman machine init && podman machine start`).
2. `nix develop` (or `direnv allow`). This creates `.env`, generates every
   `change-me-*` secret, and enables the git hooks.
3. `./adopt.py --signing` sets up SSH **commit signing** for this clone only
   (`git config --local`): pick an existing key or generate one, and
   optionally register it on GitHub as a *Signing Key* through `gh`. The
   `commit-msg` hook rejects unsigned or un-signed-off commits, so also commit
   with `git commit -s`. A project that does not want signing runs
   `git config hooks.requireSignature false` in each clone.
4. `just dev_up -d` and open <http://localhost:3000>.

## 2. Local steps

Each step also runs alone with its flag, and is skipped when already done.

| Flag | Changes | Skipped when | If you skip it |
| ---- | ------- | ------------ | -------------- |
| `--clean` | deletes `.readme-badges/*.json`, `.sast/openssf/SCORECARD.md`, `.sast/report/*` and `CHANGELOG.md`; the workflows regenerate them. The README badge stays empty until the first Scorecard PR is merged (see *Check it works*). | none of them is left | the template's old results are shown |
| `--rename` | replaces `Julian52575/Big-3-Governed-Template` (also URL-encoded) and `OWNER/REPO` (README badge, security-advisory link, …) with the `owner/repo` of `origin`, and sets `"package-name"` in `release-please-config.json` | no reference is left | the badge and vulnerability reports point at the template |
| `--version` | asks for the project's current version (default `0.0.0`) and writes `.release-please-manifest.json` | the version is not `0.0.0` | the first release is computed from `0.0.0` |
| `--contact` | fills `[INSERT CONTACT METHOD]` in `CODE_OF_CONDUCT.md` | the placeholder is gone | nobody to report conduct issues to |
| `--sonar` | fills the SonarQube Cloud keys in `.sast/sonar-project.properties`, defaulting to SonarQube's own (`<owner>`, `<owner>_<repo>`) | both keys are set | the SonarQube job fails once its token is set |
| `--signing` | proposes the four `git config --local` signing commands as one step, then `gh ssh-key add`; defaults to your configured signing key, else `~/.ssh/id_ed25519.pub` | `commit.gpgsign` and `user.signingkey` are set | commits are rejected by the hook |

Still by hand:

- check `LICENSE` (the template is MIT: keep its copyright notice and add your
  own, or ask before relicensing) and keep the README's *Built from* credit
  line, which `--rename` leaves alone;
- empty the *Open* list of `docs/issues.md`: those are the template's;
- check `SECURITY.md` (response time, supported versions; private reporting is
  enabled by `--governance`);
- the README: delete the *Big 3* part (keep the credit line) and fill in
  *Your project*, which already has the structure;
- `"release-type"` in `release-please-config.json` (`simple` → e.g. `node`
  so `package.json` versions are bumped).

## 3. GitHub steps: `--gh-vars`, `--governance`

The repository created by *Use this template* is enough; nothing has to be
pushed first. When `gh` is missing, not logged in or cannot reach the
repository, a full run skips these steps (and says why); `--gh-vars` or
`--governance` alone stop with an error.

`--gh-vars` asks for each Actions secret and variable that is **not
set yet**; set ones are left alone. Blank input skips one.

Each secret and variable, what needs it and what happens without it:
**[.github/workflows/README.md](./.github/workflows/README.md#secrets-and-variables)**.

`--governance` runs `scripts/apply-governance.sh`: the branch rulesets from
`.github/rulesets/` (`main.json`, `all-branches.json`), squash-only merges, read-only default
`GITHUB_TOKEN`, Dependabot, secret scanning, private vulnerability reporting
and the issue labels. Without it, `main` is unprotected and `ci-required`
does not block a merge. It is safe to re-run, and sets:

- **Branch ruleset** from `.github/rulesets/main.json`: PR with 1 approval
  (code owners when a `CODEOWNERS` exists), resolved threads, the single
  required check `ci-required` on an up-to-date branch, linear history, no force-push or deletion, no bypass. It can also be
  imported by hand: *Settings → Rules → Rulesets → Import*.
  See [About rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets).
- **All-branches ruleset** from `.github/rulesets/all-branches.json`: squash is
  the only PR merge method on every branch.
- **Merges:** squash only (no merge commits), PR title and commit details as
  the commit, update-branch always suggested, branches auto-deleted,
  auto-merge allowed.
- **Actions:** read-only default `GITHUB_TOKEN`.
- **Security** (best-effort, depends on your plan): Dependabot alerts and
  fixes, secret scanning + push protection, private vulnerability reporting.
- The issue labels used by the issue forms.

Then, by hand:

- **Organisation** *(if any)*: require 2FA; *Actions → General* → require
  approval for fork pull request workflows.
- **CODEOWNERS** *(optional)*: add `.github/CODEOWNERS`; the ruleset already
  requires code-owner review once it exists.
- **Signed commits on GitHub** *(optional)*: add `{ "type": "required_signatures" }`
  to `rules` in `.github/rulesets/main.json` and re-run `--governance`. Leave
  `SAST_REPORT_TOKEN` unset (or give its account a bypass) — its report
  commits are not signed.
- **SAST as a merge gate** *(optional)*: add `{ "context": "ci-sast-required" }`
  to `required_status_checks` in the same file and re-run `--governance`.

## 4. Check: `./adopt.py --workflow`

Reports `ok`, `warn` or `FAIL` for: the `origin` remote, leftover template
references and results, the manifest version, the Code of Conduct contact,
commit signing and git hooks, every secret and variable above, the SonarQube
keys (when its token is set), the `ci-required` ruleset, the read-only
`GITHUB_TOKEN` default and squash-only merges. Exits 1 if anything fails, so
it can also run in a script.

## 5. Workflow configuration

Edit the lines marked `CUSTOMISE`:

| File | What to change |
| ---- | -------------- |
| `.github/workflows/release-to-ghcr.yml` | the `matrix.include` list: one `image` / `context` per image you publish. Images land at `ghcr.io/<owner>/<repo>-<image>`; set each package's visibility in *Packages* after the first push. |
| `.github/workflows/ci.yml` → `node` | `SERVICES`: one entry per Node.js folder |
| `.github/workflows/ci.yml` → `stack` | the URLs `Call every service through the proxy` checks, once you replace the example services |
| `.github/workflows/ci-sast.yml` → `codeql` | `languages:` (ships with `actions, javascript-typescript`); compiled languages may need another `build-mode` |
| `.github/workflows/ci-sast.yml` → `sonarqube` | steps that generate coverage reports |
| `.sast/codeql-config.yml` | `paths:` to your sources |
| `.sast/sonar-project.properties` | `sonar.organization`, `sonar.projectKey`, `sonar.sources`, coverage report paths. In SonarQube Cloud, turn **Automatic Analysis off**. |
| `.github/workflows/check-conventional-commit-pr-title.yml` and `.githooks/check-conventional-commit-msg` | the allowed commit types — keep both lists identical |

Nothing to configure for: `devshell` and `lint` (they discover files on their
own), `openssf-scorecard.yml`.

Keep `ci-required`'s `needs:` list in `ci.yml` in step with your jobs: a job
is only mandatory once it is listed there. When you add a workflow, follow the
rules in `AGENTS.md` and run `just test_lint-workflows`.

## 6. Your application

- Build on the `frontend/` and `backend/` placeholders, or replace them. Give each a `Dockerfile`
  (release image, code copied in) and a `Dev.Dockerfile` (dependencies only;
  `docker-compose.yml` bind-mounts the source for live reload).
- In `docker-compose.yml`, keep the 1-second healthchecks and the `traefik.*`
  labels, or publish `ports:` directly and drop the `proxy` service. Always
  publish with an address (`"127.0.0.1:5432:5432"`); a bare `"5432:5432"`
  listens on every interface. `PROXY_BIND=0.0.0.0` in `.env` shares the app
  on the network.
- Put new environment variables in `.env.example`; secrets get a
  `change-me-…` value so the dev shell generates them.
- Add a tool as its own `nix/<tool>.nix` and list it in `nix/tools.nix`
  (see the existing files for the pattern and how to bump them).
- The `db` service is Postgres; change its schema in
  `backend/prisma/schema.prisma`. Without a database, drop `db`, Prisma and
  the `database-*` recipes, and set `_pre-nuke` back to `@true`.

Going further:

- **Tools:** every dev-shell tool except the Podman stack is pinned in its
  own `nix/<tool>.nix` (listed in `nix/tools.nix`) to its latest **prebuilt**
  release, so `nix develop` only downloads: official binaries where upstream
  publishes them, PyPI wheels for Python tools, else the newest
  `cache.nixos.org` build from nixpkgs-unstable (openssl, curl). Each file
  says how to bump it. The Podman stack follows nixpkgs: bump it by editing
  `nixpkgs.url`, then `nix flake update`.
- **Services:** `frontend` and `backend` are placeholders; build on them or
  replace them. Each has a release `Dockerfile` and a `Dev.Dockerfile` whose
  source is bind-mounted, with `node_modules` in a named volume
  (`<service>-node-modules`). After changing `package.json` or a
  `Dev.Dockerfile`, run `just dev_rebuild <svc>`; it also resets that volume.
  Keep the 1-second healthchecks and `traefik.*` labels (or `ports:` bound to
  `127.0.0.1`).
- **Database schema:** edit `backend/prisma/schema.prisma`, then
  `just dev_exec backend npx prisma migrate dev --name <change>` and commit the
  new migration. Migrations are applied on every backend start.
  See [Prisma Migrate](https://www.prisma.io/docs/orm/prisma-migrate).
- **No Traefik:** remove the `proxy` service and the labels, publish ports
  directly.

## 7. Check it works

1. Open a PR. `ci-required` must go green and blocks the merge until it does.
2. Merge it. release-please opens a Release PR; merging that creates a tag,
   and `release-to-ghcr.yml` pushes signed images. Verify one (cosign v3+):
   ```bash
   cosign verify ghcr.io/<owner>/<repo>-backend:<tag> \
     --certificate-identity-regexp 'https://github.com/<owner>/<repo>/' \
     --certificate-oidc-issuer https://token.actions.githubusercontent.com
   ```
3. Run `openssf-scorecard.yml` once by hand so the README badge has data.
