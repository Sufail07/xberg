# Xberg backend image. Build context is the project root (D:\trade-journal),
# so the importable `xberg` package and all manifests are available.
FROM python:3.11-slim AS base

# - PYTHONDONTWRITEBYTECODE: no .pyc clutter
# - PYTHONUNBUFFERED: logs flush immediately (important behind Docker)
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

# System deps: libpq for psycopg, build tools for argon2-cffi wheels.
RUN apt-get update \
    && apt-get install -y --no-install-recommends build-essential libpq-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install dependencies first (cached layer) using only the manifest.
COPY pyproject.toml requirements.txt README.md ./
RUN pip install -r requirements.txt

# Copy the package and migration assets, then install the project itself.
COPY xberg ./xberg
COPY migrations ./migrations
COPY alembic.ini ./alembic.ini
RUN pip install --no-deps -e .

# Non-root runtime user.
RUN useradd --create-home --uid 10001 appuser
USER appuser

EXPOSE 8000

# Default command runs the API; compose overrides it for the worker/beat.
CMD ["uvicorn", "xberg.main:app", "--host", "0.0.0.0", "--port", "8000"]
