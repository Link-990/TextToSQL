import logging

from fastapi import APIRouter, HTTPException

from app.memory import get_chat_history
from app.schemas import HistoryMessage, HistoryResponse, OkResponse
from typing import List


logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/sessions", tags=["sessions"])


@router.get("/{session_id}/history", response_model=HistoryResponse) 
async def  get_history(session_id: str) -> HistoryResponse:
    history = get_chat_history(session_id)
    msgs = history.messages


    items : List[HistoryMessage] = []
    for m in msgs:
        role = "user" if m.type == "human" else "assistant"
        items.append(HistoryMessage(
            role=role,
            content=m.content,
            timestamp=m.created_at,
            sql=m.sql,
            raw_sql_result=m.raw_sql_result,
        ))
    return HistoryResponse(session_id=session_id, messages=items)




@router.delete("/{session_id}/history", response_model=OkResponse)
async def clear_history(session_id :str) -> OkResponse:
    try:
        get_chat_history(session_id).clear()
        return OkResponse(message=f"session {session_id} cleared")
    except Exception as e:
        logger.exception("clear history failed")
        raise HTTPException(status_code=500, detail=str(e))


        