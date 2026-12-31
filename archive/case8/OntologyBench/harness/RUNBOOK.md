# OntologyBench Harness Runbook

This runbook explains how to configure environments and run all three benchmark stages (**T1**, **T2**, **T3 v2**) plus all evaluators.

## 1. Environment Setup

### Coding-Agent & Evaluator Python Environment
```bash
cd harness
export EOB_T1_HOME="$(pwd)/.home"
bash scripts/setup_cli_env.sh
```
This installs `pandas`, `pyarrow`, `duckdb`, `openpyxl`, `scipy`, `scikit-learn`, `pyyaml`, `jsonschema`, and domain parsers into `$EOB_T1_HOME/envs/agent`.

### Coding-Agent CLIs (`claude` and `codex`)
Install and authenticate [Claude Code](https://docs.anthropic.com/en/docs/claude-code) (`claude`) and/or [Codex CLI](https://github.com/openai/codex) (`codex`).
Optional environment overrides:
- `EOB_CLAUDE_BIN` (default: `claude`)
- `EOB_CODEX_BIN` (default: `codex`)
- `EOB_CODEX_HOME` (default: `~/.codex`)
- `EOB_CLI_MODEL_<METHOD>_<FAMILY>` (e.g., `EOB_CLI_MODEL_CLAUDE_DEEPSEEK`, `EOB_CLI_MODEL_CODEX_GPT`)

### Dedicated Ontology Builders (Optional)
1. **OGDA**:
   ```bash
   EOB_T1_HOME="$(pwd)/.home" OGDA_SRC=/path/to/ogda-ossie-adapted bash scripts/setup_ogda.sh
   ```
   Applies all 5 patches in `harness/patches/` (OS sandbox, no per-call output cap, Responses API support, model profiles, and Step 2 multi-file/timeout robustness).
2. **NVIDIA `auto-ontology`**:
   ```bash
   EOB_T1_HOME="$(pwd)/.home" AO_SRC=/path/to/auto-ontology bash scripts/setup_auto_ontology.sh
   ```
   Requires an embedding endpoint (`EOB_EMBED_BASE_URL`) and rerank endpoint (`EOB_RERANK_ENDPOINT`); see `config/models.yaml`.

### OpenAI-Compatible API Configuration (`config/models.yaml`)
Configure endpoints and keys via environment variables:
```bash
export OPENAI_BASE_URL="https://api.openai.com/v1"
export OPENAI_API_KEY="<your-key>"
# Or per family:
# export EOB_BASE_URL_DEEPSEEK="https://api.deepseek.com/v1"
# export EOB_API_KEY_DEEPSEEK="<your-key>"
# export EOB_MODEL_DEEPSEEK="deepseek-v4.1-flash"
```
Verify configuration and sandbox detection:
```bash
python -m eob_t1 info
```

---

## 2. Stage T1 — Ontology Construction & Evaluation

### Run T1
```bash
# Generate task list (supports --shards N for distributed execution)
python scripts/make_tasks.py --lake "$EOB_LAKE_DIR" --methods claude codex --out tasks

# Execute batch (resumable: finished runs with final status are skipped)
python scripts/run_batch.py --tasks tasks/assignment.csv --lake "$EOB_LAKE_DIR" --out runs/t1 --jobs 4 --timeout 3600

# Check status and write runs/t1/summary.csv
python scripts/run_batch.py --tasks tasks/assignment.csv --out runs/t1 --check
```

### Evaluate T1 (11-Metric Objective + Layered Subjective v2)
```bash
# Single-unit quick objective check
python -m eob_t1.score --dataset fdabench --unit superstore \
    --pred runs/t1/codex-deepseek/fdabench-superstore/eob \
    --gold-root "$EOB_GOLD_DIR" --lake "$EOB_LAKE_DIR" --meta "$EOB_EVAL_META_DIR"

# Full batch 11-metric objective scoring
python scripts/score_t1.py --t1-dir runs/t1 --gold-dir "$EOB_GOLD_DIR" \
    --lake-dir "$EOB_LAKE_DIR" --meta-dir "$EOB_EVAL_META_DIR" --jobs 8
python scripts/score_report_11metrics.py --in-dir runs/t1/scores-11metrics

# Full batch layered subjective v2 scoring (uses frozen 6,360-item slice)
python scripts/score_subjective_v2.py --t1-dir runs/t1 \
    --gold-dir "$EOB_GOLD_DIR" --lake-dir "$EOB_LAKE_DIR" --meta-dir "$EOB_EVAL_META_DIR" \
    --slice-path "$EOB_EVAL_META_DIR/subjective_v2_slice.jsonl" \
    --model deepseek-v4.1-flash --threads 16 --batch-size 20
```

---

## 3. Stage T2 — Downstream Task Utilization & Evaluation

```bash
export EOB_T1_DIR="$(pwd)/runs/t1"

# Smoke test (12 curated questions across BI-Bench, FDABench, KramaBench)
python scripts/run_t2.py --smoke --methods codex --model deepseek --effort high \
    --ontologies none gold pred:codex-deepseek \
    --questions "$EOB_T2_DATA_DIR/questions.jsonl" \
    --out-dir runs/t2-smoke --jobs 3

# Full 311-question run (use --max-batch-size 5 for large units)
python scripts/run_t2.py --methods codex --model deepseek --effort high \
    --ontologies none gold pred:codex-deepseek \
    --questions "$EOB_T2_DATA_DIR/questions.jsonl" \
    --max-batch-size 5 --out-dir runs/t2 --jobs 4

# Official-aligned scoring + paired permutation tests
python -m eob_t2.evaluate --runs-dir runs/t2 --questions "$EOB_T2_DATA_DIR/questions.jsonl"
python scripts/score_t2_official.py --eval-jsonl runs/t2/eval.jsonl --baseline none
```

---

## 4. Stage T3 v2 — Feedback-Driven Ontology Repair & Evaluation

```bash
# 1. Build verified zero-held-out-leakage train_feedback bundle
python scripts/build_t3_feedback.py \
    --t1-runs runs/t1 \
    --t2-eval runs/t2/eval.jsonl \
    --t2-runs runs/t2 \
    --questions "$EOB_T2_DATA_DIR/questions.jsonl" \
    --splits "$EOB_DATA_DIR/splits/splits.json" \
    --out-dir runs/t3-bundle

# 2. Run refinement (all 9 configs x 3 datasets = 27 tasks, or single label)
python scripts/run_t3_v2_all.py \
    --bundle-dir runs/t3-bundle --lake-dir "$EOB_LAKE_DIR" \
    --out-dir runs/t3-v2 --jobs 3 --skip-existing

# 3. Validate & register refined ontologies
python scripts/prepare_t2_from_t3_v2.py \
    --runs-dir runs/t3-v2 --bundle-dir runs/t3-bundle --out-dir runs/t1-t3v2-registry

# 4. Score T3 v2 intrinsic quality (11-metric objective & subjective v2)
python scripts/score_t3_v2_t1.py \
    --plan runs/t3-bundle/t3_v2_plan.json --splits "$EOB_DATA_DIR/splits/splits.json" \
    --t3-runs runs/t1-t3v2-registry/runs --base-runs runs/t1 \
    --base-scores runs/t1/scores-11metrics/runs.jsonl \
    --gold-dir "$EOB_GOLD_DIR" --lake-dir "$EOB_LAKE_DIR" --meta-dir "$EOB_EVAL_META_DIR" \
    --out-dir runs/t3-v2-scores

python scripts/score_t3_v2_subjv2.py \
    --plan runs/t3-bundle/t3_v2_plan.json --splits "$EOB_DATA_DIR/splits/splits.json" \
    --t3-runs runs/t1-t3v2-registry/runs --base-runs runs/t1 \
    --base-subj runs/t1/scores-subjective-v2/runs.jsonl \
    --slice-path "$EOB_EVAL_META_DIR/subjective_v2_slice.jsonl" \
    --gold-dir "$EOB_GOLD_DIR" --lake-dir "$EOB_LAKE_DIR" --meta-dir "$EOB_EVAL_META_DIR" \
    --model deepseek-v4.1-flash --out-dir runs/t3-v2-subjv2

# 5. Re-evaluate downstream T2 on refined ontologies and report split breakdown
EOB_T1_DIR="$(pwd)/runs/t1-t3v2-registry" python scripts/run_t2.py \
    --methods codex --model deepseek --effort high \
    --ontologies pred:t3v2-codex-deepseek-self \
    --questions "$EOB_T2_DATA_DIR/questions_blind.jsonl" \
    --max-batch-size 5 --out-dir runs/t3-v2-downstream --jobs 4

python scripts/score_t3_downstream.py \
    --runs-dir runs/t3-v2-downstream --out-dir runs/t3-v2-downstream-scores \
    --questions "$EOB_T2_DATA_DIR/questions.jsonl" --splits "$EOB_DATA_DIR/splits/splits.json"
```
