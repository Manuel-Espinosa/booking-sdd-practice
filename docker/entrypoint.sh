#!/bin/sh
set -e

# Migraciones automáticas (Principio IV de la constitución: docker compose up
# debe dejar la app funcional sin pasos manuales adicionales).
uv run manage.py migrate --noinput

exec uv run manage.py runserver 0.0.0.0:8000
