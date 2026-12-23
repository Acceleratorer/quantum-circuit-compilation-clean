param(
  [int]$PollSeconds = 300
)

$ErrorActionPreference = 'Stop'
$repo = Split-Path $PSScriptRoot -Parent
$tmp = Split-Path $repo -Parent
$workspace = Split-Path $tmp -Parent
$kaggle = Join-Path $workspace '.venv\Scripts\kaggle.exe'
$archive = Join-Path $tmp 'cand_exp203_dqi198_chem202\submission.zip'
$log = Join-Path $repo 'log\2026-12-18-exp203-submit-result.txt'
$competition = 'google-verifiable-quantum-circuit-compilation'
$message = 'exp-203: zero-failure exp-198 DQI plus exp-202 constrained chemistry; 18-member CRC PASS'

if (Test-Path $log) { exit 0 }

while ($true) {
  $limits = (& $kaggle competitions submission-limits -c $competition 2>&1 | Out-String)
  if ($limits -match 'remaining today\D+([1-9][0-9]*)') { break }
  Start-Sleep -Seconds $PollSeconds
}

$submit = (& $kaggle competitions submit -c $competition -f $archive -m $message 2>&1 | Out-String)
$stamp = [DateTime]::UtcNow.ToString('o')
Set-Content -LiteralPath $log -Value ("submitted_utc=$stamp`n$submit")

for ($i = 0; $i -lt 36; $i++) {
  $rows = (& $kaggle competitions submissions -c $competition --csv 2>&1 | Out-String)
  Add-Content -LiteralPath $log -Value ("`npolled_utc=" + [DateTime]::UtcNow.ToString('o') + "`n" + $rows)
  if ($rows -match 'exp-203' -and $rows -match 'COMPLETE|FAILED|ERROR') { break }
  Start-Sleep -Seconds 300
}
