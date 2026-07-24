"""沙箱相关 Pydantic 模型"""
from pydantic import BaseModel
from typing import Optional, Dict


class SandboxStatus(BaseModel):
    session_id: str
    container_running: bool
    cpu_usage: float = 0.0
    memory_usage: int = 0
    process_count: int = 0
    network_connections: int = 0
    uptime_seconds: int = 0


class CommandExecuteRequest(BaseModel):
    command: str


class CommandExecuteResponse(BaseModel):
    output: str
    exit_code: int = 0
    error: Optional[str] = None