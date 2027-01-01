# Workflows

All workflows follow the same hardening: actions pinned to a commit SHA
(`# vX.Y.Z` comment, maintained with `pin-github-action`), least-privilege
`permissions:`, `timeout-minutes`, `step-security/harden-runner`,
`persist-credentials: false`, and no `${{ … }}` inside `run:`. Background:
[GitHub's security hardening guide](https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions).

| Workflow | Does |
| -------- | ---- |
| `ci.yml` | flake evaluation, one `lint` job for the short checks (see below), lint + test + build of each Node.js service, hadolint, compose check, actionlint, zizmor, [osv-scanner](https://google.github.io/osv-scanner/) dependency audit, boots the stack and calls every route; all gated by the single `ci-required` job |
| `ci-sast.yml` | [CodeQL](https://codeql.github.com/docs/) always, [SonarQube Cloud](https://docs.sonarsource.com/sonarqube-cloud/) when its token is set; see [`.sast/README.md`](../../.sast/README.md) |
| `check-conventional-commit-pr-title.yml` | PR title is a Conventional Commit (advisory, not required) |
| `openssf-scorecard.yml` | weekly [OpenSSF Scorecard](https://scorecard.dev/); results go to the `openssf-update` branch and an issue with a one-click PR link. The README badge reads the merged result from `main`. |
| `release-please.yml` | keeps a [release-please](https://github.com/googleapis/release-please) Release PR open; merging it tags and publishes the release |
| `release-to-ghcr.yml` | on release: builds each image, pushes to GHCR with SBOM + provenance, signs keyless with [cosign](https://docs.sigstore.dev/cosign/signing/overview/) |
| `make-pr-draft.yml` | opt-in (`MAKE_PR_DRAFT=true` variable): new PRs start as drafts |
| `notify-discord-review-requested.yml` | opt-in (`DISCORD_WEBHOOK_URL` secret): posts review requests to a Discord channel |

`.github/actions/setup-devshell` installs Nix and caches the store in the
GitHub Actions cache (no account needed). For a cache shared with your
machine, swap it for [Cachix](https://docs.cachix.org/continuous-integration-setup/github-actions).

## Secrets and variables

Set them under *Settings → Secrets and variables → Actions*, or with
`./adopt.py --gh-vars`, which asks for the missing ones.

| Name | Kind | Needed for | Scope | If unset |
| ---- | ---- | ---------- | ----- | -------- |
| `RELEASE_PLEASE_GITHUB_TOKEN` | secret, **required** | `release-please.yml` | fine-grained PAT or GitHub App token on this repo: *Contents* and *Pull requests* read/write | release-please fails; with the built-in token instead, releases would not trigger `release-to-ghcr.yml` |
| `SONARQUBE_TOKEN` | secret | `ci-sast.yml` SonarQube job | SonarQube Cloud analysis token | SonarQube is skipped; CodeQL and Semgrep still run |
| `SAST_REPORT_TOKEN` | secret | `ci-sast.yml` report commits on `main` | fine-grained PAT: *Contents* read/write; needs a ruleset bypass if `main` is protected | reports stay in the run summary only |
| `DISCORD_WEBHOOK_URL` | secret | `notify-discord-review-requested.yml` | a Discord channel webhook URL (*Channel settings → Integrations → Webhooks*, [docs](https://support.discord.com/hc/en-us/articles/228383668-Intro-to-Webhooks)) | no Discord notification; the job runs and skips its steps |
| `MAKE_PR_DRAFT` | variable | `make-pr-draft.yml` | `true` | new PRs are not turned into drafts |

`GITHUB_TOKEN` is provided by Actions; image pushes to GHCR and the Scorecard
workflow use it.

## Cost in a private repository

GitHub bills each job of a **private** repository by the full minute, rounded
up; public repositories pay nothing. Add a short check as a step of an existing
job (`lint` in `ci.yml`) rather than as a job: ten jobs of 10 seconds cost ten
minutes, one job of 100 seconds costs two.
