# Contributing

Nothing reaches `main` except through a pull request (solo projects may push
a single commit directly, see below), and pull requests should close the
issue they resolve. Read the [README](README.md) for the stack itself, and follow
the [Code of Conduct](CODE_OF_CONDUCT.md).

## Setup

1. `nix develop` (or `direnv allow`): creates `.env`, fills `change-me-*`
   secrets, enables the git hooks.
2. `just dev_up -d`, then open <http://localhost:3000>.

[direnv](https://direnv.net/) is the fast way in: after `direnv allow`, `cd`
loads the shell from a cache (`nix print-dev-env`, through a pinned nix-direnv)
that is rebuilt only when `flake.nix`, `flake.lock`, `.envrc` or `nix/` changes.
The size of the Nix store is checked once a day.

Without Nix: `cp .env.example .env`, install `just` and Docker, and
run `git config core.hooksPath .githooks`.

## The chain

```mermaid
flowchart LR
    ISSUE["Issue"] --> BRANCH["Branch"] --> PR["Pull request"]
    ISSUE -- "Closes #NNN" --> PR
    PR -- "checks green + 1 approval + squash" --> MAIN["main"]
    MAIN -- "merge the Release PR" --> RELEASE["Release"]
```

### 1. Issues

- Open issues through one of the four forms (Feature, Bug, R&D, Debt); blank
  issues are disabled. Each form adds its type label and `needs-triage`.
- **Never** report a vulnerability in a public issue; use the private
  security advisory linked from the *New issue* page.
- **Small issues** (minutes to fix, nothing to discuss) go in
  [docs/issues.md](docs/issues.md) instead, in the PR you are working on. Every
  PR adds the ones it found and deletes the ones it fixed.
- `openssf` and `auto-update` labels are set by workflows, not by hand. When
  you add a label, describe it and list it here.

### 2. Branches and commits

- Branch from `main` (`feat/add-grid`, `42-fix-proxy-crash`). No direct pushes
  to `main`; rebase rather than merging `main` in.
- **Solo projects** (one maintainer) may push a single commit directly to
  `main`; anything larger goes through a PR. The ruleset applied by
  `--governance` still requires a PR, so add yourself as a bypass actor
  to use this.
- Commits and PR titles are [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/#summary):
  `<type>[(scope)][!]: description`, lower-case description, no trailing
  period. Types: `feat fix docs style refactor perf test build ci chore revert`.
  [Cheatsheet](https://gist.github.com/qoomon/5dfcdf8eec66a051ecd85625518cfd13#commit-message-formats).
- The type sets the next version: `fix` → patch, `feat` → minor, `!` or a
  `BREAKING CHANGE:` footer → major; other types don't release.
- Commits must be **signed off** (`git commit -s`) and **signed**. One-time
  SSH signing setup, then add the key on GitHub as a *Signing Key*
  ([docs](https://docs.github.com/en/authentication/managing-commit-signature-verification/about-commit-signature-verification)):

  ```bash
  git config --global gpg.format ssh
  git config --global user.signingkey ~/.ssh/id_ed25519.pub
  git config --global commit.gpgsign true
  ```

The `commit-msg` hook checks all of this locally (opt out of the signing part
with `git config hooks.requireSignature false`). It is only feedback —
`--no-verify` skips it; CI and the ruleset are the real gate. The type list
lives in both `.githooks/check-conventional-commit-msg` and
`check-conventional-commit-pr-title.yml`; keep them identical.

#### Codetags

Code shows what it does, not what its author meant. When you knowingly leave
something imperfect (a deadline, a refactor put off), tag it so the next
person, or agent, knows. Write it in the file's own comment syntax:

```
# TODO: paginate once a user can have more than a few projects (#42)
```

`KEYWORD: why`, then the issue number if there is one. Author and date are left
to `git blame`.

| Keyword | Meaning |
| ------- | ------- |
| `TODO` | work still to be done |
| `FIXME` | known to be wrong or fragile |
| `BUG` | a defect with an open issue |
| `HACK` | a deliberate workaround |
| `XXX` | risky or unclear; look before changing |
| `NOTE` | context a reader would otherwise miss |

The keywords come from [PEP 350](https://peps.python.org/pep-0350/) (rejected);
its metadata fields are not used.

#### API documentation

`backend/openapi.json` ([OpenAPI](https://spec.openapis.org/oas/latest.html))
describes the API. Don't edit it by hand: declare each route with `route()`
(`backend/src/route.js`), run `just doc_api-generate` and commit the result. A
backend test fails when the file is stale or a route skips `route()`. A project
that replaces the backend keeps the recipe and supplies its own generator.

- Browse it at `/swagger` on the running stack.
- `just doc_api [METHOD] [ENDPOINT]` lists the endpoints; with an endpoint, such as
  `just doc_api get /items`, it prints its schemas too, which is the quickest way to
  hand it to a coding agent.

#### Container privileges

Services run without root's powers, and only `docker-api` holds the Docker
socket, which gives root on the host. It forwards a few read requests from
`proxy` and `monitoring` and refuses the rest. Two limits: those reads include
the environment variables, so the passwords, of every container on the machine;
and containers share the host's kernel, so none of this replaces updates.

- `frontend` and `backend` run as you. To try a system package out:
  `docker compose exec -u root backend bash`, then `apt-get update && apt-get
  install <package>`. To keep it, add it to the `Dev.Dockerfile`.
- A new service starts with `<<: *locked-down`, or `<<: *dev-service` if it
  mounts source code. If it then fails with `Operation not permitted`, try the
  image's own user first (`user: nginx`), then `cap_add` the one it needs.
- `just dev_logs docker-api` shows the requests it refused.

#### Monitoring

`just dev_up` starts the base stack. `just dev_up-monitoring -d` adds Grafana at
`/monitoring`, also to a stack that is already running: requests, errors and
response times per service as the proxy sees them, CPU and memory of each
container, and the failed requests. `just dev_down` stops both.

Anyone who can reach the proxy can read it. To edit, log in as `admin` with
`GRAFANA_ADMIN_PASSWORD` from `.env`, then save the change in
`monitoring/dashboard.json`. It costs about 1 GB to download, 3 to 4 GB on disk,
500 MB of memory and 4% of one core at rest.

#### Software bill of materials

`just doc_sbom` lists everything the project depends on and saves it as
`sbom.cdx.json` ([CycloneDX](https://cyclonedx.org/), git-ignored):
npm packages (development ones included), GitHub Actions, container images,
dev-shell tools and the nixpkgs revisions. `just doc_sbom --list` prints every
entry. Each release carries the file as an asset; the published images also have
their own SBOM, which covers the operating system packages inside them.

### 3. Pull requests

- Fill in the template and link the issue with `Closes #NNN`. The PR title
  becomes the squash commit on `main`.
- 1 approval (plus code owners where set) and every thread resolved.
- Never merge another open PR's branch into yours when both target the same
  branch: land them separately, close one, or stack yours with
  `gh pr edit <yours> --base <other branch>`. The `pre-push`,
  `pre-merge-commit` and `pre-commit` hooks refuse it and print the `gh` commands (needs an
  authenticated `gh`; opt out with `git config hooks.preventShadowMerge false`).
- The ruleset requires a single check, `ci-required`, on a branch up to date
  with `main`. It aggregates the `ci.yml` jobs below; `conventional-title`
  runs too but is advisory.

| Check | Enforces | Reproduce locally |
| ----- | -------- | ----------------- |
| `conventional-title` (advisory) | PR title (and a lone commit) is a Conventional Commit | — edit the title, it re-runs |
| `ci-required` ← `devshell` | the flake evaluates | `nix flake check --no-build` |
| `ci-required` ← `devshell-cache` | the Nix store cache restores, when `setup-devshell` changes | — |
| `ci-required` ← `node` | each Node.js service lints, tests and builds | `npm run lint && npm test` in its folder |
| `ci-required` ← `lint` | hadolint on every Dockerfile | `hadolint <file>` |
| `ci-required` ← `lint` | compose file resolves | `docker compose config -q` |
| `ci-required` ← `lint` | workflows lint clean and pass the security audit | `just test_lint-workflows` |
| `ci-required` ← `lint` | no Critical/High and fewer than 5 Moderate+Low advisories | bump the dependency |
| `ci-required` ← `lint` | the tooling's own tests (`tests/`) | `just test_tooling` |
| `ci-required` ← `stack` | the stack boots and every route answers | `just dev_up -d && just dev_logs` |
| `ci-sast-required` (opt-in) | no CodeQL error; SonarQube gate passes | see [`.sast/README.md`](.sast/README.md) |

GitHub bills each job of a **private** repository by the full minute, so an
11-second job costs a minute. Add a short check as a step of the `lint` job,
with `if: ${{ !cancelled() && … }}` so it runs even when another step failed.
Give a check its own job only when it is long or needs isolation.

Before opening: issue linked, PR title a Conventional Commit, branch rebased, `just test_lint-workflows` run if you
touched `.github/`, tests and docs updated, [docs/issues.md](docs/issues.md)
up to date. Saying whether AI generated part of it is optional, but be honest
if you do.

#### Automated pull requests

A PR counts as automated when its author is on the list in the workflow that
exempts it, currently only `dependabot[bot]`. Branch names and labels are not
used: anyone can imitate them. Such PRs skip the auto-draft and have no issue to
link; they still need green checks and a review.

### 4. Releases

Never by hand. release-please keeps a Release PR open with the next version
and changelog; merging it tags the release (no `v` prefix), and
`release-to-ghcr.yml` publishes signed images.

## Tools in the dev shell

`just`, `actionlint` + `shellcheck`, `zizmor`
(same version as CI), `check-jsonschema`, `pin-github-action` (pins `uses:` to
commit SHAs), `syft` and `jq`.

## Troubleshooting

**Stack not working?** Run `just other_compose-diagnostic` first. It checks the
container tool, `.env`, the compose file, each container's state, health and
logs, the host ports, Traefik's routes and the disk, then lists what looks
wrong in plain words. The full report (logs and state) is saved as
`.compose-diagnostic-<time>.md` (git-ignored) with `.env` values and other
credentials masked: skim it, then attach it to your bug issue or send it to
the DevOps team.

Record every incident under [`docs/troubleshooting/`](docs/troubleshooting/),
in a subfolder per area, one Markdown file per incident:

```
docs/troubleshooting/
├── docker/port-already-in-use.md
├── ci/stack-job-timeout.md
└── backend/prisma-openssl-missing.md
```

Each file names the **Error** (what was observed), its **Occurrences**
(dates, environment), the **Cause** and the **Solution**, written for someone
who wasn't there. Same cause as an existing entry? Add an occurrence to it
instead of a new file; link related entries by relative path. Example:

```markdown
# Port 3000 already in use when starting the stack

**Error:** `just dev_up` fails with `Bind for 127.0.0.1:3000 failed: port is already allocated`.

**Occurrences:** 2026-01-01 (Linux, two projects made from the template).

**Cause:** another stack already publishes the proxy on port 3000.

**Solution:** stop it with `just dev_down` in its folder, or set another
`PROXY_PORT` in `.env`.
```
