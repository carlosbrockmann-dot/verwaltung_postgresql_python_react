#!/usr/bin/env bash
# Auf der EC2: cd ~/verwaltung && ./deploy_on_aws.sh
# Erwartet: backend/ und frontend/dist/ (vom deploy_to_aws.ps1)
# Vorher backend/.env.production mit echter DATABASE_URL anlegen.

set -euo pipefail
cd "$(dirname "$0")/backend"

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

export APP_ENV=production
alembic upgrade head

echo "UI + API: http://0.0.0.0:8000/  |  Docs: /api/docs"
uvicorn app.main:app --host 0.0.0.0 --port 8000
