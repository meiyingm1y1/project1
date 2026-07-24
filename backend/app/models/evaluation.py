"""评估相关模型"""
import uuid
from datetime import datetime
from sqlalchemy import (
    String, DateTime, ForeignKey, Text, func, JSON,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.session import Base


class ActionLog(Base):
    """学员操作记录"""
    __tablename__ = "action_logs"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    session_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("training_sessions.id"), nullable=False, index=True
    )
    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    command: Mapped[str] = mapped_column(Text, nullable=True)
    output: Mapped[str] = mapped_column(Text, nullable=True)
    action_type: Mapped[str] = mapped_column(
        String(32), default="command"
    )  # command / decision / dialogue
    scene_id: Mapped[str] = mapped_column(String(64), nullable=True)
    knowledge_points: Mapped[list | None] = mapped_column(JSON, nullable=True)

    # 关系
    session = relationship("TrainingSession", back_populates="action_logs")


class NPCInteraction(Base):
    """NPC 交互记录"""
    __tablename__ = "npc_interactions"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    session_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("training_sessions.id"), nullable=False, index=True
    )
    npc_type: Mapped[str] = mapped_column(String(32), nullable=False)  # leader / colleague / media
    trigger_type: Mapped[str] = mapped_column(String(64), nullable=True)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # 关系
    session = relationship("TrainingSession", back_populates="npc_interactions")


class KnowledgeCard(Base):
    """知识卡片"""
    __tablename__ = "knowledge_cards"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    command_pattern: Mapped[str] = mapped_column(String(256), nullable=False)
    title: Mapped[str] = mapped_column(String(256), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    concept: Mapped[str] = mapped_column(String(128), nullable=True)
    severity: Mapped[str] = mapped_column(String(16), default="info")  # info/low/medium/high/critical
    reference_url: Mapped[str] = mapped_column(Text, nullable=True)