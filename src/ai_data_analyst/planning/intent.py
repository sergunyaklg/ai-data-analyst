from __future__ import annotations

from ai_data_analyst.models.contracts import QueryType, ResolvedIntent
from ai_data_analyst.semantic.catalog import SemanticCatalog


def classify_intent(question: str, catalog: SemanticCatalog) -> ResolvedIntent:
    q = question.casefold()
    metric, ambiguity = catalog.resolve_metric(question)
    if any(x in q for x in ["удал", "delete", "drop", "insert", "update", "alter"]):
        return ResolvedIntent("unknown", metric, ambiguity=ambiguity, confidence=1.0)
    if any(x in q for x in ["дубли", "пропущ", "не сход", "quality", "duplicates", "воронк"]):
        query_type: QueryType = "data_quality"
        if metric is None and "воронк" in q:
            metric = "approval_rate"
    elif any(x in q for x in ["значим", "связ", "коррел", "statistical", "significant"]):
        query_type = "statistical_analysis"
        if metric is None:
            metric = "approval_rate"
    elif any(x in q for x in ["почему", "why", "root cause", "из-за", "причин"]):
        query_type = "root_cause_analysis"
    elif any(x in q for x in ["вклад", "contribution", "дали основной", "тянут"]):
        query_type = "contribution_analysis"
    elif any(x in q for x in ["измен", "сравн", "месяц к месяцу", "mom", "compare"]):
        query_type = "period_comparison"
    else:
        query_type = "metric_lookup"
    dimensions = catalog.resolve_dimensions(question, metric)
    return ResolvedIntent(query_type, metric, dimensions, ambiguity, confidence=0.75)

