from __future__ import annotations

from typing import Any

from ai_data_analyst.models.contracts import AnalysisPlan, QualityCheck
from ai_data_analyst.semantic.catalog import MetricDefinition


def render_answer(
    plan: AnalysisPlan,
    metric: MetricDefinition,
    results: dict[str, Any],
    quality_checks: list[QualityCheck],
) -> tuple[str, list[str], list[str], list[str]]:
    facts: list[str] = []
    hypotheses: list[str] = []
    limitations: list[str] = []
    warnings = [q for q in quality_checks if q.status != "PASS"]
    if warnings:
        limitations.append("Data-quality warnings are present; treat conclusions as qualified.")
    if plan.query_type == "metric_lookup":
        value = results["current_value"]
        facts.append(f"{metric.title}: {value:,.2f} за период {plan.current_period.label}.")
        answer = facts[0]
    elif plan.query_type == "period_comparison":
        facts.append(
            f"{metric.title}: {results['baseline_value']:,.2f} -> {results['current_value']:,.2f}; "
            f"delta {results['delta']:,.2f} ({results['delta_pct']:.2%})."
        )
        answer = facts[0]
    elif plan.query_type in {"contribution_analysis", "root_cause_analysis"}:
        top = results["contributions"][0] if results["contributions"] else None
        if top:
            facts.append(
                f"Крупнейший вклад по {top['dimension']}: {top['segment']} "
                f"с delta {top['delta']:,.2f}."
            )
            hypotheses.append(
                "Observed segment contribution is a hypothesis for business follow-up, not causal proof."
            )
        answer = facts[0] if facts else "Contribution analysis completed without dominant segment."
    elif plan.query_type == "statistical_analysis":
        stat = results["statistical_test"]
        facts.append(
            f"Approval-rate z-test: p-value={stat.get('p_value')}, "
            f"significant_at_0_05={stat.get('significant_at_0_05')}."
        )
        if not stat.get("significant_at_0_05"):
            limitations.append("The observed difference is not statistically significant at alpha=0.05.")
        answer = facts[0]
    else:
        answer = "Analysis completed."
    return answer, facts, hypotheses, limitations
