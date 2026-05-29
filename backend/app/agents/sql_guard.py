import re
from functools import lru_cache
from typing import Mapping

from sqlalchemy import inspect

from app.db import INCLUDE_TABLES, get_engine

RESERVED_WORDS = {
    "as", "by", "from", "group", "having", "join", "left", "limit", "on",
    "order", "right", "select", "where",
}


def _normalize_identifier(identifier: str) -> str:
    return identifier.strip().strip("`").lower()


@lru_cache
def get_schema_columns() -> dict[str, set[str]]:
    inspector = inspect(get_engine())
    schema: dict[str, set[str]] = {}
    for table_name in INCLUDE_TABLES:
        try:
            columns = inspector.get_columns(table_name)
        except Exception:
            continue
        schema[table_name.lower()] = {col["name"].lower() for col in columns}
    return schema


def allowed_schema_text(schema_columns: Mapping[str, set[str]] | None = None) -> str:
    schema_columns = schema_columns or get_schema_columns()
    lines = []
    for table_name in sorted(schema_columns):
        columns = ", ".join(sorted(schema_columns[table_name]))
        lines.append(f"- {table_name}({columns})")
    return "\n".join(lines)


def validate_sql_schema(
    sql: str,
    schema_columns: Mapping[str, set[str]] | None = None,
) -> str | None:
    schema_columns = schema_columns or get_schema_columns()
    normalized = sql.strip()
    if not re.match(r"^\s*select\b", normalized, re.IGNORECASE):
        return "Only SELECT statements are allowed"
    if re.search(r"\b(insert|update|delete|drop|alter|truncate)\b", normalized, re.IGNORECASE):
        return "Only SELECT statements are allowed"

    aliases = _extract_table_aliases(sql)
    for table_name in aliases.values():
        if table_name not in schema_columns:
            return f"Unknown table or view: {table_name}"

    for alias, column in _extract_qualified_columns(sql):
        if alias not in aliases:
            continue
        table_name = aliases[alias]
        if column not in schema_columns.get(table_name, set()):
            return f"Unknown column: {alias}.{column} (table {table_name})"
    return None


def _extract_table_aliases(sql: str) -> dict[str, str]:
    aliases: dict[str, str] = {}
    pattern = re.compile(
        r"\b(?:from|join)\s+`?([a-zA-Z_][\w]*)`?(?:\s+(?:as\s+)?`?([a-zA-Z_][\w]*)`?)?",
        re.IGNORECASE,
    )
    for match in pattern.finditer(sql):
        table_name = _normalize_identifier(match.group(1))
        alias = _normalize_identifier(match.group(2) or table_name)
        if alias in RESERVED_WORDS:
            alias = table_name
        aliases[alias] = table_name
        aliases[table_name] = table_name
    return aliases


def _extract_qualified_columns(sql: str) -> list[tuple[str, str]]:
    refs: list[tuple[str, str]] = []
    for alias, column in re.findall(r"`?([a-zA-Z_][\w]*)`?\.`?([a-zA-Z_][\w]*)`?", sql):
        refs.append((_normalize_identifier(alias), _normalize_identifier(column)))
    return refs
