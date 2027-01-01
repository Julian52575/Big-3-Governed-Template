<!-- `./adopt.py --rename` points the badge at your repository. -->
[![CI](https://github.com/Julian52575/Big-3-Governed-Template/actions/workflows/ci.yml/badge.svg)](https://github.com/Julian52575/Big-3-Governed-Template/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![Use this template](https://img.shields.io/badge/use%20this-template-2ea44f)](https://github.com/Julian52575/Big-3-Governed-Template/generate)
[![Conventional Commits](https://img.shields.io/badge/Conventional%20Commits-1.0.0-yellow)](https://www.conventionalcommits.org)
[![OpenSSF Scorecard](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2FJulian52575%2FBig-3-Governed-Template%2Fmain%2F.readme-badges%2Fscorecard-badge.json)](.readme-badges/scorecard-results.json)


# Big 3: Nix + Just + Docker

<img width="150" height="187" alt="Big3NixPodJust" src="https://github.com/user-attachments/assets/0044d938-f98a-44a2-9057-2fa8246e9a1a" />

> Looking for the project itself? Go to **[Your project](#your-project)**.
> Making your own from this template? That part is the one to edit, and this one the one to delete.

A GitHub **template repository**: install Nix, clone, and you get a
multi-service dev environment that is identical on every Linux or macOS
machine — plus hardened CI, automation tools and repository governance out of the box.
Windows users, unfortunately, do not have access to nix ~~unless using WSL~~, but docker, just and the github tools work "just" 😉 fine!

Have you ever heard of _["yak shaving"](https://en.wiktionary.org/wiki/yak_shaving)_ or _["when you're up to your neck in alligators, it's hard to remember that your initial objective was to drain the swamp"](https://en.wiktionary.org/wiki/when_you%27re_up_to_your_neck_in_alligators,_it%27s_hard_to_remember_that_your_initial_objective_was_to_drain_the_swamp#English)_?
Here is an example, courtesy of Hal:

<img width="240" height="180" alt="Hal changes a lightbulb" src="./docs/yak_shaving_example.gif" />

**Most developers hate DevOpsing and testing, let this template do it for you!**

## What you get

📈 **Time-to-market**: working time is spent on the app, not around it.

- One command to enter the same toolbox everywhere (`nix develop`), one to start the stack (`just dev_up -d`).
- Frontend, backend, database and proxy already talk to each other, with hot reload.
- Common commands have a name: run `just` to see them all.
- A broken stack explains itself: `just other_compose-diagnostic` says what looks wrong in plain words.
- Generated API reference, in the browser (`/swagger`) and in the terminal (`just doc_api`).
- Versions, changelog and container images are released by merging one pull request.

🔒 **Cybersecurity**: the supply chain is pinned, scanned and signed.

- Tools pinned by hash, GitHub Actions by commit, npm packages by lockfile; Dependabot proposes the updates.
- Every pull request is scanned: dependencies (osv-scanner), code (CodeQL, Semgrep, optionally SonarQube), workflows (zizmor).
- Published images carry an SBOM and provenance, and are signed with cosign; `just doc_sbom` lists everything the project depends on.
- Containers run without root's powers, behind a filter for the Docker socket, and are published on `127.0.0.1` only; secrets are generated locally and never committed.
- Weekly [OpenSSF Scorecard](https://scorecard.dev/).

🥗 **Frictionless governance**: the rules are checked by machines, and you can check them first.

- Issue forms, pull request template, branch rulesets and labels, applied by one script.
- Conventional Commits, signed and signed off, verified by git hooks before you push.
- One required check, `ci-required`; most of what it covers runs locally with a `just test_…` command.
- Code of conduct, security policy and contributing guide included.

🔭 **Observability**: see what the services are doing.

- Optional Grafana at `/monitoring`, started with `just dev_up-monitoring -d`: requests, errors and response times per service, CPU and memory per container, failed requests.

🤓 **Shared knowledge**: everyone starts equal, AI agents included.

- Code, configuration, dependencies and knowledge live in this one repository.
- `AGENTS.md` gives coding agents the rules; a glossary, an incident log and a list of small issues keep what people learn.
- External guidelines are kept up to date, like Google Chrome's modern web guidance.

🤑 **Free**: steal my professional-level hard work for free! [MIT](./LICENSE), keeping the copyright notice.

## Make it yours

Click **Use this template**, then run `./adopt.py` and follow
**[README-ADOPT.md](./README-ADOPT.md)**: a script does most of the work, and a
coding agent can guide you through it.

Built from [Big-3-Governed-Template](https://github.com/Julian52575/Big-3-Governed-Template) by Julian Bottiglione. <!-- template-credit -->

# Your project

<!--
  Edit from here. Every section is written to stay true if you leave it as it
  is, so start with the TLDR and come back for the rest.
  Links: `./path` for files of this repository. GitHub pages such as releases
  need `../../releases` instead (it only works on GitHub).
-->

## TLDR

<!-- What it is, how it is used, the philosophy behind it. Only what users must know. -->

A web application with a React frontend, an Express API and a PostgreSQL
database, behind a single entry point. It starts as a working example to build on.

## Release

<!-- Simple users stop reading here: tell them how to install the app. -->

Get the [latest release](../../releases/latest). Each one publishes a signed
container image per service, listed under the repository's *Packages*;
what changed is in the release notes.

## Architecture

<!-- Simple and visual. Be proud of it if it makes the application better! -->

```mermaid
flowchart LR
    USER(["Browser"]) --> PROXY["proxy<br/>Traefik, :3000"]
    PROXY -- "/" --> FRONT["frontend<br/>React + Vite"]
    PROXY -- "/api" --> BACK["backend<br/>Express + Prisma"]
    BACK --> DB[("db<br/>PostgreSQL")]
    PROXY -. "/swagger" .-> SWAGGER["swagger<br/>API reference"]
    PROXY -. "/monitoring" .-> MON["monitoring<br/>Grafana"]
```

Everything goes through the proxy, so the browser sees one address and no
service is exposed by accident. A new service needs two labels in
`docker-compose.yml` to be routed. Dotted lines are development tools.

## Quick start for collaborators

The rules and the complete reference are in **[CONTRIBUTING.md](./CONTRIBUTING.md)**.

```bash
nix develop      # enter the dev shell (the first run downloads the tools)
just dev_up -d   # start the stack, then open http://localhost:3000
```

### Requirements

<!-- Steps specific to this project (an SDK, a licence key) go here. Keep it to one screen. -->

| System | Install |
| ------ | ------- |
| Linux, or Windows with [WSL 2](https://learn.microsoft.com/windows/wsl/install) | [Nix](https://install.determinate.systems/) and [Docker Engine](https://docs.docker.com/engine/install/), usable [without sudo](https://docs.docker.com/engine/install/linux-postinstall/); in WSL, Docker Desktop works too. In WSL, keep the repository in the Linux filesystem (`~/…`). |
| macOS | [Nix](https://install.determinate.systems/) and [Docker Desktop](https://docs.docker.com/desktop/setup/install/mac-install/) |
| Windows without WSL | [Git for Windows](https://gitforwindows.org/), [just](https://just.systems/man/en/packages.html), and [Docker Desktop](https://docs.docker.com/desktop/setup/install/windows-install/) |

Without Nix, [docs/DEV-SHELL.md](./docs/DEV-SHELL.md) gives the command behind
each step of the shell. Optional: [direnv](https://direnv.net/) loads the shell
when you `cd` into the folder.

### Just recipes

| Command | Purpose |
| ------- | ------- |
| `just` | list every command |
| `just dev_up -d` / `just dev_down` | start / stop the stack (data is kept) |
| `just dev_up-monitoring -d` | start the stack with Grafana at `/monitoring`, or add it to a running one |
| `just dev_logs [service]` | follow the logs |
| `just dev_sh <service>` | open a shell in a service |
| `just dev_rebuild <service>` | rebuild a service, after changing its dependencies |
| `just other_compose-diagnostic` | explain what is wrong with the stack |

There are more, for the database, the API and the checks: run `just`, or read the
[justfile](./justfile).

### Layout

```
frontend/, backend/        the application
docker-compose.yml         the services and how they are routed
justfile                   the project's commands
flake.nix, nix/            the dev shell, one file per pinned tool
docs/                      glossary, resources, incident log
.github/workflows/         CI and releases
```

### Configuration

The dev shell creates `.env` from [`.env.example`](./.env.example), which
describes every variable, and generates the secrets (`change-me-…`).

| File | Variable | Purpose |
| ---- | -------- | ------- |
| `.env` | `PROXY_PORT`, `PROXY_DASHBOARD_PORT` | ports of the application and of Traefik's dashboard |
| `.env` | `PROXY_BIND` | `0.0.0.0` shares the application on your network; default: this machine only |
| `.env` | `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` | database access, also used to build the backend's `DATABASE_URL` |
| `.env` | `GRAFANA_ADMIN_PASSWORD` | `admin` login of `/monitoring`, only needed to edit dashboards |
| `.env` | `DOCKER_SOCK` | Docker's socket, when it is not `/var/run/docker.sock` |
| `.env` | `DEV_UID`, `DEV_GID` | user the frontend and backend containers run as; default: you |

The secrets and variables of GitHub Actions are in
[.github/workflows/README.md](./.github/workflows/README.md#secrets-and-variables).

## Going further

- [Glossary](./docs/GLOSSARY.md): the project's vocabulary, also `just doc_glossary <term>`
- [Resources](./docs/RESOURCES.md): external references
- [The dev shell](./docs/DEV-SHELL.md): what it does, step by step
- [Workflows](./.github/workflows/README.md): what CI runs, its secrets and its cost
- [Static analysis](./.sast/README.md) and the [security policy](./SECURITY.md)

## Maintainers

<!-- Who to talk to, and how. -->

See the [contributors](../../graphs/contributors). For a question or a bug,
[open an issue](../../issues/new/choose).

## AI usage disclosure

<!-- Your stance on using AI in the project. -->

Parts of this repository were generated with AI assistants. Those commits carry
a `Co-Authored-By:` trailer naming the assistant, and a pull request can say
whether AI generated part of it.

## License

See [LICENSE](./LICENSE).
