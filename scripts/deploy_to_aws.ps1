# Lokal: Backend + Frontend-Build + setup_on_aws.sh per SCP auf EC2.
# Beispiel: .\scripts\deploy_to_aws.ps1 -HostName 18.184.x.x -KeyPath C:\keys\verwaltung.pem

param(
    [Parameter(Mandatory = $true)][string]$HostName,
    [Parameter(Mandatory = $true)][string]$KeyPath,
    [string]$UserName = "ec2-user"
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$target = "${UserName}@${HostName}"

Write-Host "==> Frontend bauen (API = gleiche Origin wie die EC2)"
Push-Location "$root\frontend"
$env:VITE_API_URL = ""
$env:VITE_APP_ENV = "production"
npm run build
Pop-Location

Write-Host "==> Nach EC2 kopieren"
ssh -i $KeyPath $target "mkdir -p ~/verwaltung/frontend"
scp -i $KeyPath -r "$root\backend" "${target}:~/verwaltung/"
scp -i $KeyPath -r "$root\frontend\dist" "${target}:~/verwaltung/frontend/"
scp -i $KeyPath "$root\scripts\setup_on_aws.sh" "${target}:~/verwaltung/"
ssh -i $KeyPath $target "chmod +x ~/verwaltung/setup_on_aws.sh"

Write-Host "Fertig. Auf der EC2: cd ~/verwaltung && nano backend/.env.production && ./setup_on_aws.sh"
Write-Host "Danach: http://$HostName:8000/  (UI)  und  http://$HostName:8000/api/docs"
