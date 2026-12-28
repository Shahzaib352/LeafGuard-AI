#!/usr/bin/env bash
# LeafGuard AI - first-time server setup on Ubuntu 24.04 (AWS EC2).
# Run once on the server:   bash setup.sh
# It asks a few questions, then installs and starts everything.
set -euo pipefail

APP_DIR=/opt/leafguard
REPO_URL=https://github.com/Shahzaib352/LeafGuard-AI.git
BRANCH=main

echo "== LeafGuard AI server setup =="
read -rp "Domain name (for example leafguard.duckdns.org): " DOMAIN
read -rp "Your email (for the HTTPS certificate notices): " CERT_EMAIL
read -rp "Project Gmail address that sends app emails: " GMAIL_USER
read -rsp "Gmail app password (16 letters, input hidden): " GMAIL_PASS; echo
GMAIL_PASS=${GMAIL_PASS// /}

echo "== 1/8 Swap memory (helps the small server build the app) =="
if [ ! -f /swapfile ]; then
  sudo fallocate -l 2G /swapfile && sudo chmod 600 /swapfile
  sudo mkswap /swapfile && sudo swapon /swapfile
  echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab >/dev/null
fi

echo "== 2/8 System packages =="
sudo apt-get update -y
sudo apt-get install -y python3-venv python3-dev build-essential libpq-dev git \
  postgresql nginx certbot python3-certbot-nginx curl
if ! command -v node >/dev/null || [ "$(node -v | cut -c2- | cut -d. -f1)" -lt 22 ]; then
  curl -fsSL https://deb.nodesource.com/setup_22.x | sudo -E bash -
  sudo apt-get install -y nodejs
fi

echo "== 3/8 Get the code =="
sudo mkdir -p "$APP_DIR" && sudo chown "$USER":"$USER" "$APP_DIR"
if [ ! -d "$APP_DIR/.git" ]; then git clone -b "$BRANCH" "$REPO_URL" "$APP_DIR"; fi
cd "$APP_DIR" && git pull

echo "== 4/8 Database (PostgreSQL) =="
DB_PASS=$(openssl rand -hex 16)
sudo -u postgres psql -tc "SELECT 1 FROM pg_roles WHERE rolname='leafguard'" | grep -q 1 \
  && sudo -u postgres psql -c "ALTER USER leafguard WITH PASSWORD '$DB_PASS';" \
  || sudo -u postgres psql -c "CREATE USER leafguard WITH PASSWORD '$DB_PASS';"
sudo -u postgres psql -tc "SELECT 1 FROM pg_database WHERE datname='leafguard'" | grep -q 1 \
  || sudo -u postgres psql -c "CREATE DATABASE leafguard OWNER leafguard;"

echo "== 5/8 Backend settings and packages =="
cat > "$APP_DIR/backend/.env" <<ENV
DJANGO_DEBUG=False
DJANGO_SECRET_KEY=$(openssl rand -hex 32)
DJANGO_ALLOWED_HOSTS=$DOMAIN
DJANGO_CSRF_TRUSTED_ORIGINS=https://$DOMAIN
DJANGO_CORS_ALLOWED_ORIGINS=https://$DOMAIN
FRONTEND_URL=https://$DOMAIN
DJANGO_NUM_PROXIES=1
DB_NAME=leafguard
DB_USER=leafguard
DB_PASSWORD=$DB_PASS
DJANGO_EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST_USER=$GMAIL_USER
EMAIL_HOST_PASSWORD=$GMAIL_PASS
DJANGO_DEFAULT_FROM_EMAIL=LeafGuard AI <$GMAIL_USER>
ENV
chmod 600 "$APP_DIR/backend/.env"
cd "$APP_DIR/backend"
python3 -m venv .venv
.venv/bin/pip install --upgrade pip -q
.venv/bin/pip install -r requirements.txt -q
.venv/bin/python manage.py migrate --noinput
.venv/bin/python manage.py collectstatic --noinput -v0
mkdir -p media

echo "== 6/8 Build the website =="
cd "$APP_DIR/frontend" && npm ci --no-audit --no-fund && npm run build

echo "== 7/8 Start the app (Gunicorn + Nginx) =="
sudo sed "s#__USER__#$USER#g; s#__APP_DIR__#$APP_DIR#g" "$APP_DIR/deploy/leafguard.service" \
  | sudo tee /etc/systemd/system/leafguard.service >/dev/null
sudo sed "s#__DOMAIN__#$DOMAIN#g; s#__APP_DIR__#$APP_DIR#g" "$APP_DIR/deploy/nginx.conf" \
  | sudo tee /etc/nginx/sites-available/leafguard >/dev/null
sudo ln -sf /etc/nginx/sites-available/leafguard /etc/nginx/sites-enabled/leafguard
sudo rm -f /etc/nginx/sites-enabled/default
sudo chmod o+x /home/"$USER" 2>/dev/null || true
sudo systemctl daemon-reload
sudo systemctl enable --now leafguard
sudo nginx -t && sudo systemctl reload nginx

echo "== Hourly clean-up of never-verified accounts =="
( crontab -l 2>/dev/null | grep -v cleanup_unverified || true; \
  echo "0 * * * * cd $APP_DIR/backend && .venv/bin/python manage.py cleanup_unverified >> /tmp/leafguard-cleanup.log 2>&1" ) | crontab -

echo "== 8/8 HTTPS certificate (Let's Encrypt) =="
sudo certbot --nginx -d "$DOMAIN" --non-interactive --agree-tos -m "$CERT_EMAIL" --redirect

echo
echo "Done. Now create your admin account:"
echo "  cd $APP_DIR/backend && .venv/bin/python manage.py createsuperuser"
echo "Then open https://$DOMAIN"
