param([string]$Workspace=(Get-Location).Path)
$ErrorActionPreference='Stop'
$taskRoot=(Resolve-Path -LiteralPath $Workspace).Path
$taskPython=(Resolve-Path -LiteralPath (Join-Path $taskRoot '.venv/Scripts/python.exe')).Path
$taskOutput=Join-Path $taskRoot 'tmp/exp302'
$taskHash='bb1ada0be6aba3b8a9d0e46f0378a7fd3b7a08632ccd810533e140f3e5f9f61c'
$taskVerifier='tmp/competition_data_refresh/verifiers/invsqrt/verify_submission_invsqrt.py'
if ((Get-FileHash -LiteralPath (Join-Path $taskOutput 'inputs/invsqrt.kmb') -Algorithm SHA256).Hash.ToLowerInvariant() -ne $taskHash) { throw 'Candidate changed' }
if ((Get-FileHash -LiteralPath (Join-Path $taskRoot $taskVerifier) -Algorithm SHA256).Hash.ToLowerInvariant() -ne 'ddef520dec6b68d1cf0a6f328ddd36d79eb84570b9192cf3f7acaf073f06733a') { throw 'Official verifier changed' }
if (Test-Path -LiteralPath (Join-Path $taskOutput 'jobs.json')) { throw 'Existing launch manifest; inspect actual jobs instead of restarting' }
$taskLive=@(Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object { $_.CommandLine -like '*exp302*' -and ($_.CommandLine -like '*windows_runner.py*' -or $_.CommandLine -like '*verify_submission_invsqrt.py*') })
if ($taskLive.Count) { throw 'Candidate verification is already live' }
$env:OPENBLAS_NUM_THREADS='1'
$taskSpecs=@(
    @{name='all_x_one_shot';args=@('-u',$taskVerifier,'tmp/exp302/inputs/invsqrt.kmb','--shots-per-x','1','--batch-size','196','--max-workers','1')},
    @{name='smoke_alternate';args=@('-u',$taskVerifier,'tmp/exp302/inputs/invsqrt.kmb','--max-x','19600','--salt','exp302-independent','--max-workers','1')},
    @{name='full_default';args=@('-u','tmp/github_publish/experiments/exp-280/windows_runner.py','run','--circuit','tmp/exp302/inputs/invsqrt.kmb','--verifier',$taskVerifier,'--output','tmp/exp302/full_jobs/default','--max-x','3133452','--workers','4','--expected-circuit-sha',$taskHash)},
    @{name='full_alternate';args=@('-u','tmp/github_publish/experiments/exp-280/windows_runner.py','run','--circuit','tmp/exp302/inputs/invsqrt.kmb','--verifier',$taskVerifier,'--output','tmp/exp302/full_jobs/alternate','--max-x','3133452','--workers','4','--expected-circuit-sha',$taskHash,'--salt','exp302-independent')}
)
$taskJobs=@()
foreach ($taskSpec in $taskSpecs) {
    $taskReceipt=Join-Path $taskOutput ($taskSpec.name+'.json')
    $taskStderr=Join-Path $taskOutput ($taskSpec.name+'.log')
    if ((Test-Path -LiteralPath $taskReceipt) -or (Test-Path -LiteralPath $taskStderr)) { throw 'Preserve existing verification files' }
    if ($taskSpec.name -like 'full_*') {
        $taskVariant=if ($taskSpec.name -eq 'full_default') {'default'} else {'alternate'}
        if (Test-Path -LiteralPath (Join-Path $taskOutput ('full_jobs/'+$taskVariant))) { throw 'Preserve existing shard directory' }
    }
    $taskProcess=Start-Process -FilePath $taskPython -ArgumentList $taskSpec.args -WorkingDirectory $taskRoot -WindowStyle Hidden -RedirectStandardOutput $taskReceipt -RedirectStandardError $taskStderr -PassThru
    $taskJobs += [pscustomobject]@{name=$taskSpec.name;pid=$taskProcess.Id;started_utc=$taskProcess.StartTime.ToUniversalTime().ToString('o');receipt=$taskReceipt;stderr=$taskStderr}
    $taskJobs | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Join-Path $taskOutput 'jobs.json') -Encoding utf8
}
$taskJobs | ConvertTo-Json -Depth 5
