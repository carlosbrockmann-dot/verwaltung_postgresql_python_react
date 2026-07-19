# Manuelles Deployment auf AWS

Schritt-für-Schritt-Anleitung, die Anwendung **ohne CI/CD** nach AWS zu bringen: zuerst RDS PostgreSQL, danach Backend (EC2) und Frontend (S3 + CloudFront).

Voraussetzungen: AWS-Konto, Region z. B. `eu-central-1`, Zugriff auf die AWS-Konsole.

### Ports (Security Groups)

| Dienst | Port | Wo freigeben | Quelle (Übung) |
|---|---:|---|---|
| PostgreSQL (RDS) | **5432** | Security Group der RDS-Instanz | deine IP + später SG der EC2 |
| SSH | **22** | Security Group der EC2 | deine IP |
| FastAPI / UI (uvicorn) | **8000** | Security Group der EC2 | `0.0.0.0/0` (Übung) oder nur deine IP |

**5432** ist der Standard-Port von PostgreSQL – den bei RDS und in der `DATABASE_URL` so belassen. Nicht ändern, außer du konfigurierst in RDS bewusst einen anderen Port (unüblich).

---

## Übersicht der Zielarchitektur

```text
Browser
   |
   |  HTTPS
   v
CloudFront + S3          (Frontend-Build)
   |
   |  HTTPS API-Calls
   v
EC2 (FastAPI / uvicorn)  (Backend)
   |
   |  TCP 5432 (Security Group)
   v
RDS PostgreSQL           (Geschäftsdaten)
```

Optional: MongoDB (DocumentDB oder eigene Instanz) – für den Pflichtteil nicht nötig.

---

## 1. RDS PostgreSQL bereitstellen

### 1.1 Instanz anlegen (AWS-Konsole)

1. **RDS → Datenbanken → Datenbank erstellen**
2. Option: **Standard erstellen**
3. Engine: **PostgreSQL** (z. B. Version 16)
4. Vorlagen: **Kostenlose Kontingente** (Übung) oder **Produktion**
5. Einstellungen:
   - DB-Instanzkennung: z. B. `verwaltung-db`
   - Master-Benutzer: z. B. `verwaltung_admin`
   - Master-Passwort: starkes Passwort (sicher speichern, **nicht** ins Repo)
6. Instanzklasse: z. B. `db.t4g.micro` / `db.t3.micro`
7. Speicher: General Purpose SSD, z. B. 20 GB
8. Konnektivität:
   - VPC: Default-VPC (Übung) oder eigene VPC
   - **Öffentlicher Zugriff:** für die Übung `Ja` (nur mit IP-Beschränkung!)
   - VPC-Sicherheitsgruppe: neue Gruppe, z. B. `verwaltung-rds-sg`
9. Zusätzliche Konfiguration:
   - Anfänglicher Datenbankname: `verwaltung`
10. **Datenbank erstellen** – warten, bis Status **Verfügbar** ist

### 1.2 Endpoint notieren

Unter der Instanz:

- **Endpunkt** (Hostname), z. B. `verwaltung-db.xxxx.eu-central-1.rds.amazonaws.com`
- **Port:** `5432`

Connection-String später:

```text
postgresql://verwaltung_admin:DEIN_PASSWORT@ENDPUNKT:5432/verwaltung
```

### 1.3 Security Group (Netzwerk)

1. **EC2 → Sicherheitsgruppen → `verwaltung-rds-sg`**
2. **Eingehende Regeln** bearbeiten:
   - Typ: PostgreSQL
   - Port: `5432`
   - Quelle: **Meine IP** (deine aktuelle öffentliche IP)  
     Später zusätzlich: Security Group der EC2-Instanz (`verwaltung-ec2-sg`)
3. Ausgehende Regeln: Standard belassen

**Warum so (Übung):** schneller Zugriff von lokal und von der EC2 ohne VPN.

**Risiken:** Port 5432 ist aus dem Internet erreichbar (wenn öffentlich) – Brute-Force, Credential-Leak = direkter DB-Zugriff.

**Produktion:** RDS nur in privaten Subnets; Zugriff nur aus der App-Security-Group; Admin per Bastion/SSM/VPN; Secrets Manager; SSL (`sslmode=require`).

### 1.4 Schema per Migration anlegen

Vom lokalen Rechner (IP in der RDS-SG erlaubt):

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
$env:APP_ENV = "production"
# In .env.production DATABASE_URL auf den RDS-Endpoint setzen
alembic upgrade head
```

Prüfen (optional mit `psql` oder DBeaver): Tabelle `projects` existiert.

Screenshots (ohne Passwörter) unter `docs/` ablegen, z. B. Instanzübersicht und Security-Group-Regeln.

---

## 2. Backend manuell auf EC2

### 2.1 EC2-Instanz

1. **EC2 → Instanzen → Instanz starten**
2. Name: `verwaltung-api`
3. AMI: **Amazon Linux 2023** (oder Ubuntu 22.04)
4. Typ: `t3.micro` / `t3.small`
5. Schlüsselpaar: vorhandenes oder neues (`.pem` sicher verwahren)
6. Netzwerk:
   - gleiche VPC wie RDS
   - öffentliche IP aktivieren (Übung)
   - Sicherheitsgruppe `verwaltung-ec2-sg`:
     - Inbound **SSH 22** von Meine IP
     - Inbound **HTTP 80** und/oder **TCP 8000** von `0.0.0.0/0` (Übung) bzw. nur CloudFront/ALB später
7. Speichern / starten, **öffentliche IPv4-Adresse** notieren

### 2.2 RDS-SG um EC2 erweitern

In `verwaltung-rds-sg` eingehende Regel ergänzen:

- PostgreSQL / 5432
- Quelle: Sicherheitsgruppe `verwaltung-ec2-sg`

### 2.3 Code und Python auf der EC2

Per SSH (Beispiel Amazon Linux, Pfad zur `.pem` anpassen):

```bash
ssh -i ~/keys/verwaltung.pem ec2-user@EC2_PUBLIC_IP
```

Auf dem Server:

```bash
sudo dnf update -y
sudo dnf install -y python3.12 python3.12-pip git   # Ubuntu: apt install python3 python3-venv git

# Code holen (Git) ODER per SCP vom PC kopieren
git clone <DEIN_REPO_URL> verwaltung
cd verwaltung/backend

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**Alternative ohne Git – von Windows per SCP:**

```powershell
scp -i C:\keys\verwaltung.pem -r backend ec2-user@EC2_PUBLIC_IP:~/verwaltung-backend
```

### 2.4 Production-Umgebung auf der EC2

Datei `~/verwaltung/backend/.env.production` (nur auf dem Server, nicht committen):

```env
APP_ENV=production
DATABASE_URL=postgresql://verwaltung_admin:********@RDS_ENDPUNKT:5432/verwaltung
MONGODB_URL=mongodb://localhost:27017
MONGODB_DB=verwaltung_events
CORS_ORIGINS=https://DEINE_CLOUDFRONT_DOMAIN.cloudfront.net,http://EC2_PUBLIC_IP:8000
```

Migrationen (falls noch nicht lokal gegen RDS gelaufen):

```bash
export APP_ENV=production
alembic upgrade head
```

### 2.5 API starten

Kurztest:

```bash
export APP_ENV=production
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Prüfen: `http://EC2_PUBLIC_IP:8000/health` und `http://EC2_PUBLIC_IP:8000/api/docs`

Dauerhaft (einfach mit systemd), Datei `/etc/systemd/system/verwaltung-api.service`:

```ini
[Unit]
Description=Verwaltung FastAPI
After=network.target

[Service]
User=ec2-user
WorkingDirectory=/home/ec2-user/verwaltung/backend
Environment=APP_ENV=production
ExecStart=/home/ec2-user/verwaltung/backend/.venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now verwaltung-api
sudo systemctl status verwaltung-api
```

Optional später: Nginx als Reverse Proxy auf Port 80/443 + Let’s Encrypt.

---

## 3. Frontend manuell (S3 + CloudFront)

### 3.1 Production-Build lokal

In `frontend/.env.production` die API-URL setzen:

```env
VITE_API_URL=http://EC2_PUBLIC_IP:8000
VITE_APP_ENV=production
```

Besser mit eigener Domain/HTTPS:

```env
VITE_API_URL=https://api.dein-domain.example
```

Bauen:

```powershell
cd frontend
npm install
npm run build
```

Ergebnis liegt in `frontend/dist/`.

### 3.2 S3-Bucket

1. **S3 → Bucket erstellen**, Name z. B. `verwaltung-frontend-<dein-name>`
2. Region: gleiche wie übrige Ressourcen (oder passend zu CloudFront)
3. Öffentlichen Zugriff zunächst blockiert lassen (CloudFront OAC empfohlen)
4. Inhalt von `dist/` hochladen (Konsole oder AWS CLI):

```powershell
aws s3 sync frontend/dist s3://verwaltung-frontend-<dein-name>/ --delete
```

### 3.3 CloudFront

1. **CloudFront → Distribution erstellen**
2. Origin: der S3-Bucket (Origin Access Control / OAC)
3. Viewer-Protokoll: Redirect HTTP → HTTPS
4. Default Root Object: `index.html`
5. Für SPA-Routing optional Custom Error Response: 403/404 → `/index.html` mit 200
6. Distribution deployen, **Distribution-Domain** notieren (`xxxx.cloudfront.net`)

S3-Bucket-Policy laut CloudFront-OAC-Assistenten setzen (nur CloudFront darf lesen).

### 3.4 CORS am Backend anpassen

In `.env.production` auf der EC2 `CORS_ORIGINS` um die CloudFront-URL ergänzen, Dienst neu starten:

```bash
sudo systemctl restart verwaltung-api
```

Browser öffnen: `https://xxxx.cloudfront.net` – Projekte anlegen/lesen testen.

---

## 4. Checkliste nach dem Deployment

| Schritt | Erledigt |
|---|---|
| RDS läuft, Endpoint bekannt | ☐ |
| SG: 5432 nur eigene IP + EC2-SG | ☐ |
| `alembic upgrade head` gegen RDS | ☐ |
| EC2: App unter `/health` erreichbar | ☐ |
| `/api/docs` erreichbar | ☐ |
| Frontend-Build mit korrektem `VITE_API_URL` | ☐ |
| S3 + CloudFront ausgeliefert | ☐ |
| CORS erlaubt die Frontend-Origin | ☐ |
| Keine Secrets im Git | ☐ |
| Screenshots unter `docs/` | ☐ |

---

## 5. Kosten & Aufräumen

Übungsressourcen verursachen laufende Kosten. Nach der Abgabe:

1. CloudFront-Distribution deaktivieren/löschen
2. S3-Bucket leeren und löschen
3. EC2-Instanz beenden/löschen
4. RDS-Instanz löschen (Snapshot nur bei Bedarf)
5. Unbenutzte Security Groups / Key Pairs aufräumen

---

## 6. Typische Fehler

| Symptom | Ursache / Fix |
|---|---|
| Timeout zur DB | RDS-SG blockiert EC2- oder Heim-IP |
| `password authentication failed` | falsche `DATABASE_URL` / Sonderzeichen URL-encoden |
| CORS-Fehler im Browser | CloudFront-Origin fehlt in `CORS_ORIGINS` |
| Frontend spricht alte API an | `VITE_API_URL` war falsch → neu bauen und S3 sync |
| Port 8000 nicht erreichbar | EC2-SG Inbound fehlt |

---

## 7. Hilfsskripte (Übertragen + Setup + Update auf EC2)

| Skript | Wo | Zweck |
|---|---|---|
| [`scripts/deploy_to_aws.ps1`](scripts/deploy_to_aws.ps1) | lokal | Erstes Hochladen (Frontend-Build, `backend/`, `frontend/dist`) |
| [`scripts/deploy_on_aws.sh`](scripts/deploy_on_aws.sh) | EC2 | Erstes Setup: venv, pip, Migration, uvicorn |
| [`scripts/update_to_aws.ps1`](scripts/update_to_aws.ps1) | lokal | Update hochladen + remote `update_on_aws.sh` ausführen |
| [`scripts/update_on_aws.sh`](scripts/update_on_aws.sh) | EC2 | pip, Migration, App neu starten (`.env.production` bleibt) |

Frontend und API laufen auf derselben EC2 unter Port **8000**.

Schlüssel-Default: `$env:USERPROFILE\.ssh\meinschluessel.pem`

### 1. Erste Übertragung

```powershell
.\scripts\deploy_to_aws.ps1 -HostName 18.184.x.x
# Ubuntu: zusätzlich -UserName ubuntu
```

### 2. Erstes Setup auf der EC2

```powershell
ssh -i $env:USERPROFILE\.ssh\meinschluessel.pem ec2-user@18.184.x.x
```

```bash
cd ~/verwaltung
nano backend/.env.production   # echte DATABASE_URL setzen
./deploy_on_aws.sh
```

Beispiel `.env.production`:

```env
APP_ENV=production
DATABASE_URL=postgresql://verwaltung_admin:********@RDS_ENDPUNKT:5432/verwaltung
MONGODB_URL=mongodb://localhost:27017
MONGODB_DB=verwaltung_events
CORS_ORIGINS=http://EC2_PUBLIC_IP:8000
```

### 3. Später aktualisieren

Lokal (baut Frontend, kopiert Dateien, erhält `.env.production`, startet Update auf der EC2):

```powershell
.\scripts\update_to_aws.ps1 -HostName 18.184.x.x
```

Nur auf der EC2 (wenn Dateien schon da sind):

```bash
cd ~/verwaltung
./update_on_aws.sh
```

### Prüfen

- UI: `http://EC2_PUBLIC_IP:8000/`
- Health: `http://EC2_PUBLIC_IP:8000/health`
- Swagger: `http://EC2_PUBLIC_IP:8000/api/docs`

SG: Port 22 und 8000 freigeben. `deploy_on_aws.sh` läuft im Vordergrund; nach dem ersten Setup besser systemd (Abschnitt 2.5) oder Updates über `update_to_aws.ps1` (startet uvicorn im Hintergrund neu).

