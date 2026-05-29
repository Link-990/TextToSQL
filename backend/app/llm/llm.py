from functools import lru_cache

from langchain_openai import ChatOpenAI

from app.config import get_settings


@lru_cache
def get_llm() -> ChatOpenAI:
    """快/便宜模型：deepseek-v4-flash。Schema Linking、SQL 生成默认用它。"""
    s = get_settings()
    return ChatOpenAI(
        model=s.deepseek_model,                    # deepseek-v4-flash
        api_key=s.deepseek_api_key,
        base_url=s.deepseek_base_url,
        temperature=0,                              # SQL 生成必须确定性
        max_retries=2,
        timeout=60,
    )


@lru_cache
def get_reasoner_llm() -> ChatOpenAI:
    """强推理模型：deepseek-v4-pro。复杂 Query Plan、Correction Plan 用它。"""
    s = get_settings()
    return ChatOpenAI(
        model=s.deepseek_reasoner_model,            # deepseek-v4-pro
        api_key=s.deepseek_api_key,
        base_url=s.deepseek_base_url,
        temperature=0,
        max_retries=2,
        timeout=120,                                # 推理模型给更长超时
    )