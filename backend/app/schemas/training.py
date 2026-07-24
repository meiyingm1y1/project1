"""训练相关 Pydantic 模型"""
from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional, List


class TrainingStartRequest(BaseModel):
    scenario_id: str = "webserver_hack"
    username: Optional[str] = None


class TrainingSessionResponse(BaseModel):
    id: str
    scenario_id: str
    status: str
    current_scene: Optional[str] = None
    started_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None
    score: Optional[dict] = None

    class Config:
        from_attributes = True


class ActionRequest(BaseModel):
    action_type: str = Field(default="command", description="command / decision / dialogue")
    command: Optional[str] = None
    decision: Optional[str] = None
    scene_id: Optional[str] = None


class NPCReply(BaseModel):
    npc_type: str
    message: str
    trigger_type: Optional[str] = None


class ActionResponse(BaseModel):
    success: bool
    new_scene: Optional[str] = None
    output: Optional[str] = None
    knowledge_points: List[dict] = []
    npc_messages: List[NPCReply] = []


class TimelineEntry(BaseModel):
    timestamp: datetime
    action_type: str
    command: Optional[str] = None
    scene_id: Optional[str] = None