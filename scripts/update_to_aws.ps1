# Lokal: geänderte App nach EC2 hochladen und dort aktualisieren.
# Beispiel: .\scripts\update_to_aws.ps1 -HostName 18.184.x.x

param(
    [Parameter(Mandatory = $true)][string]$HostName,
    [string]$KeyPath = "$env:USERPROFILE\.ssh\meinschluessel.pem",
    [string]$UserName = "ec2-user"
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$target = "${UserName}@${HostName}"

if (-not (Test-Path $KeyPath)) {
    Write-Error "Schlüssel nicht gefunden: $KeyPath"
}

Write-Host "==> Frontend bauen"
Push-Location "$root\frontend"
$env:VITE_API_URL = ""
$env:VITE_APP_ENV = "production"
npm run build
Pop-Location

Write-Host "==> .env.production auf EC2 sichern (falls vorhanden)"
ssh -i $KeyPath $target "cp ~/verwaltung/backend/.env.production /tmp/verwaltung.env.bak 2>/dev/null || true"

Write-Host "==> Dateien nach EC2 kopieren"
ssh -i $KeyPath $target "mkdir -p ~/verwaltung/frontend"
scp -i $KeyPath -r "$root\backend" "${target}:~/verwaltung/"
scp -i $KeyPath -r "$root\frontend\dist" "${target}:~/verwaltung/frontend/"
scp -i $KeyPath "$root\scripts\deploy_on_aws.sh" "${target}:~/verwaltung/"
scp -i $KeyPath "$root\scripts\update_on_aws.sh" "${target}:~/verwaltung/"
ssh -i $KeyPath $target "chmod +x ~/verwaltung/deploy_on_aws.sh ~/verwaltung/update_on_aws.sh"

Write-Host "==> .env.production wiederherstellen"
ssh -i $KeyPath $target "mv /tmp/verwaltung.env.bak ~/verwaltung/backend/.env.production 2>/dev/null || true"

Write-Host "==> Update auf EC2 ausführen"
ssh -i $KeyPath $target "cd ~/verwaltung && ./update_on_aws.sh"

Write-Host "Fertig: http://$HostName:8000/  |  http://$HostName:8000/api/docs"
