"""
BaseAgent：所有 Agent 的抽象基类。
统一负责：计时、写 AgentTrace、捕获异常、记录所用模型。
子类只需实现 _execute(state) 方法。
"""


import logging
import time
from abc import ABC, abstractmethod
from typing import Optional

from langchain_core.language_models import BaseChatModel

from app.llm import get_llm
from app.pipeline.state import AgentTrace, PipelineState

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """Agent 抽象基类。"""
    agent_name: str = "base_agent"   # 子类必须覆盖 
    

    def __init__(self, llm: Optional[BaseChatModel] = None):
        self._llm = llm or get_llm()


    @abstractmethod
    async def _execute(self,state : PipelineState)  -> PipelineState:
        """子类实现：读 state、调 LLM、写 state。"""
        raise NotImplementedError

    async def run(self,state :PipelineState) -> PipelineState:
        """统一入口：计时 + 异常捕获 + 写 trace。"""
        start = time.perf_counter()
        success = True
        error_msg: Optional[str] = None
        output_preview: Optional[str] = None

        # 默认假设用 flash；如果子类要切到 pro，自己在 _execute 里改 state._pending_model
        state._pending_model = "deepseek-v4-flash"


        try:
            state = await self._execute(state)
            output_preview = self._make_preview(state)
        except Exception as e:
            success = False
            error_msg = f"{type(e).__name__}: {e}"
            logger.exception("%s failed", self.agent_name)
        finally:
            duration_ms = int((time.perf_counter() - start) * 1000)
            state.add_trace(AgentTrace(
                agent_name=self.agent_name,
                duration_ms=duration_ms,
                success=success,
                error_msg=error_msg,
                output_preview=(output_preview or "")[:500],
                model_used=state._pending_model,
            ))
        return state

    def _make_preview(self, state: PipelineState) -> str:
        """供 trace 的 output_preview 字段使用，子类可覆盖。"""
        return ""