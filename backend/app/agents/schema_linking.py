"""
Schema Linking Agent —— "导航员"

两步式：
  Pass 1: 只给 LLM 全部表名（短），让它选出 ≤6 张相关表
  Pass 2: 只查这几张表的完整 DDL + 字段语义，再让 LLM 输出"必要字段 + JOIN 路径"清单
"""
import logging
from typing import List

from langchain_core.prompts import ChatPromptTemplate

from app.agents.base import BaseAgent
from app.agents.business_schema import recall_tables, schema_hints_text
from app.db import get_sql_database
from app.pipeline.state import PipelineState
from app.prompts import schema_linking as p

logger = logging.getLogger(__name__)


class SchemaLinkingAgent(BaseAgent):
    agent_name = "schema_linking"

    def __init__(self, llm=None):
        super().__init__(llm)
        self._db = get_sql_database()

    async def _execute(self, state: PipelineState) -> PipelineState:
        all_tables = self._db.get_usable_table_names()

        # ── Pass 1：选表 ─────────────────────────────────
        prompt1 = ChatPromptTemplate.from_messages([
            ("system", p.SELECT_TABLES_SYSTEM),
            ("human",  p.SELECT_TABLES_HUMAN),
        ])
        chain1 = prompt1 | self._llm
        resp1 = await chain1.ainvoke({
            "all_tables": "\n".join(all_tables),
            "business_hints": schema_hints_text(),
            "question":   state.question,
        })
        selected = self._merge_tables(
            recall_tables(state.question, all_tables),
            self._parse_table_list(resp1.content, all_tables),
            max_tables=8,
        )
        state.selected_tables = selected
        logger.info("[schema_linking] selected_tables=%s", selected)

        # ── 取精选表的完整 DDL（含 custom_table_info）─────
        selected_schema = self._db.get_table_info(table_names=selected)
        state.full_schema = selected_schema

        # ── Pass 2：细粒度元素清单 ───────────────────────
        prompt2 = ChatPromptTemplate.from_messages([
            ("system", p.SYSTEM),
            ("human",  p.HUMAN),
        ])
        chain2 = prompt2 | self._llm
        resp2 = await chain2.ainvoke({
            "question":        state.question,
            "business_hints":  schema_hints_text(),
            "selected_schema": selected_schema,
        })
        state.trimmed_schema = resp2.content
        return state

    @staticmethod
    def _parse_table_list(raw: str, all_tables: List[str]) -> List[str]:
        """解析 LLM 输出，过滤不存在的表；若全部解析失败则返回兜底表集。"""
        all_set = set(all_tables)
        candidates = [t.strip() for t in raw.replace("\n", ",").split(",")]
        valid = [t for t in candidates if t and t in all_set]
        if valid:
            return valid[:6]
        # Fallback：避免后续 Agent 拿到空 schema
        fallback = [t for t in ["orders", "order_items", "users", "skus", "products"]
                    if t in all_set]
        return fallback or all_tables[:4]

    @staticmethod
    def _merge_tables(primary: List[str], secondary: List[str], max_tables: int) -> List[str]:
        merged: List[str] = []
        for table in [*primary, *secondary]:
            if table not in merged:
                merged.append(table)
        return merged[:max_tables]

    def _make_preview(self, state: PipelineState) -> str:
        return f"tables={state.selected_tables}; trimmed_len={len(state.trimmed_schema)}"
