# Praxisprojekt: FastAPI Anwendung mit AWS RDS PostgreSQL Integration

## Projektszenario

Ein Unternehmen betreibt eine interne FastAPI-basierte Anwendung zur Verwaltung von Geschäftsdaten.

Die Anwendung soll von einer lokalen Entwicklungsumgebung auf eine Cloud-fähige Architektur erweitert werden.

Die zentrale Aufgabe besteht darin, eine **verwaltete PostgreSQL-Datenbank mit AWS RDS** bereitzustellen, sicher anzubinden und in die bestehende FastAPI-Anwendung zu integrieren. (Im ersten Schritt soll es eine Datenbank sein, die im lokal installierten PostGreSQL Server zur Verfügung steht. Gestalte die Lösung mit einer .env.development und einer .env.production funktioniert, sowohl im Backend als auch im Frontend.) 

Baue das Backend und das Frontend in Unterverzeichnisssen backend und frontend nach SOLID-Prinzipien auf, und zwar eher eine leichte als eine komplizierte Lösung. 

Optional soll die Architektur durch eine zweite Datenbank für nicht-relationale Daten erweitert werden.

---

# Projektziel

Erweitere eine bestehende FastAPI-Anwendung so, dass:

- Geschäftsdaten in AWS RDS PostgreSQL gespeichert werden
- die Datenbank sicher über AWS Netzwerk- und Zugriffskonzepte erreichbar ist
- die Anwendung über eine konfigurierte Datenbankverbindung verfügt
- Datenmodelle und Migrationen professionell verwaltet werden
- eine REST-Schnittstelle auf die Datenbank zugreift

Optional:

- Integration einer MongoDB für flexible Event- und Log-Daten

---

# Architekturvorgabe

Die Zielarchitektur:

```text
                Benutzer / API Client

                       |

                       |

                    FastAPI

                       |

        --------------------------------

        |                              |

        |                              |

 AWS RDS PostgreSQL              MongoDB (Bonus)

 Geschäftsdaten                  Events / Logs


```

---

# Pflichtteil: AWS RDS PostgreSQL Integration

## 1. AWS RDS Datenbank bereitstellen

Erstelle eine PostgreSQL-Datenbank mit AWS RDS.

Die Datenbank muss:

- als verwaltete AWS-Datenbank betrieben werden
- über eine eigene RDS-Instanz verfügen
- einen eigenen Datenbankbenutzer besitzen
- eine eigene Anwendungsdatenbank besitzen
- für die FastAPI-Anwendung erreichbar sein

---

## Erwartete AWS-Konfiguration

Dokumentiere:

| Bereich | Beschreibung |
|---|---|
| AWS Region | verwendete Region |
| Datenbank Engine | PostgreSQL Version |
| RDS Instanz | verwendeter Instanztyp |
| Datenbankname | Name der Anwendung |
| Benutzerverwaltung | verwendeter Datenbankbenutzer |
| Netzwerkzugriff | Beschreibung der Erreichbarkeit |

---

# 2. AWS Netzwerk und Sicherheit

Konfiguriere den Zugriff auf die Datenbank.

Berücksichtige:

- Security Groups
- PostgreSQL Port 5432
- erlaubte IP-Adressen
- sichere Zugriffsbeschränkung

Bewerte und dokumentiere:

- Warum wurde diese Zugriffsmöglichkeit gewählt?
- Welche Risiken entstehen durch öffentliche Erreichbarkeit?
- Wie würde eine produktive Lösung aussehen?

---

# 3. Verbindung AWS RDS ↔ FastAPI

Verbinde die Anwendung mit der AWS RDS PostgreSQL Datenbank.

Anforderungen:

- Verbindung über PostgreSQL Treiber
- Nutzung von SQLAlchemy
- keine Zugangsdaten im Quellcode
- Konfiguration über Umgebungsvariablen

Beispiel:

```env
DATABASE_URL=postgresql://user:password@host:5432/database
```

---

# 4. Datenmodell für Geschäftsdaten

Implementiere ein realistisches Datenmodell.

Beispiel:

## Projektverwaltung

### Tabelle: projects

| Feld | Beschreibung |
|---|---|
| id | eindeutige ID |
| name | Projektname |
| owner | Verantwortlicher |
| status | aktueller Status |
| created_at | Erstellungsdatum |

Zusätzlich können eigene Modelle entwickelt werden.

Beispiele:

- Kundenverwaltung
- Ticketsystem
- Bestellungen
- Inventarverwaltung

---

# 5. REST API Umsetzung

Implementiere API-Endpunkte für deine Geschäftsdaten.

Mindestens:

| Methode | Route | Funktion |
|---|---|---|
| POST | `/items` | neuen Datensatz speichern |
| GET | `/items` | Daten abrufen |
| GET | `/items/{id}` | einzelnen Datensatz abrufen |
| DELETE | `/items/{id}` | Datensatz löschen |

---

# 6. Datenbankmigrationen

Die Datenbankstruktur muss versioniert verwaltet werden.

Anforderungen:

- Migrationstool verwenden
- Tabellen über Migrationen erzeugen
- Änderungen nachvollziehbar machen

Bewertet wird:

- saubere Migrationen
- reproduzierbarer Datenbankaufbau

---

# 7. Dokumentation

Erstelle eine README.md.

Die Dokumentation muss enthalten:

## Architektur

Beschreibung:

- FastAPI Anwendung
- AWS RDS Integration
- Datenfluss
- Sicherheitskonzept

---

## AWS Dokumentation

Enthalten:

- RDS Konfiguration
- Security Group Einstellungen
- Verbindungskonzept
- Screenshots oder Nachweise

---

## Installation

Beschreibe:

- benötigte Pakete
- Umgebungsvariablen
- Start der Anwendung

---

## Testnachweis

Dokumentiere:

- erfolgreiche Datenbankverbindung
- API Tests
- gespeicherte Daten

---

# Bonusaufgabe: MongoDB Integration

## Praxisbezug

Das Unternehmen möchte zusätzlich technische Ereignisse und Benutzeraktivitäten analysieren.

Diese Daten besitzen keine feste Struktur und ändern sich häufig.

Daher soll MongoDB zusätzlich eingesetzt werden.

---

# Erweiterte Architektur

```text
                 FastAPI

                    |

        -------------------------

        |                       |

 AWS RDS PostgreSQL        MongoDB

 Geschäftsdaten            Events

 Kunden                    Logs

 Projekte                  Tracking

 Bestellungen              Aktivitäten

```

---

# MongoDB Anforderungen

Integriere MongoDB für:

- API-Logs
- Benutzeraktivitäten
- Systemereignisse
- Tracking-Daten

---

## Beispiel Event-Dokument

```json
{
  "event": "login",
  "user": "max",
  "timestamp": "2026-01-01T10:00:00",
  "ip": "192.168.1.10"
}
```

---

## Bonus Anforderungen

Umsetzung:

- MongoDB Verbindung herstellen
- Dokumente speichern
- Dokumente abrufen
- sinnvolle Collection-Struktur erstellen
- mindestens einen Index verwenden

---

# Bonus Architekturentscheidung

Begründe:

Warum werden bestimmte Daten in PostgreSQL gespeichert und andere in MongoDB?

Beispiel:

PostgreSQL:

- strukturierte Daten
- Beziehungen
- Transaktionen

MongoDB:

- flexible Datenstrukturen
- große Mengen Events
- Logs und Tracking

---

# Bewertung

## Pflichtteil AWS RDS / PostgreSQL (85 Punkte)

| Bereich | Punkte |
|---|---:|
| AWS RDS PostgreSQL bereitgestellt | 20 |
| Security Group und Netzwerk richtig konfiguriert | 15 |
| Sichere Verbindung FastAPI ↔ RDS | 15 |
| SQLAlchemy Integration | 10 |
| Datenmodellierung | 10 |
| REST API Umsetzung | 10 |
| Migrationen | 5 |

---

## Bonus MongoDB (15 Punkte)

| Bereich | Punkte |
|---|---:|
| MongoDB Integration | 5 |
| Sinnvolle Verwendung im Praxisfall | 5 |
| Indexierung und Performanceüberlegung | 3 |
| Architekturbegründung SQL/NoSQL | 2 |

---

# Abgabe

Abzugeben:

- Quellcode
- README.md
- Datenbankmigrationen
- API-Dokumentation
- AWS RDS Nachweise
- optional MongoDB Erweiterung

Nicht abgeben:

- Passwörter
- AWS Access Keys
- private Zugangsdaten

---

# Erfolgsziel

Nach Abschluss des Projekts kann die Anwendung:

✅ eine AWS RDS PostgreSQL Datenbank produktionsnah verwenden  
✅ sicher mit einer Cloud-Datenbank kommunizieren  
✅ relationale Geschäftsdaten verwalten  
✅ Datenbankänderungen migrieren  
✅ REST APIs auf Datenbanken bereitstellen  
✅ optional PostgreSQL und MongoDB sinnvoll kombinieren