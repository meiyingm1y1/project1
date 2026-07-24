"""训练会话模型"""
import uuid
from datetime import datetime
from sqlalchemy import (
    String, DateTime, ForeignKey, Text, JSON, Integer, func
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.session import Base


class TrainingSession(Base):
    __tablename__ = "training_sessions"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id"), nullable=False, index=True
    )
    scenario_id: Mapped[str] = mapped_column(String(64), nullable=False)
    current_scene: Mapped[str] = mapped_column(String(64), nullable=True)
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str] = mapped_column(
        String(32), default="active", index=True
    )  # active / crisis / completed / timeout
    score: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    sandbox_container_id: Mapped[str] = mapped_column(String(128), nullable=True)
    sandbox_port: Mapped[int | None] = mapped_column(Integer, nullable=True)

    # 关系
    user = relationship("User", back_populates="sessions")
    action_logs = relationship("ActionLog", back_populates="session", cascade="all, delete-orphan")
    npc_interactions = relationship("NPCInteraction", back_populates="session", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<TrainingSession {self.id[:8]} user={self.user_id} status={self.status}>"