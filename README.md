# Xberg — Backend

Backend for **Xberg**, a trading-journal SaaS. FastAPI + async SQLAlchemy (Postgres) +
Celery/Redis, organised as a set of Domain-Driven Design modules (hexagonal:
`domain` / `application` / `infrastructure` / `presentation`).

> **Status: work in progress.** Core infrastructure and 8 feature modules are
> complete and API-wired (`auth`, `users`, `trades`, `trading_accounts`,
> `journal`, `analytics`, `csv_import`, `broker_sync`). The remaining modules
> have their database models defined but application/API layers are still stubs.
> See the "Roadmap" section below.

## Layout

```
trade-journal/            <- project root (install/run from here)
├── pyproject.toml        <- package + dependency manifest
├── requirements.txt      <- pip mirror of runtime deps
├── alembic.ini
├── .env.example
├── migrations/           <- Alembic (env.py imports the model registry)
└── xberg/                <- the importable package (all code uses `xberg.*` imports)
    ├── main.py           <- FastAPI app factory (`xberg.main:app`)
    ├── api/v1/           <- router aggregation
    ├── core/             <- config, security, database, logging, cache, email, storage
    ├── shared/           <- Base model, mixins, enums
    ├── modules/          <- feature modules
    └── workers/          <- Celery tasks
```

All code imports itself as the top-level package `xberg`, so the app must be
installed (or the project root put on `PYTHONPATH`) — you cannot run from inside
the `xberg/` directory.

## Prerequisites

- Python 3.11+
- PostgreSQL 14+
- Redis 6+ (cache + Celery broker/result backend)
- Optional: MinIO or S3 (screenshot/object storage), an SMTP sink such as
  Mailpit/MailHog on port 1025 for local email.

## Setup

```bash
# from the project root: D:\trade-journal
python -m venv .venv
.venv\Scripts\activate            # Windows PowerShell
# source .venv/bin/activate       # macOS/Linux

pip install -e ".[dev]"           # or: pip install -r requirements.txt

copy .env.example .env            # then edit secrets (see below)
```

Generate the two secrets that must not stay at their defaults:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"                     # SECRET_KEY
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"  # CREDENTIALS_ENCRYPTION_KEY
```

## Database migrations

`migrations/env.py` reads the database URL from `xberg.core.config.settings`
(no URL in `alembic.ini`) and imports the full model registry, so autogenerate
sees every table.

```bash
# create the initial migration (DB must be reachable)
alembic revision --autogenerate -m "initial schema"
# apply
alembic upgrade head
```

## Running

```bash
# API
uvicorn xberg.main:app --reload --host 0.0.0.0 --port 8000
#   docs:   http://localhost:8000/docs
#   health: http://localhost:8000/health

# Celery worker (broker sync tasks)
celery -A xberg.workers worker --loglevel=info

# Celery beat (periodic broker polling) — schedule is wired in a later step
celery -A xberg.workers beat --loglevel=info
```

## Roadmap (staged build)

The codebase is built in numbered steps; comments in the source mark what is
pending:

- **Fully implemented & API-wired:** auth, users, trades, trading_accounts,
  journal, analytics, csv_import, broker_sync.
- **Models only (no service/router yet):** settings, strategies, subscriptions,
  communities, calendar.
- **Models only / stubbed:** admin, ai, backtesting, notifications, reports.
- **Pending — "Step 11":** Celery beat schedule wiring in `xberg/workers/schedules`.
