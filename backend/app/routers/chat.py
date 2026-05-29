import logging
import uuid

from fastapi import APIRouter, HTTPException

from app.memory import get_chat_history
from app.pipeline.runner import NL2SQLPipeline
from app.schemas import ChatRequest, ChatResponse

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1", tags=["chat"])

# 全局单例：6 个 Agent 内部的 LLM/DB 都是 lru_cache，复用没问题
_pipeline = NL2SQLPipeline()


@router.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest) -> ChatResponse:
    # 1. session_id 兜底
    session_id = req.user_id or str(uuid.uuid4())

    # 2. 跑流水线
    try:
        state = await _pipeline.run(question=req.message, session_id=session_id)
    except Exception as e:
        logger.exception("pipeline run failed")
        raise HTTPException(status_code=500, detail=f"Pipeline 执行失败: {e}")

    # 3. 写历史（用户消息 + 助手回复）
    history = get_chat_history(session_id)
    history.add_user_message(req.message)
    history.add_ai_message(state.nl_answer)

    # 4. 组装响应
    return ChatResponse(
        question=req.message,
        reply=state.nl_answer,
        sql=state.final_sql() or None,
        raw_sql_result=state.sql_result or None,
        session_id=session_id,
    )