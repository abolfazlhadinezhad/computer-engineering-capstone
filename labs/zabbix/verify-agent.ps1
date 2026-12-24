$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    $stack = @('compose','-f','compose.yaml','-f','agent.yaml')
    $agent = docker @stack ps --status running -q agent
    $server = docker @stack ps --status running -q server
    if (!$agent -or !$server) { throw 'Start the lab and agent first.' }
    $mode = docker inspect --format '{{.HostConfig.NetworkMode}}' $agent
    if ($mode -ne "container:$server") { throw 'Unexpected network namespace.' }
    $ping = docker @stack exec -T server zabbix_get -s 127.0.0.1 -k agent.ping
    if ($LASTEXITCODE -or $ping -ne '1') { throw 'Direct check failed.' }
    $sql = @"
SELECT i.itemid, u.clock, to_timestamp(u.clock) AT TIME ZONE 'UTC', u.value
FROM hosts h JOIN items i USING (hostid)
JOIN interface a ON a.interfaceid=i.interfaceid
JOIN history_uint u ON u.itemid=i.itemid
WHERE h.host='Zabbix server' AND i.key_='agent.ping'
  AND i.type=0 AND i.status=0 AND a.available=1
  AND u.clock >= extract(epoch from now()) - 130
ORDER BY u.clock DESC LIMIT 1
"@
    $deadline = (Get-Date).AddSeconds(180)
    do {
        $row = docker @stack exec -T db psql -X -v ON_ERROR_STOP=1 -U zabbix -Atc $sql
        if ($LASTEXITCODE) { throw 'Database check failed.' }
        if ($row -and $row.EndsWith('|1')) {
            "Direct ping 1 | scheduled sample (item ID, epoch, UTC, value) $row"
            return
        }
        Start-Sleep 5
    } while ((Get-Date) -lt $deadline)
    throw 'No recent successful scheduled sample. Check availability and the polling interval.'
} finally { Pop-Location }
