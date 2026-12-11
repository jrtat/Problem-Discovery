# Tier L, T2 only: 15 units x 3 ontology conditions on the Command Code route.
# T1 output (runs/tier_L/t1) is reused untouched; only T2 is (re)built here.
# The token-plan gateway that produced T2 the first time ran out of quota, so this
# pass uses provider `commandcode` (model deepseek/deepseek-v4.1-flash) end to end.
param(
  [int]$Jobs = 4,
  [int]$Timeout = 7200,
  [switch]$SkipNoneGold,
  [switch]$OnlyPred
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

if (-not $env:COMMANDCODE_API_KEY) { throw 'set COMMANDCODE_API_KEY first' }
if (-not (Test-Path (Join-Path $runs 't1\summary.csv'))) { throw 'T1 output missing; run the T1 stage first' }

$t2Units = @(
  'fdabench:superstore', 'fdabench:professional_basketball', 'fdabench:world_development_indicators',
  'fdabench:app_store', 'fdabench:movielens',
  'kramabench:legal', 'kramabench:archeology', 'kramabench:environment', 'kramabench:wildfire',
  'kramabench:biomedical', 'kramabench:astronomy',
  'bi-bench:151159190', 'bi-bench:101102807', 'bi-bench:120119190', 'bi-bench:280113507'
)

function Stamp($msg) { Write-Host ("[{0}] {1}" -f (Get-Date -Format 'HH:mm:ss'), $msg) -ForegroundColor Cyan }

if (-not $OnlyPred) {
  Stamp "T2 none+gold: $($t2Units.Count) units x 2 conditions (jobs=$Jobs)"
  python (Join-Path $root 'dsh_t2\run_t2_dsh.py') --questions (Join-Path $data 'downstream\questions.jsonl') `
    --lake $lake --gold (Join-Path $data 'gold-ontology') --t1-dir (Join-Path $runs 't1') `
    --ontologies none gold --units @t2Units --out-dir (Join-Path $runs 't2') --work-base $work `
    --jobs $Jobs --timeout $Timeout
  if ($LASTEXITCODE -ne 0) { throw "T2 none/gold exited $LASTEXITCODE" }
}

Stamp "T2 pred:dsh-deepseek: $($t2Units.Count) units (jobs=$Jobs)"
$env:EOB_T1_DIR = (Join-Path $runs 't1')
python (Join-Path $root 'dsh_t2\run_t2_dsh.py') --questions (Join-Path $data 'downstream\questions.jsonl') `
  --lake $lake --gold (Join-Path $data 'gold-ontology') --t1-dir (Join-Path $runs 't1') `
  --ontologies pred:dsh-deepseek --units @t2Units --out-dir (Join-Path $runs 't2') --work-base $work `
  --jobs $Jobs --timeout $Timeout
if ($LASTEXITCODE -ne 0) { throw "T2 pred exited $LASTEXITCODE" }

Stamp 'evaluating T2'
Push-Location $harness
try {
  $env:EOB_T2_DATA_DIR = Join-Path $data 'downstream'
  $env:EOB_EVAL_META_DIR = Join-Path $data 'evaluation'
  python -m eob_t2.evaluate --runs-dir (Join-Path $runs 't2') --questions (Join-Path $data 'downstream\questions.jsonl')
  python scripts\score_t2_official.py --eval-jsonl (Join-Path $runs 't2\eval.jsonl') --baseline none
}
finally { Pop-Location }

Stamp 'Tier L T2 finished'