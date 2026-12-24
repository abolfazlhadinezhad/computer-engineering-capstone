$file = Join-Path $PSScriptRoot '.env'
if (Test-Path $file) { throw 'Existing .env preserved.' }
$bytes = New-Object byte[] 32
$rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
try { $rng.GetBytes($bytes) } finally { $rng.Dispose() }
"DB_PASSWORD=$([BitConverter]::ToString($bytes).Replace('-', ''))" | Set-Content -Encoding ascii $file
