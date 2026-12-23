param(
    [string]$Workspace = (Get-Location).Path,
    [ValidateSet('exp279','exp287')][string]$Experiment = 'exp279',
    [ValidatePattern('^[0-9a-f]{64}$')][string]$CandidateHash = '2dc42c7a14a29cb806efc456e1f0eee5ce9c2dc44d1471572c69fbb2ca1781a2'
)
$ErrorActionPreference = 'Stop'
$taskWorkspace = (Resolve-Path -LiteralPath $Workspace).Path
$taskPython = (Resolve-Path (Join-Path $taskWorkspace '.venv\Scripts\python.exe')).Path
$taskOutput = Join-Path $taskWorkspace "tmp\$Experiment"
$taskHash = $CandidateHash
if ((Get-FileHash -LiteralPath (Join-Path $taskOutput 'inputs\invsqrt.kmb') -Algorithm SHA256).Hash.ToLowerInvariant() -ne $taskHash) {
    throw 'Unexpected staged candidate'
}
$taskVerifier = Join-Path $taskWorkspace 'tmp\competition_data_refresh\verifiers\invsqrt\verify_submission_invsqrt.py'
if ((Get-FileHash -LiteralPath $taskVerifier -Algorithm SHA256).Hash.ToLowerInvariant() -ne 'ddef520dec6b68d1cf0a6f328ddd36d79eb84570b9192cf3f7acaf073f06733a') {
    throw 'Unexpected official verifier revision'
}
$active = @(Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object {
    $_.CommandLine -like "*windows_runner.py*$Experiment*"
})
if ($active.Count -gt 0) { throw 'Candidate sharded verification already live; monitor its process' }
$env:OPENBLAS_NUM_THREADS = '1'
$taskJobs = @()
$taskShardRoot = if ($Experiment -eq 'exp279') { 'tmp/exp280' } else { "tmp/$Experiment/full_jobs" }
foreach ($variant in @('default','alternate')) {
    $jobPath = Join-Path $taskWorkspace "$taskShardRoot/full_$variant"
    $resultPath = Join-Path $taskOutput "full_$variant.json"
    $errorPath = Join-Path $taskOutput "full_$variant.log"
    if ((Test-Path -LiteralPath $resultPath) -and (Get-Item -LiteralPath $resultPath).Length -gt 0) {
        $r = Get-Content -LiteralPath $resultPath -Raw | ConvertFrom-Json
        if ($r.status -eq 'PASS' -and $r.circuit_sha256 -eq $taskHash -and $r.verified_shots -eq 200540928) {
            $taskJobs += [pscustomobject]@{variant=$variant;existing_pass=$true}
            continue
        }
        throw 'Preserve nonempty full receipt for review'
    }
    if (Test-Path -LiteralPath $jobPath) { throw 'Existing shard directory: inspect its manifest and actual PIDs' }
    if ((Test-Path -LiteralPath $errorPath) -and (Get-Item -LiteralPath $errorPath).Length -gt 0) {
        throw 'Preserve full-run stderr for review'
    }
    $taskArgs = @('-u','tmp/github_publish/experiments/exp-280/windows_runner.py','run',
        '--circuit',"tmp/$Experiment/inputs/invsqrt.kmb",
        '--verifier','tmp/competition_data_refresh/verifiers/invsqrt/verify_submission_invsqrt.py',
        '--output',"$taskShardRoot/full_$variant",'--max-x','3133452','--workers','4',
        '--expected-circuit-sha',$taskHash)
    if ($variant -eq 'alternate') { $taskArgs += @('--salt',"$Experiment-independent") }
    $p = Start-Process -FilePath $taskPython -ArgumentList $taskArgs -WorkingDirectory $taskWorkspace `
        -WindowStyle Hidden -RedirectStandardOutput $resultPath -RedirectStandardError $errorPath -PassThru
    $taskJobs += [pscustomobject]@{
        variant=$variant;pid=$p.Id;started_utc=$p.StartTime.ToUniversalTime().ToString('o')
        receipt=$resultPath;stderr=$errorPath;shard_directory=$jobPath
        shots_per_x=64;max_x=3133452;workers=4
    }
    ConvertTo-Json -InputObject $taskJobs -Depth 5 | Set-Content -LiteralPath (Join-Path $taskOutput 'jobs_full.json') -Encoding utf8
}
$taskJobs | Format-Table variant,pid,started_utc,workers,existing_pass
