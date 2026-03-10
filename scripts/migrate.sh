#!/usr/bin/env bash
# scripts/migrate.sh — Run Alembic migrations
# Usage: ./scripts/migrate.sh [upgrade|downgrade|revision]

set -euo pipefail

ACTION=${1:-upgrade}
cd "$(dirname "$0")/../backend"

case "$ACTION" in
  upgrade)
    echo "Running migrations: upgrade to head"
    alembic upgrade head
    ;;
  downgrade)
    echo "Running migrations: downgrade by 1"
    alembic downgrade -1
    ;;
  revision)
    MSG=${2:-"auto migration"}
    echo "Creating new migration: $MSG"
    alembic revision --autogenerate -m "$MSG"
    ;;
  *)
    echo "Usage: migrate.sh [upgrade|downgrade|revision <message>]"
    exit 1
    ;;
esac
