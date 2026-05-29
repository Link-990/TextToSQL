from functools import lru_cache
from sqlalchemy import create_engine
from langchain_community.utilities import SQLDatabase
from app.config import get_settings


# 给 LLM "喂"的字段语义说明 —— 提升 SQL 生成准确率的关键
CUSTOM_TABLE_INFO: dict[str, str] = {
    "products":   "商品SPU表。字段: id(主键), spu_code(商品编码), name(商品名), brand_id(品牌ID→brands), category_id(分类ID→categories), is_active(是否上架)。一款SPU对应多个SKU。",
    "skus":       "商品SKU表。字段: id(主键), sku_code, product_id(→products), name(规格), price(售价), cost_price(成本价), attributes(JSON属性)。销量/库存均以SKU为粒度。",
    "orders":     "订单主表。字段: id, order_no, user_id(→users), status(created/paid/shipped/delivered/completed/refunded/cancelled), total_amount, discount_amount, shipping_fee, created_at, paid_at。",
    "order_items":"订单明细表。字段: id, order_id(→orders), sku_id(→skus), qty(数量), unit_price(成交单价), subtotal(小计)。**统计商品销量的核心表**。",
    "users":      "用户表。字段: id, phone, email, nickname, member_level_id(→member_levels), is_active, created_at。",
    "inventories":"库存表。字段: id, sku_id(→skus), warehouse_code(BJ/SH/GZ/CD/WH), qty_available, qty_reserved。",
    "v_order_summary":  "订单汇总视图。已预JOIN orders+order_items+skus+products+users。查询订单+商品/用户信息时**优先使用**，避免手写多表JOIN。",
    "v_member_value":   "用户价值视图。字段: user_id, total_spent(累计消费), order_count, last_active_at。用于会员/沉睡用户分析。",
    "v_product_sales":  "SKU月度销售视图。字段: sku_id, sku_name, sales_month, sold_qty, gmv。**销量榜单首选**。",
}


INCLUDE_TABLES = [
    # 商品
    "brands", "categories", "products", "skus", "inventories", "price_histories",
    # 订单
    "orders", "order_items", "payments", "refunds", "shipments",
    # 用户
    "member_levels", "users", "addresses", "coupons", "coupon_users", "cart_items",
    # 运营
    "promotions", "promotion_rules",
    # 视图
    "v_order_summary", "v_member_value", "v_product_sales",
]


@lru_cache
def get_engine():
    s = get_settings()
    return create_engine(
        s.database_url,
        pool_pre_ping=True,
        pool_size=10,
        max_overflow=20,
        pool_recycle=3600,
    )


@lru_cache
def get_sql_database() -> SQLDatabase:
    return SQLDatabase(
        engine=get_engine(),
        include_tables=INCLUDE_TABLES,
        view_support=True,
        custom_table_info=CUSTOM_TABLE_INFO,
        max_string_length=300,
        sample_rows_in_table_info=2,    # 给 LLM 看 2 条示例行
    )