from app.agents.sql_guard import validate_sql_schema


SCHEMA = {
    "users": {"id", "nickname", "phone", "member_level_id"},
    "member_levels": {"id", "name"},
    "orders": {"id", "user_id", "created_at", "total_amount"},
}


def test_validate_sql_schema_accepts_known_tables_and_columns() -> None:
    error = validate_sql_schema(
        "SELECT u.nickname, ml.name FROM users u JOIN member_levels ml ON u.member_level_id = ml.id",
        schema_columns=SCHEMA,
    )
    assert error is None


def test_validate_sql_schema_rejects_unknown_table() -> None:
    error = validate_sql_schema(
        "SELECT u.nickname FROM user u",
        schema_columns=SCHEMA,
    )
    assert error == "Unknown table or view: user"


def test_validate_sql_schema_rejects_unknown_aliased_column() -> None:
    error = validate_sql_schema(
        "SELECT u.nickname, ml.level_name FROM users u JOIN member_levels ml ON u.member_level_id = ml.id",
        schema_columns=SCHEMA,
    )
    assert error == "Unknown column: ml.level_name (table member_levels)"


def test_validate_sql_schema_rejects_non_readonly_sql() -> None:
    error = validate_sql_schema("DELETE FROM users", schema_columns=SCHEMA)
    assert error == "Only SELECT statements are allowed"
