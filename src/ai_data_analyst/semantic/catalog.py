from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class MetricDefinition:
    name: str
    title: str
    description: str
    source: str
    aggregation: str
    date_field: str
    supported_dimensions: list[str]
    default_filters: list[str]
    owner: str
    raw: dict[str, Any]

    @property
    def formula(self) -> str:
        if self.aggregation == "ratio":
            num = self.raw["numerator"]["expression"]
            den = self.raw["denominator"]["expression"]
            return f"sum({num}) / nullif(sum({den}), 0)"
        return str(self.raw.get("expression", self.aggregation))


class SemanticCatalog:
    def __init__(self, semantic_dir: Path):
        self.semantic_dir = semantic_dir
        self.metrics_raw = self._load("metrics.yaml")["metrics"]
        self.dimensions_raw = self._load("dimensions.yaml")["dimensions"]
        self.sources_raw = self._load("data_sources.yaml")["data_sources"]

    def _load(self, name: str) -> dict[str, Any]:
        # Catalog files are JSON-compatible YAML, so stdlib json keeps the demo dependency-free.
        return json.loads((self.semantic_dir / name).read_text(encoding="utf-8-sig"))

    def list_metrics(self) -> list[str]:
        return sorted(self.metrics_raw)

    def get_metric(self, name: str) -> MetricDefinition:
        raw = self.metrics_raw[name]
        return MetricDefinition(
            name=name,
            title=raw["title"],
            description=raw["description"],
            source=raw["source"],
            aggregation=raw["aggregation"],
            date_field=raw["date_field"],
            supported_dimensions=list(raw.get("supported_dimensions", [])),
            default_filters=list(raw.get("default_filters", [])),
            owner=raw["owner"],
            raw=raw,
        )

    def resolve_metric(self, question: str) -> tuple[str | None, list[str]]:
        q = question.casefold()
        matches: list[str] = []
        for name, raw in self.metrics_raw.items():
            terms = [name, raw["title"], *raw.get("synonyms", [])]
            if any(term.casefold() in q for term in terms):
                matches.append(name)
        if len(matches) == 1:
            return matches[0], []
        if len(matches) > 1:
            return None, matches
        return None, []

    def resolve_dimensions(self, question: str, metric: str | None) -> list[str]:
        q = question.casefold()
        found: list[str] = []
        for name, raw in self.dimensions_raw.items():
            terms = [name, raw["title"], *raw.get("synonyms", [])]
            if any(term.casefold() in q for term in terms):
                found.append(name)
        if not found and metric:
            found = ["partner"] if "почему" in q or "why" in q or "вклад" in q else []
        return [d for d in found if d != "month"]

