# Run from PowerShell 7 against the local Lab 01 instance.
$ErrorActionPreference = 'Stop'
function Invoke-LabHostQuery($method, $parameters, $token) {
    $headers = @{}
    if ($token) { $headers.Authorization = "Bearer $token" }
    $body = @{jsonrpc='2.0';id=1;method=$method;params=$parameters} | ConvertTo-Json -Depth 6
    $reply = Invoke-RestMethod -Uri 'http://127.0.0.1:18081/api_jsonrpc.php' -Method Post -Body $body -Headers $headers -ContentType application/json -TimeoutSec 10 -MaximumRedirection 0 -NoProxy
    if ($reply.error) { throw "$method failed ($($reply.error.code))" }
    return $reply.result
}

Push-Location $PSScriptRoot
$sessionToken = $null
try {
    $secret = (Get-Content .env | Where-Object { $_ -match '^LAB_ADMIN_PASSWORD=' }) -replace '^LAB_ADMIN_PASSWORD=', ''
    if (!$secret) { $secret = Read-Host 'Local lab Admin password' -MaskInput }
    $sessionToken = Invoke-LabHostQuery 'user.login' @{username='Admin';password=$secret}
    $params = @{
        filter = @{host=@('Zabbix server')}
        output = @('hostid','host','name','status')
        selectHostGroups = @('groupid','name')
        selectParentTemplates = @('name')
    }
    $records = @(Invoke-LabHostQuery 'host.get' $params $sessionToken)
    if ($records.Count -ne 1) { throw 'Expected one default host' }
    $record = $records[0]
    $api = @($record.hostgroups | ForEach-Object { "$($record.hostid)|$($record.host)|$($_.groupid)|$($_.name)" })
    $query = @"
SELECT h.hostid, h.host, g.groupid, g.name
FROM hosts h JOIN hosts_groups hg USING (hostid)
JOIN hstgrp g USING (groupid)
WHERE h.host='Zabbix server' AND g.type=0
ORDER BY g.groupid
"@
    $db = @(docker compose exec -T db psql -X -U zabbix -At -v ON_ERROR_STOP=1 -c $query)
    if ($LASTEXITCODE -or !$api.Count -or !$db.Count) { throw 'Membership missing' }
    if (Compare-Object $api $db) { throw 'API and database disagree' }
    if ('Zabbix servers' -notin $record.hostgroups.name) { throw 'Default membership missing' }
    "API and PostgreSQL agree (host ID | host | group ID | group)"
    $api
    "Templates: $($record.parentTemplates.name -join ', ')"
} finally {
    Pop-Location
    if ($sessionToken) { $null = Invoke-LabHostQuery 'user.logout' @() $sessionToken }
}
