# Glossary

The shared names of this project. Use them as written in code, issues and docs.
Search with `just glossary <term>`, and add your project's own terms: one `###`
heading per term under its topic, then its definition.

## Git

### git
The version control system. [Learn Git](https://git-scm.com/doc)

### issue
A tracked feature, bug or task. Pull requests close them.

### branch
A line of work started from `main`.

### commit
A recorded change. Here it follows
[Conventional Commits](https://www.conventionalcommits.org/), signed and signed off.

### rebase
Replaying a branch on top of a newer base, instead of merging the base into it.

### pull request
Or PR: a branch proposed for review before it reaches `main`.
[About pull requests](https://docs.github.com/en/pull-requests)

### PR stack
Pull requests based on one another, each reviewed alone and merged from the bottom up.

### squash merge
Merging a pull request as a single commit, titled after the PR.

### workflow
An automation GitHub Actions runs on events such as a push or a PR, in
`.github/workflows/`. [GitHub Actions](https://docs.github.com/en/actions)

### ruleset
The GitHub branch protection rules, kept in `.github/rulesets/`.

## Nix

### nix
The package manager that provides the tools, identically on every machine.
[Learn Nix](https://nix.dev/)

### flake
`flake.nix` and `flake.lock`: the Nix inputs and outputs, locked to exact versions.
[Flakes](https://nix.dev/concepts/flakes)

### dev shell
The shell `nix develop` opens, with every tool at its pinned version.

### direnv
Enters the dev shell automatically when you `cd` into the repository.
[direnv](https://direnv.net/)

## Just

### just
The command runner. `just` alone lists the recipes.
[Just manual](https://just.systems/man/en/)

### recipe
A named command in the `justfile`, run as `just <recipe>`.

## Docker

### docker
A container engine. [Get started](https://docs.docker.com/get-started/)

### podman
The daemonless, rootless engine used here; it reads the same Dockerfiles.
[Podman docs](https://docs.podman.io/)

### image
The packaged filesystem a container starts from, built from a Dockerfile.

### container
A running, isolated instance of an image.

### compose
The description of the services that run together, in `docker-compose.yml`.
[Compose](https://docs.docker.com/compose/)

## Traefik

### traefik
The reverse proxy that routes requests to the services.
[Traefik docs](https://doc.traefik.io/traefik/)

## Frontend

### frontend
The browser application, in `frontend/`.

### react
The library the frontend's interface is built with. [Learn React](https://react.dev/learn)

### vite
The frontend's development server and bundler. [Guide](https://vite.dev/guide/)

## Backend

### backend
The HTTP API, in `backend/`.

### express
The Node.js web framework of the backend. [Express](https://expressjs.com/)

### prisma
The database toolkit: schema, client and migrations. [Prisma docs](https://www.prisma.io/docs)

### migration
A versioned change to the database schema.
