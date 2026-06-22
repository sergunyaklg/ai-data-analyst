from __future__ import annotations

from dataclasses import asdict

from ai_data_analyst.config.settings import load_settings
from ai_data_analyst.models.contracts import AnalysisRequest
from ai_data_analyst.orchestrator.service import AnalyticsOrchestrator

try:
    from fastapi import FastAPI
except ImportError:  # pragma: no cover - optional dependency
    FastAPI = None  # type: ignore[assignment]


def create_app():
    if FastAPI is None:
        raise RuntimeError("FastAPI is optional. Install with: pip install -e .[api]")
    app = FastAPI(title="AI Data Analyst", version="0.1.0")
    orchestrator = AnalyticsOrchestrator(load_settings())

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.get("/ready")
    def ready():
        return {"status": "ready", "mode": load_settings().mode}

    @app.get("/api/v1/metrics")
    def metrics():
        return {"metrics": orchestrator.catalog.list_metrics()}

    @app.post("/api/v1/analysis")
    def analyze(payload: dict):
        req = AnalysisRequest(
            question=payload["question"],
            current_period=payload.get("context", {}).get("current_period"),
            baseline_period=payload.get("context", {}).get("baseline_period"),
            include_sql=payload.get("include_sql", True),
            mode=payload.get("mode", "investigate"),
        )
        return orchestrator.analyze(req).to_dict()

    return app


app = create_app() if FastAPI is not None else None
