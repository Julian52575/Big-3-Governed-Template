set dotenv-load := true
set shell := ["bash", "-eu", "-c"]
# Recipes also get their arguments as "$@", so quoted arguments stay intact.
set positional-arguments := true

# Every recipe goes through this: podman if installed (the nix shell provides
# it), else docker. IN_NIX_SHELL alone does not prove podman is there.
tool := `command -v podman >/dev/null && echo podman || echo docker`
compose-base := tool + " compose"
# Every recipe but dev_up selects the monitoring too, so stopping or cleaning
# never misses it.
compose := compose-base + " --profile monitoring"
# compose's own default: the directory name without special characters. Exported
# because podman-compose leaves it empty inside docker-compose.yml.
project := env("COMPOSE_PROJECT_NAME", replace_regex(lowercase(file_name(justfile_directory())), '[^a-z0-9_-]', ""))
export COMPOSE_PROJECT_NAME := project

# List available recipes
default:
    @just --list
    @echo -e "\nusing '{{tool}}' as a container tool."

#### Container

# Start the stack. Pass `-d` to detach (recommended: Ctrl-C on an attached podman-compose can leave processes behind).
dev_up *args:
    @echo "App: http://localhost:${PROXY_PORT:-3000} (through the proxy)"
    {{compose-base}} up {{args}}
    @echo "App: http://localhost:${PROXY_PORT:-3000} (through the proxy)"

# Like `just dev_up`, plus Grafana at /monitoring. Also adds it to a running stack.
dev_up-monitoring *args:
    @echo "Monitoring: http://localhost:${PROXY_PORT:-3000}/monitoring/"
    {{compose}} up {{args}}
    @echo "Monitoring: http://localhost:${PROXY_PORT:-3000}/monitoring/"

# Stop the stack, keeping volumes
dev_down *args:
    {{compose}} down {{args}}

# Stop the stack and delete its built images (`just dev_rm; just dev_up` = clean rebuild).
dev_rm *args:
    #!/usr/bin/env bash
    set -euo pipefail
    {{compose}} down --remove-orphans {{args}}
    {{tool}} images -q \
        --filter "reference={{project}}*" --filter "reference=localhost/{{project}}*" \
      | sort -u | xargs -r {{tool}} rmi -f || true

# Rebuild one service from scratch and recreate it, leaving the rest running: `just dev_rebuild backend`
dev_rebuild service:
    #!/usr/bin/env bash
    set -euo pipefail
    {{compose}} build --no-cache {{service}}
    # via the container tool: podman-compose has no `rm`
    {{tool}} ps -aq --filter "label=com.docker.compose.project.working_dir={{justfile_directory()}}" \
        --filter "label=com.docker.compose.service={{service}}" | xargs -r {{tool}} rm -f >/dev/null
    # a stale <service>-node-modules volume would hide the image's fresh dependencies
    {{tool}} volume rm -f "{{project}}_{{service}}-node-modules" >/dev/null 2>&1 || true
    {{compose}} up -d --no-deps {{service}}

# Like `just dev_rm`, but also delete named volumes -- wipes db data etc.
dev_nuke *args:
    #!/usr/bin/env bash
    set -euo pipefail
    # A checkout on main or a release tag is usually a deployment: refuse.
    # Override with NUKE_ANYWAY=1.
    if [[ -z "${NUKE_ANYWAY:-}" ]]; then
        branch="$(git rev-parse --abbrev-ref HEAD 2>/dev/null || true)"
        tag="$(git describe --tags --exact-match 2>/dev/null || true)"
        [[ "$branch" != "main" ]] || { echo "refusing to nuke on 'main' (NUKE_ANYWAY=1 to override)"; exit 1; }
        [[ -z "$tag" ]] || { echo "refusing to nuke on release tag '$tag' (NUKE_ANYWAY=1 to override)"; exit 1; }
    fi
    read -rp "⚠️  Delete containers, images AND volumes for this project? type 'yes': " c
    [[ "$c" == "yes" ]] || { echo "aborted"; exit 1; }
    just _pre-nuke
    {{compose}} down --volumes --remove-orphans {{args}}
    just dev_rm
    # catches volumes left by services no longer in the compose file
    {{tool}} volume prune --force --filter "label=com.docker.compose.project={{project}}"
    echo "done"

# (internal) hook run by `nuke` before anything is deleted
_pre-nuke:
    just dev_database-dump

# Show container status
dev_ps:
    {{compose}} ps

# Follow logs, optionally for one service: `just dev_logs frontend`
dev_logs *args:
    {{compose}} logs -f {{args}}

# Run a command in a running service container: `just dev_exec frontend ls`
dev_exec service *cmd:
    #!/usr/bin/env bash
    set -euo pipefail
    cid="$(just _cid {{service}})"
    [ -n "$cid" ] || { echo "no running container for service '{{service}}'"; exit 1; }
    ti=-i; [ -t 0 ] && ti=-ti
    shift # "$@" keeps each argument intact; {{cmd}} would re-split quoted ones
    exec {{tool}} exec $ti "$cid" "$@"

# Open an interactive shell in a service container: `just dev_sh frontend`
dev_sh service:
    #!/usr/bin/env bash
    set -euo pipefail
    cid="$(just _cid {{service}})"
    [ -n "$cid" ] || { echo "no running container for service '{{service}}'"; exit 1; }
    ti=-i; [ -t 0 ] && ti=-ti
    exec {{tool}} exec $ti "$cid" sh -c 'exec "$(command -v bash || command -v sh)"'

# Detach with Ctrl-C (non-tty services) or ctrl-p ctrl-q; the container keeps running.
# Attach this terminal to a running service's live stdio: `just dev_attach frontend`
dev_attach service:
    #!/usr/bin/env bash
    set -euo pipefail
    cid="$(just _cid {{service}})"
    [ -n "$cid" ] || { echo "no running container for service '{{service}}'"; exit 1; }
    exec {{tool}} attach --sig-proxy=false "$cid"

# (internal) print the container id for a compose service in this project
_cid service:
    @{{tool}} ps -q --filter "label=com.docker.compose.project.working_dir={{justfile_directory()}}" --filter "label=com.docker.compose.service={{service}}" | head -n1

# Diagnose the stack: prints what looks wrong; full report in .compose-diagnostic-<time>.md to share
other_compose-diagnostic:
    @python3 scripts/compose_diagnostic.py --tool {{tool}}

# Search the glossary; without a term, list every entry
doc_glossary *term:
    @python3 scripts/glossary.py "$@"

# List everything the project depends on and save it as sbom.cdx.json (CycloneDX)
doc_sbom *args:
    @python3 scripts/sbom.py --tool {{tool}} "$@"

#### SAST

# Run Semgrep (the rules CI uses); the report is saved in .sast/local/
test_sast:
    @python3 .sast/bin/semgrep.py scan --tool {{tool}}

# Print the last `just test_sast` report and whether it matches the worktree
test_sast-report:
    @python3 .sast/bin/semgrep.py show

# List the API's endpoints, or detail one: `just doc_api get /items`
doc_api *args:
    @python3 scripts/api.py "$@"

# Rebuild backend/openapi.json from the routes (the stack need not be running)
doc_api-generate:
    {{tool}} build -q -t {{project}}-openapi -f backend/Dev.Dockerfile backend
    {{tool}} run --rm -v "$PWD/backend/src:/app/src:ro,z" {{project}}-openapi node src/openapi.js > backend/openapi.json.tmp
    @# Written in place: the swagger container mounts this very file.
    cat backend/openapi.json.tmp > backend/openapi.json && rm backend/openapi.json.tmp

#### Lint

# Lint every workflow: syntax + shellcheck, security audit, schema
test_lint-workflows:
    actionlint
    zizmor .github/
    check-jsonschema --builtin-schema vendor.github-workflows .github/workflows/*.yml

#### Tests

# Test the tooling itself: scripts, compose file, workflows
test_tooling:
    python3 -m unittest discover -s tests -v

#### Database
# Postgres backup/restore in pg_dump's custom format (compressed, restorable
# with pg_restore) for the `db` service, using POSTGRES_USER / POSTGRES_DB
# from .env. `nuke` dumps first through `_pre-nuke`.

# Dump the database to db_backup_<timestamp>.dump
dev_database-dump:
    #!/usr/bin/env bash
    set -euo pipefail
    source <(just _ensure-db)
    # computed once, so the file written and the name printed always match
    out="db_backup_$(date +%Y%m%d_%H%M%S).dump"
    # via a temp file: a failed pg_dump must not leave an empty "backup"
    {{tool}} exec "$cid" pg_dump -U "${POSTGRES_USER}" -d "${POSTGRES_DB}" -Fc > "$out.part" \
        || { rm -f "$out.part"; exit 1; }
    mv "$out.part" "$out"
    echo "Dumped database into $out"

# Restore a dump, replacing what it contains: `just dev_database-pipe db_backup_x.dump`
dev_database-pipe file:
    #!/usr/bin/env bash
    set -euo pipefail
    [[ -f "{{file}}" ]] || { echo "{{file}} not found" >&2; exit 1; }
    source <(just _ensure-db)
    {{tool}} exec -i "$cid" pg_restore -U "${POSTGRES_USER}" -d "${POSTGRES_DB}" --clean --if-exists < "{{file}}"
    echo "Restored {{file}} into the database"

# (internal) start `db` if it is down, wait for it, and print `cid=<id>`.
# A db started here is stopped again when the calling recipe exits.
_ensure-db:
    #!/usr/bin/env bash
    set -euo pipefail
    cid="$(just _cid db)"
    if [[ -z "$cid" ]]; then
        echo "db is down -- starting it" >&2
        {{compose}} up -d db >&2
        for _ in $(seq 1 30); do
            cid="$(just _cid db)"
            [[ -n "$cid" ]] && {{tool}} exec "$cid" pg_isready -U "${POSTGRES_USER}" >/dev/null 2>&1 && break
            sleep 1
        done
        echo "trap '{{tool}} stop $cid >/dev/null || true' EXIT"
    fi
    [[ -n "$cid" ]] || { echo "could not find the db container" >&2; exit 1; }
    echo "cid=$cid"
