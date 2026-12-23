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
$active = @(Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object {
    $_.CommandLine -like "*verify_submission_invsqrt.py*$Experiment*"
})
if ($active.Count -gt 0) { throw 'Verification is already live; inspect its PID/start time' }
$env:OPENBLAS_NUM_THREADS = '1'
$taskJobs = @()
$variants = @(
    @{ name='all_x_one_shot'; extra=@('--shots-per-x','1','--batch-size','196'); shots=3133452 },
    @{ name='smoke_default'; extra=@('--max-x','19600'); shots=1254400 },
    @{ name='smoke_alternate'; extra=@('--max-x','19600','--salt',"$Experiment-independent"); shots=1254400 }
)
foreach ($variant in $variants) {
    $resultPath = Join-Path $taskOutput ($variant.name + '.json')
    $errorPath = Join-Path $taskOutput ($variant.name + '.log')
    if ((Test-Path -LiteralPath $resultPath) -and (Get-Item -LiteralPath $resultPath).Length -gt 0) {
        $r = Get-Content -LiteralPath $resultPath -Raw | ConvertFrom-Json
        if ($r.status -eq 'PASS' -and $r.circuit_sha256 -eq $taskHash -and $r.verified_shots -eq $variant.shots) {
            $taskJobs += [pscustomobject]@{ variant=$variant.name; existing_pass=$true }
            continue
        }
        throw 'Preserve nonempty receipt for review'
    }
    if ((Test-Path -LiteralPath $errorPath) -and (Get-Item -LiteralPath $errorPath).Length -gt 0) {
        throw 'Preserve nonempty stderr for review'
    }
    $taskArgs = @('-u','tmp/competition_data_refresh/verifiers/invsqrt/verify_submission_invsqrt.py',
                  "tmp/$Experiment/inputs/invsqrt.kmb",'--max-workers','1') + $variant.extra
    $p = Start-Process -FilePath $taskPython -ArgumentList $taskArgs -WorkingDirectory $taskWorkspace `
        -WindowStyle Hidden -RedirectStandardOutput $resultPath -RedirectStandardError $errorPath -PassThru
    $taskJobs += [pscustomobject]@{
        variant=$variant.name; pid=$p.Id; started_utc=$p.StartTime.ToUniversalTime().ToString('o')
        receipt=$resultPath; stderr=$errorPath; expected_shots=$variant.shots
    }
    ConvertTo-Json -InputObject $taskJobs -Depth 5 | Set-Content -LiteralPath (Join-Path $taskOutput 'jobs_checks.json') -Encoding utf8
}
$taskJobs | Format-Table variant,pid,started_utc,existing_pass
