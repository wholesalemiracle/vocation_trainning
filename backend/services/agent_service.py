# backend/services/agent_service.py - LangGraph Agent（工具调用）
# 所有对话默认走 Agent，LLM 自动决定何时调用工具（数据库查询 / 知识库检索）
from typing import Generator

from sqlalchemy.orm import Session
from langgraph.prebuilt import create_react_agent
from langchain_core.tools import tool

from backend.models import BusinessData as BusinessDataModel
from backend.services.llm_service import get_langchain_chat_model
from backend.services.rag_service import retrieve


def _query_by_owner(owner_id: int, db: Session) -> str:
    items = db.query(BusinessDataModel).filter(
        BusinessDataModel.owner_id == owner_id
    ).all()
    if not items:
        return f"未找到 owner_id={owner_id} 的商务数据"
    result = []
    for it in items:
        result.append(
            f"ID={it.id}, 标题={it.title}, 金额={it.amount}元, "
            f"状态={it.status}, 内容={it.content or '-'}, "
            f"创建时间={it.created_at}"
        )
    return "\n".join(result)


def _search_business(keyword: str, db: Session) -> str:
    kw = f"%{keyword}%"
    items = (
        db.query(BusinessDataModel)
        .filter(
            (BusinessDataModel.title.ilike(kw))
            | (BusinessDataModel.content.ilike(kw))
        )
        .all()
    )
    if not items:
        return f"未找到包含'{keyword}'的商务数据"
    result = []
    for it in items:
        result.append(
            f"ID={it.id}, 标题={it.title}, 金额={it.amount}元, "
            f"状态={it.status}, owner_id={it.owner_id}"
        )
    return "\n".join(result)


def _list_business(db: Session) -> str:
    items = db.query(BusinessDataModel).all()
    if not items:
        return "暂无商务数据"
    result = []
    for it in items:
        result.append(
            f"ID={it.id}, 标题={it.title}, 金额={it.amount}元, "
            f"状态={it.status}, owner_id={it.owner_id}"
        )
    return "\n".join(result)


def _build_tools(db: Session):
    @tool
    def query_by_owner(owner_id: int) -> str:
        """查询指定所有者(owner_id)的商务数据"""
        return _query_by_owner(owner_id, db)

    @tool
    def search_business(keyword: str) -> str:
        """按关键词搜索商务数据，匹配标题和内容"""
        return _search_business(keyword, db)

    @tool
    def list_all_business() -> str:
        """列出所有商务数据"""
        return _list_business(db)

    @tool
    def search_knowledge(query: str) -> str:
        """搜索企业知识库，获取文档中的相关信息"""
        results = retrieve(query, top_k=3)
        if not results:
            return "知识库中未找到相关信息"
        return "\n\n---\n\n".join([r["content"] for r in results])

    return [query_by_owner, search_business, list_all_business, search_knowledge]


def chat_with_tools(messages: list, db: Session) -> str:
    """Agent 对话（非流式）"""
    llm = get_langchain_chat_model()
    tools = _build_tools(db)
    agent = create_react_agent(llm, tools)
    # messages 的第一条已是完整的 system prompt（已在 ai_chat 里合并好）
    result = agent.invoke({"messages": messages})
    return result["messages"][-1].content


def chat_with_tools_stream(messages: list, db: Session) -> Generator[str, None, None]:
    """Agent 对话（流式）"""
    llm = get_langchain_chat_model()
    tools = _build_tools(db)
    agent = create_react_agent(llm, tools)
    # messages 的第一条已是完整的 system prompt（已在 ai_chat 里合并好）

    for chunk in agent.stream({"messages": messages}, stream_mode="messages"):
        if isinstance(chunk, tuple) and len(chunk) == 2:
            msg, meta = chunk
            if hasattr(msg, "content") and msg.content and meta.get("langgraph_node") == "agent":
                yield msg.content
