from __future__ import annotations

import csv
from pathlib import Path
from typing import Any


class LocalDataLake:
    def __init__(self, fixture_dir: Path):
        self.fixture_dir = fixture_dir

    def read_transactions(self) -> list[dict[str, Any]]:
        path = self.fixture_dir / "transactions.csv"
        if not path.exists():
            raise FileNotFoundError(f"Demo fixture not found: {path}. Run scripts/generate_demo_data.py")
        with path.open("r", encoding="utf-8", newline="") as fh:
            rows = list(csv.DictReader(fh))
        return [_coerce(row) for row in rows]


def _coerce(row: dict[str, str]) -> dict[str, Any]:
    out: dict[str, Any] = dict(row)
    for key in ["submitted", "approved", "issued", "is_test"]:
        out[key] = int(row[key])
    for key in ["amount", "revenue", "cost", "refund"]:
        out[key] = float(row[key])
    return out
