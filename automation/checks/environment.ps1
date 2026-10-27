$ErrorActionPreference = 'Stop'
Push-Location (Split-Path (Split-Path $PSScriptRoot -Parent) -Parent)
try {
    & vagrant validate
    if ($LASTEXITCODE -ne 0) { throw 'Vagrant validation failed.' }
    $gns3Port = if ($env:BGP_GNS3_PORT) { $env:BGP_GNS3_PORT } else { '13080' }
    $gns3 = Invoke-RestMethod "http://localhost:$gns3Port/v2/version" -TimeoutSec 15
    Write-Host "GNS3 $($gns3.version) responds."
    & curl.exe --max-time 15 --fail --silent --show-error --insecure https://localhost:9443/api/status
    if ($LASTEXITCODE -ne 0) { throw 'Portainer did not respond.' }
    & vagrant ssh -c 'systemctl is-active gns3 docker; sudo docker run --rm hello-world; getcap /usr/bin/ubridge'
    if ($LASTEXITCODE -ne 0) { throw 'VM checks failed.' }
} finally { Pop-Location }
