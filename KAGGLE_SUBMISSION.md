# AI Data Analyst Kaggle Submission

## Project

AI Data Analyst is a governed analytical agent for answering business metric questions with semantic metric resolution, read-only SQL policy gates, data-quality checks, evidence-backed responses, and auditable run artifacts.

This project is built for the Kaggle Vibe Coding Agents Capstone. It is a demo-ready educational project, not a production deployment.

## GitHub Submission

Attach the public GitHub repository link in Kaggle. The repository intentionally excludes:

- `private/config.ini`
- `.env`
- `runs/`
- Python caches
- generated archives
- real credentials
## Key Files for Judges

- `README.md` - project overview and quick start.
- `specs/product_spec.md` - product requirements and definition of done.
- `specs/architecture.md` - architecture and component responsibilities.
- `specs/security.md` - security model, authority tiers, and policy gates.
- `specs/evaluation.md` - evaluation strategy and passing criteria.
- `specs/scenarios.feature` - BDD scenarios.
- `src/ai_data_analyst/orchestrator/service.py` - main orchestration pipeline.
- `src/ai_data_analyst/policy/sql_policy.py` - read-only SQL policy gate.
- `src/ai_data_analyst/semantic/catalog.py` - semantic catalog loader and metric resolution.
- `src/ai_data_analyst/analysis/metrics.py` - deterministic demo analytics workflows.
- `src/ai_data_analyst/analysis/real_sql.py` - real DB SQL builder.
- `src/ai_data_analyst/tools/sql_clients.py` - read-only ClickHouse/PostgreSQL clients.
- `semantic/metrics.yaml` - metric definitions.
- `evals/end_to_end/cases.json` - 20-case evaluation dataset.
- `scripts/run_evals.py` - evaluation runner.
- `scripts/generate_demo_data.py` - deterministic demo fixture generator.
- `scripts/package_kaggle.py` - safe packaging script.
- `docs/demo.md` - demo instructions.
- `docs/real_db.md` - real database mode notes.

## Demo Commands

```powershell
cd "B:\work_sergei\учёба\project analityc agent"
$env:PYTHONPATH="src"
$env:PYTHONDONTWRITEBYTECODE="1"
$env:AI_DATA_ANALYST_MODE="demo"

python scripts\generate_demo_data.py
python -m ai_data_analyst.cli "Какие партнёры дали основной вклад в падение выручки?" --current-period 2026-06 --baseline-period 2026-05
python -m pytest -p no:cacheprovider
python scripts\run_evals.py
```

Expected checks:

```text
11 passed
EVAL PASSED: 20 cases
```

## Real Database Demo

The project also supports real ClickHouse mode through a local private config excluded from the archive.

Verified real question:

```text
Какая выручка в июне
```

Verified ClickHouse mapping:

- table: `terpay_cl.terpay_invoices_logs`
- date field: `purchase_at`
- revenue expression: `zayavka_vidana_rub`
- filter: `purchase_at IS NOT NULL`

Read-only SQL used:

```sql
SELECT sum(zayavka_vidana_rub) AS revenue
FROM terpay_cl.terpay_invoices_logs
WHERE toDate(purchase_at) BETWEEN toDate('2026-06-01') AND toDate('2026-06-30')
  AND (purchase_at IS NOT NULL);
```

Real result from local run:

```text
54,409,149.20
```

Secrets are not included in the submission.

## What Makes It Agentic

- The system classifies analytical intent.
- It resolves metrics from a semantic catalog instead of prompt memory.
- It plans before execution.
- It validates SQL before tool use.
- It records run artifacts for auditability.
- It separates facts, hypotheses, limitations, SQL, and quality warnings.
- It evaluates both final answer quality and tool trajectory.

## Security Notes

- Real database credentials are excluded from git and public artifacts.
- `.gitignore` excludes `private/`, `.env`, and `config.ini`.
- SQL policy blocks DDL, DML, multi-statement SQL, and unrestricted `SELECT *`.
- Real DB clients use read-only execution settings.
- Prompt-injection payloads are included in demo fixtures and tested as untrusted data.

## Limitations

- Real DB mode currently supports metric lookup and period comparison only.
- Demo root-cause/contribution workflows run on local synthetic fixtures.
- UI is API/CLI-first in this iteration.
- Production readiness requires formal security review, IAM, monitoring, load testing, and data-owner approval.


