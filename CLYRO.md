# CLYRO.md

<!-- Schema version: 1 -->

Contract for [Clyro](https://clyro.cloud). Written by the `clyro-scan` skill from
a local read of this repository, so Clyro can skip its cloud scan on connect.
Regenerate with `/clyro-scan` after changing dependencies, settings, URLs, the
Dockerfile, or migrations.

## What this repo is

A single root-level Django 6.0 backend (`config` project, `core` app) serving a
JSON API over PostgreSQL. There is no frontend, no cache, no worker and no
object storage, so those sections are recorded as not detected rather than
guessed at.

| Component | Detected | Where it came from |
|---|---|---|
| Django backend | yes | `manage.py` and `requirements.txt` at the root |
| PostgreSQL | yes | `psycopg2-binary` in `requirements.txt` |
| Dockerfile | yes, committed | `./Dockerfile` |
| React frontend | no | no `package.json` anywhere in the tree |
| Redis cache | no | no `redis` or `django-redis` requirement |
| Celery worker | no | no `celery` requirement |
| S3 storage | no | no `boto3` plus `django-storages` pair |
| Existing IaC | no | no `terraform/`, `cdk/`, `cloudformation/` or `infrastructure/` |

```yaml
repository:
  is_monorepo: false
services:
  backend:
    detected: true
    framework: django
    path: .
    project_name: config
    wsgi_path: config.wsgi:application
    dockerfile_found: true
    dockerfile_generated: false
  frontend:
    detected: false
  worker:
    detected: false
    type: null
    scheduled: false
    broker: null
infrastructure:
  database:
    detected: true
    engine: postgres
    source: requirements.txt
  cache:
    detected: false
    engine: null
    source: null
  storage:
    detected: false
    type: null
    source: null
  queue:
    detected: false
    type: null
    source: null
existing_iac:
  found: false
  type: null
  path: null
```

## Environment variables

Four, all read in `config/settings.py`. Clyro supplies `DATABASE_URL` from the
database it provisions. `SECRET_KEY` is pure entropy with nothing external to
match, so Clyro mints its own at deploy time and never asks for it; a separate
local value was written to the gitignored `.env.clyro` so the app still runs on
this machine.

| Key | Classification | Note |
|---|---|---|
| `DATABASE_URL` | generated | Clyro injects the connection string |
| `SECRET_KEY` | user_secret (agent_generatable) | minted at deploy, not prompted for |
| `DEBUG` | optional | defaults to `False` in production |
| `ALLOWED_HOSTS` | optional | Clyro sets this to match the load balancer |

```yaml
env_vars:
  - key: DATABASE_URL
    source: config/settings.py
    context: "dj_database_url.config(default=..., env='DATABASE_URL')"
    classification: generated
    production_default: null
  - key: SECRET_KEY
    source: config/settings.py
    context: "SECRET_KEY = os.environ.get('SECRET_KEY', <insecure default, redacted>)"
    classification: user_secret
    production_default: null
    hint: agent_generatable
  - key: DEBUG
    source: config/settings.py
    context: "DEBUG = os.environ.get('DEBUG', 'True') == 'True'"
    classification: optional
    production_default: "False"
  - key: ALLOWED_HOSTS
    source: config/settings.py
    context: "ALLOWED_HOSTS = os.environ.get('ALLOWED_HOSTS', '*').split(',')"
    classification: optional
    production_default: null
```

## Compliance

Six checks applied, six passing. One of them, `dockerfile_registry`, failed on
the first pass and was fixed in this run.

| Check | Result |
|---|---|
| `database_url_env` | pass, settings read one `DATABASE_URL` through `dj-database-url` |
| `allowed_hosts_env` | pass, `ALLOWED_HOSTS` comes from the environment |
| `django_migrations` | pass, `core` has `0001_initial.py` creating `Note`, and `makemigrations --check` reports no drift |
| `health_endpoint` | pass, `config/urls.py` routes `health` to `core.views.health`, unauthenticated, returning 200 |
| `dockerfile_registry` | pass after fix, the base image now comes from the public ECR mirror instead of Docker Hub |
| `django_system_check` | pass, `manage.py check` exits 0 with no issues |

`manage.py check --deploy` additionally reports six hardening warnings
(`security.W004`, `W008`, `W009`, `W012`, `W016`, `W018`). These are warnings
rather than errors, so they do not block a deploy, and most resolve themselves
in production once `DEBUG` is false and a real `SECRET_KEY` is injected.

**Conditional / not-applicable checks**

| Check | Why it was skipped |
|---|---|
| `frontend_lockfile` | no React frontend in this repo, so there is no lockfile to require |
| `frontend_build_script` | no React frontend, so nothing runs `npm run build` |

```yaml
compliance_findings:
  - id: database_url_env
    title: Reads a single DATABASE_URL
    passed: true
    severity: blocker
    detail: config/settings.py builds DATABASES from dj_database_url.config(env='DATABASE_URL').
    fix_hint: null
  - id: allowed_hosts_env
    title: ALLOWED_HOSTS is read from the environment
    passed: true
    severity: warning
    detail: ALLOWED_HOSTS = os.environ.get('ALLOWED_HOSTS', '*').split(',') in config/settings.py.
    fix_hint: null
  - id: django_migrations
    title: Every app with models has a migration
    passed: true
    severity: blocker
    detail: core/migrations/0001_initial.py creates the Note model, and makemigrations --check reports no changes.
    fix_hint: null
  - id: health_endpoint
    title: Exposes a /health route
    passed: true
    severity: warning
    detail: config/urls.py maps path('health', views.health), which returns 200 with no authentication.
    fix_hint: null
  - id: dockerfile_registry
    title: Base image is not pulled anonymously from Docker Hub
    passed: true
    severity: warning
    detail: >-
      The Dockerfile pulled python:3.12-slim straight from Docker Hub, which
      rate-limits anonymous pulls and fails builds with a 429. Rewritten in this
      run to public.ecr.aws/docker/library/python:3.12-slim.
    fix_hint: null
  - id: django_system_check
    title: The app passes its own Django system checks
    passed: true
    severity: blocker
    detail: manage.py check exited 0 with "System check identified no issues (0 silenced)".
    fix_hint: null
```

## Status

```yaml
status: complete
block_reason: null
block_message: null
agent: "clyro-scan skill"
commit_sha: "adfd16f2e9bdd2c4ebbd225d751bda11340a6232"
scan_mode: fix
confidence: high
schema_version: 1
```
