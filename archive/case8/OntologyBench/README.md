# OntologyBench

This is the official repository of **"OntologyBench: Benchmarking How Agents Construct, Utilize, and Refine Ontologies for Enterprise Data"**.

- **Code**: https://github.com/HKUST-KnowComp/OntologyBench
- **Data**: https://huggingface.co/datasets/Eason-nuo/OntologyBench

**OntologyBench** is a benchmark and evaluation harness for ontology construction, downstream utilization, and feedback-driven refinement over heterogeneous enterprise data across **109 enterprise data units** spanning **BI-Bench** (83 Power BI projects), **FDABench** (10 BIRD SQLite databases), **RelBench** (10 relational databases), and **KramaBench** (6 multi-format data-lake domains).

Every ontology is represented in the **Apache Ossie** three-layer format (**Semantic Layer S**, **Mapping Layer M**, **Ontology Layer O**) extended with **EOB** executable parsing and analytical semantics metadata.

## Tasks

- **T1 — From-Scratch Ontology Construction**: Given only the masked data lake (`./lake/`), an agent or ontology builder constructs a valid three-layer Ossie + EOB ontology without access to source schemas, primary/foreign keys, or downstream tasks. Evaluated via:
  - **11-metric column-anchored objective scorer** (`S`: 5, `M`: 3, `O`: 3)
  - **Zero-omission-bias layered subjective v2 evaluator** over a fixed 6,360-item high-information slice
- **T2 — Downstream Task Utilization**: Given a switchable ontology condition (`none`, `pred:<config>`, or `gold`), a data agent answers **311 audited downstream analytical questions** (94 BI-Bench, 118 FDABench, 99 KramaBench) over the masked lake. Evaluated via official-aligned metrics (BI-Bench EX, FDABench EX, KramaBench continuous score) and paired two-sided permutation tests.
- **T3 — Feedback-Driven Ontology Repair (v2)**: Given a model-agnostic split (**118 `train_feedback`** / **86 `eval_same_unit`** / **107 `eval_cross_unit`** across 94 units), a refiner agent diagnoses training failures under strict zero-held-out-leakage controls and edits its initial T1 ontologies. Evaluated on both intrinsic ontology delta (11-metric objective + subjective v2) and held-out downstream transfer.

## Repository Structure

```text
.
├── lake_build/          # Deterministic masked data-lake downloader, masker & sha256 verifier
├── harness/             # Unified T1 / T2 / T3 v2 execution & evaluation harness
│   ├── config/          # Model family configuration template (OpenAI-compatible)
│   ├── eob_t1/          # T1 builders (claude, codex, ogda, auto_ontology), sandbox, audit, 11-metric & subj-v2 scorers
│   ├── eob_t2/          # T2 downstream runner, leak-free agent view, official evaluator & split builder
│   ├── eob_t3/          # T3 v2 zero-leakage per-dataset ontology refinement runner
│   ├── guide/           # Ossie + EOB specification, examples, check_eob.py, vendored Apache Ossie validator
│   ├── patches/         # Reproducibility patches for OGDA (sandbox, output cap, responses API, profiles, step2)
│   ├── prompts/         # T1 construction prompt template
│   └── scripts/         # CLI entrypoints for setup, running, and scoring all stages
└── gold_tools/          # Gold ontology schema/EOB & executable data verification utilities
```

> **Benchmark Data**: Frozen gold ontologies (109 units), audited downstream questions & answers (311 questions), T3 v2 splits (`splits.json`), evaluation metadata (`gold_to_lake.jsonl`, `scoring_exclusions.json`, `subjective_v2_slice.jsonl`), and all T1 (12 configs) & T3 v2 (9 configs) constructed ontologies (`predicted-ontologies/`) are distributed separately in the companion data package (`OntologyBench-Data`). Raw source lake files are **not** redistributed; rebuild them deterministically from official upstream sources using `lake_build/`.

## Quickstart

### 1. Build the Masked Data Lake

```bash
cd lake_build
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python build_lake.py --out ../eob-lake
```

Use `--lite` to skip the 3 largest units (`rel-amazon`, `rel-ratebeer`, `world_development_indicators`) for faster local testing. See [`lake_build/README.md`](lake_build/README.md) for full details and upstream licensing.

### 2. Configure Environment & Paths

Set paths pointing to your rebuilt lake and downloaded `OntologyBench-Data` directory:

```bash
export EOB_DATA_DIR=/path/to/OntologyBench-Data
export EOB_GOLD_DIR="$EOB_DATA_DIR/gold-ontology"
export EOB_T2_DATA_DIR="$EOB_DATA_DIR/downstream"
export EOB_EVAL_META_DIR="$EOB_DATA_DIR/evaluation"
export EOB_LAKE_DIR=/path/to/eob-lake
```

Install the agent & evaluation Python environment:

```bash
cd harness
EOB_T1_HOME=./.home bash scripts/setup_cli_env.sh
```

Validate the downloaded gold ontologies (all 109 units):

```bash
bash gold_tools/validate_gold.sh
```

### 3. Run & Evaluate T1 (Ontology Construction)

Generate a task matrix and run coding agents (`claude`, `codex`) or dedicated builders (`ogda`, `auto_ontology`):

```bash
cd harness
# Single-unit example
python -m eob_t1 run --method codex --model deepseek \
    --dataset fdabench --unit superstore \
    --lake "$EOB_LAKE_DIR" --out runs/t1/codex-deepseek/fdabench-superstore

# Batch execution
python scripts/make_tasks.py --lake "$EOB_LAKE_DIR" --methods claude codex --out tasks
python scripts/run_batch.py --tasks tasks/assignment.csv --lake "$EOB_LAKE_DIR" --out runs/t1 --jobs 4
```

Score T1 runs (11-metric objective + layered subjective v2):

```bash
# 11-metric objective scoring
python scripts/score_t1.py --t1-dir runs/t1 --gold-dir "$EOB_GOLD_DIR" \
    --lake-dir "$EOB_LAKE_DIR" --meta-dir "$EOB_EVAL_META_DIR" --jobs 8
python scripts/score_report_11metrics.py --in-dir runs/t1/scores-11metrics

# Layered subjective v2 scoring (OpenAI-compatible judge API)
export OPENAI_BASE_URL="<your-url>"
export OPENAI_API_KEY="<your-api-key>"
python scripts/score_subjective_v2.py --t1-dir runs/t1 \
    --gold-dir "$EOB_GOLD_DIR" --lake-dir "$EOB_LAKE_DIR" --meta-dir "$EOB_EVAL_META_DIR" \
    --slice-path "$EOB_EVAL_META_DIR/subjective_v2_slice.jsonl" \
    --model deepseek-v4.1-flash --threads 16 --batch-size 20
```

### 4. Run & Evaluate T2 (Downstream Task Utilization)

```bash
cd harness
export EOB_T1_DIR="$(pwd)/runs/t1"

# Run T2 under switchable ontology conditions (none / gold / pred:<config>)
python scripts/run_t2.py --methods codex --model deepseek --effort high \
    --ontologies none gold pred:codex-deepseek \
    --questions "$EOB_T2_DATA_DIR/questions.jsonl" \
    --out-dir runs/t2 --jobs 4

# Evaluate answers and compute official-aligned metrics + paired permutation p-values
python -m eob_t2.evaluate --runs-dir runs/t2 --questions "$EOB_T2_DATA_DIR/questions.jsonl"
python scripts/score_t2_official.py --eval-jsonl runs/t2/eval.jsonl --baseline none
```

### 5. Run & Evaluate T3 v2 (Feedback-Driven Ontology Repair)

```bash
cd harness
# 1) Build strictly zero-held-out-leakage train_feedback packages
python scripts/build_t3_feedback.py \
    --t1-runs runs/t1 \
    --t2-eval runs/t2/eval.jsonl \
    --t2-runs runs/t2 \
    --questions "$EOB_T2_DATA_DIR/questions.jsonl" \
    --splits "$EOB_DATA_DIR/splits/splits.json" \
    --out-dir runs/t3-bundle

# 2) Run T3 v2 refinement (single config or all configs)
python scripts/run_t3_v2.py --label codex-deepseek-self --dataset all \
    --bundle-dir runs/t3-bundle --lake-dir "$EOB_LAKE_DIR" --out-dir runs/t3-v2

# 3) Normalize, validate, and register refined ontologies for T2 re-evaluation
python scripts/prepare_t2_from_t3_v2.py \
    --runs-dir runs/t3-v2 --bundle-dir runs/t3-bundle --out-dir runs/t1-t3v2-registry

# 4) Score intrinsic ontology deltas (11-metric objective & subjective v2)
python scripts/score_t3_v2_t1.py \
    --plan runs/t3-bundle/t3_v2_plan.json --splits "$EOB_DATA_DIR/splits/splits.json" \
    --t3-runs runs/t1-t3v2-registry/runs --base-runs runs/t1 \
    --base-scores runs/t1/scores-11metrics/runs.jsonl \
    --gold-dir "$EOB_GOLD_DIR" --lake-dir "$EOB_LAKE_DIR" --meta-dir "$EOB_EVAL_META_DIR" \
    --out-dir runs/t3-v2-scores

# 5) Re-run T2 on refined ontologies and score Train / Same-unit / Cross-unit / Held-out splits
EOB_T1_DIR="$(pwd)/runs/t1-t3v2-registry" python scripts/run_t2.py \
    --methods codex --model deepseek --effort high \
    --ontologies pred:t3v2-codex-deepseek-self \
    --questions "$EOB_T2_DATA_DIR/questions_blind.jsonl" \
    --out-dir runs/t3-v2-downstream --jobs 4

python scripts/score_t3_downstream.py \
    --runs-dir runs/t3-v2-downstream --out-dir runs/t3-v2-downstream-scores \
    --questions "$EOB_T2_DATA_DIR/questions.jsonl" --splits "$EOB_DATA_DIR/splits/splits.json"
```

For full setup details (including OGDA and NVIDIA `auto-ontology` baselines), see [`harness/RUNBOOK.md`](harness/RUNBOOK.md).

## License

- Code in this repository is licensed under the **Apache License 2.0** (see [`LICENSE`](LICENSE)).
- Upstream data sources downloaded by `lake_build/` retain their original licenses; see [`lake_build/README.md`](lake_build/README.md).
- Vendored Apache Ossie schemas and validator in `harness/guide/ossie/` are licensed under Apache-2.0 (`apache/ossie`).

## Citation

```bibtex
@misc{gao2026ontologybench,
  title  = {OntologyBench: Benchmarking How Agents Construct, Utilize, and Refine Ontologies for Enterprise Data},
  author = {Yisen Gao and Boyi Zhang and Hong Ting Tsang and Runyu Zhou and Qiqi Wu and Lijinfen Wan and Qidi Kong and Minho Joh and Jinyu Wu and Jiawei Zhou and Haoyu Huang and Zhongwei Xie and Yufei Li and Qiao Xiao and Jiaxin Bai and Yangqiu Song},
  year   = {2026}
}
```
