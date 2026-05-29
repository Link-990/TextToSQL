"""
Correction Plan Agent —— "诊断专家"

输入：失败 SQL + 错误信息
输出：JSON 格式的结构化诊断（错误类别 + 根因 + 修复策略）
"""
import logging

from langchain_core.prompts import ChatPromptTemplate

from app.agents.base import BaseAgent
from app.llm import get_reasoner_llm
from app.pipeline.state import PipelineState
from app.prompts import correction_plan as p

logger = logging.getLogger(__name__)


class CorrectionPlanAgent(BaseAgent):
    """错误诊断用 deepseek-v4-pro，因为需要强推理。"""
    agent_name = "correction_plan"

    def __init__(self, llm=None):
        # 强制用 reasoner，忽略 BaseAgent 的默认 flash
        super().__init__(llm or get_reasoner_llm())

    async def _execute(self, state: PipelineState) -> PipelineState:
        state._pending_model = "deepseek-v4-pro"

        prompt = ChatPromptTemplate.from_messages([
            ("system", p.SYSTEM),
            ("human",  p.HUMAN),
        ])
        chain = prompt | self._llm
        resp = await chain.ainvoke({
            "question":       state.question,
            "trimmed_schema": state.trimmed_schema,
            "query_plan":     state.query_plan,
            "failed_sql":     state.generated_sql,
            "sql_error":      state.sql_error,
        })
        state.correction_plan = resp.content
        logger.info("[correction_plan] %s", state.correction_plan[:200])
        return state

    def _make_preview(self, state: PipelineState) -> str:
        return state.correction_plan[:200]