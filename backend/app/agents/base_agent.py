"""Agent 基类 - 所有 NPC 智能体的基础"""
from abc import ABC, abstractmethod
from typing import Optional


class BaseAgent(ABC):
    """智能体基类"""

    def __init__(self, name: str, system_prompt: str):
        self.name = name
        self.system_prompt = system_prompt
        self.conversation_history: list[dict] = []

    @abstractmethod
    async def generate_response(self, context: dict) -> str:
        """根据上下文生成 NPC 回复"""
        ...

    def add_to_history(self, role: str, content: str):
        """添加对话历史"""
        self.conversation_history.append({"role": role, "content": content})

    def get_recent_history(self, n: int = 5) -> list[dict]:
        """获取最近 N 条对话历史"""
        return self.conversation_history[-n:]

    def build_prompt(self, context: dict) -> list[dict]:
        """构建完整的 LLM 提示"""
        messages = [{"role": "system", "content": self.system_prompt}]
        messages.extend(self.get_recent_history())
        messages.append({"role": "user", "content": str(context)})
        return messages