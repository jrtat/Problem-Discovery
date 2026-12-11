# Tier L, T2 resume: run ONLY the conditions that are missing, then evaluate.
# The `none` condition already completed; `gold` and `pred` are re-run from scratch
# because their sessions were killed mid-flight (no run.json is written for those).
param(
  [int]$Jobs = 4,
  [int]$Timeout = 7200,
  [string[]]$Conditions = @('gold', 'pred:dsh-deepseek')
)
$ErrorActionPreference = 'Stop'
$root = 'C:\JRTAT\Application\DSH\workspace\final_task_find_problem\case8'
$lake = Join-Path $root 'eob-lake'
$data = Join-Path $root 'OntologyBench-Data'
$runs = Join-Path $root 'runs\tier_L'
$work = 'C:\Users\jrtat\ob-work'
$harness = Join-Path $root 'OntologyBench\harness'
$env:DSH_PROVIDER = 'commandcode'
$env:DSH_MODEL = 'deepseek-v4.1-flash'
$env:EOB_T1_DIR = (Join-Path $runs 't1')

if (-not $env:COMMANDCODE_API_KEY) { throw 'set COMMANDCODE_API_KEY first' }

$t2Units = @(
  'fdabench:superstore', 'fdabench:professional_basketball', 'fdabench:world_development_indicators',
  'fdabench:app_store', 'fdabench:movielens',
  'kramabench:legal', 'kramabench:archeology', 'kramabench:environment', 'kramabench:wildfire',
  'kramabench:biomedical', 'kramabench:astronomy',
  'bi-bench:151159190', 'bi-bench:101102807', 'bi-bench:120119190', 'bi-bench:280113507'
)

function Stamp($m) { Write-Host ("[{0}] {1}" -f (Get-Date -Format 'HH:mm:ss'), $m) -ForegroundColor Cyan }

foreach ($cond in $Conditions) {
  $dirName = $cond -replace ':', '_'
  $existing = Get-ChildItem (Join-Path $runs "t2\$dirName") -Directory -ErrorAction SilentlyContinue |
    Where-Object { Test-Path (Join-Path $_.FullName 'run.json') }
  if ($existing -and $existing.Count -eq $t2Units.Count) { Stamp "$cond already complete ($($existing.Count) runs); skip"; continue }

  # remove a partial tree for this condition, and any half-finished staging copy
  if (Test-Path (Join-Path $runs "t2\$dirName")) { Remove-Item (Join-Path $runs "t2\$dirName") -Recurse -Force }
  if (Test-Path (Join-Path $work "case8-t2\$dirName")) {
    Get-ChildItem (Join-Path $work "case8-t2\$dirName") -Recurse -File -Force -ErrorAction SilentlyContinue |
      ForEach-Object { try { $_.IsReadOnly = $false } catch {} }
    Remove-Item (Join-Path $work "case8-t2\$dirName") -Recurse -Force
  }

  Stamp "$cond : $($t2Units.Count) units (jobs=$Jobs)"
  python (Join-Path $root 'dsh_t2\run_t2_dsh.py') --questions (Join-Path $data 'downstream\questions.jsonl') `
    --lake $lake --gold (Join-Path $data 'gold-ontology') --t1-dir (Join-Path $runs 't1') `
    --ontologies $cond --units @t2Units --out-dir (Join-Path $runs 't2') --work-base $work `
    --jobs $Jobs --timeout $Timeout
  if ($LASTEXITCODE -ne 0) { throw "$cond exited $LASTEXITCODE" }
}

Stamp 'evaluating T2 over all present conditions'
Push-Location $harness
try {
  $env:EOB_T2_DATA_DIR = Join-Path $data 'downstream'
  $env:EOB_EVAL_META_DIR = Join-Path $data 'evaluation'
  python -m eob_t2.evaluate --runs-dir (Join-Path $runs 't2') --questions (Join-Path $data 'downstream\questions.jsonl')
  python scripts\score_t2_official.py --eval-jsonl (Join-Path $runs 't2\eval.jsonl') --baseline none
}
finally { Pop-Location }

Stamp 'resume finished'