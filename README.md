# AI Data Analyst

Governed AI Data Analyst demo for the Kaggle Vibe Coding Agents Capstone.

The project answers natural-language analytical questions using a semantic catalog, read-only analysis tools, data-quality checks, policy gates, run artifacts, and evidence-backed responses.

## Status

`READY_FOR_DEMO_CORE`: tests and evals pass for demo mode; real ClickHouse lookup is supported via private local config.

## Quick Start

```powershell
python scripts\generate_demo_data.py
python -m ai_data_analyst.cli "Какие партнёры дали основной вклад в падение выручки?" --current-period 2026-06 --baseline-period 2026-05
python -m pytest
python scripts\run_evals.py
```

If running without package installation, set:

```powershell
$env:PYTHONPATH="src"
```

## Private Configs

Do not copy real configs into this repository.

Use:

```powershell
$env:AI_DATA_ANALYST_PRIVATE_CONFIG="private\config.ini"
```

The project only stores placeholders in `.env.example`.

## What Makes This Agent Agentic

- It routes questions into analytical workflows.
- It resolves metrics from a semantic catalog instead of prompt memory.
- It plans before execution.
- It uses policy gates before tools.
- It validates data quality before conclusions.
- It records tool trajectory and run artifacts.
- It separates facts, hypotheses, limitations, and recommendations.

## Security and Evaluation

- SQL is read-only by policy.
- DDL/DML and multi-statement SQL are blocked.
- Prompt injection in data is treated as data, not instructions.
- Evals check intent, trajectory, calculations, quality warnings, and forbidden claims.

## Limitations

- Demo mode uses local CSV fixtures, not production ClickHouse.
- API requires optional `fastapi` dependencies.
- Production readiness requires security review, IAM, monitoring, real data-owner approval, and load testing.


