# backend/services/llm_service.py - DashScope LLM 调用封装
from typing import Generator
import dashscope

from backend.config import DASHSCOPE_API_KEY, LLM_MODEL

dashscope.api_key = DASHSCOPE_API_KEY


def chat(messages: list, model: str = None) -> str:
    """普通对话：发 messages → 返回完整回复文本"""
    model = model or LLM_MODEL
    response = dashscope.Generation.call(
        model=model,
        messages=messages,
        result_format="message",
    )
    if response.status_code != 200:
        raise Exception(f"DashScope 调用失败: {response.code} - {response.message}")
    return response.output.choices[0].message.content


def chat_stream(messages: list, model: str = None) -> Generator[str, None, None]:
    """流式对话：发 messages → 逐 chunk yield 增量文本"""
    model = model or LLM_MODEL
    response = dashscope.Generation.call(
        model=model,
        messages=messages,
        result_format="message",
        stream=True,
        incremental_output=True,
    )
    for chunk in response:
        if chunk.status_code != 200:
            raise Exception(f"DashScope 流式调用失败: {chunk.code} - {chunk.message}")
        delta = chunk.output.choices[0].message.get("content", "")
        if delta:
            yield delta


def get_langchain_chat_model(model: str = None):
    """返回 LangChain 兼容的 ChatModel 实例"""
    from langchain_community.chat_models import ChatTongyi
    return ChatTongyi(
        model=model or LLM_MODEL,
        dashscope_api_key=DASHSCOPE_API_KEY,
    )
