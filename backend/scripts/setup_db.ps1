# Erstellt lokale Role/DB. Fragt nach dem Passwort des Superusers "postgres".
$ErrorActionPreference = "Stop"
$psql = "C:\Program Files\PostgreSQL\18\bin\psql.exe"
if (-not (Test-Path $psql)) {
    Write-Error "psql nicht gefunden unter $psql"
}

$secure = Read-Host "Passwort für PostgreSQL-Superuser 'postgres'" -AsSecureString
$BSTR = [System.Runtime.InteropServices.Marshal]::SecureStringToBSTR($secure)
$env:PGPASSWORD = [System.Runtime.InteropServices.Marshal]::PtrToStringAuto($BSTR)

try {
    & $psql -U postgres -h localhost -v ON_ERROR_STOP=1 -c "DO `$`$ BEGIN IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'verwaltung') THEN CREATE ROLE verwaltung LOGIN PASSWORD 'verwaltung'; END IF; END `$`$;"
    & $psql -U postgres -h localhost -v ON_ERROR_STOP=1 -tc "SELECT 1 FROM pg_database WHERE datname = 'verwaltung_dev'" | ForEach-Object { $_.Trim() } | Out-Null
    $exists = & $psql -U postgres -h localhost -Atc "SELECT 1 FROM pg_database WHERE datname = 'verwaltung_dev'"
    if (-not $exists) {
        & $psql -U postgres -h localhost -v ON_ERROR_STOP=1 -c "CREATE DATABASE verwaltung_dev OWNER verwaltung;"
    } else {
        Write-Host "Datenbank verwaltung_dev existiert bereits."
    }
    & $psql -U postgres -h localhost -v ON_ERROR_STOP=1 -c "GRANT ALL PRIVILEGES ON DATABASE verwaltung_dev TO verwaltung;"
    Write-Host "Fertig: Role 'verwaltung' und DB 'verwaltung_dev' sind bereit."
}
finally {
    Remove-Item Env:PGPASSWORD -ErrorAction SilentlyContinue
}
