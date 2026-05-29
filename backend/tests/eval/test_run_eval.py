from tests.eval.run_eval import (
    case_passed,
    keyword_hit_rate,
    row_count_ok,
    table_hit_rate,
)


def test_keyword_hit_rate_is_case_insensitive() -> None:
    assert keyword_hit_rate("select * from orders group by status", ["SELECT", "GROUP BY"]) == 1.0
    assert keyword_hit_rate("select * from orders", ["SELECT", "GROUP BY"]) == 0.5


def test_table_hit_rate_matches_table_names_in_sql() -> None:
    sql = "SELECT * FROM orders JOIN order_items ON orders.id = order_items.order_id"
    assert table_hit_rate(sql, ["orders", "order_items"]) == 1.0
    assert table_hit_rate(sql, ["orders", "users"]) == 0.5


def test_row_count_ok_supports_exact_and_minimum_expectations() -> None:
    assert row_count_ok({"expected_row_count": 3}, 3)
    assert not row_count_ok({"expected_row_count": 3}, 2)
    assert row_count_ok({"expected_row_count_min": 3}, 5)
    assert not row_count_ok({"expected_row_count_min": 3}, 2)
    assert row_count_ok({}, 0)


def test_case_passed_requires_success_tables_keywords_and_rows() -> None:
    case = {
        "expected_tables": ["orders"],
        "expected_sql_keywords": ["SELECT"],
        "expected_row_count": 1,
    }
    assert case_passed(case, "SELECT * FROM orders", True, 1)
    assert not case_passed(case, "SELECT * FROM users", True, 1)
    assert not case_passed(case, "SELECT * FROM orders", False, 1)
    assert not case_passed(case, "SELECT * FROM orders", True, 2)
