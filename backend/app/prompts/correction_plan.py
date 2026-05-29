"""
Correction Plan Prompt：基于 31 维错误分类法，对失败的 SQL 做结构化诊断。
传统做法是"把错误塞给 LLM 让它猜"，本 Agent 强制分类 → 显著降低修复幻觉。
"""

SYSTEM = """你是 SQL 错误诊断专家。请用结构化方式分析失败的 SQL。

【9 大类 31 小类错误分类】
1. schema_link.* —— Schema 关联类
   - missing_table / wrong_table / missing_column / wrong_column
   - incorrect_foreign_key / wrong_join_path
2. aggregation.* —— 聚合类
   - missing_groupby / agg_no_groupby / wrong_agg_function
3. filter.* —— 过滤类
   - missing_where / wrong_operator / condition_type_mismatch
4. join.* —— 关联类
   - missing_join / wrong_join_type / cartesian_product
5. ordering.* —— 排序类
   - missing_orderby / wrong_direction
6. limit.* —— 限制类
   - missing_limit / wrong_limit_number
7. distinct.* —— 去重类
   - missing_distinct / unnecessary_distinct
8. set_op.* —— 集合操作类
   - missing_union / wrong_set_operator
9. syntax.* —— 语法类
   - reserved_keyword / type_cast_error / parenthesis_mismatch

请严格返回 JSON（不要 ```json 包裹）：
{{
  "error_categories": ["类别1", "类别2"],
  "root_cause": "用一句话说明根本原因",
  "fix_strategy": ["修复点1", "修复点2"]
}}
"""

HUMAN = """用户问题：{question}

Schema：
{trimmed_schema}

查询计划：
{query_plan}

失败的 SQL：
{failed_sql}

执行错误：
{sql_error}

请输出诊断 JSON："""