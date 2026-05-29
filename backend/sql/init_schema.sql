-- ============================================================
-- ecommerce_db 完整建表脚本  v2.1
-- 19 张业务表 + 3 个视图 + 2 张基础设施表
-- 执行：mysql -u root -p < backend/sql/init_schema.sql
-- ============================================================

CREATE DATABASE IF NOT EXISTS ecommerce_db
  DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE ecommerce_db;

SET FOREIGN_KEY_CHECKS = 0;

-- ============================================================
-- 一、用户域（6 表）
-- ============================================================

-- 1. 会员等级
CREATE TABLE IF NOT EXISTS member_levels (
  id               INT PRIMARY KEY AUTO_INCREMENT,
  name             VARCHAR(32)    NOT NULL COMMENT '等级名称：普通/银卡/金卡/钻石',
  min_total_spent  DECIMAL(12,2)  NOT NULL DEFAULT 0 COMMENT '升级所需累计消费金额',
  discount_rate    DECIMAL(4,2)   NOT NULL DEFAULT 1.00 COMMENT '折扣率，1.00=无折扣'
);

-- 2. 电商客户（业务表，仅供 NL2SQL 查询，不做登录）
CREATE TABLE IF NOT EXISTS users (
  id              INT PRIMARY KEY AUTO_INCREMENT,
  phone           VARCHAR(20)  UNIQUE,
  email           VARCHAR(128),
  nickname        VARCHAR(64),
  member_level_id INT          DEFAULT 1,
  points_balance  INT          DEFAULT 0  COMMENT '积分余额',
  is_active       TINYINT(1)   DEFAULT 1,
  created_at      DATETIME     DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (member_level_id) REFERENCES member_levels(id)
);

-- 3. 收货地址
CREATE TABLE IF NOT EXISTS addresses (
  id         INT PRIMARY KEY AUTO_INCREMENT,
  user_id    INT         NOT NULL,
  receiver   VARCHAR(32) NOT NULL,
  phone      VARCHAR(20) NOT NULL,
  province   VARCHAR(32),
  city       VARCHAR(32),
  detail     VARCHAR(256),
  is_default TINYINT(1)  DEFAULT 0,
  FOREIGN KEY (user_id) REFERENCES users(id)
);

-- 4. 优惠券模板
CREATE TABLE IF NOT EXISTS coupons (
  id               INT PRIMARY KEY AUTO_INCREMENT,
  code             VARCHAR(32)    UNIQUE NOT NULL,
  name             VARCHAR(64)    NOT NULL,
  discount_type    VARCHAR(16)    NOT NULL COMMENT 'percent（折扣率）或 fixed（减固定金额）',
  discount_value   DECIMAL(8,2)   NOT NULL COMMENT 'percent时为折扣率如0.9，fixed时为减少金额如20',
  min_order_amount DECIMAL(10,2)  DEFAULT 0,
  valid_from       DATE,
  valid_to         DATE,
  total_quota      INT            DEFAULT 0 COMMENT '0=不限量',
  issued_count     INT            DEFAULT 0
);

-- 5. 用户领券记录
CREATE TABLE IF NOT EXISTS coupon_users (
  id           INT PRIMARY KEY AUTO_INCREMENT,
  user_id      INT        NOT NULL,
  coupon_id    INT        NOT NULL,
  status       VARCHAR(16) DEFAULT 'unused' COMMENT 'unused/used/expired',
  received_at  DATETIME   DEFAULT CURRENT_TIMESTAMP,
  used_at      DATETIME   NULL,
  used_order_id BIGINT    NULL,
  FOREIGN KEY (user_id)   REFERENCES users(id),
  FOREIGN KEY (coupon_id) REFERENCES coupons(id)
);

-- 6. 购物车
CREATE TABLE IF NOT EXISTS cart_items (
  id       INT PRIMARY KEY AUTO_INCREMENT,
  user_id  INT NOT NULL,
  sku_id   INT NOT NULL,
  qty      INT NOT NULL DEFAULT 1,
  added_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id)
);

-- ============================================================
-- 二、商品域（6 表）
-- ============================================================

-- 7. 品牌
CREATE TABLE IF NOT EXISTS brands (
  id           INT PRIMARY KEY AUTO_INCREMENT,
  name         VARCHAR(64) NOT NULL,
  country      VARCHAR(32),
  founded_year SMALLINT
);

-- 8. 商品分类（树形，parent_id 自引用）
CREATE TABLE IF NOT EXISTS categories (
  id         INT PRIMARY KEY AUTO_INCREMENT,
  name       VARCHAR(64) NOT NULL,
  parent_id  INT         NULL,
  sort_order INT         DEFAULT 0,
  FOREIGN KEY (parent_id) REFERENCES categories(id)
);

-- 9. 商品SPU（一款产品的基础信息）
CREATE TABLE IF NOT EXISTS products (
  id          INT PRIMARY KEY AUTO_INCREMENT,
  spu_code    VARCHAR(32)  UNIQUE NOT NULL,
  name        VARCHAR(128) NOT NULL,
  brand_id    INT          NOT NULL,
  category_id INT          NOT NULL,
  is_active   TINYINT(1)   DEFAULT 1,
  FOREIGN KEY (brand_id)    REFERENCES brands(id),
  FOREIGN KEY (category_id) REFERENCES categories(id)
);

-- 10. 商品SKU（库存和销量的最小统计粒度）
CREATE TABLE IF NOT EXISTS skus (
  id         INT PRIMARY KEY AUTO_INCREMENT,
  sku_code   VARCHAR(32)   UNIQUE NOT NULL,
  product_id INT           NOT NULL,
  name       VARCHAR(128)  NOT NULL COMMENT '规格描述，如"128G 黑色"',
  price      DECIMAL(10,2) NOT NULL,
  cost_price DECIMAL(10,2) NOT NULL,
  attributes JSON          COMMENT '颜色、存储等规格属性',
  FOREIGN KEY (product_id) REFERENCES products(id)
);

-- 11. 库存（多仓）
CREATE TABLE IF NOT EXISTS inventories (
  id            INT PRIMARY KEY AUTO_INCREMENT,
  sku_id        INT         NOT NULL,
  warehouse_code VARCHAR(8) NOT NULL COMMENT 'BJ/SH/GZ/CD/WH',
  qty_available INT         NOT NULL DEFAULT 0,
  qty_reserved  INT         NOT NULL DEFAULT 0,
  UNIQUE KEY uk_sku_wh (sku_id, warehouse_code),
  FOREIGN KEY (sku_id) REFERENCES skus(id)
);

-- 12. 调价记录
CREATE TABLE IF NOT EXISTS price_histories (
  id         INT PRIMARY KEY AUTO_INCREMENT,
  sku_id     INT           NOT NULL,
  old_price  DECIMAL(10,2) NOT NULL,
  new_price  DECIMAL(10,2) NOT NULL,
  changed_at DATETIME      DEFAULT CURRENT_TIMESTAMP,
  reason     VARCHAR(128),
  FOREIGN KEY (sku_id) REFERENCES skus(id)
);

-- ============================================================
-- 三、订单域（5 表）
-- ============================================================

-- 13. 订单主表
CREATE TABLE IF NOT EXISTS orders (
  id              BIGINT PRIMARY KEY AUTO_INCREMENT,
  order_no        VARCHAR(32)    UNIQUE NOT NULL,
  user_id         INT            NOT NULL,
  status          VARCHAR(16)    NOT NULL COMMENT 'created/paid/shipped/delivered/completed/refunded/cancelled',
  total_amount    DECIMAL(12,2)  NOT NULL,
  discount_amount DECIMAL(12,2)  DEFAULT 0,
  shipping_fee    DECIMAL(8,2)   DEFAULT 0,
  created_at      DATETIME       DEFAULT CURRENT_TIMESTAMP,
  paid_at         DATETIME       NULL,
  FOREIGN KEY (user_id) REFERENCES users(id),
  INDEX idx_user_created (user_id, created_at),
  INDEX idx_status       (status),
  INDEX idx_created_at   (created_at)
);

-- 14. 订单明细
CREATE TABLE IF NOT EXISTS order_items (
  id         BIGINT PRIMARY KEY AUTO_INCREMENT,
  order_id   BIGINT        NOT NULL,
  sku_id     INT           NOT NULL,
  qty        INT           NOT NULL,
  unit_price DECIMAL(10,2) NOT NULL,
  subtotal   DECIMAL(12,2) NOT NULL,
  FOREIGN KEY (order_id) REFERENCES orders(id),
  FOREIGN KEY (sku_id)   REFERENCES skus(id),
  INDEX idx_sku     (sku_id),
  INDEX idx_order   (order_id)
);

-- 15. 支付记录（一单可多次支付）
CREATE TABLE IF NOT EXISTS payments (
  id             INT PRIMARY KEY AUTO_INCREMENT,
  order_id       BIGINT        NOT NULL,
  amount         DECIMAL(12,2) NOT NULL,
  method         VARCHAR(16)   NOT NULL COMMENT 'alipay/wechat/credit_card/bank',
  transaction_no VARCHAR(64)   UNIQUE NOT NULL,
  status         VARCHAR(16)   DEFAULT 'success' COMMENT 'success/failed/pending',
  paid_at        DATETIME      DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (order_id) REFERENCES orders(id)
);

-- 16. 退款记录
CREATE TABLE IF NOT EXISTS refunds (
  id          INT PRIMARY KEY AUTO_INCREMENT,
  order_id    BIGINT        NOT NULL,
  amount      DECIMAL(12,2) NOT NULL,
  reason      VARCHAR(256),
  status      VARCHAR(16)   DEFAULT 'processing' COMMENT 'processing/completed/rejected',
  refunded_at DATETIME      NULL,
  FOREIGN KEY (order_id) REFERENCES orders(id)
);

-- 17. 物流记录
CREATE TABLE IF NOT EXISTS shipments (
  id           INT PRIMARY KEY AUTO_INCREMENT,
  order_id     BIGINT      NOT NULL,
  carrier      VARCHAR(32) COMMENT '顺丰/京东/圆通',
  tracking_no  VARCHAR(64) UNIQUE,
  status       VARCHAR(16) DEFAULT 'pending' COMMENT 'pending/shipped/delivered',
  shipped_at   DATETIME    NULL,
  delivered_at DATETIME    NULL,
  FOREIGN KEY (order_id) REFERENCES orders(id)
);

-- ============================================================
-- 四、运营域（2 表）
-- ============================================================

-- 18. 促销活动
CREATE TABLE IF NOT EXISTS promotions (
  id         INT PRIMARY KEY AUTO_INCREMENT,
  name       VARCHAR(64)  NOT NULL,
  valid_from DATE,
  valid_to   DATE,
  is_active  TINYINT(1)   DEFAULT 1
);

-- 19. 促销规则
CREATE TABLE IF NOT EXISTS promotion_rules (
  id           INT PRIMARY KEY AUTO_INCREMENT,
  promotion_id INT         NOT NULL,
  rule_type    VARCHAR(32) NOT NULL COMMENT 'discount_rate/fixed_reduce/buy_x_get_y/free_shipping',
  params       JSON        COMMENT '规则参数，如 {"rate": 0.8} 或 {"reduce": 50, "threshold": 300}',
  priority     INT         DEFAULT 0,
  FOREIGN KEY (promotion_id) REFERENCES promotions(id)
);

-- ============================================================
-- 五、基础设施表（不属于业务 19 表）
-- ============================================================

-- 对话历史（LangChain 自动创建，此处手动建确保结构一致）
CREATE TABLE IF NOT EXISTS chat_messages (
  id         INT          PRIMARY KEY AUTO_INCREMENT,
  session_id VARCHAR(255) NOT NULL,
  message    JSON         NOT NULL,
  INDEX idx_session (session_id)
);

-- Agent 追踪（可观测性核心）
CREATE TABLE IF NOT EXISTS agent_traces (
  id            BIGINT       PRIMARY KEY AUTO_INCREMENT,
  session_id    VARCHAR(64)  NOT NULL,
  question      TEXT,
  agent_name    VARCHAR(64)  NOT NULL,
  input_tokens  INT          DEFAULT 0,
  output_tokens INT          DEFAULT 0,
  duration_ms   INT          DEFAULT 0,
  success       TINYINT(1)   DEFAULT 1,
  error_msg     TEXT         NULL,
  output_preview VARCHAR(500) NULL,
  model_used    VARCHAR(64)  DEFAULT 'deepseek-v4-flash',
  created_at    DATETIME     DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_session  (session_id),
  INDEX idx_agent    (agent_name),
  INDEX idx_created  (created_at)
);

-- NL2SQL 系统登录账号（与业务 users 表完全无关）
CREATE TABLE IF NOT EXISTS sys_users (
  id            INT          PRIMARY KEY AUTO_INCREMENT,
  username      VARCHAR(64)  UNIQUE NOT NULL COMMENT '登录用户名',
  password_hash VARCHAR(128) NOT NULL        COMMENT 'bcrypt hash',
  role          VARCHAR(16)  DEFAULT 'user'  COMMENT 'admin / user',
  is_active     TINYINT(1)   DEFAULT 1,
  created_at    DATETIME     DEFAULT CURRENT_TIMESTAMP
);

-- JWT 会话归属（§11 扩展，可选）
CREATE TABLE IF NOT EXISTS session_owners (
  session_id  VARCHAR(64)  PRIMARY KEY,
  sys_user_id INT          NOT NULL,
  created_at  DATETIME     DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_user (sys_user_id),
  FOREIGN KEY (sys_user_id) REFERENCES sys_users(id)
);

-- ============================================================
-- 六、视图（3 个）
-- ============================================================

CREATE OR REPLACE VIEW v_order_summary AS
SELECT
  o.id           AS order_id,
  o.order_no,
  o.status,
  o.total_amount,
  o.created_at,
  u.id           AS user_id,
  u.nickname,
  oi.sku_id,
  s.name         AS sku_name,
  p.name         AS product_name,
  b.name         AS brand_name,
  c.name         AS category_name,
  oi.qty,
  oi.unit_price,
  oi.subtotal
FROM orders       o
JOIN order_items  oi ON oi.order_id  = o.id
JOIN skus         s  ON s.id         = oi.sku_id
JOIN products     p  ON p.id         = s.product_id
JOIN brands       b  ON b.id         = p.brand_id
JOIN categories   c  ON c.id         = p.category_id
JOIN users        u  ON u.id         = o.user_id;

CREATE OR REPLACE VIEW v_member_value AS
SELECT
  u.id                  AS user_id,
  u.nickname,
  ml.name               AS member_level,
  COALESCE(SUM(
    CASE WHEN o.status IN ('paid','shipped','delivered','completed')
         THEN o.total_amount ELSE 0 END), 0) AS total_spent,
  COUNT(o.id)           AS order_count,
  MAX(o.created_at)     AS last_active_at
FROM users        u
LEFT JOIN member_levels ml ON ml.id = u.member_level_id
LEFT JOIN orders        o  ON o.user_id = u.id
GROUP BY u.id, u.nickname, ml.name;

CREATE OR REPLACE VIEW v_product_sales AS
SELECT
  s.id                           AS sku_id,
  s.name                         AS sku_name,
  p.name                         AS product_name,
  b.name                         AS brand_name,
  c.name                         AS category_name,
  DATE_FORMAT(o.created_at,'%Y-%m') AS sales_month,
  SUM(oi.qty)                    AS sold_qty,
  SUM(oi.subtotal)               AS gmv
FROM order_items oi
JOIN orders      o  ON o.id  = oi.order_id
JOIN skus        s  ON s.id  = oi.sku_id
JOIN products    p  ON p.id  = s.product_id
JOIN brands      b  ON b.id  = p.brand_id
JOIN categories  c  ON c.id  = p.category_id
WHERE o.status IN ('paid','shipped','delivered','completed')
GROUP BY s.id, s.name, p.name, b.name, c.name, sales_month;

SET FOREIGN_KEY_CHECKS = 1;
