"""
启发式复杂度检测：决定 Query Plan / Correction Plan 路由到
deepseek-v4-flash（快/便宜）还是 deepseek-v4-pro（强推理）。
"""
from typing import Optional

# 触发"复杂推理"的关键词（中英双语）
COMPLEX_KEYWORDS: tuple[str, ...] = (
    "环比", "同比", "增长率", "增长", "占比", "分布", "对比",
    "排名", "趋势", "百分", "去重", "差集", "并集", "中位数",
    "rank", "percent", "trend", "growth", "compare",
)


def is_complex_query(question: str, trimmed_schema: Optional[str] = None) -> bool:
    """
    三条规则任一满足即视为复杂：
      1. 命中复杂关键词
      2. 问题长度 > 35 字
      3. 涉及 ≥ 4 张表（从 schema 文本里数 CREATE TABLE 出现次数）
    """
    q_lower = question.lower()
    for kw in COMPLEX_KEYWORDS:
        if kw.lower() in q_lower:
            return True
    if len(question) > 35:
        return True
    if trimmed_schema and trimmed_schema.count("CREATE TABLE") >= 4:
        return True
    return False


def get_complexity_label(question: str, trimmed_schema: Optional[str] = None) -> str:
    """便于打日志/写 trace 时使用。"""
    return "complex" if is_complex_query(question, trimmed_schema) else "simple"


  