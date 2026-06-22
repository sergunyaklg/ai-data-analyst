from __future__ import annotations

import json
import uuid
from dataclasses import asdict, is_dataclass
from pathlib import Path
from typing import Any


def new_run_id() -> str:
    return str(uuid.uuid4())


class ArtifactStore:
    def __init__(self, runs_dir: Path, run_id: str):
        self.run_id = run_id
        self.root = runs_dir / run_id
        self.root.mkdir(parents=True, exist_ok=True)
        (self.root / "queries").mkdir(exist_ok=True)

    def write_json(self, name: str, payload: Any) -> str:
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(_jsonable(payload), ensure_ascii=False, indent=2), encoding="utf-8")
        return str(path)

    def write_sql(self, name: str, sql: str) -> str:
        path = self.root / "queries" / name
        path.write_text(sql, encoding="utf-8")
        return str(path)


def _jsonable(value: Any) -> Any:
    if is_dataclass(value):
        return asdict(value)
    if isinstance(value, list):
        return [_jsonable(v) for v in value]
    if isinstance(value, dict):
        return {k: _jsonable(v) for k, v in value.items()}
    return value
