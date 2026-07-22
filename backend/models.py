# models.py - SQLAlchemy 数据库模型

from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, ForeignKey, Text
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from backend.database import Base


class User(Base):
    """
    用户表
    对应数据库中的 users 表
    """

    __tablename__ = "users"  # 表名  #如果不写，SQLAlchemy会自动用类名的小写（user）。

    # Column = 列（字段）
    # Integer = 整数类型
    # primary_key = 主键（唯一标识每条记录）
    # index = 索引（加速查询）
    id = Column(Integer, primary_key=True, index=True)

    # String(50) = 字符串，最大50字符
    # unique = 唯一约束（不能重复）
    # nullable = 是否可为空
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)

    # 存加密后的密码，永远不应该存明文！
    hashed_password = Column(String(255), nullable=False)

    # Boolean = 布尔类型（True/False）
    is_active = Column(Boolean, default=True)

    # DateTime = 日期时间
    # server_default=func.now() = 数据库自动生成当前时间
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # relationship = 定义表之间的关系
    # 一个用户可以有多个商务数据
    # back_populates = 双向关联，BusinessData 里也要定义 owner
    # 关联到 BusinessData 表
    business_datas = relationship("BusinessData", back_populates="owner")


class BusinessData(Base):
    """
    商务数据表
    """
    __tablename__ = "business_datas"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    content = Column(Text)  # Text = 长文本，不限制长度
    amount = Column(Float, default=0.0)  # Float = 浮点数
    status = Column(String(20), default="draft")

    # ForeignKey = 外键，关联到另一张表的主键
    # 表示"这条商务数据属于哪个用户" 多对一（多条business_datas对应一条User）
    owner_id = Column(Integer, ForeignKey("users.id"))

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # 关联到 User 表
    owner = relationship("User", back_populates="business_datas")


class Conversation(Base):
    """对话会话表"""
    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    title = Column(String(200), default="新对话")
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User")
    messages = relationship("ChatMessage", back_populates="conversation", order_by="ChatMessage.created_at")


class ChatMessage(Base):
    """对话消息表"""
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id"))
    role = Column(String(20), nullable=False)  # "user" / "assistant"
    content = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    conversation = relationship("Conversation", back_populates="messages")
