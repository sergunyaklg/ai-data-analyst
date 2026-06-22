from __future__ import annotations

import argparse
import json

from ai_data_analyst.config.settings import load_settings
from ai_data_analyst.models.contracts import AnalysisRequest
from ai_data_analyst.orchestrator.service import AnalyticsOrchestrator


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("question")
    parser.add_argument("--current-period", default=None)
    parser.add_argument("--baseline-period", default=None)
    parser.add_argument("--no-sql", action="store_true")
    args = parser.parse_args()
    orchestrator = AnalyticsOrchestrator(load_settings())
    response = orchestrator.analyze(
        AnalysisRequest(
            question=args.question,
            current_period=args.current_period,
            baseline_period=args.baseline_period,
            include_sql=not args.no_sql,
        )
    )
    print(json.dumps(response.to_dict(), ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()
