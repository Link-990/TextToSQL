from typing import List

from langchain_community.chat_message_histories import SQLChatMessageHistory
from langchain_core.messages import BaseMessage

from app.config import get_settings

HISTORY_TABLE = "chat_messages"


def get_chat_history(session_id: str) -> SQLChatMessageHistory:
    """每次调用新建一个实例（轻量），底层连接由 SQLAlchemy 池管理。"""
    s = get_settings()
    return SQLChatMessageHistory(
        session_id=session_id,
        connection_string=s.database_url,
        table_name=HISTORY_TABLE,
    )


def format_recent_history(messages: List[BaseMessage], window: int) -> str:
    """取最近 N 条，拼成 prompt 可用字符串。"""
    recent = messages[-window:] if window > 0 else messages
    lines = []
    for m in recent:
        role = "User" if m.type == "human" else "Assistant"
        lines.append(f"{role}: {m.content}")
    return "\n".join(lines)