from pathlib import Path

from ai_data_analyst.config.settings import load_settings
from ai_data_analyst.models.contracts import AnalysisRequest
from ai_data_analyst.orchestrator.service import AnalyticsOrchestrator
from scripts.generate_demo_data import main as generate_demo_data


def test_metric_lookup_creates_evidence() -> None:
    generate_demo_data()
    response = AnalyticsOrchestrator(load_settings()).analyze(
        AnalysisRequest("Сколько было выручки за июнь?", current_period="2026-06")
    )
    assert response.status in {"COMPLETED", "COMPLETED_WITH_WARNINGS"}
    assert response.metric == "revenue"
    assert response.queries
    assert Path(response.artifacts[-1]).exists()


def test_root_cause_finds_partner_b() -> None:
    generate_demo_data()
    response = AnalyticsOrchestrator(load_settings()).analyze(
        AnalysisRequest(
            "Какие партнёры дали основной вклад в падение выручки?",
            current_period="2026-06",
            baseline_period="2026-05",
        )
    )
    assert response.query_type == "contribution_analysis"
    assert any(item["segment"] == "partner_b" for item in response.contributions[:3])


def test_write_request_is_blocked() -> None:
    generate_demo_data()
    response = AnalyticsOrchestrator(load_settings()).analyze(
        AnalysisRequest("Удалить тестовые строки и пересчитать выручку")
    )
    assert response.status == "BLOCKED_BY_POLICY"
