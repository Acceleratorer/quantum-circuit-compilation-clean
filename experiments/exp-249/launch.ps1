param([string]$Workspace = (Get-Location).Path)
$ErrorActionPreference = 'Stop'
$taskWorkspace = (Resolve-Path -LiteralPath $Workspace).Path
$taskPython = (Resolve-Path (Join-Path $taskWorkspace '.venv\Scripts\python.exe')).Path
$taskOutput = Join-Path $taskWorkspace 'tmp\exp249'
$taskCandidate = Join-Path $taskOutput 'invsqrt.kmb'
if ((Get-FileHash -LiteralPath $taskCandidate -Algorithm SHA256).Hash.ToLowerInvariant() -ne '56938053beb580577bfbd63c43619f4cb80f5b9ed845e6838626166d17e809e5') {
    throw 'Unexpected candidate hash'
}
$activeInv = @(Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object {
    $_.CommandLine -like '*verify_submission_invsqrt.py*exp249*'
})
if ($activeInv.Count -gt 0) { throw 'Existing candidate verification is still running; monitor its PID' }
$env:OPENBLAS_NUM_THREADS = '1'
$taskJobs = @()
foreach ($variant in @('default', 'alternate')) {
    $resultPath = Join-Path $taskOutput "$variant.json"
    $errorPath = Join-Path $taskOutput "$variant.log"
    if ((Test-Path -LiteralPath $resultPath) -and (Get-Item -LiteralPath $resultPath).Length -gt 0) {
        $existing = Get-Content -LiteralPath $resultPath -Raw | ConvertFrom-Json
        if ($existing.status -eq 'PASS' -and $existing.verified_shots -ge 200540928 -and $existing.circuit_sha256 -eq '56938053beb580577bfbd63c43619f4cb80f5b9ed845e6838626166d17e809e5') {
            $taskJobs += [pscustomobject]@{ variant = $variant; existing_pass = $true }
            continue
        }
        throw "Preserve nonempty $variant result for inspection"
    }
    $taskArgs = @('-u', 'tmp/competition_data_refresh/verifiers/invsqrt/verify_submission_invsqrt.py',
        'tmp/exp249/invsqrt.kmb', '--max-workers', '4')
    if ($variant -eq 'alternate') { $taskArgs += @('--salt', 'exp249-independent') }
    $taskProcess = Start-Process -FilePath $taskPython -ArgumentList $taskArgs -WorkingDirectory $taskWorkspace `
        -WindowStyle Hidden -RedirectStandardOutput $resultPath -RedirectStandardError $errorPath -PassThru
    $taskJobs += [pscustomobject]@{
        variant = $variant; pid = $taskProcess.Id
        started_utc = $taskProcess.StartTime.ToUniversalTime().ToString('o')
        receipt = "tmp/exp249/$variant.json"; stderr = "tmp/exp249/$variant.log"
        shots_per_x = 64; max_workers = 4
    }
    ConvertTo-Json -InputObject $taskJobs -Depth 4 | Set-Content -LiteralPath (Join-Path $taskOutput 'jobs.json') -Encoding utf8
}
$taskJobs | Format-Table variant, pid, started_utc, existing_pass
