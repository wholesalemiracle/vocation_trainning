# routers/ai_chat.py - AI 对话接口（默认走 Agent，自动调用工具）
import json

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import Optional
from pydantic import BaseModel

from backend.database import get_db
from backend.models import User, Conversation, ChatMessage
from backend.services.agent_service import chat_with_tools, chat_with_tools_stream
from backend.prompts.templates import get_prompt_list, build_messages
from routers.auth import get_current_user

router = APIRouter(prefix="/ai", tags=["AI对话"])


class ChatRequest(BaseModel):
    prompt_key: str = "customer_service"
    message: str
    conversation_id: Optional[int] = None


def _build_history_messages(conversation_id: int, db: Session) -> list:
    msgs = (
        db.query(ChatMessage)
        .filter(ChatMessage.conversation_id == conversation_id)
        .order_by(ChatMessage.created_at)
        .all()
    )
    return [{"role": m.role, "content": m.content} for m in msgs]


@router.get("/prompts")
def list_prompts():
    return get_prompt_list()


@router.post("/chat")
def chat_api(
    req: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """AI 对话（Agent 自动调用工具：数据库查询 / 知识库检索）"""
    conv_id = req.conversation_id
    if not conv_id:
        conv = Conversation(user_id=current_user.id, title=req.message[:30])
        db.add(conv)
        db.commit()
        db.refresh(conv)
        conv_id = conv.id

    user_msg = ChatMessage(conversation_id=conv_id, role="user", content=req.message)
    db.add(user_msg)

    history = _build_history_messages(conv_id, db)
    tone = build_messages(req.prompt_key, req.message)
    # 把角色提示词和工具说明合并为一条 system message
    system_msg = tone[0]["content"] + "\n\n你可以调用工具查询数据库和知识库来获取真实信息。"
    messages = [{"role": "system", "content": system_msg}] + history + [{"role": "user", "content": req.message}]

    reply = chat_with_tools(messages, db)

    assistant_msg = ChatMessage(conversation_id=conv_id, role="assistant", content=reply)
    db.add(assistant_msg)
    db.commit()

    return {"conversation_id": conv_id, "reply": reply}


@router.post("/chat/stream")
def chat_stream_api(
    req: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """AI 流式对话（Agent 自动调用工具）"""
    conv_id = req.conversation_id
    if not conv_id:
        conv = Conversation(user_id=current_user.id, title=req.message[:30])
        db.add(conv)
        db.commit()
        db.refresh(conv)
        conv_id = conv.id

    user_msg = ChatMessage(conversation_id=conv_id, role="user", content=req.message)
    db.add(user_msg)
    db.commit()

    history = _build_history_messages(conv_id, db)
    tone = build_messages(req.prompt_key, req.message)
    system_msg = tone[0]["content"] + "\n\n你可以调用工具查询数据库和知识库来获取真实信息。"
    messages = [{"role": "system", "content": system_msg}] + history + [{"role": "user", "content": req.message}]

    def generate():
        full_reply = ""
        try:
            for delta in chat_with_tools_stream(messages, db):
                full_reply += delta
                yield f"data: {json.dumps({'delta': delta}, ensure_ascii=False)}\n\n"
            yield f"data: {json.dumps({'done': True, 'conversation_id': conv_id}, ensure_ascii=False)}\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e), 'conversation_id': conv_id}, ensure_ascii=False)}\n\n"
        finally:
            if full_reply:
                assistant_msg = ChatMessage(conversation_id=conv_id, role="assistant", content=full_reply)
                db.add(assistant_msg)
                db.commit()

    return StreamingResponse(generate(), media_type="text/event-stream")


@router.get("/conversations")
def list_conversations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    convs = (
        db.query(Conversation)
        .filter(Conversation.user_id == current_user.id)
        .order_by(Conversation.created_at.desc())
        .all()
    )
    return [
        {
            "id": c.id,
            "title": c.title,
            "created_at": c.created_at.isoformat() if c.created_at else None,
        }
        for c in convs
    ]


@router.get("/conversations/{conv_id}")
def get_conversation_messages(
    conv_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conv = db.query(Conversation).filter(Conversation.id == conv_id).first()
    if not conv or conv.user_id != current_user.id:
        return {"messages": []}
    msgs = (
        db.query(ChatMessage)
        .filter(ChatMessage.conversation_id == conv_id)
        .order_by(ChatMessage.created_at)
        .all()
    )
    return {
        "conversation_id": conv_id,
        "title": conv.title,
        "messages": [
            {"role": m.role, "content": m.content, "created_at": m.created_at.isoformat() if m.created_at else None}
            for m in msgs
        ],
    }
