param([string]$Workspace=(Get-Location).Path)
$ErrorActionPreference='Stop'
$taskRoot=(Resolve-Path -LiteralPath $Workspace).Path
$taskPython=(Resolve-Path -LiteralPath (Join-Path $taskRoot '.venv/Scripts/python.exe')).Path
$taskOutput=Join-Path $taskRoot 'tmp/exp302'
$taskHash='bb1ada0be6aba3b8a9d0e46f0378a7fd3b7a08632ccd810533e140f3e5f9f61c'
$taskVerifier='tmp/competition_data_refresh/verifiers/invsqrt/verify_submission_invsqrt.py'
if ((Get-FileHash -LiteralPath (Join-Path $taskOutput 'inputs/invsqrt.kmb') -Algorithm SHA256).Hash.ToLowerInvariant() -ne $taskHash) { throw 'Candidate changed' }
if ((Get-FileHash -LiteralPath (Join-Path $taskRoot $taskVerifier) -Algorithm SHA256).Hash.ToLowerInvariant() -ne 'ddef520dec6b68d1cf0a6f328ddd36d79eb84570b9192cf3f7acaf073f06733a') { throw 'Verifier changed' }
$taskLive=@(Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object { $_.CommandLine -like '*exp302*' -and $_.CommandLine -like '*windows_runner.py*' })
if ($taskLive.Count) { throw 'Verification process exists; do not restart' }
$taskOld=Join-Path $taskOutput 'interrupted_20261222T0631'
if (Test-Path -LiteralPath $taskOld) { throw 'This recovery has already been attempted' }
# Preserve interrupted evidence. Every resolved source/destination stays in this workspace.
$taskNames=@('full_jobs','full_default.json','full_default.log','full_alternate.json','full_alternate.log','jobs.json')
foreach ($taskName in $taskNames) {
    $taskSource=(Resolve-Path -LiteralPath (Join-Path $taskOutput $taskName)).Path
    if (-not $taskSource.StartsWith($taskRoot+[IO.Path]::DirectorySeparatorChar,[StringComparison]::OrdinalIgnoreCase)) { throw 'Source outside workspace' }
}
if (-not ([IO.Path]::GetFullPath($taskOld)).StartsWith($taskRoot+[IO.Path]::DirectorySeparatorChar,[StringComparison]::OrdinalIgnoreCase)) { throw 'Destination outside workspace' }
New-Item -ItemType Directory -Path $taskOld | Out-Null
foreach ($taskName in $taskNames) { Move-Item -LiteralPath (Join-Path $taskOutput $taskName) -Destination (Join-Path $taskOld $taskName) }
$env:OPENBLAS_NUM_THREADS='1'
$taskJobs=@()
foreach ($taskVariant in @('default','alternate')) {
    $taskArgs=@('-u','tmp/github_publish/experiments/exp-280/windows_runner.py','run','--circuit','tmp/exp302/inputs/invsqrt.kmb','--verifier',$taskVerifier,'--output',('tmp/exp302/full_jobs/'+$taskVariant),'--max-x','3133452','--workers','4','--expected-circuit-sha',$taskHash)
    if ($taskVariant -eq 'alternate') { $taskArgs+=@('--salt','exp302-independent') }
    $taskReceipt=Join-Path $taskOutput ('full_'+$taskVariant+'.json')
    $taskStderr=Join-Path $taskOutput ('full_'+$taskVariant+'.log')
    $taskProcess=Start-Process -FilePath $taskPython -ArgumentList $taskArgs -WorkingDirectory $taskRoot -WindowStyle Hidden -RedirectStandardOutput $taskReceipt -RedirectStandardError $taskStderr -PassThru
    $taskJobs += [pscustomobject]@{name=('full_'+$taskVariant);pid=$taskProcess.Id;started_utc=$taskProcess.StartTime.ToUniversalTime().ToString('o');receipt=$taskReceipt;stderr=$taskStderr}
    $taskJobs | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Join-Path $taskOutput 'jobs.json') -Encoding utf8
}
$taskJobs | ConvertTo-Json -Depth 5
