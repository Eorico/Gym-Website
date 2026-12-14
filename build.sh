#!/usr/bin/env bash
# Build script for hosts such as Render: install, build CSS, collect static, migrate.
set -o errexit
pip install -r requirements.txt
if command -v npm >/dev/null 2>&1; then
  npm ci && npm run build
fi
python manage.py collectstatic --no-input
python manage.py migrate --no-input
# Create the admin account once, if ADMIN_USERNAME / ADMIN_PASSWORD are set on the host.
if [ -n "${ADMIN_PASSWORD:-}" ]; then
  python manage.py create_admin --if-missing
fi
