$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    docker compose config --quiet
    if ($LASTEXITCODE) { throw 'Invalid Compose configuration' }
    foreach ($name in 'db','server','web') {
        $id = docker compose ps --status running -q $name
        if (!$id) { throw "$name is not running" }
        $bindings = docker inspect --format '{{json .HostConfig.PortBindings}}' $id | ConvertFrom-Json
        if ($name -eq 'web') {
            if ((docker compose port web 8080) -ne '127.0.0.1:18081') { throw 'Unexpected web binding' }
        } elseif ($bindings -and $bindings.PSObject.Properties.Name) { throw "Published port on $name" }
    }
    if ((docker network inspect capstone-zbx_default --format '{{.Internal}}') -ne 'true') { throw 'Unexpected network' }
    $schema = docker compose exec -T db psql -U zabbix -Atc 'SELECT mandatory FROM dbversion'
    if ($LASTEXITCODE -or !$schema) { throw 'Schema not ready' }
    $server = docker compose exec -T server zabbix_server -V
    if ($LASTEXITCODE -or $server[0] -notmatch '8\.0\.1\b') { throw 'Unexpected server version' }
    $base = 'http://127.0.0.1:18081'
    $page = Invoke-WebRequest $base -TimeoutSec 10 -UseBasicParsing
    if ($page.Content -notmatch 'name="password"') { throw 'Sign-in form missing' }
    $body = '{"jsonrpc":"2.0","method":"apiinfo.version","params":{},"id":1}'
    $version = Invoke-RestMethod "$base/api_jsonrpc.php" -Method Post -ContentType application/json -Body $body -TimeoutSec 10
    if ($version.result -ne '8.0.1') { throw 'Unexpected API version' }
    "Internal network | loopback only | DB schema $schema | server and API 8.0.1 | login HTTP $($page.StatusCode)"
} finally { Pop-Location }
