# Glossary

The shared names of this project. Use them as written in code, issues and docs.
Search with `just glossary <term>`, and add your project's own terms: one `###`
heading per term, then its definition.

### compose
The description of the services that run together, in `docker-compose.yml`.

### dev shell
The shell `nix develop` opens, with every tool at its pinned version.

### direnv
Enters the dev shell automatically when you `cd` into the repository.

### docker
A container engine. This project uses Podman, which reads the same Dockerfiles.

### flake
`flake.nix` and `flake.lock`: the Nix inputs and outputs, locked to exact versions.

### just
The command runner. Recipes live in the `justfile`; `just` alone lists them.

### nix
The package manager that provides the tools, identically on every machine.

### podman
The daemonless, rootless engine that builds and runs the containers.

### ruleset
The GitHub branch protection rules, kept in `.github/rulesets/`.

### traefik
The reverse proxy that routes requests to the services.
