#!/bin/sh
# Arranque del backend en desarrollo (lo usa docker compose).
set -e

# Primer arranque: si todavía no hay migraciones iniciales, se generan.
# Después de generarlas hay que commitearlas al repo (git add backend/*/migrations).
for app in maestros administracion; do
  if ! ls "$app"/migrations/0*.py >/dev/null 2>&1; then
    echo ">> Generando migraciones iniciales de $app (commitealas al repo)"
    python manage.py makemigrations "$app"
  fi
done

python manage.py migrate --noinput
python manage.py seed_inicial
exec python manage.py runserver 0.0.0.0:8000
