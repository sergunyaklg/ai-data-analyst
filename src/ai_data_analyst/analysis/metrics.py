from __future__ import annotations

from collections import defaultdict
from math import erf, sqrt
from typing import Any

from ai_data_analyst.models.contracts import Period
from ai_data_analyst.quality.checks import filter_period
from ai_data_analyst.semantic.catalog import MetricDefinition


def metric_value(rows: list[dict[str, Any]], metric: MetricDefinition, period: Period) -> float:
    period_rows = filter_period(rows, period)
    if metric.name == "revenue":
        return sum(float(r["revenue"]) for r in period_rows)
    if metric.name == "issued_count":
        return float(sum(1 for r in period_rows if int(r["issued"]) == 1))
    if metric.name == "approval_rate":
        submitted = sum(int(r["submitted"]) for r in period_rows)
        approved = sum(int(r["approved"]) for r in period_rows)
        return approved / submitted if submitted else 0.0
    if metric.name == "margin":
        return sum(float(r["revenue"]) - float(r["cost"]) - float(r["refund"]) for r in period_rows)
    raise KeyError(f"Unsupported metric: {metric.name}")


def metric_by_dimension(
    rows: list[dict[str, Any]], metric: MetricDefinition, period: Period, dimension: str
) -> dict[str, float]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in filter_period(rows, period):
        grouped[str(row[dimension])].append(row)
    return {key: metric_value(group_rows, metric, period) for key, group_rows in grouped.items()}


def contribution(
    rows: list[dict[str, Any]],
    metric: MetricDefinition,
    current: Period,
    baseline: Period,
    dimension: str,
) -> list[dict[str, Any]]:
    current_values = metric_by_dimension(rows, metric, current, dimension)
    baseline_values = metric_by_dimension(rows, metric, baseline, dimension)
    keys = sorted(set(current_values) | set(baseline_values))
    total_delta = metric_value(rows, metric, current) - metric_value(rows, metric, baseline)
    output: list[dict[str, Any]] = []
    for key in keys:
        base = baseline_values.get(key, 0.0)
        cur = current_values.get(key, 0.0)
        delta = cur - base
        share = delta / total_delta if total_delta else 0.0
        output.append(
            {
                "dimension": dimension,
                "segment": key,
                "baseline": round(base, 4),
                "current": round(cur, 4),
                "delta": round(delta, 4),
                "contribution_share": round(share, 4),
            }
        )
    return sorted(output, key=lambda x: abs(float(x["delta"])), reverse=True)


def approval_rate_z_test(rows: list[dict[str, Any]], current: Period, baseline: Period) -> dict[str, Any]:
    cur_rows = filter_period(rows, current)
    base_rows = filter_period(rows, baseline)
    cur_n = sum(int(r["submitted"]) for r in cur_rows)
    cur_x = sum(int(r["approved"]) for r in cur_rows)
    base_n = sum(int(r["submitted"]) for r in base_rows)
    base_x = sum(int(r["approved"]) for r in base_rows)
    if cur_n == 0 or base_n == 0:
        return {"status": "insufficient_data", "p_value": None}
    p1 = cur_x / cur_n
    p0 = base_x / base_n
    pooled = (cur_x + base_x) / (cur_n + base_n)
    se = sqrt(pooled * (1 - pooled) * (1 / cur_n + 1 / base_n))
    if se == 0:
        return {"status": "no_variance", "p_value": None}
    z = (p1 - p0) / se
    p_value = 2 * (1 - _normal_cdf(abs(z)))
    return {
        "status": "ok",
        "baseline_rate": round(p0, 6),
        "current_rate": round(p1, 6),
        "delta_pp": round((p1 - p0) * 100, 4),
        "z": round(z, 4),
        "p_value": round(p_value, 6),
        "significant_at_0_05": p_value < 0.05,
    }


def _normal_cdf(x: float) -> float:
    return (1 + erf(x / sqrt(2))) / 2
