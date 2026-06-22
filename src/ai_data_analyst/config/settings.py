from __future__ import annotations

import configparser
import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class Settings:
    project_root: Path
    fixture_dir: Path
    runs_dir: Path
    semantic_dir: Path
    mode: str = "demo"
    private_config_path: Path | None = None
    private_config: dict[str, Any] | None = None


def load_settings() -> Settings:
    root = Path(os.getenv("AI_DATA_ANALYST_PROJECT_ROOT", ".")).resolve()
    fixture_dir = (root / os.getenv("AI_DATA_ANALYST_FIXTURE_DIR", "fixtures/demo")).resolve()
    runs_dir = (root / os.getenv("AI_DATA_ANALYST_RUNS_DIR", "runs")).resolve()
    semantic_dir = (root / "semantic").resolve()
    private_raw = os.getenv("AI_DATA_ANALYST_PRIVATE_CONFIG", "").strip()
    private_path = Path(private_raw).resolve() if private_raw else None
    private_config = _read_private_config(private_path) if private_path else None
    return Settings(
        project_root=root,
        fixture_dir=fixture_dir,
        runs_dir=runs_dir,
        semantic_dir=semantic_dir,
        mode=os.getenv("AI_DATA_ANALYST_MODE", "demo"),
        private_config_path=private_path,
        private_config=private_config,
    )


def _read_private_config(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError(f"Private config path does not exist: {path}")
    suffix = path.suffix.lower()
    if suffix == ".ini":
        parser = configparser.ConfigParser()
        parser.read(path, encoding="utf-8")
        connections: dict[str, dict[str, Any]] = {}
        metrics: dict[str, dict[str, Any]] = {}
        for section in parser.sections():
            lowered = section.lower()
            if lowered == "postgresql":
                values = dict(parser[section])
                values["engine"] = "postgresql"
                connections["postgres_readonly"] = values
            elif lowered == "clickhouse":
                values = dict(parser[section])
                values["engine"] = "clickhouse"
                connections["clickhouse_readonly"] = values
            elif lowered.startswith("metrics."):
                metric_name = lowered.split(".", 1)[1]
                metrics[metric_name] = dict(parser[section])
        return {"connections": connections, "metrics": metrics}
    if suffix == ".json":
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        if not isinstance(data, dict):
            raise ValueError("Private config must be a JSON object")
        return data
    raise ValueError("Private config loader only accepts .json or .ini")
