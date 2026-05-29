"""
Query Plan Agent —— "总设计师"

职责：基于 Schema Linking 结果，输出 CoT 步骤式查询计划。
关键：严禁 SQL 关键字，让 LLM 在自然语言层面思考清楚再交给 SQL Generation。
"""
import logging
import re

from langchain_core.prompts import ChatPromptTemplate

from app.agents.business_schema import schema_hints_text
from app.agents.base import BaseAgent
from app.llm import get_llm, get_reasoner_llm
from app.pipeline.state import PipelineState
from app.prompts import query_plan as p
from app.utils.complexity import is_complex_query

logger = logging.getLogger(__name__)


class QueryPlanAgent(BaseAgent):
    agent_name = "query_plan"

    def __init__(self, llm=None, reasoner_llm=None):
        super().__init__(llm)
        self._reasoner = reasoner_llm or get_reasoner_llm()

    async def _execute(self, state: PipelineState) -> PipelineState:
        # ── 模型路由 ────────────────────────────────────
        if is_complex_query(state.question, state.trimmed_schema):
            llm = self._reasoner
            state._pending_model = "deepseek-v4-pro"
        else:
            llm = self._llm
            state._pending_model = "deepseek-v4-flash"
        logger.info("[query_plan] route=%s", state._pending_model)

        # ── 调 LLM ──────────────────────────────────────
        prompt = ChatPromptTemplate.from_messages([
            ("system", p.SYSTEM),
            ("human",  p.HUMAN),
        ])
        chain = prompt | llm
        resp = await chain.ainvoke({
            "question":       state.question,
            "business_hints": schema_hints_text(),
            "trimmed_schema": state.trimmed_schema,
        })
        state.query_plan = self._postprocess(resp.content)
        return state

    def _make_preview(self, state: PipelineState) -> str:
        return state.query_plan[:200]

    @staticmethod
    def _postprocess(raw: str) -> str:
        text = raw.strip()
        match = re.search(r"```(?:json)?\s*([\s\S]+?)```", text, re.IGNORECASE)
        if match:
            text = match.group(1).strip()
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1 and end > start:
            return text[start:end + 1]
        return text
