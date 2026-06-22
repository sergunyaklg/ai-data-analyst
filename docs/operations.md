# Operations

## Local Run

Set `PYTHONPATH=src`, generate fixtures, then run the CLI or tests.

## Private Config

Real database settings must stay outside the repository. Point `AI_DATA_ANALYST_PRIVATE_CONFIG` to a local JSON file if needed.

## Run Artifacts

Each analysis creates `runs/<run_id>/` with request, intent, plan, quality checks, SQL, evidence, answer, trace, and audit files.

## Approval Gates

Human approval is required before dependency installation, deployment, production access, database writes, IAM changes, or external notifications.
