#!/bin/sh
# entrypoint.sh — run Alembic migrations then start the server

set -e

if [ "${APP_ENV:-development}" != "demo" ]; then
    echo "Running database migrations..."
    python -m alembic upgrade head
fi

exec python -m uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-8000}"
