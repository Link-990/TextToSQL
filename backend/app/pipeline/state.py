"""
PipelineState：在 6 个 Agent 之间传递的中央状态对象。
AgentTrace：每个 Agent 执行后的可观测性记录。
"""

from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field, PrivateAttr

#这是一个pandtic 类，用于定义AgentTrace对象
class AgentTrace(BaseModel):
    """单个 Agent 的执行记录，最终持久化到 agent_traces 表。"""
    agent_name: str
    input_tokens: int = 0
    output_tokens: int = 0
    duration_ms: int = 0
    success: bool = True
    error_msg: Optional[str] = None
    output_preview: Optional[str] = None
    model_used: str = "deepseek-v4-flash"


class PipelineState(BaseModel):
    """在多 Agent 流水线中流转的状态。"""
    # ── 输入 ─────────────────────────────────────────────
    question : str
    session_id: str
    # ── Schema Linking 输出 ──────────────────────────────
    selected_tables : List[str] = Field(default_factory=list)
    full_schema : str = ""          # 精选表的完整 DDL
    trimmed_schema : str = ""       # LLM 再次裁剪后的字段/JOIN 清单
    # ── Query Plan 输出 ──────────────────────────────────
    query_plan : str = ""
    # ── SQL Generation 输出 ──────────────────────────────
    generated_sql : str = ""
    sql_success : bool = False
    sql_result : str = ""           # 执行成功时的结果文本
    sql_error : str = ""            # 执行失败时的错误信息
    # ── Correction 输出 ──────────────────────────────────
    correction_plan : str = ""
    corrected_sql : str = ""
    # ── 最终答复 ─────────────────────────────────────────
    nl_answer : str =""
    # ── 可观测性 ─────────────────────────────────────────
    traces : List[AgentTrace] = Field(default_factory=list)

    # ── 内部：当前 Agent 实际使用的模型，供 BaseAgent 写入 trace ──
    _pending_model: str = PrivateAttr(default="deepseek-v4-flash")
    model_config = ConfigDict(arbitrary_types_allowed=True)


    def add_trace(self, trace: AgentTrace) -> None:
        self.traces.append(trace)

    @property
    def total_tokens(self) -> int:
        return sum(t.input_tokens + t.output_tokens for t in self.traces)

    
    def effective_schema(self) -> str:
        """trimmed 优先；为空时降级到 full_schema。"""
        return self.trimmed_schema or self.full_schema
 


    def final_sql(self) -> str:
        """最终 SQL 语句，有 SQL 成功时用 corrected_sql，否则用 generated_sql。"""
        return self.corrected_sql or self.generated_sql