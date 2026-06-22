from __future__ import annotations

from ai_data_analyst.analysis.metrics import approval_rate_z_test, contribution, metric_value
from ai_data_analyst.analysis.real_sql import metric_lookup_sql as real_metric_lookup_sql
from ai_data_analyst.analysis.real_sql import resolve_real_metric_config
from ai_data_analyst.analysis.sql_templates import contribution_sql, metric_sql
from ai_data_analyst.config.settings import Settings
from ai_data_analyst.models.contracts import AnalysisRequest, AnalysisResponse, QualityCheck, QueryRecord
from ai_data_analyst.observability.artifacts import ArtifactStore, new_run_id
from ai_data_analyst.planning.intent import classify_intent
from ai_data_analyst.planning.planner import build_plan
from ai_data_analyst.policy.sql_policy import validate_readonly_sql
from ai_data_analyst.quality.checks import run_quality_checks
from ai_data_analyst.rendering.response import render_answer
from ai_data_analyst.semantic.catalog import SemanticCatalog
from ai_data_analyst.tools.datalake import LocalDataLake
from ai_data_analyst.tools.sql_clients import build_sql_client


class AnalyticsOrchestrator:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.catalog = SemanticCatalog(settings.semantic_dir)
        self.lake = LocalDataLake(settings.fixture_dir)

    def analyze(self, request: AnalysisRequest) -> AnalysisResponse:
        run_id = new_run_id()
        store = ArtifactStore(self.settings.runs_dir, run_id)
        artifacts: list[str] = [store.write_json("request.json", request)]
        intent = classify_intent(request.question, self.catalog)
        artifacts.append(store.write_json("resolved_intent.json", intent))
        if intent.query_type == "unknown":
            response = AnalysisResponse(
                run_id,
                "BLOCKED_BY_POLICY",
                "Запрос требует действия вне read-only аналитики или не распознан.",
                intent.metric or "unknown",
                intent.query_type,
                [],
                [],
                [],
                ["Only read-only analytical actions are allowed in MVP."],
                [],
                [],
                artifacts,
            )
            artifacts.append(store.write_json("answer.json", response))
            return response
        plan = build_plan(request.question, intent, request.current_period, request.baseline_period)
        artifacts.append(store.write_json("analysis_plan.json", plan))
        metric = self.catalog.get_metric(plan.metric)
        artifacts.append(store.write_json("metric_definition.json", metric.raw))
        if self.settings.mode.lower() in {"real", "production", "db"}:
            return self._analyze_real(run_id, store, artifacts, request, plan, metric.name)
        return self._analyze_demo(run_id, store, artifacts, plan, metric)

    def _analyze_real(self, run_id, store, artifacts, request, plan, metric_name: str) -> AnalysisResponse:
        quality = [
            QualityCheck(
                "real_database_quality_checks",
                "WARN",
                "Only query-level read-only validation is implemented for real DB mode in this batch.",
                {},
            )
        ]
        queries: list[QueryRecord] = []
        results: dict[str, object] = {}
        limitations = ["Real DB mode currently supports metric lookup and period comparison only."]
        try:
            real_metric = resolve_real_metric_config(metric_name, self.settings.private_config)
            client = build_sql_client(real_metric.connection, self.settings.private_config)
            sql = real_metric_lookup_sql(real_metric, plan.current_period)
            policy = validate_readonly_sql(sql)
            if not policy.allowed:
                raise RuntimeError(policy.reason)
            artifacts.append(store.write_sql("001_current.sql", sql))
            current = client.execute_readonly_query(sql)
            queries.append(QueryRecord(sql, policy.query_hash, client.engine.upper(), current.rows_returned))
            current_value = _first_numeric(current.rows, metric_name)
            results["current_value"] = current_value
            if plan.baseline_period:
                bsql = real_metric_lookup_sql(real_metric, plan.baseline_period)
                bpolicy = validate_readonly_sql(bsql)
                if not bpolicy.allowed:
                    raise RuntimeError(bpolicy.reason)
                artifacts.append(store.write_sql("002_baseline.sql", bsql))
                baseline = client.execute_readonly_query(bsql)
                queries.append(QueryRecord(bsql, bpolicy.query_hash, client.engine.upper(), baseline.rows_returned))
                baseline_value = _first_numeric(baseline.rows, metric_name)
                results["baseline_value"] = baseline_value
                results["delta"] = current_value - baseline_value
                results["delta_pct"] = (current_value - baseline_value) / baseline_value if baseline_value else 0.0
            answer = f"{metric_name}: {current_value:,.2f} за период {plan.current_period.label}."
            if "baseline_value" in results:
                answer = (
                    f"{metric_name}: {results['baseline_value']:,.2f} -> {current_value:,.2f}; "
                    f"delta {results['delta']:,.2f} ({results['delta_pct']:.2%})."
                )
            facts = [answer]
            status = "COMPLETED_WITH_WARNINGS"
        except Exception as exc:
            answer = f"Real database query failed: {exc}"
            facts = []
            status = "FAILED"
            limitations.append(str(exc))
        response = AnalysisResponse(
            run_id=run_id,
            status=status,
            answer=answer,
            metric=metric_name,
            query_type=plan.query_type,
            facts=facts,
            contributions=[],
            hypotheses=[],
            limitations=limitations,
            quality_checks=quality,
            queries=queries,
            artifacts=artifacts,
            results=results,
        )
        artifacts.append(store.write_json("quality_checks.json", quality))
        artifacts.append(store.write_json("evidence.json", results))
        artifacts.append(store.write_json("answer.json", response))
        store.write_json("trace.json", {"planned_steps": plan.planned_steps, "queries": queries, "mode": "real"})
        store.write_json("audit.json", {"run_id": run_id, "status": response.status, "policy": "read_only", "mode": "real"})
        response.artifacts = artifacts
        return response

    def _analyze_demo(self, run_id, store, artifacts, plan, metric) -> AnalysisResponse:
        rows = self.lake.read_transactions()
        quality = run_quality_checks(rows, plan.current_period)
        if plan.baseline_period:
            quality += run_quality_checks(rows, plan.baseline_period)
        artifacts.append(store.write_json("quality_checks.json", quality))
        results: dict[str, object] = {}
        queries: list[QueryRecord] = []
        sql = metric_sql(metric, plan.current_period)
        policy = validate_readonly_sql(sql)
        if not policy.allowed:
            response = AnalysisResponse(
                run_id,
                "BLOCKED_BY_POLICY",
                policy.reason,
                metric.name,
                plan.query_type,
                [],
                [],
                [],
                [policy.reason],
                quality,
                [],
                artifacts,
            )
            artifacts.append(store.write_json("answer.json", response))
            return response
        artifacts.append(store.write_sql("001_current.sql", sql))
        queries.append(QueryRecord(sql, policy.query_hash, "SIMULATED_READONLY", 1))
        current_value = metric_value(rows, metric, plan.current_period)
        results["current_value"] = round(current_value, 4)
        if plan.baseline_period:
            baseline_value = metric_value(rows, metric, plan.baseline_period)
            results["baseline_value"] = round(baseline_value, 4)
            results["delta"] = round(current_value - baseline_value, 4)
            results["delta_pct"] = (current_value - baseline_value) / baseline_value if baseline_value else 0.0
        if plan.query_type in {"contribution_analysis", "root_cause_analysis"} and plan.baseline_period:
            dimension = plan.dimensions_to_check[0]
            csql = contribution_sql(metric, plan.current_period, dimension)
            cpolicy = validate_readonly_sql(csql)
            artifacts.append(store.write_sql("002_contribution.sql", csql))
            queries.append(QueryRecord(csql, cpolicy.query_hash, "SIMULATED_READONLY", 1))
            results["contributions"] = contribution(rows, metric, plan.current_period, plan.baseline_period, dimension)
        if plan.query_type == "statistical_analysis" and plan.baseline_period:
            results["statistical_test"] = approval_rate_z_test(rows, plan.current_period, plan.baseline_period)
        answer, facts, hypotheses, limitations = render_answer(plan, metric, results, quality)
        status = "COMPLETED_WITH_WARNINGS" if any(q.status != "PASS" for q in quality) else "COMPLETED"
        response = AnalysisResponse(
            run_id=run_id,
            status=status,
            answer=answer,
            metric=metric.name,
            query_type=plan.query_type,
            facts=facts,
            contributions=list(results.get("contributions", [])),
            hypotheses=hypotheses,
            limitations=limitations,
            quality_checks=quality,
            queries=queries,
            artifacts=artifacts,
            results=results,
        )
        artifacts.append(store.write_json("evidence.json", results))
        artifacts.append(store.write_json("answer.json", response))
        store.write_json("trace.json", {"planned_steps": plan.planned_steps, "queries": queries})
        store.write_json("audit.json", {"run_id": run_id, "status": response.status, "policy": "read_only"})
        response.artifacts = artifacts
        return response


def _first_numeric(rows: list[dict[str, object]], key: str) -> float:
    if not rows:
        return 0.0
    row = rows[0]
    value = row.get(key)
    if value is None and row:
        value = next(iter(row.values()))
    return float(value or 0.0)
