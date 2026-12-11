# 复现仓库里的这一批结果：10 个单元，T1 构造 → T2 三条件 → 评分。
#
#   $env:QIANWEN_TOKEN_PLAN_PERSONAL_API_KEY = 'sk-sp-...'
#   powershell -File configs\run.ps1
#
# 默认用千问 Token Plan（与仓库数据同一网关）；换网关时设 DSH_PROVIDER / DSH_MODEL，
# 并把对应的 key 放进环境变量（Command Code 是 COMMANDCODE_API_KEY）。
param(
  [int]$T1Jobs = 3,
  [int]$T2Jobs = 4,
  [int]$Timeout = 7200,
  [string]$Lake = '',
  [string]$Data = ''
)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot          # case8/
$work = Join-Path $env:USERPROFILE 'ob-work'      # 会话工作目录（勿放非系统盘，见 DEPLOY_NOTES §3b）
$runs = Join-Path $root 'runs'
$harness = Join-Path $root 'OntologyBench\harness'

if (-not $Lake) { $Lake = Join-Path $root '_artifacts\eob-lake' }
if (-not $Data) { $Data = Join-Path $root '_artifacts\OntologyBench-Data' }
if (-not (Test-Path $Lake)) { throw "lake not found: $Lake（按 DATA.md 重建）" }
if (-not (Test-Path $Data)) { throw "data package not found: $Data（按 DATA.md 下载）" }
if (-not $env:DSH_PROVIDER) { $env:DSH_PROVIDER = 'qianwen-token-plan-personal' }
if (-not $env:DSH_MODEL)    { $env:DSH_MODEL = 'deepseek-v4.1-flash' }

# 这 10 个单元就是仓库里的结果；T2 只在这些单元上有题（RelBench 无 T2）。
$units = @(
  'fdabench:superstore', 'fdabench:professional_basketball', 'fdabench:world_development_indicators',
  'kramabench:legal', 'kramabench:archeology', 'kramabench:environment',
  'kramabench:wildfire', 'kramabench:biomedical',
  'bi-bench:151159190', 'bi-bench:101102807'
)

function Stamp($m) { Write-Host ("[{0}] {1}" -f (Get-Date -Format 'HH:mm:ss'), $m) -ForegroundColor Cyan }

Stamp "T1: $($units.Count) units (provider=$env:DSH_PROVIDER, jobs=$T1Jobs)"
python (Join-Path $root 'agents\run_t1_dsh.py') --lake $Lake --units @units `
  --out-dir (Join-Path $runs 't1') --work-base $work --jobs $T1Jobs --timeout $Timeout
if ($LASTEXITCODE -ne 0) { throw "T1 exited $LASTEXITCODE" }

Stamp "T2 none + gold (jobs=$T2Jobs)"
python (Join-Path $root 'agents\run_t2_dsh.py') --questions (Join-Path $Data 'downstream\questions.jsonl') `
  --lake $Lake --gold (Join-Path $Data 'gold-ontology') --t1-dir (Join-Path $runs 't1') `
  --ontologies none gold --units @units --out-dir (Join-Path $runs 't2') --work-base $work `
  --jobs $T2Jobs --timeout $Timeout
if ($LASTEXITCODE -ne 0) { throw "T2 none/gold exited $LASTEXITCODE" }

Stamp 'T2 pred:dsh-deepseek'
python (Join-Path $root 'agents\run_t2_dsh.py') --questions (Join-Path $Data 'downstream\questions.jsonl') `
  --lake $Lake --gold (Join-Path $Data 'gold-ontology') --t1-dir (Join-Path $runs 't1') `
  --ontologies pred:dsh-deepseek --units @units --out-dir (Join-Path $runs 't2') --work-base $work `
  --jobs $T2Jobs --timeout $Timeout
if ($LASTEXITCODE -ne 0) { throw "T2 pred exited $LASTEXITCODE" }

Stamp 'scoring'
Push-Location $harness
try {
  $env:EOB_LAKE_DIR = $Lake
  $env:EOB_GOLD_DIR = Join-Path $Data 'gold-ontology'
  $env:EOB_EVAL_META_DIR = Join-Path $Data 'evaluation'
  $env:EOB_DATA_DIR = $Data
  $env:EOB_T2_DATA_DIR = Join-Path $Data 'downstream'
  python scripts\score_t1.py --t1-dir (Join-Path $runs 't1') --gold-dir $env:EOB_GOLD_DIR `
    --lake-dir $env:EOB_LAKE_DIR --meta-dir $env:EOB_EVAL_META_DIR --jobs 3
  python scripts\score_report_11metrics.py --in-dir (Join-Path $runs 't1\scores-11metrics')
  python -m eob_t2.evaluate --runs-dir (Join-Path $runs 't2') --questions (Join-Path $Data 'downstream\questions.jsonl')
  python scripts\score_t2_official.py --eval-jsonl (Join-Path $runs 't2\eval.jsonl') --baseline none
}
finally { Pop-Location }

Stamp 'done'
