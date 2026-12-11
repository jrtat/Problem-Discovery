# Run one KC-Bench sampling tier with the official harness (llm_agent) and
# deepseek-v4.1-flash on the Qianwen Token Plan endpoint.
#
#   powershell -ExecutionPolicy Bypass -File .\run_tier.ps1 -Tier S
#   powershell -ExecutionPolicy Bypass -File .\run_tier.ps1 -Tier M -Concurrency 3
#
# Results:  KC-Bench\data\KC-Bench\simulations\tier_<Tier>_<domain>.json
# Tokens:   case9\usage_<Tier>.jsonl   (one line per LLM call, via the kc patch)
param(
  [string]$Tier = 'S',
  [int]$Concurrency = 3,
  [int]$MaxSteps = 30,
  [switch]$NumTrials1
)
$ErrorActionPreference = 'Stop'
$root    = Split-Path -Parent $MyInvocation.MyCommand.Path
$bench   = Join-Path $root 'KC-Bench'
$venv    = 'C:\Users\jrtat\kcb-venv'
$kc      = Join-Path $venv 'Scripts\kc.exe'
$plan    = Get-Content (Join-Path $root "tier_$Tier.json") -Raw | ConvertFrom-Json

if (-not (Test-Path $kc)) { throw "kc not found at $kc" }
if (-not (Test-Path (Join-Path $bench '.env'))) { throw "missing $bench\.env" }

$env:KCB_USAGE_LOG = Join-Path $root "usage_$Tier.jsonl"
if (Test-Path $env:KCB_USAGE_LOG) { Remove-Item $env:KCB_USAGE_LOG -Force }
$logDir = Join-Path $root 'logs'
New-Item -ItemType Directory -Force -Path $logDir | Out-Null

Push-Location $bench
try {
  foreach ($domain in @('region','retail','personalAssistant')) {
    $ids = @($plan.domains.$domain)
    $saveTo = "tier_${Tier}_$domain"
    $common = @('run','--domain',$domain,'--num-trials','1','--max-steps',$MaxSteps,
                '--max-concurrency',$Concurrency,'--save-to',$saveTo,'--log-level','ERROR')
    Write-Host "== $domain ($($ids.Count)) -> $saveTo" -ForegroundColor Cyan
    $sw = [Diagnostics.Stopwatch]::StartNew()
    # Run kc via Start-Process: kc writes loguru records to stderr, and a plain
    # `& kc ... 2>&1` makes PowerShell 5.1 raise NativeCommandError and abort.
    $argList = @($common)
    if (-not ($ids.Count -eq 1 -and $ids[0] -eq '__ALL__')) { $argList += @('--task-ids') + $ids }
    $outLog = Join-Path $logDir "$saveTo.stdout.log"
    $errLog = Join-Path $logDir "$saveTo.stderr.log"
    $proc = Start-Process -FilePath $kc -ArgumentList $argList -NoNewWindow -Wait -PassThru `
              -RedirectStandardOutput $outLog -RedirectStandardError $errLog
    Get-Content $outLog -Tail 12 -ErrorAction SilentlyContinue | Out-Host
    if ($proc.ExitCode -ne 0) { throw "kc failed for $domain (exit $($proc.ExitCode)); see $errLog" }
    "{0,-18} {1,7:N0}s" -f $domain, $sw.Elapsed.TotalSeconds
  }
} finally {
  Pop-Location
}
Write-Host "done. inspect with:" -ForegroundColor Green
Write-Host "  $kc view --dir $bench\data\KC-Bench\simulations"