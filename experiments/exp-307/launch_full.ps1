param([string]$Workspace=(Get-Location).Path)
$ErrorActionPreference='Stop'
$taskRoot=(Resolve-Path -LiteralPath $Workspace).Path
$taskPython=(Resolve-Path -LiteralPath (Join-Path $taskRoot '.venv/Scripts/python.exe')).Path
$taskHash='3366a5da95bb4a8001f0c694056252d2ff05eb66c43d5482131431588d046b0a'
$taskVerifier='tmp/competition_data_refresh/verifiers/invsqrt/verify_submission_invsqrt.py'
$taskOutput=Join-Path $taskRoot 'tmp/exp307'
if ((Get-FileHash -LiteralPath (Join-Path $taskRoot 'tmp/exp306/wellkilo_v11/invsqrt.kmb') -Algorithm SHA256).Hash.ToLowerInvariant() -ne $taskHash) { throw 'Candidate changed' }
if ((Get-FileHash -LiteralPath (Join-Path $taskRoot $taskVerifier) -Algorithm SHA256).Hash.ToLowerInvariant() -ne 'ddef520dec6b68d1cf0a6f328ddd36d79eb84570b9192cf3f7acaf073f06733a') { throw 'Verifier changed' }
$taskComparison=@(Get-Content -LiteralPath (Join-Path $taskOutput 'bounded/comparison.json') -Raw | ConvertFrom-Json)
if ($taskComparison.Count -ne 2) { throw 'Both bounded comparisons required' }
foreach ($taskRow in $taskComparison) {
    if ($taskRow.exact_entire_metrics_equal -ne $true -or $taskRow.metrics.status -ne 'PASS' -or $taskRow.metrics.circuit_sha256 -ne $taskHash -or $taskRow.metrics.verified_shots -ne 1254400) { throw 'Invalid bounded comparison' }
}
if ($taskComparison[0].salt -ne '' -or $taskComparison[1].salt -ne 'exp306-independent') { throw 'Wrong comparison salts' }
if (Test-Path -LiteralPath (Join-Path $taskOutput 'full_jobs.json')) { throw 'Existing attempt; inspect live processes/checkpoints' }
$taskLive=@(Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object { $_.CommandLine -like '*exp307*' -and $_.CommandLine -like '*full_*' })
if ($taskLive.Count) { throw 'Full verification already exists' }
foreach ($taskVariant in @('default','alternate')) {
    foreach ($taskName in @('full_'+$taskVariant,'full_'+$taskVariant+'.json','full_'+$taskVariant+'.log')) {
        if (Test-Path -LiteralPath (Join-Path $taskOutput $taskName)) { throw 'Preserve existing attempt files' }
    }
}
$env:OPENBLAS_NUM_THREADS='1'
$taskJobs=@()
foreach ($taskVariant in @('default','alternate')) {
    $taskArgs=@('-u','tmp/github_publish/experiments/exp-307/checkpoint_runner.py','run','--circuit','tmp/exp306/wellkilo_v11/invsqrt.kmb','--verifier',$taskVerifier,'--output',('tmp/exp307/full_'+$taskVariant),'--max-x','3133452','--workers','2','--expected-circuit-sha',$taskHash)
    if ($taskVariant -eq 'alternate') { $taskArgs+=@('--salt','exp306-independent') }
    $taskReceipt=Join-Path $taskOutput ('full_'+$taskVariant+'.json')
    $taskStderr=Join-Path $taskOutput ('full_'+$taskVariant+'.log')
    $taskProcess=Start-Process -FilePath $taskPython -ArgumentList $taskArgs -WorkingDirectory $taskRoot -WindowStyle Hidden -RedirectStandardOutput $taskReceipt -RedirectStandardError $taskStderr -PassThru
    $taskJobs += [pscustomobject]@{name=('full_'+$taskVariant);pid=$taskProcess.Id;started_utc=$taskProcess.StartTime.ToUniversalTime().ToString('o');receipt=$taskReceipt;stderr=$taskStderr}
    $taskJobs | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Join-Path $taskOutput 'full_jobs.json') -Encoding utf8
}
$taskJobs | ConvertTo-Json -Depth 5
