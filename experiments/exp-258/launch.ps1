param([string]$Workspace = (Get-Location).Path)
$ErrorActionPreference = 'Stop'
$taskWorkspace = (Resolve-Path -LiteralPath $Workspace).Path
$taskPython = (Resolve-Path (Join-Path $taskWorkspace '.venv\Scripts\python.exe')).Path
$taskOutput = Join-Path $taskWorkspace 'tmp\exp258'
$taskCandidate = Join-Path $taskOutput 'inputs\invsqrt.kmb'
$taskHash = '41ac27107e5494356d00fc8f5533ee6ef4729b0d3546183e10b5016c8806f18b'
if ((Get-FileHash -LiteralPath $taskCandidate -Algorithm SHA256).Hash.ToLowerInvariant() -ne $taskHash) {
    throw 'Unexpected staged candidate hash'
}
$activeInv = @(Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object {
    $_.CommandLine -like '*verify_submission_invsqrt.py*exp258*'
})
if ($activeInv.Count -gt 0) { throw 'Candidate verification is already running; monitor actual PIDs' }
$env:OPENBLAS_NUM_THREADS = '1'
$taskJobs = @()
foreach ($variant in @('default', 'alternate')) {
    $resultPath = Join-Path $taskOutput "full_$variant.json"
    $errorPath = Join-Path $taskOutput "full_$variant.log"
    if ((Test-Path -LiteralPath $resultPath) -and (Get-Item -LiteralPath $resultPath).Length -gt 0) {
        $existing = Get-Content -LiteralPath $resultPath -Raw | ConvertFrom-Json
        if ($existing.status -eq 'PASS' -and $existing.verified_shots -eq 200540928 -and $existing.circuit_sha256 -eq $taskHash) {
            $taskJobs += [pscustomobject]@{ variant = $variant; existing_pass = $true }
            continue
        }
        throw "Preserve nonempty $variant result for inspection"
    }
    if ((Test-Path -LiteralPath $errorPath) -and (Get-Item -LiteralPath $errorPath).Length -gt 0) {
        throw "Preserve $variant stderr for inspection"
    }
    $taskArgs = @('-u', 'tmp/competition_data_refresh/verifiers/invsqrt/verify_submission_invsqrt.py',
        'tmp/exp258/inputs/invsqrt.kmb', '--max-workers', '4')
    if ($variant -eq 'alternate') { $taskArgs += @('--salt', 'exp258-independent') }
    $taskProcess = Start-Process -FilePath $taskPython -ArgumentList $taskArgs -WorkingDirectory $taskWorkspace `
        -WindowStyle Hidden -RedirectStandardOutput $resultPath -RedirectStandardError $errorPath -PassThru
    $taskJobs += [pscustomobject]@{
        variant = $variant; pid = $taskProcess.Id
        started_utc = $taskProcess.StartTime.ToUniversalTime().ToString('o')
        receipt = "tmp/exp258/full_$variant.json"; stderr = "tmp/exp258/full_$variant.log"
        shots_per_x = 64; max_workers = 4
    }
    ConvertTo-Json -InputObject $taskJobs -Depth 4 | Set-Content -LiteralPath (Join-Path $taskOutput 'jobs.json') -Encoding utf8
}
$taskJobs | Format-Table variant, pid, started_utc, existing_pass
