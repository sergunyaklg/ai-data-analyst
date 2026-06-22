from __future__ import annotations

from ai_data_analyst.models.contracts import Period
from ai_data_analyst.semantic.catalog import MetricDefinition


def metric_sql(metric: MetricDefinition, period: Period) -> str:
    expression = _aggregate_expression(metric)
    return (
        f"SELECT {expression} AS {metric.name} "
        f"FROM {metric.source} "
        f"WHERE {metric.date_field} BETWEEN '{period.start}' AND '{period.end}' "
        "AND is_test = 0;"
    )


def contribution_sql(metric: MetricDefinition, period: Period, dimension: str) -> str:
    expression = _aggregate_expression(metric)
    return (
        f"SELECT {dimension}, {expression} AS {metric.name} "
        f"FROM {metric.source} "
        f"WHERE {metric.date_field} BETWEEN '{period.start}' AND '{period.end}' "
        "AND is_test = 0 "
        f"GROUP BY {dimension};"
    )


def _aggregate_expression(metric: MetricDefinition) -> str:
    if metric.name == "revenue":
        return "sum(revenue)"
    if metric.name == "issued_count":
        return "sum(issued)"
    if metric.name == "approval_rate":
        return "sum(approved) / nullif(sum(submitted), 0)"
    if metric.name == "margin":
        return "sum(revenue - cost - refund)"
    return f"sum({metric.formula})"
