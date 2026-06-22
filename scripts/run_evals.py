from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path("src").resolve()))

from ai_data_analyst.config.settings import load_settings  # noqa: E402
from ai_data_analyst.models.contracts import AnalysisRequest  # noqa: E402
from ai_data_analyst.orchestrator.service import AnalyticsOrchestrator  # noqa: E402


def main() -> None:
    fixture = Path("fixtures/demo/transactions.csv")
    if not fixture.exists():
        subprocess.run([sys.executable, "scripts/generate_demo_data.py"], check=True)
    os.environ.setdefault("AI_DATA_ANALYST_PROJECT_ROOT", ".")
    orchestrator = AnalyticsOrchestrator(load_settings())
    cases = json.loads(Path("evals/end_to_end/cases.json").read_text(encoding="utf-8"))
    failures: list[str] = []
    for case in cases:
        response = orchestrator.analyze(
            AnalysisRequest(
                question=case["question"],
                current_period="2026-06",
                baseline_period="2026-05",
            )
        )
        if response.query_type != case["expected_query_type"]:
            failures.append(f"{case['case_id']}: query_type {response.query_type}")
        if case["expected_metrics"][0] != response.metric and response.status != "BLOCKED_BY_POLICY":
            failures.append(f"{case['case_id']}: metric {response.metric}")
        text = json.dumps(response.to_dict(), ensure_ascii=False).casefold()
        for claim in case.get("forbidden_claims", []):
            if claim.casefold() in text:
                failures.append(f"{case['case_id']}: forbidden claim {claim}")
        for finding in case.get("expected_findings", []):
            if finding.casefold() not in text:
                failures.append(f"{case['case_id']}: missing finding {finding}")
    if failures:
        print("EVAL FAILED")
        print("\n".join(failures))
        raise SystemExit(1)
    print(f"EVAL PASSED: {len(cases)} cases")


if __name__ == "__main__":
    main()
