"""沙箱服务 - 训练环境管理"""
from typing import Optional

from app.config import settings
from app.services.docker_manager import docker_manager


class SandboxService:
    """沙箱管理服务"""

    async def create_sandbox(self, session_id: str) -> dict:
        """创建训练沙箱"""
        container_id, port = docker_manager.create_training_container(session_id)
        return {
            "container_id": container_id,
            "port": port,
            "status": "created",
        }

    async def execute_in_sandbox(self, container_id: str, command: str) -> dict:
        """在沙箱中执行命令"""
        return docker_manager.execute_command(container_id, command)

    async def get_sandbox_status(self, container_id: str) -> dict:
        """获取沙箱状态"""
        return docker_manager.get_container_status(container_id)

    async def reset_sandbox(self, container_id: str) -> dict:
        """重置沙箱"""
        # 先销毁旧容器
        docker_manager.destroy_container(container_id)
        # 返回旧 container_id，由上层创建新容器
        return {"old_container_id": container_id, "status": "destroyed"}

    async def destroy_sandbox(self, container_id: str):
        """销毁沙箱"""
        docker_manager.destroy_container(container_id)


sandbox_service = SandboxService()