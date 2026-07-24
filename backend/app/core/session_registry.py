"""会话引擎注册表 - 在内存中管理活跃的 ScenarioEngine 实例"""
from typing import Optional
from app.agents.scenario_engine import ScenarioEngine

# 内存字典：session_id -> ScenarioEngine
# 单进程模式下工作正常，多进程需改为 Redis 序列化
_active_engines: dict[str, ScenarioEngine] = {}


def get_engine(session_id: str) -> Optional[ScenarioEngine]:
    """获取会话的剧情引擎"""
    return _active_engines.get(session_id)


def set_engine(session_id: str, engine: ScenarioEngine):
    """设置会话的剧情引擎"""
    _active_engines[session_id] = engine


def remove_engine(session_id: str):
    """移除会话的剧情引擎"""
    _active_engines.pop(session_id, None)


def has_engine(session_id: str) -> bool:
    """检查会话是否有剧情引擎"""
    return session_id in _active_engines