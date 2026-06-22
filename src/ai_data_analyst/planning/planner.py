from __future__ import annotations

import calendar
from datetime import date

from ai_data_analyst.models.contracts import AnalysisPlan, Period, ResolvedIntent


def month_period(month: str) -> Period:
    year, month_num = [int(part) for part in month.split("-")]
    last = calendar.monthrange(year, month_num)[1]
    return Period(f"{year:04d}-{month_num:02d}-01", f"{year:04d}-{month_num:02d}-{last:02d}", month)


def default_baseline(current: str) -> str:
    year, month_num = [int(part) for part in current.split("-")]
    if month_num == 1:
        return f"{year - 1}-12"
    return f"{year:04d}-{month_num - 1:02d}"


def build_plan(question: str, intent: ResolvedIntent, current_period: str | None, baseline_period: str | None) -> AnalysisPlan:
    metric = intent.metric or "revenue"
    current = month_period(current_period or _infer_period(question) or "2026-06")
    needs_baseline = intent.query_type in {
        "period_comparison",
        "contribution_analysis",
        "root_cause_analysis",
        "statistical_analysis",
    }
    baseline = month_period(baseline_period or default_baseline(current.label)) if needs_baseline else None
    steps = ["resolve_metric", "validate_data"]
    if needs_baseline:
        steps += ["compare_periods"]
    if intent.query_type in {"contribution_analysis", "root_cause_analysis"}:
        steps += ["decompose_change"]
    if intent.query_type == "statistical_analysis":
        steps += ["run_statistical_test"]
    steps += ["review_insights", "render_response"]
    return AnalysisPlan(
        question=question,
        query_type=intent.query_type,
        metric=metric,
        current_period=current,
        baseline_period=baseline,
        dimensions_to_check=intent.dimensions or ["partner"],
        quality_checks=["missing_dates", "duplicates", "null_rate"],
        planned_steps=steps,
    )


def _infer_period(question: str) -> str | None:
    q = question.casefold()
    if "июнь" in q or "june" in q:
        return "2026-06"
    if "май" in q or "may" in q:
        return "2026-05"
    return None
