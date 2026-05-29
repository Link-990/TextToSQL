BUSINESS_TERMS = [
    ("商品 / SPU", "products"),
    ("SKU / 规格", "skus"),
    ("销量", "order_items.qty or v_product_sales.sold_qty"),
    ("销售额 / GMV", "order_items.subtotal or v_product_sales.gmv"),
    ("下单时间", "orders.created_at or v_order_summary.created_at"),
    ("会员等级", "member_levels.name or v_member_value.member_level"),
    ("北京仓库", "inventories.warehouse_code = 'BJ'"),
]

JOIN_PATHS = [
    "orders.user_id -> users.id",
    "order_items.order_id -> orders.id",
    "order_items.sku_id -> skus.id",
    "skus.product_id -> products.id",
    "products.brand_id -> brands.id",
    "products.category_id -> categories.id",
    "inventories.sku_id -> skus.id",
    "refunds.order_id -> orders.id",
    "payments.order_id -> orders.id",
    "coupon_users.user_id -> users.id",
    "coupon_users.coupon_id -> coupons.id",
]

KEYWORD_TABLES: list[tuple[tuple[str, ...], tuple[str, ...]]] = [
    (("销量", "销售额", "gmv", "销售", "热销"), ("orders", "order_items", "skus", "products")),
    (("sku", "规格"), ("skus", "products")),
    (("库存", "仓库"), ("inventories", "skus")),
    (("品牌",), ("brands", "products", "skus")),
    (("会员", "用户", "消费"), ("users", "member_levels", "orders")),
    (("支付",), ("payments", "orders")),
    (("退款", "退货"), ("refunds", "orders", "users")),
    (("优惠券", "券"), ("coupons", "coupon_users", "orders")),
    (("订单", "下单"), ("orders", "order_items")),
    (("分类", "类目"), ("categories", "products", "skus")),
]


def recall_tables(question: str, all_tables: list[str], max_tables: int = 8) -> list[str]:
    all_set = set(all_tables)
    lowered = question.lower()
    if any(keyword in lowered for keyword in ("退款", "退货")):
        return [table for table in ("refunds", "orders", "users") if table in all_set][:max_tables]

    recalled: list[str] = []
    for keywords, tables in KEYWORD_TABLES:
        if any(keyword.lower() in lowered for keyword in keywords):
            for table in tables:
                if table in all_set and table not in recalled:
                    recalled.append(table)
    return recalled[:max_tables]


def schema_hints_text() -> str:
    terms = "\n".join(f"- {term} -> {target}" for term, target in BUSINESS_TERMS)
    joins = "\n".join(f"- {path}" for path in JOIN_PATHS)
    return f"Business term mapping:\n{terms}\n\nStandard join paths:\n{joins}"
