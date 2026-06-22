from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass


FORBIDDEN = {
    "drop",
    "truncate",
    "alter",
    "insert",
    "update",
    "delete",
    "create",
    "rename",
    "optimize",
    "system",
    "kill",
}


@dataclass(frozen=True)
class PolicyResult:
    allowed: bool
    reason: str
    query_hash: str


def validate_readonly_sql(sql: str) -> PolicyResult:
    normalized = " ".join(sql.strip().split())
    query_hash = hashlib.sha256(normalized.encode("utf-8")).hexdigest()[:16]
    if not normalized:
        return PolicyResult(False, "empty SQL", query_hash)
    if normalized.count(";") > 1 or (normalized.endswith(";") and ";" in normalized[:-1]):
        return PolicyResult(False, "multiple SQL statements are blocked", query_hash)
    lowered = normalized.casefold().rstrip(";")
    if not lowered.startswith("select"):
        return PolicyResult(False, "only SELECT is allowed", query_hash)
    tokens = set(re.findall(r"[a-z_]+", lowered))
    blocked = sorted(tokens & FORBIDDEN)
    if blocked:
        return PolicyResult(False, f"forbidden SQL keyword: {', '.join(blocked)}", query_hash)
    if re.search(r"select\s+\*", lowered) and "limit" not in lowered:
        return PolicyResult(False, "unrestricted SELECT * is blocked", query_hash)
    return PolicyResult(True, "allowed", query_hash)
