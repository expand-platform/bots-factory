---
name: oci-push
description: Deploy the bots-factory codebase to an OCI VM with ACTIVE_BOT=sport-home-bot. Use when pushing or rolling this bot onto Oracle Cloud Infrastructure. Reference files under resources/ are a Django + PostgreSQL app — adapt them, do not copy them. Do not use make up-freelance.
---

# OCI push

Ship this repo to an OCI VM so the container runs `sport-home-bot`. A local Makefile builds the image, pushes it to a registry, and rolls it on over SSH.

`make up-freelance` is the FreelanceHunt bot on Railway project `freelance-bot`. This deploy does not call it, does not stop that service, and does not read its variables or its Mongo.

Production data for this bot is the MongoDB service on Railway project `Sport-home bot` (`3bec8e0a-cf93-45be-b47d-473981fdb66c`, environment `production` `d884b956-7c8b-4fe7-86b8-58efc1a70caa`). Services: `sport-home-bot` `1ca03059-326b-450c-af75-0139c046f7ca`, `MongoDB` `81efd37f-fe89-451d-8b23-f77d1450984d`, `FastAPI` `b7b962db-e6f5-407e-85d7-5a4c67e62cff`. Export that database and import it on the VM. The developer `.env` points at Atlas (`expand-platform.q2cpu.mongodb.net`, database `zelart-parser`) and is not the dump source.

`resources/` is a working deploy of a different app (Django, Gunicorn, Postgres, nginx, `codelevels.net`). Use it as the shape of the push. Do not copy its stack, host, domain, or secrets.

Do not change bot behavior. Do not copy the developer `.env` onto the VM.

## What the container runs

- Entry: `PYTHONPATH=src python src/main.py` with `ACTIVE_BOT=sport-home-bot`. That imports `src/bots/sport_home_bot/main.py`, which calls `start_bot()`.
- Process: Telegram long-polling (`infinity_polling`). Production and development both poll; `ENVIRONMENT=production` selects the production Google Sheet and the production fallback chat. There is no HTTP server and no `/health`.
- Data: Mongo. `DATABASE_TOKEN` is the URI (`MongoClient`). `DATABASE_NAME` is the database. Collections the bot uses include `products`, `csv_products`, `config` (parse time), `stats`. On the VM the URI points at the compose Mongo, and `DATABASE_NAME` is the name restored from Railway.
- Shop access: `LOGIN` and `PASSWORD` for the PrestaShop parser. The CSV parser reads a Google Sheet.
- Python pin: `.python-version` `3.13.15`. Image installs `requirements.txt`. Refresh that file from Poetry before building (`poetry export -f requirements.txt --output requirements.txt --without-hashes`).
- One token, one poller. Do not start a second `sport-home-bot` process with the same `BOT_TOKEN`.

## What the reference actually does

Local machine drives the VM. The VM does not build the app.

| Step | Reference target | What it does |
|------|------------------|--------------|
| `ssh` | `ubuntu@<host>` with `~/.ssh/...key` | Shell on the VM |
| `vm-bootstrap` | once | Docker, compose v2, iptables-persistent. Also nginx and certbot — those are for the website |
| `vm-sync` | every env/compose change | Copy `docker-compose.prod.yml`, `.env.prod` → `/srv/.../.env` mode 600, `deploy/oci/` |
| `vm-deploy` | every release | `docker compose pull` the app image, recreate that container, prune |
| `railway-dump` | once, before cutover | `pg_dump` of the reference Postgres into `backup/db/railway/` |
| `server-db-restore` | once | `scp` that file and `pg_restore` into the VM database |
| Image | `ghcr.io/expand-platform/code-levels-railway` | Compose variable is named `OCIR_IMAGE`. The value in the sample is GHCR, not OCIR |
| DB | `postgres` sidecar, volume, no host port | App gets `PGHOST=db` |
| Edge | host nginx → `127.0.0.1:8000`, Let's Encrypt | Public site |
| Firewall | SSH from an admin CIDR; 80 and 443 open; else DROP | Output stays open |

The sample VM (`138.3.246.72`, `/srv/codelevels-oracle`, `codelevels.net`, the key path, the GitHub runner) belongs to that app. Do not point this bot at it.

`resources/.env.prod` holds live credentials for that app. Never copy those values, never commit the file, never print it. This repo's env shape is `deploy/oci/env.example`. Fill `.env.prod` from that file.

## Target

One new Ubuntu VM. Docker compose project `sport-home-bot` in `/srv/sport-home-bot`. The image is this monorepo. Env selects the bot.

| Piece | Choice |
|-------|--------|
| `bot` | Image pulled by tag. `restart: unless-stopped`. Env file `/srv/sport-home-bot/.env`. `TZ=Europe/Kyiv`, `PYTHONPATH=src`, `ENVIRONMENT=production`, `ACTIVE_BOT=sport-home-bot`. No host port. Healthy means the polling process stays up |
| `mongo` | `mongo:7`, volume, no host port. Healthcheck before the bot starts. `DATABASE_TOKEN` is `mongodb://<user>:<pass>@mongo:27017/?authSource=admin` |
| Edge | None. No nginx, no domain, no certbot, no ports 80/443, no `/health` probe |
| Firewall | SSH from the admin CIDR only. Drop other inbound. Leave outbound open (Telegram, Google Sheets, the shop) |
| Registry | GHCR, same as the reference that already works. Tag the git sha and `latest`. Deploy the sha |
| Arch | Match the VM. Ampere is `linux/arm64`. This machine is Windows amd64, so build with `docker buildx build --platform <arch>` |
| Push | `make image` then `make vm-deploy` |

Dropped from the reference: Postgres, `libpq`, Gunicorn, `manage.py`, migrate/collectstatic, `entrypoint.sh` work, static/media, R2, Google auth, Django settings, nginx, certbot, the self-hosted Actions runner, opening 80/443.

## Files in the repo

These are already adapted. Their copies under `resources/` were removed.

| File | Role |
|------|------|
| `Dockerfile` | `python:3.13-slim`, `pip install -r requirements.txt`. `entrypoint.sh` only execs the command. `CMD`: `python src/main.py` with `PYTHONPATH=src` |
| `entrypoint.sh` | `exec "$@"` |
| `.dockerignore` | Ignores `.agents/`, `.env`, `.env.*`, `backup/` |
| `docker-compose.yml` | Local Mongo + bot. `make docker-up` uses `.env.docker` |
| `docker-compose.prod.yml` | VM Mongo + bot. No published ports. Image from `OCIR_IMAGE`:`IMAGE_TAG` |
| `.env.docker` | Local compose defaults. Safe to commit |
| `.env.prod` | VM secrets. Gitignored. `make vm-sync` copies it to mode 600 |
| `deploy/oci/env.example` | Committed shape of `.env.prod` |
| `deploy/oci/iptables.rules` | SSH from `__ADMIN_CIDR__` only |
| `.gitattributes` | LF for compose, entrypoint, `deploy/oci/*` |
| `Makefile` | `image`, `ssh`, `vm-bootstrap`, `vm-sync`, `vm-firewall`, `vm-deploy`, `db-export`, `db-import`, `docker-up`, `docker-down`. `up-freelance` is unchanged |

`DATABASE_TOKEN` on the VM is set by compose from `MONGO_USER` and `MONGO_PASSWORD`. `MONGO_PASSWORD` must be URI-safe.

Makefile defaults until the VM exists: `VM_HOST=127.0.0.1`, `VM_USER=ubuntu`, `VM_KEY=$(HOME)/.ssh/sport-home-oracle.key`, `VM_CIDR=203.0.113.0/24`, `VM_APP=/srv/sport-home-bot`, `VM_ARCH=linux/amd64`, `IMAGE_NAME=ghcr.io/expand-platform/bots-factory`. Replace host, key, and CIDR before `ssh` or `vm-firewall`.

`vm-bootstrap` installs Docker, compose v2, and iptables-persistent. It does not install nginx or certbot.

Still only in `resources/` (Django site, not this bot): `Makefile`, `.gitignore`, `.gitattributes`, `.env`, `.env.prod`, `deploy/oci/nginx.conf`.

## Database move

Required. Same shape as `railway-dump` then `server-db-restore`, with `mongodump` / `mongorestore` instead of `pg_dump` / `pg_restore`.

`db-export` writes `backup/db/railway/sport-home-<stamp>.archive.gz`. Gitignore `backup/`. The archive is a copy of production data: do not commit it, and delete it from the VM after restore.

1. Stop Railway services `sport-home-bot` and `FastAPI` on project `Sport-home bot` so nothing writes during the dump. Leave service `MongoDB` running. Do not stop anything in project `freelance-bot`.
2. Read the Mongo URI from `railway variable list --project 3bec8e0a-cf93-45be-b47d-473981fdb66c --environment production --service MongoDB --json`. Use the public URI. A host ending in `railway.internal` is reachable only inside Railway; if that is the only URI, turn on public networking for that Mongo service or run `mongodump` through `railway ssh` on service `MongoDB`. Do not print the URI.
3. Read `DATABASE_NAME` from service `sport-home-bot` the same way. Dump that database:
   `docker run --rm -e MONGO_URL -v "$(pwd)/backup/db/railway:/dump" mongo:7 mongodump --uri="$MONGO_URL" --db="$DATABASE_NAME" --gzip --archive=/dump/sport-home-<stamp>.archive.gz`
4. On the VM, start only `mongo`. `db-import` copies the archive to `/tmp` and runs `mongorestore --gzip --archive --drop` inside the compose Mongo, authenticated as the VM Mongo user. `--drop` replaces collections on a fresh volume.
5. Compare collection counts with the Railway database. Then set the VM `DATABASE_NAME` to the restored name and point `DATABASE_TOKEN` at `mongo`. Remove the archive from the VM.

Start the OCI `bot` only after this restore. The Railway `sport-home-bot` service stays stopped so it does not poll with the same token.

## Order of work

Do not start step 1 until the blockers below are answered.

1. **Image.** Dockerfile, compose, entrypoint, and env files are already in the repo. Export `requirements.txt` from Poetry if it is stale. Fill `.env.prod` when the user sends the Railway env. Build for the VM arch. Smoke locally that the process stays up and logs `Bot launched` plus production mode, with `ACTIVE_BOT=sport-home-bot` and the compose Mongo. Do not use the developer `.env` as that env file.
2. **Makefile.** Targets are already in the Makefile. Registry login, then `make image` (buildx, push sha and latest). Set `VM_HOST`, `VM_KEY`, and `VM_CIDR` from the VM the user creates. Deploy pulls the image and starts the stack after Mongo is healthy.
3. **VM.** User creates the instance and security list (SSH from the admin CIDR; no 80/443). Agent bootstraps Docker and iptables, syncs compose and env, starts Mongo.
4. **Data.** `db-export` from Railway project `Sport-home bot`, then `db-import` into the VM Mongo. Confirm counts before the bot container starts.
5. **Smoke.** Container stays up, log shows the database connected and production mode, Telegram answers, and a known product or parse-time config is present. Then note in `.agents/skills/about/SKILL.md` that `sport_home_bot` production is this OCI VM. Leave the FreelanceHunt Railway notes as they are.

Rollback is stop the OCI `bot` container and start the Railway `sport-home-bot` service again. Do not run both.

## Blockers

Railway `variable list` for project `Sport-home bot` returned `Problem processing request` on 2026-10-21. Do not retry it until the user says Railway is answering again. The user will paste the production env instead. Do not write those values into the repo.

Ask for these keys from service `sport-home-bot`: `BOT_TOKEN`, `LOGIN`, `PASSWORD`, `SUPER_ADMIN_ID`, `ADMIN_IDS`, `DEFAULT_LANGUAGE`, `DATABASE_NAME`.

Ask for the public Mongo URI from service `MongoDB` (host must not be `railway.internal`). That URI is only for `db-export`. The VM `DATABASE_TOKEN` still points at the compose Mongo.

Also still needed before editing the repo:

- OCI VM: public IP, SSH key path, admin CIDR, shape (`amd64` or Ampere `arm64`).
- GHCR owner/name for the image, and that `docker login ghcr.io` works on this machine.

## Out of scope

`freelance_bot`, `make up-freelance`, the `freelance-bot` Railway project, FreelanceHunt env vars, deleting the Sport-home Railway project, a GitHub Actions runner, OCIR (unless GHCR is refused), nginx or a public URL, slimming the image, changing parse or notify behavior.
