# Tier L: 16 T1 units + 15 T2 units x 3 ontology conditions, DSH + deepseek-v4.1-flash.
# One contiguous pipeline: T1 -> T2(none,gold) -> T2(pred) -> scoring.
# bi-bench/168073359 is excluded: the token-plan gateway rejects that lake's text with
# 400 data_inspection_failed (deterministic, verified 3x), so bi-bench/280113507 replaces it.
param(
  [int]$T1Jobs = 3,
  [int]$T2Jobs = 4,
  [int]$Timeout = 7200
)
$ErrorActionPreference = 'Stop'
$root = 'C:\JRTAT\Application\DSH\workspace\final_task_find_problem\case8'
$lake = Join-Path $root 'eob-lake'
$data = Join-Path $root 'OntologyBench-Data'
$runs = Join-Path $root 'runs\tier_L'
$work = 'C:\Users\jrtat\ob-work'
$harness = Join-Path $root 'OntologyBench\harness'

$t1Units = @(
  'fdabench:superstore', 'fdabench:professional_basketball', 'fdabench:world_development_indicators',
  'fdabench:app_store', 'fdabench:movielens',
  'kramabench:legal', 'kramabench:archeology', 'kramabench:environment', 'kramabench:wildfire',
  'kramabench:biomedical', 'kramabench:astronomy',
  'bi-bench:151159190', 'bi-bench:101102807', 'bi-bench:120119190', 'bi-bench:280113507',
  'relbench:rel-f1'
)
# T2 has no RelBench questions.
$t2Units = $t1Units | Where-Object { $_ -notlike 'relbench:*' }

function Stamp($msg) { Write-Host ("[{0}] {1}" -f (Get-Date -Format 'HH:mm:ss'), $msg) -ForegroundColor Cyan }

New-Item -ItemType Directory -Force -Path $runs | Out-Null
Stamp "T1: $($t1Units.Count) units (jobs=$T1Jobs)"
python (Join-Path $root 'dsh_t1\run_t1_dsh.py') --lake $lake --units @t1Units `
  --out-dir (Join-Path $runs 't1') --work-base $work --jobs $T1Jobs --timeout $Timeout
if ($LASTEXITCODE -ne 0) { throw "T1 driver exited $LASTEXITCODE" }

Stamp "T2 none+gold: $($t2Units.Count) units x 2 conditions (jobs=$T2Jobs)"
python (Join-Path $root 'dsh_t2\run_t2_dsh.py') --questions (Join-Path $data 'downstream\questions.jsonl') `
  --lake $lake --gold (Join-Path $data 'gold-ontology') --t1-dir (Join-Path $runs 't1') `
  --ontologies none gold --units @t2Units --out-dir (Join-Path $runs 't2') --work-base $work `
  --jobs $T2Jobs --timeout $Timeout
if ($LASTEXITCODE -ne 0) { throw "T2 none/gold exited $LASTEXITCODE" }

Stamp "T2 pred:dsh-deepseek: $($t2Units.Count) units (jobs=$T2Jobs)"
$env:EOB_T1_DIR = (Join-Path $runs 't1')
python (Join-Path $root 'dsh_t2\run_t2_dsh.py') --questions (Join-Path $data 'downstream\questions.jsonl') `
  --lake $lake --gold (Join-Path $data 'gold-ontology') --t1-dir (Join-Path $runs 't1') `
  --ontologies pred:dsh-deepseek --units @t2Units --out-dir (Join-Path $runs 't2') --work-base $work `
  --jobs $T2Jobs --timeout $Timeout
if ($LASTEXITCODE -ne 0) { throw "T2 pred exited $LASTEXITCODE" }

Stamp 'scoring T1 (11 metrics)'
Push-Location $harness
try {
  $env:EOB_LAKE_DIR = $lake
  $env:EOB_GOLD_DIR = Join-Path $data 'gold-ontology'
  $env:EOB_EVAL_META_DIR = Join-Path $data 'evaluation'
  $env:EOB_DATA_DIR = $data
  $env:EOB_T2_DATA_DIR = Join-Path $data 'downstream'
  python scripts\score_t1.py --t1-dir (Join-Path $runs 't1') --gold-dir $env:EOB_GOLD_DIR `
    --lake-dir $env:EOB_LAKE_DIR --meta-dir $env:EOB_EVAL_META_DIR --jobs 3
  python scripts\score_report_11metrics.py --in-dir (Join-Path $runs 't1\scores-11metrics')

  Stamp 'evaluating T2'
  python -m eob_t2.evaluate --runs-dir (Join-Path $runs 't2') --questions (Join-Path $data 'downstream\questions.jsonl')
  python scripts\score_t2_official.py --eval-jsonl (Join-Path $runs 't2\eval.jsonl') --baseline none
}
finally { Pop-Location }

Stamp 'Tier L finished'