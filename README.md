# Verwaltung – FastAPI mit PostgreSQL (lokal / AWS RDS) und MongoDB

Interne Projektverwaltung: Geschäftsdaten in PostgreSQL, optionale Events/Logs in MongoDB.

## Architektur

```text
Benutzer (Browser)
        |
     Frontend (Vite)
        |
     FastAPI Backend
        |
   -------------------------------
   |                             |
PostgreSQL (lokal / AWS RDS)   MongoDB (Bonus)
Projekte / Items               Events / Aktivitäten
```

### SOLID (leichtgewichtig)

| Prinzip | Umsetzung |
|---|---|
| Single Responsibility | Router, Repository, Models, Schemas, EventService getrennt |
| Open/Closed | Neue Ressourcen über eigene Router/Repos erweiterbar |
| Dependency Inversion | DB-Session und Settings über FastAPI `Depends` / Config |

### Datenfluss

1. Frontend ruft `VITE_API_URL` auf (`/items`, `/events`).
2. FastAPI validiert mit Pydantic und persistiert über SQLAlchemy.
3. Schreibende Item-Operationen loggen zusätzlich ein Event in MongoDB (falls erreichbar).
4. In **development** zeigt `.env.development` auf lokale PostgreSQL; in **production** auf AWS RDS.

### Sicherheitskonzept

- Keine Passwörter/Keys im Quellcode – nur Umgebungsvariablen.
- CORS auf bekannte Frontend-Origins beschränkt.
- RDS: Security Group Port 5432 nur für erlaubte IPs (bzw. später VPC/private Subnets).
- MongoDB-Ausfälle blockieren die Geschäftsdaten-API nicht.

---

## Verzeichnisstruktur

```text
verwaltung/
├── backend/          # FastAPI, Alembic, SQLAlchemy, pymongo
├── frontend/         # Vite SPA
├── docs/             # AWS-Nachweise / Screenshots
├── README.md
└── README_AWS.md     # Manuelles Deployment nach AWS
```

---

## AWS RDS Dokumentation

**Manuelles Deployment (RDS + EC2 + S3/CloudFront):** siehe [README_AWS.md](README_AWS.md).

> **Hinweis:** Für den lokalen Pflichtpfad reicht PostgreSQL auf dem Rechner. RDS wird über `.env.production` angebunden. Ersetze Platzhalter und lege Nachweise (Screenshots) unter `docs/` ab.

### Empfohlene / dokumentierte Konfiguration

| Bereich | Beschreibung |
|---|---|
| AWS Region | z. B. `eu-central-1` (Frankfurt) |
| Datenbank Engine | PostgreSQL 16.x (oder kompatibel zu lokal 18) |
| RDS Instanz | z. B. `db.t4g.micro` (Übung) / `db.t3.micro` |
| Datenbankname | `verwaltung` |
| Benutzerverwaltung | eigener App-User (kein Master dauerhaft in der App) |
| Netzwerkzugriff | Security Group: Inbound TCP `5432` nur von deiner öffentlichen IP bzw. App-Server-SG |

### Security Group und Risiken

**Gewählte Übungsvariante:** öffentliche Erreichbarkeit von Port 5432, eingeschränkt auf deine IP.

**Warum:** Schneller Zugriff aus der lokalen FastAPI-Entwicklung ohne VPN/Bastion.

**Risiken öffentlicher Erreichbarkeit:**

- Brute-Force / Scanning auf Port 5432
- Credential-Leak = direkter DB-Zugriff aus dem Internet
- Keine Netzwerkisolation wie in Produktivumgebungen

**Produktive Lösung:**

- RDS in privaten Subnets
- Zugriff nur aus App-Subnet / Security Group der Compute-Instanz
- Optional: SSM/Bastion oder VPN für Admin-Zugriff
- Secrets Manager / Parameter Store statt Klartext-`.env` auf Servern
- SSL/`sslmode=require` in der Connection URL

### Verbindungskonzept

```env
DATABASE_URL=postgresql://app_user:********@<rds-endpoint>:5432/verwaltung
```

Backend lädt je nach `APP_ENV`:

- `APP_ENV=development` → `backend/.env.development` (lokal)
- `APP_ENV=production` → `backend/.env.production` (RDS)

---

## Installation

### Voraussetzungen

- Python 3.12+ (getestet mit 3.14)
- Node.js 20+
- PostgreSQL lokal (Dienst läuft)
- Optional: MongoDB lokal für Events

### 1. Lokale PostgreSQL vorbereiten

PowerShell (fragt nach dem `postgres`-Passwort):

```powershell
cd backend
.\scripts\setup_db.ps1
```

Alternativ manuell:

```powershell
& "C:\Program Files\PostgreSQL\18\bin\psql.exe" -U postgres -f backend\scripts\init_local_db.sql
```

Das erzeugt Role `verwaltung` / Passwort `verwaltung` und DB `verwaltung_dev`.

### 2. Backend

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:APP_ENV = "development"
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

API-Docs: http://127.0.0.1:8000/api/docs  
Health: http://127.0.0.1:8000/health

### 3. Frontend

```powershell
cd frontend
npm install
npm run dev
```

Öffnen: http://127.0.0.1:5173

### Umgebungsvariablen

**Backend** (`backend/.env.development` / `.env.production`):

| Variable | Bedeutung |
|---|---|
| `APP_ENV` | `development` oder `production` |
| `DATABASE_URL` | PostgreSQL Connection String |
| `MONGODB_URL` | MongoDB URI |
| `MONGODB_DB` | MongoDB Datenbankname |
| `CORS_ORIGINS` | Kommagetrennte Frontend-Origins |

**Frontend** (`frontend/.env.development` / `.env.production`):

| Variable | Bedeutung |
|---|---|
| `VITE_API_URL` | Basis-URL des Backends |
| `VITE_APP_ENV` | Anzeige der Umgebung |

---

## REST API

| Methode | Route | Funktion |
|---|---|---|
| POST | `/items` | Projekt speichern |
| GET | `/items` | alle Projekte |
| GET | `/items/{id}` | ein Projekt |
| DELETE | `/items/{id}` | Projekt löschen |
| POST | `/events` | Event speichern (MongoDB) |
| GET | `/events` | Events abrufen |
| GET | `/health` | Status |

Datenmodell `projects` / Payload:

- `name`, `owner`, `status` (`planned` \| `active` \| `on_hold` \| `done`)
- `id`, `created_at` (serverseitig)

### Migrationen

Alembic-Version `001_create_projects` legt Tabelle `projects` an.

```powershell
cd backend
$env:APP_ENV = "development"
alembic upgrade head
alembic history
```

---

## Bonus: MongoDB

- Collection: `events`
- Indizes: `timestamp`, `event`
- Verwendung: API-Logs / Aktivitäten bei Create/Delete sowie manuell über `/events`

### Warum PostgreSQL vs. MongoDB?

| PostgreSQL | MongoDB |
|---|---|
| strukturierte Projekte, feste Felder | flexible Event-Payloads |
| Integrität, Abfragen, Migrationen | hohe Schreibmengen, schema-flexibel |
| Transaktionen für Geschäftsdaten | Logs/Tracking ohne starres Schema |

---

## Testnachweis

Nach Start von Backend (+ optional MongoDB):

```powershell
# Health
Invoke-RestMethod http://127.0.0.1:8000/health

# Item anlegen
Invoke-RestMethod -Method POST http://127.0.0.1:8000/items `
  -ContentType "application/json" `
  -Body '{"name":"Demo Projekt","owner":"Carlos","status":"active"}'

# Items lesen
Invoke-RestMethod http://127.0.0.1:8000/items

# Events lesen
Invoke-RestMethod http://127.0.0.1:8000/events
```

Erwartet: `health.status = ok`, angelegtes Item in der Liste, bei laufendem MongoDB ein `item_created`-Event.

Screenshots der RDS-Konsole und erfolgreicher API-Calls bitte unter `docs/` ablegen (ohne Secrets).

---

## Abgabe-Checkliste

- [x] Quellcode Backend/Frontend
- [x] README (Architektur, AWS, Installation, Tests)
- [x] [README_AWS.md](README_AWS.md) (manuelles AWS-Deployment)
- [x] Alembic-Migrationen
- [x] OpenAPI unter `/api/docs`
- [ ] AWS-RDS-Screenshots in `docs/` (nach Provisionierung)
- [x] MongoDB-Erweiterung (Bonus)
- [x] Keine echten Passwords/Keys committen (nur Platzhalter in `.env.production`)
