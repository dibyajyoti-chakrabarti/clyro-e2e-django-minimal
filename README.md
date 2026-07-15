# clyro-e2e-django-minimal

A minimal Django + Postgres API, no frontend, no Celery/Redis worker — used as the "simple backend"
test fixture for Clyro's Step 4 IaC-generation e2e tests (single Django service + a database, the
smallest architecture shape Clyro supports).

- `GET /health` — health check
- `GET /notes`, `POST /notes` — a trivial CRUD resource backed by Postgres

Reads `DATABASE_URL`, `SECRET_KEY`, `ALLOWED_HOSTS`, `DEBUG` from the environment.
