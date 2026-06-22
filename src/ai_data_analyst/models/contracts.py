from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Literal

QueryType = Literal[
    "metric_lookup",
    "period_comparison",
    "contribution_analysis",
    "root_cause_analysis",
    "statistical_analysis",
    "data_quality",
    "unknown",
]


@dataclass(frozen=True)
class Period:
    start: str
    end: str
    label: str


@dataclass
class AnalysisRequest:
    question: str
    current_period: str | None = None
    baseline_period: str | None = None
    include_sql: bool = True
    mode: str = "investigate"


@dataclass
class ResolvedIntent:
    query_type: QueryType
    metric: str | None
    dimensions: list[str] = field(default_factory=list)
    ambiguity: list[str] = field(default_factory=list)
    confidence: float = 0.0


@dataclass
class AnalysisPlan:
    question: str
    query_type: QueryType
    metric: str
    current_period: Period
    baseline_period: Period | None
    dimensions_to_check: list[str]
    quality_checks: list[str]
    planned_steps: list[str]


@dataclass
class QualityCheck:
    name: str
    status: Literal["PASS", "WARN", "FAIL"]
    message: str
    details: dict[str, Any] = field(default_factory=dict)


@dataclass
class QueryRecord:
    sql: str
    query_hash: str
    status: str
    rows_returned: int


@dataclass
class AnalysisResponse:
    run_id: str
    status: str
    answer: str
    metric: str
    query_type: QueryType
    facts: list[str]
    contributions: list[dict[str, Any]]
    hypotheses: list[str]
    limitations: list[str]
    quality_checks: list[QualityCheck]
    queries: list[QueryRecord]
    artifacts: list[str]
    results: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
