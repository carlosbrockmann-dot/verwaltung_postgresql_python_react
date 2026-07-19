#!/usr/bin/env bash
# Auf der EC2: nach Upload mit update_to_aws.ps1 (wird von dort meist per SSH gestartet).
# Aktualisiert Dependencies, Migrationen und startet die App neu.

set -euo pipefail
cd "$(dirname "$0")/backend"

if [[ ! -d .venv ]]; then
  echo "Kein .venv – bitte zuerst ./deploy_on_aws.sh ausführen." >&2
  exit 1
fi

source .venv/bin/activate
pip install -r requirements.txt

export APP_ENV=production
alembic upgrade head

if systemctl is-active --quiet verwaltung-api 2>/dev/null; then
  sudo systemctl restart verwaltung-api
  echo "systemd-Dienst verwaltung-api neu gestartet."
else
  pkill -f "uvicorn app.main:app" 2>/dev/null || true
  nohup uvicorn app.main:app --host 0.0.0.0 --port 8000 >/tmp/verwaltung-api.log 2>&1 &
  echo "uvicorn neu gestartet (Log: /tmp/verwaltung-api.log)."
fi

echo "Update fertig."
