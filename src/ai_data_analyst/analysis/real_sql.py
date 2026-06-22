from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any

from ai_data_analyst.models.contracts import Period


@dataclass(frozen=True)
class RealMetricConfig:
    metric: str
    engine: str
    connection: str
    table: str
    date_field: str
    expression: str
    filters: str = "1 = 1"


def resolve_real_metric_config(metric: str, private_config: dict[str, Any] | None) -> RealMetricConfig:
    private_metric = (private_config or {}).get("metrics", {}).get(metric, {})
    prefix = f"AI_DATA_ANALYST_{metric.upper()}_"
    engine = os.getenv(prefix + "ENGINE", private_metric.get("engine", "clickhouse")).lower()
    connection = os.getenv(prefix + "CONNECTION", private_metric.get("connection", f"{engine}_readonly"))
    table = os.getenv(prefix + "TABLE", private_metric.get("table", private_metric.get("source", "")))
    date_field = os.getenv(prefix + "DATE_FIELD", private_metric.get("date_field", ""))
    expression = os.getenv(prefix + "EXPRESSION", private_metric.get("expression", ""))
    filters = os.getenv(prefix + "FILTERS", private_metric.get("filters", "1 = 1"))
    missing = [
        name
        for name, value in {
            "table": table,
            "date_field": date_field,
            "expression": expression,
        }.items()
        if not value
    ]
    if missing:
        joined = ", ".join(missing)
        raise RuntimeError(
            f"Real metric {metric!r} is missing {joined}. Set env vars like "
            f"{prefix}TABLE, {prefix}DATE_FIELD, {prefix}EXPRESSION or add [metrics.{metric}] to private config."
        )
    return RealMetricConfig(metric, engine, connection, table, date_field, expression, filters)


def metric_lookup_sql(config: RealMetricConfig, period: Period) -> str:
    if config.engine == "clickhouse":
        return (
            f"SELECT sum({config.expression}) AS {config.metric} "
            f"FROM {config.table} "
            f"WHERE toDate({config.date_field}) BETWEEN toDate('{period.start}') AND toDate('{period.end}') "
            f"AND ({config.filters});"
        )
    if config.engine in {"postgresql", "postgres"}:
        return (
            f"SELECT sum({config.expression}) AS {config.metric} "
            f"FROM {config.table} "
            f"WHERE {config.date_field}::date BETWEEN DATE '{period.start}' AND DATE '{period.end}' "
            f"AND ({config.filters});"
        )
    raise RuntimeError(f"Unsupported real metric engine: {config.engine}")
