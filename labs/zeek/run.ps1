$ErrorActionPreference = 'Stop'
$pythonImage = 'python@sha256:168d3a5d10f2152f8e8d77b6843ac82c22a846cfefeef7afdf9aa630404e82a7'
$zeekImage = 'zeek/zeek@sha256:3e411089767bdcb3c5e6c07c1326d8bbad95a7a5515c7fc345ca48373ca66366'
$run = Join-Path $PSScriptRoot ("runs/" + [guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path $run | Out-Null
Write-Output "Private output: $run"
$common = @('run','--rm','--network','none','--cap-drop','ALL','-v',"${run}:/work",'-w','/work')
docker @common --cap-add NET_RAW -v "${PSScriptRoot}/exchange.py:/exchange.py:ro" $pythonImage python /exchange.py
if ($LASTEXITCODE) { throw 'Loopback exchange failed' }
docker @common --entrypoint zeek $zeekImage -C -r local.pcap LogAscii::use_json=T
if ($LASTEXITCODE) { throw 'Offline analysis failed' }
python "$PSScriptRoot/verify.py" "$run/conn.log"
if ($LASTEXITCODE) { throw 'Evidence mismatch' }
