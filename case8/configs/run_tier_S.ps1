# Tier S: 6 T1 units + 5 T2 units x 3 ontology conditions (DSH + deepseek-v4.1-flash)
# Usage:  powershell -ExecutionPolicy Bypass -File .\run_tier_S.ps1
# Time:   about 1.5 h wall clock at --jobs 3 (see plan_sampling_time.md)
param(
  [int]$Jobs = 3,
  [int]$Timeout = 3600,
  [switch]$SkipT1,
  [switch]$OnlyPred
)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$lake = Join-Path $root 'eob-lake'
$data = Join-Path $root 'OntologyBench-Data'
$runs = Join-Path $root 'runs\tier_S'
$work = 'C:\Users\jrtat\ob-work'

if (-not $env:QIANWEN_TOKEN_PLAN_PERSONAL_API_KEY) {
  throw 'set QIANWEN_TOKEN_PLAN_PERSONAL_API_KEY first'
}

$t1Units = @('fdabench:superstore','fdabench:professional_basketball','kramabench:legal',
             'kramabench:archeology','bi-bench:151159190','bi-bench:101102807')
$t2Units = @('fdabench:superstore','fdabench:professional_basketball','kramabench:legal',
             'kramabench:archeology','bi-bench:151159190','bi-bench:101102807')

if (-not $OnlyPred) {
  # Phase A: T1 builds the ontologies that T2-pred later consumes.
  if (-not $SkipT1) {
    Write-Host "== T1 ($($t1Units.Count) units)" -ForegroundColor Cyan
    & python (Join-Path $root 'dsh_t1\run_t1_dsh.py') --lake $lake --units @t1Units `
      --out-dir (Join-Path $runs 't1') --work-base $work --jobs $Jobs --timeout $Timeout
  }
  # Phase A: none / gold do not depend on T1, so they can run right after (or alongside).
  Write-Host "== T2 none + gold" -ForegroundColor Cyan
  & python (Join-Path $root 'dsh_t2\run_t2_dsh.py') --questions (Join-Path $data 'downstream\questions.jsonl') `
    --lake $lake --gold (Join-Path $data 'gold-ontology') --t1-dir (Join-Path $runs 't1') `
    --ontologies none gold --units @t2Units --out-dir (Join-Path $runs 't2') --work-base $work `
    --jobs $Jobs --timeout $Timeout
}

# Phase B: pred (needs T1's runs/<cfg>/<unit>/eob + summary.csv).
Write-Host "== T2 pred:dsh-deepseek" -ForegroundColor Cyan
$env:EOB_T1_DIR = (Join-Path $runs 't1')
& python (Join-Path $root 'dsh_t2\run_t2_dsh.py') --questions (Join-Path $data 'downstream\questions.jsonl') `
  --lake $lake --gold (Join-Path $data 'gold-ontology') --t1-dir (Join-Path $runs 't1') `
  --ontologies pred:dsh-deepseek --units @t2Units --out-dir (Join-Path $runs 't2') --work-base $work `
  --jobs $Jobs --timeout $Timeout

Write-Host "== done; score with:" -ForegroundColor Green
Write-Host "  python dsh_t2\..\OntologyBench\harness\scripts\score_t2_official.py --eval-jsonl $runs\t2\eval.jsonl --baseline none"
