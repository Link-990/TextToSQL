"""
Answer Generation Agent —— "翻译收口"

输入：state.final_sql() 与 state.sql_result（或失败时的 sql_error）
输出：中文自然语言答复 → state.nl_answer
"""
import logging

from langchain_core.prompts import ChatPromptTemplate

from app.agents.base import BaseAgent
from app.pipeline.state import PipelineState
from app.prompts import answer_generation as p

logger = logging.getLogger(__name__)


class AnswerGenerationAgent(BaseAgent):
    agent_name = "answer_generation"

    async def _execute(self, state: PipelineState) -> PipelineState:
        # 失败兜底：直接给用户一个友好提示，不再调 LLM 浪费 token
        if not state.sql_success:
            state.nl_answer = (
                f"抱歉，没能成功查询到结果。原因可能是：{state.sql_error or '问题超出当前数据库范围'}。"
                "请尝试换一种问法或提供更具体的条件。"
            )
            return state

        prompt = ChatPromptTemplate.from_messages([
            ("system", p.SYSTEM),
            ("human",  p.HUMAN),
        ])
        chain = prompt | self._llm
        resp = await chain.ainvoke({
            "question":   state.question,
            "sql":        state.final_sql(),
            "sql_result": state.sql_result,
        })
        state.nl_answer = resp.content.strip()
        return state

    def _make_preview(self, state: PipelineState) -> str:
        return state.nl_answer[:200]