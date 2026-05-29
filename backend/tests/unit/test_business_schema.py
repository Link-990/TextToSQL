from app.agents.business_schema import recall_tables, schema_hints_text


def test_recall_tables_for_sales_question() -> None:
    all_tables = ["orders", "order_items", "skus", "products", "users"]
    assert recall_tables("销量最高的5个SKU", all_tables) == ["orders", "order_items", "skus", "products"]


def test_recall_tables_for_refund_question() -> None:
    all_tables = ["refunds", "orders", "users", "order_items"]
    assert recall_tables("退款订单对应的用户是谁", all_tables) == ["refunds", "orders", "users"]


def test_schema_hints_include_join_paths_and_terms() -> None:
    hints = schema_hints_text()
    assert "order_items.sku_id -> skus.id" in hints
    assert "商品 / SPU -> products" in hints
