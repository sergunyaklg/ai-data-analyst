# AI Data Analyst Architecture

## Architecture Summary

Use a single governed analytics orchestrator with skills, deterministic policy gates, semantic catalog resolution, read-only tools, quality checks, and auditable run artifacts.

Do not start with a complex multi-agent system. The first design keeps autonomy bounded and makes each stage reviewable.

## Directory Structure

```text
ai-data-analyst/
├── AGENTS.md
├── README.md
├── CHANGELOG.md
├── LICENSE
├── pyproject.toml
├── .env.example
├── .gitignore
├── specs/
├── docs/
├── semantic/
├── src/ai_data_analyst/
├── .agents/skills/
├── evals/
├── tests/
├── fixtures/
├── scripts/
├── ui/
├── runs/
└── .github/workflows/
```

Major directories:

- `specs/`: source-of-truth product, architecture, security, evaluation, and BDD contracts.
- `semantic/`: metric, dimension, entity, join, source, rule, and glossary catalog.
- `src/ai_data_analyst/`: application code grouped by orchestration, planning, policy, tools, quality, analysis, review, rendering, API, and observability.
- `.agents/skills/`: project-specific Agent Skills with progressive disclosure.
- `fixtures/`: reproducible demo data and golden datasets.
- `evals/`: scenario-based evaluation suite.
- `runs/`: local run artifacts, excluded from source control except `.gitkeep`.
- `ui/`: local demo interface.

## Components

```text
UI / API
    ↓
Analytics Orchestrator
    ↓
Intent + Metric + Schema Resolution
    ↓
Analysis Planner
    ↓
Policy Gate
    ↓
ClickHouse / Data Lake / Python tools
    ↓
Data Quality Validator
    ↓
Result Validator
    ↓
Insight Reviewer
    ↓
Response Renderer
```

Component responsibilities:

- API/UI accepts questions and displays plan, progress, evidence, SQL, and final answer.
- Orchestrator coordinates stages and writes run artifacts.
- Intent resolver maps user questions to query types.
- Semantic resolver maps terms to metric definitions and dimensions.
- Planner creates a structured analysis plan before execution.
- Policy gate validates SQL, file access, tool permissions, limits, and authority tier.
- Tool layer exposes read-only ClickHouse, Data Lake, filesystem artifact, and Python analysis operations.
- Data-quality validator checks freshness, missing dates, duplicates, nulls, ranges, and schema drift.
- Analysis workflows compute metrics, comparisons, contributions, root-cause decompositions, and statistical tests.
- Insight reviewer prevents unsupported causal claims and enforces fact/hypothesis separation.
- Renderer returns a structured response with audit evidence.

## Technology Stack

Proposed stack, pending version verification and approval before installation:

- Python 3.12;
- FastAPI for API;
- Pydantic v2 for contracts;
- SQLGlot for SQL parsing and policy validation;
- DuckDB for local fixture SQL;
- pandas or Polars plus PyArrow for local Data Lake fixtures;
- ClickHouse Connect or official ClickHouse client for future production read-only access;
- pytest for tests;
- Ruff and mypy for quality gates;
- Streamlit or a small static UI for demo;
- structured JSON logging;
- GitHub Actions.

## Semantic Layer

Semantic catalog files:

- `metrics.yaml`;
- `dimensions.yaml`;
- `entities.yaml`;
- `joins.yaml`;
- `data_sources.yaml`;
- `business_rules.yaml`;
- `glossary.yaml`.

Rules:

- no metric formula lives only in a prompt;
- every metric has owner, source, aggregation, expression, date field, dimensions, filters, grain, limitations, validation, and synonyms;
- ambiguous metric resolution must ask for clarification or use an explicit documented default;
- joins declare cardinality and uniqueness checks to avoid duplicate multiplication.

## Tool Layer

Minimum tools:

- `list_data_sources`;
- `list_tables`;
- `describe_table`;
- `estimate_query`;
- `execute_readonly_query`;
- `list_datalake_files`;
- `read_parquet_schema`;
- `read_reference_file`;
- `run_python_analysis`;
- `write_run_artifact`.

Tool outputs are data, not instructions. Each tool has input validation, timeout, row limits, result size limits, logging, and failure metadata.

## Data Flow

1. User submits question.
2. Orchestrator creates `run_id` and writes `request.json`.
3. Intent and metric are resolved from semantic catalog.
4. Planner writes `analysis_plan.json`.
5. Policy gate validates planned tool calls and SQL.
6. Read-only tools execute against fixture or configured read-only source.
7. Quality checks and result validation run.
8. Insight reviewer blocks unsupported claims.
9. Renderer writes `answer.json`, `evidence.json`, `trace.json`, and `audit.json`.

## Run Artifacts

```text
runs/<run_id>/
├── request.json
├── resolved_intent.json
├── analysis_plan.json
├── metric_definition.json
├── schema_context.json
├── quality_checks.json
├── queries/
├── python/
├── evidence.json
├── answer.json
├── trace.json
└── audit.json
```

Artifacts store aggregates, metadata, hashes, and safe samples only.

## API

- `POST /api/v1/analysis`
- `GET /api/v1/runs/{run_id}`
- `GET /api/v1/runs/{run_id}/artifacts`
- `GET /api/v1/metrics`
- `GET /api/v1/data-sources`
- `GET /health`
- `GET /ready`

## Risks and Trade-offs

- Local DuckDB demo SQL is not identical to ClickHouse SQL; ClickHouse policy and dialect support must be tested separately.
- Statistical tests can be correct mathematically but misleading if data-quality gates fail.
- A deterministic router may miss nuanced user intent; LLM routing can be added later behind evaluation gates.
- Streamlit is fast for demo but less representative of production UI architecture.
- Real production readiness depends on external IAM, owners, infrastructure, monitoring, and security review.

## Planned Implementation Order

1. Scaffold structure and config.
2. Demo fixture generator.
3. Pydantic contracts and semantic catalog loader.
4. SQL policy engine.
5. Data-quality checks.
6. Deterministic intent resolver and planner.
7. Metric lookup, period comparison, contribution, root-cause, and statistical workflows.
8. API and UI.
9. Project skills.
10. Evaluation suite and documentation.

