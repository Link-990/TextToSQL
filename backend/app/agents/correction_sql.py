import logging
import re

from langchain_core.prompts import ChatPromptTemplate
from sqlalchemy import text

from app.agents.business_schema import schema_hints_text
from app.agents.base import BaseAgent
from app.agents.sql_guard import allowed_schema_text, validate_sql_schema
from app.db import get_engine
from app.pipeline.state import PipelineState
from app.prompts import correction_sql as p

logger = logging.getLogger(__name__)


class CorrectionSQLAgent(BaseAgent):
    agent_name = "correction_sql"

    async def _execute(self, state: PipelineState) -> PipelineState:
        prompt = ChatPromptTemplate.from_messages([
            ("system", p.SYSTEM),
            ("human", p.HUMAN),
        ])
        chain = prompt | self._llm
        resp = await chain.ainvoke({
            "question": state.question,
            "allowed_schema": allowed_schema_text(),
            "business_hints": schema_hints_text(),
            "trimmed_schema": state.trimmed_schema,
            "query_plan": state.query_plan,
            "correction_plan": state.correction_plan,
        })
        sql = self._postprocess(resp.content)
        state.corrected_sql = sql
        logger.info("[correction_sql] corrected=%s", sql[:200])

        schema_error = validate_sql_schema(sql)
        if schema_error:
            state.sql_success = False
            state.sql_error = f"SchemaValidationError: {schema_error}"
            logger.warning("[correction_sql] schema validation failed: %s", state.sql_error)
            return state

        try:
            with get_engine().connect() as conn:
                result = conn.execute(text(sql))
                rows = result.fetchall()
                cols = list(result.keys())
            state.sql_result = self._format_rows(cols, rows)
            state.sql_success = True
            state.sql_error = ""
        except Exception as e:
            state.sql_success = False
            state.sql_error = f"{type(e).__name__}: {e}"
            logger.warning("[correction_sql] still failed: %s", state.sql_error)
        return state

    @staticmethod
    def _postprocess(raw: str) -> str:
        s = raw.strip()
        m = re.search(r"```(?:sql)?\s*([\s\S]+?)```", s, re.IGNORECASE)
        if m:
            s = m.group(1).strip()
        return s.rstrip(";").strip()

    @staticmethod
    def _format_rows(cols, rows, max_rows: int = 50) -> str:
        lines = ["\t".join(str(c) for c in cols)]
        for row in rows[:max_rows]:
            lines.append("\t".join(str(c) if c is not None else "" for c in row))
        if len(rows) > max_rows:
            lines.append(f"... ({len(rows) - max_rows} more rows)")
        return "\n".join(lines)

    def _make_preview(self, state: PipelineState) -> str:
        return f"corrected={state.corrected_sql[:120]}; success={state.sql_success}"
