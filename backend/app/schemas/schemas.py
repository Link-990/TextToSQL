from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


# ===== /chat =====
class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    user_id: Optional[str] = Field(None, description="前端传入的会话ID（其实是 session_id）")


class ChatResponse(BaseModel):
    question: str              # 原始用户问题，前端用于渲染用户气泡
    reply: str
    sql: Optional[str] = None
    raw_sql_result: Optional[str] = None
    session_id: str


# ===== /sessions/{id}/history =====
class HistoryMessage(BaseModel):
    role: str                                       # "user" | "assistant"
    content: str
    timestamp: Optional[datetime] = None
    sql: Optional[str] = None
    raw_sql_result: Optional[str] = None


class HistoryResponse(BaseModel):
    session_id: str
    messages: List[HistoryMessage]


class OkResponse(BaseModel):
    status: str = "ok"
    message: Optional[str] = None