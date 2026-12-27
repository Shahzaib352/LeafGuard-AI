#!/usr/bin/env bash
# LeafGuard AI - put the latest code from GitHub (main branch) live.
# Run on the server:   bash /opt/leafguard/deploy/update.sh
set -euo pipefail
APP_DIR=/opt/leafguard
cd "$APP_DIR" && git pull
cd backend
.venv/bin/pip install -r requirements.txt -q
.venv/bin/python manage.py migrate --noinput
.venv/bin/python manage.py collectstatic --noinput -v0
cd ../frontend && npm ci --no-audit --no-fund && npm run build
sudo systemctl restart leafguard
echo "Updated. The site is running the latest code."
