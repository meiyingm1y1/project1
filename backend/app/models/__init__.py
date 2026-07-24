"""数据模型 - 初始化"""
from app.models.user import User
from app.models.session import TrainingSession
from app.models.scenario import ScenarioTemplate
from app.models.evaluation import ActionLog, NPCInteraction, KnowledgeCard

__all__ = [
    "User",
    "TrainingSession",
    "ScenarioTemplate",
    "ActionLog",
    "NPCInteraction",
    "KnowledgeCard",
]