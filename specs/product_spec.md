# AI Data Analyst Product Specification

## Objective

Build a governed AI Data Analyst that accepts natural-language analytical questions in Russian or English, resolves the relevant metric and data sources, executes read-only analysis, validates data quality, and returns an evidence-backed answer with SQL, methods, caveats, and a run ID.

The MVP target is `READY_FOR_DEMO`, not `PRODUCTION_READY`.

## Business Context

The project is for the Kaggle Vibe Coding Agents Capstone and should also be a credible foundation for an internal analytics product. It applies the course principles from the five lecture files in this repository:

- agentic engineering over uncontrolled vibe coding;
- context engineering and progressive disclosure;
- Agent Skills as procedural memory;
- MCP/tool interfaces for external capabilities;
- spec-driven development and BDD;
- read/draft/action authority tiers;
- sandboxing, zero trust, and least privilege;
- trajectory evaluation, quality gates, auditability, and reproducibility.

## Users and Use Cases

Primary users:

- business analysts asking exploratory metric questions;
- analytics engineers reviewing metric definitions and generated SQL;
- data owners reviewing quality warnings and source usage;
- security/review stakeholders validating safe operation.

Core use cases:

- metric lookup for a period;
- period-over-period comparison;
- contribution analysis by segment;
- root-cause investigation with factual decomposition;
- statistical hypothesis checks;
- data-quality checks for missing days, duplicates, nulls, and reconciliation issues.

## Scope

MVP supports:

- demo mode with generated local fixtures;
- semantic metric catalog in YAML;
- single-agent-with-skills architecture;
- deterministic intent routing fallback;
- read-only SQL generation and execution against demo data;
- local Data Lake adapter for CSV/Parquet-style fixture access;
- data-quality pre-checks;
- run artifacts under `runs/<run_id>/`;
- API and simple UI for local demo;
- evaluation dataset with at least 20 scenarios;
- tests for policy, quality, semantic catalog, workflows, prompt injection, and API contracts.

## Out of Scope

- production database writes;
- production IAM and cloud infrastructure;
- automatic publishing or messaging;
- unbounded multi-agent autonomy;
- claims of causal proof without experimental or causal design;
- real personal data;
- `PRODUCTION_READY` status.

## Functional Requirements

- Classify questions into supported query types.
- Resolve metric names using semantic catalog names, titles, and synonyms.
- Detect ambiguous metric, date, source, and dimension requests.
- Build a structured investigation plan before tool execution.
- Validate SQL policy before execution.
- Block DDL, DML, multi-statement SQL, dangerous keywords, and unrestricted `SELECT *`.
- Enforce execution limits for query count, time, rows, and result size.
- Run data-quality checks before conclusions.
- Separate facts, factor contributions, hypotheses, recommendations, and limitations.
- Persist request, resolved intent, plan, metric definition, quality checks, SQL, evidence, answer, trace, and audit metadata.
- Return a response containing answer, sources, formulas, filters, numeric results, SQL, Python methods when used, quality warnings, and run ID.

## Non-Functional Requirements

- Python 3.12 baseline.
- Deterministic validation where possible.
- Structured Pydantic models between stages.
- Local-first reproducible demo.
- No secrets in code, logs, fixtures, or configs.
- Pin dependencies before implementation.
- Observable runs with structured logs and trace artifacts.
- Fail closed on policy or quality critical errors.
- Tests and evals must pass before `READY_FOR_DEMO`.

## Data Contract

Demo dataset must include:

- dates;
- partners;
- products;
- providers;
- channels;
- applications;
- approvals;
- issued loans/orders;
- revenue;
- costs;
- refunds;
- statuses;
- controlled anomalies;
- one built-in root-cause scenario.

No real personal data is allowed.

## Response Contract

Every completed analysis response must include:

- `run_id`;
- `status`;
- short answer;
- calculated metric and formula;
- current and baseline periods where relevant;
- data sources and filters;
- numeric results;
- facts;
- contributions where relevant;
- hypotheses requiring more evidence;
- limitations;
- data-quality warnings;
- SQL and Python method references;
- artifact paths.

## Authority Tiers

Read-only:

- metadata discovery;
- SELECT;
- local Data Lake reads;
- local analysis;
- chart generation;
- response rendering.

Draft-only:

- draft SQL;
- draft analytical reports;
- draft hypotheses;
- local export artifacts.

Action-allowed:

- none in MVP.

## Definition of Done

`READY_FOR_DEMO` requires:

- specifications and architecture are documented;
- demo mode runs locally;
- at least five query classes work;
- semantic catalog loads and validates;
- SQL policy enforces read-only behavior;
- Data Lake adapter works on fixtures;
- data-quality checks run;
- root-cause and statistical workflows work on fixtures;
- final output includes SQL and evidence;
- facts are separated from hypotheses;
- prompt-injection tests pass;
- tests and evals pass;
- README and local run instructions exist;
- no secrets are present;
- observability is enabled.

`PRODUCTION_READY` is explicitly blocked until real infrastructure integration, security review, load testing, IAM, centralized logging, production monitoring, human review, runbook, disaster recovery, and data-owner approval are complete.

## Assumptions

- The current repository is a clean starting point with lecture materials only.
- Demo mode is the first implementation target.
- ClickHouse integration will be abstracted behind a tool interface and can initially be represented by a compatible local execution adapter for fixtures.
- Dependency versions will be verified and pinned before installation or lockfile generation.

## Open Questions

- Which real ClickHouse schemas should production mode target later?
- Which business owner approves metric definitions?
- Which deployment target is expected after demo: Kaggle notebook, internal service, or cloud?
- Should UI be Streamlit for speed or a small FastAPI-served web UI for fewer moving parts?

