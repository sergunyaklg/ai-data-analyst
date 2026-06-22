from __future__ import annotations

from collections import Counter
from datetime import date, timedelta
from typing import Any

from ai_data_analyst.models.contracts import Period, QualityCheck


def filter_period(rows: list[dict[str, Any]], period: Period) -> list[dict[str, Any]]:
    return [r for r in rows if period.start <= str(r["event_date"]) <= period.end and int(r["is_test"]) == 0]


def run_quality_checks(rows: list[dict[str, Any]], period: Period) -> list[QualityCheck]:
    period_rows = filter_period(rows, period)
    checks = [
        _missing_dates(period_rows, period),
        _duplicates(period_rows),
        _null_rate(period_rows),
    ]
    return checks


def _missing_dates(rows: list[dict[str, Any]], period: Period) -> QualityCheck:
    seen = {str(r["event_date"]) for r in rows}
    start = date.fromisoformat(period.start)
    end = date.fromisoformat(period.end)
    missing: list[str] = []
    current = start
    while current <= end:
        value = current.isoformat()
        if value not in seen:
            missing.append(value)
        current += timedelta(days=1)
    status = "PASS" if not missing else "WARN"
    return QualityCheck("missing_dates", status, f"{len(missing)} missing dates", {"missing": missing[:10]})


def _duplicates(rows: list[dict[str, Any]]) -> QualityCheck:
    counts = Counter(str(r["transaction_id"]) for r in rows)
    duplicates = [key for key, count in counts.items() if count > 1]
    status = "PASS" if not duplicates else "WARN"
    return QualityCheck("duplicates", status, f"{len(duplicates)} duplicate transaction ids", {"sample": duplicates[:10]})


def _null_rate(rows: list[dict[str, Any]]) -> QualityCheck:
    required = ["event_date", "partner", "provider", "product", "channel", "status"]
    nulls = {key: sum(1 for r in rows if r.get(key) in ("", None)) for key in required}
    total = max(len(rows), 1)
    worst = max(nulls.values(), default=0) / total
    status = "PASS" if worst == 0 else "WARN"
    return QualityCheck("null_rate", status, f"worst required-field null rate {worst:.2%}", {"nulls": nulls})
