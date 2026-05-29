"""
NL2SQLPipeline：编排 6 个 Agent，跑完整流水线。
"""
import logging
from typing import Literal

from sqlalchemy import text

from app.agents.answer_generation import AnswerGenerationAgent
from app.agents.correction_plan import CorrectionPlanAgent
from app.agents.correction_sql import CorrectionSQLAgent
from app.agents.query_plan import QueryPlanAgent
from app.agents.schema_linking import SchemaLinkingAgent
from app.agents.sql_generation import SQLGenerationAgent
from app.db import get_engine
from app.pipeline.state import PipelineState

logger = logging.getLogger(__name__)

AblationMode = Literal["full", "no_query_plan", "no_correction", "no_schema_linking"]


class NL2SQLPipeline:
    """组合 6 个 Agent，提供 run() 入口。"""

    def __init__(self) -> None:
        self.schema_linking    = SchemaLinkingAgent()
        self.query_plan        = QueryPlanAgent()
        self.sql_generation    = SQLGenerationAgent()
        self.correction_plan   = CorrectionPlanAgent()
        self.correction_sql    = CorrectionSQLAgent()
        self.answer_generation = AnswerGenerationAgent()

    async def run(
        self,
        question: str,
        session_id: str,
        ablation_mode: AblationMode = "full",
    ) -> PipelineState:
        state = PipelineState(question=question, session_id=session_id)

        # Step 1: Schema Linking（可消融）
        if ablation_mode != "no_schema_linking":
            state = await self.schema_linking.run(state)
        else:
            # 消融时用全部表 DDL 兜底
            from app.db import get_sql_database
            state.full_schema = get_sql_database().get_table_info()
            state.trimmed_schema = state.full_schema

        # Step 2: Query Plan（可消融）
        if ablation_mode != "no_query_plan":
            state = await self.query_plan.run(state)
        # 消融时 state.query_plan 留空，SQL Generation prompt 里 {query_plan} 会被空字符串占位

        # Step 3: SQL Generation
        state = await self.sql_generation.run(state)

        # Step 4: Correction（可消融，且只在失败时跑一次）
        if not state.sql_success and ablation_mode != "no_correction":
            state = await self.correction_plan.run(state)
            state = await self.correction_sql.run(state)

        # Step 5: Answer
        state = await self.answer_generation.run(state)

        # Step 6: 持久化 traces
        await self._persist_traces(state)
        return state

    async def _persist_traces(self, state: PipelineState) -> None:
        """把本次请求的所有 AgentTrace 写入 agent_traces 表。"""
        if not state.traces:
            return
        try:
            with get_engine().connect() as conn:
                for tr in state.traces:
                    conn.execute(
                        text("""
                            INSERT INTO agent_traces
                              (session_id, question, agent_name, input_tokens, output_tokens,
                               duration_ms, success, error_msg, output_preview, model_used)
                            VALUES
                              (:s, :q, :a, :it, :ot, :d, :ok, :err, :prev, :model)
                        """),
                        {
                            "s": state.session_id, "q": state.question,
                            "a": tr.agent_name,
                            "it": tr.input_tokens, "ot": tr.output_tokens,
                            "d": tr.duration_ms, "ok": int(tr.success),
                            "err": tr.error_msg, "prev": tr.output_preview,
                            "model": tr.model_used,
                        },
                    )
                conn.commit()
        except Exception:
            logger.exception("persist agent_traces failed (non-fatal)")