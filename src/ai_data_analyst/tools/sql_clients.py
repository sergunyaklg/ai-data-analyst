from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol


@dataclass(frozen=True)
class SqlResult:
    rows: list[dict[str, Any]]
    rows_returned: int
    metadata: dict[str, Any]


class ReadOnlySqlClient(Protocol):
    engine: str

    def execute_readonly_query(self, sql: str) -> SqlResult:
        ...


class ClickHouseReadOnlyClient:
    engine = "clickhouse"

    def __init__(self, config: dict[str, Any]):
        try:
            import clickhouse_connect
        except ImportError as exc:
            raise RuntimeError("Install clickhouse-connect to use real ClickHouse mode") from exc
        kwargs: dict[str, Any] = {
            "host": config["host"],
            "port": int(config.get("port", 8123)),
            "username": config.get("user"),
            "password": config.get("password"),
            "database": config.get("database"),
        }
        if str(config.get("secure", "")).lower() in {"1", "true", "yes"}:
            kwargs["secure"] = True
        crt_path = config.get("crt_path")
        if crt_path:
            kwargs["ca_cert"] = crt_path
            kwargs["secure"] = True
        self.client = clickhouse_connect.get_client(**{k: v for k, v in kwargs.items() if v not in (None, "")})

    def execute_readonly_query(self, sql: str) -> SqlResult:
        result = self.client.query(sql, settings={"readonly": 1, "max_execution_time": 30})
        rows = [dict(zip(result.column_names, row)) for row in result.result_rows]
        return SqlResult(rows=rows, rows_returned=len(rows), metadata={"engine": self.engine})


class PostgresReadOnlyClient:
    engine = "postgresql"

    def __init__(self, config: dict[str, Any]):
        try:
            import psycopg
            from psycopg.rows import dict_row
        except ImportError as exc:
            raise RuntimeError("Install psycopg[binary] to use real PostgreSQL mode") from exc
        self.psycopg = psycopg
        self.dict_row = dict_row
        self.config = config

    def execute_readonly_query(self, sql: str) -> SqlResult:
        conninfo = {
            "host": self.config["host"],
            "port": int(self.config.get("port", 5432)),
            "user": self.config.get("user"),
            "password": self.config.get("password"),
            "dbname": self.config.get("database"),
        }
        with self.psycopg.connect(**{k: v for k, v in conninfo.items() if v not in (None, "")}) as conn:
            conn.execute("SET TRANSACTION READ ONLY")
            conn.execute("SET statement_timeout = '30s'")
            with conn.cursor(row_factory=self.dict_row) as cur:
                cur.execute(sql)
                rows = list(cur.fetchall())
        return SqlResult(rows=rows, rows_returned=len(rows), metadata={"engine": self.engine})


def build_sql_client(connection_name: str, private_config: dict[str, Any] | None) -> ReadOnlySqlClient:
    if not private_config:
        raise RuntimeError("AI_DATA_ANALYST_PRIVATE_CONFIG is required for real database mode")
    connections = private_config.get("connections", {})
    if connection_name not in connections:
        raise RuntimeError(f"Connection {connection_name!r} is not present in private config")
    config = connections[connection_name]
    engine = str(config.get("engine", "")).lower()
    if engine == "clickhouse":
        return ClickHouseReadOnlyClient(config)
    if engine in {"postgresql", "postgres"}:
        return PostgresReadOnlyClient(config)
    raise RuntimeError(f"Unsupported database engine: {engine}")


