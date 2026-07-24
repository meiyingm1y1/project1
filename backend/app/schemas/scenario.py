"""剧情相关 Pydantic 模型"""
from pydantic import BaseModel
from typing import Optional, List, Dict


class DecisionRequest(BaseModel):
    decision: str
    scene_id: str


class SceneTransition(BaseModel):
    from_scene: str
    to_scene: str
    reason: Optional[str] = None


class NPCInteractionResponse(BaseModel):
    npc_type: str
    message: str
    timestamp: str


class ScenarioConfig(BaseModel):
    id: str
    title: str
    description: Optional[str] = None
    initial_scene: str
    scenes: Dict[str, "SceneConfig"]


class SceneConfig(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    transitions: List[SceneTransition]
    npc_triggers: List[Dict] = []
    timeout_minutes: Optional[int] = None