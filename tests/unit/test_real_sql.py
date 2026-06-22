from ai_data_analyst.analysis.real_sql import RealMetricConfig, metric_lookup_sql
from ai_data_analyst.models.contracts import Period


def test_clickhouse_revenue_sql() -> None:
    cfg = RealMetricConfig(
        metric="revenue",
        engine="clickhouse",
        connection="clickhouse_readonly",
        table="analytics.fact_payments",
        date_field="created_at",
        expression="amount",
        filters="status = 'paid'",
    )
    sql = metric_lookup_sql(cfg, Period("2026-06-01", "2026-06-30", "2026-06"))
    assert "toDate(created_at)" in sql
    assert "sum(amount) AS revenue" in sql
    assert "analytics.fact_payments" in sql


def test_postgres_revenue_sql() -> None:
    cfg = RealMetricConfig(
        metric="revenue",
        engine="postgresql",
        connection="postgres_readonly",
        table="public.payments",
        date_field="created_at",
        expression="amount",
    )
    sql = metric_lookup_sql(cfg, Period("2026-06-01", "2026-06-30", "2026-06"))
    assert "created_at::date" in sql
    assert "DATE '2026-06-01'" in sql
