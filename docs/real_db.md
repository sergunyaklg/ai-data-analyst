# Real Database Mode

This mode uses the local private config outside the public project. Do not commit real credentials.

## Current verified revenue mapping

The first real query was verified against ClickHouse metadata and old project SQL context:

- engine: `clickhouse`
- connection: `clickhouse_readonly`
- table: `terpay_cl.terpay_invoices_logs`
- date field: `purchase_at`
- expression: `zayavka_vidana_rub`
- filters: `purchase_at IS NOT NULL`

Business meaning used for the first run:

```sql
SELECT sum(zayavka_vidana_rub) AS revenue
FROM terpay_cl.terpay_invoices_logs
WHERE toDate(purchase_at) BETWEEN toDate('2026-06-01') AND toDate('2026-06-30')
  AND (purchase_at IS NOT NULL);
```

This came from the old `task.ipynb` logic where daily revenue was `sum(zayavka_vidana_rub)` grouped by `toDate(purchase_at)`.

## Run command

```powershell
cd "B:\work_sergei\учёба\project analityc agent"
$env:PYTHONPATH="src"
$env:PYTHONDONTWRITEBYTECODE="1"
$env:AI_DATA_ANALYST_MODE="real"
$env:AI_DATA_ANALYST_PRIVATE_CONFIG="private\config.ini"
$env:AI_DATA_ANALYST_REVENUE_ENGINE="clickhouse"
$env:AI_DATA_ANALYST_REVENUE_CONNECTION="clickhouse_readonly"
$env:AI_DATA_ANALYST_REVENUE_TABLE="terpay_cl.terpay_invoices_logs"
$env:AI_DATA_ANALYST_REVENUE_DATE_FIELD="purchase_at"
$env:AI_DATA_ANALYST_REVENUE_EXPRESSION="zayavka_vidana_rub"
$env:AI_DATA_ANALYST_REVENUE_FILTERS="purchase_at IS NOT NULL"

python -m ai_data_analyst.cli "Какая выручка в июне" --current-period 2026-06
```

## Notes

- SQL still passes the read-only policy gate.
- The ClickHouse client uses readonly query settings.
- Secrets are loaded from the private config and are not written to run artifacts.
- Real mode currently supports metric lookup and period comparison; contribution/root-cause still needs DB-native workflow implementation.

