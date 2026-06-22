from pathlib import Path

from ai_data_analyst.planning.intent import classify_intent
from ai_data_analyst.planning.planner import build_plan
from ai_data_analyst.semantic.catalog import SemanticCatalog


def test_resolves_revenue_metric() -> None:
    catalog = SemanticCatalog(Path("semantic"))
    metric, ambiguity = catalog.resolve_metric("Сколько было выручки за июнь?")
    assert metric == "revenue"
    assert ambiguity == []


def test_builds_root_cause_plan() -> None:
    catalog = SemanticCatalog(Path("semantic"))
    intent = classify_intent("Почему снизилась выручка?", catalog)
    plan = build_plan("Почему снизилась выручка?", intent, "2026-06", "2026-05")
    assert plan.query_type == "root_cause_analysis"
    assert "decompose_change" in plan.planned_steps
