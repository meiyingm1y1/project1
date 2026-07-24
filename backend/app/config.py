"""Linux 安全攻防智能体平台 - 全局配置"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # 应用基础配置
    APP_NAME: str = "Linux Security Training Platform"
    DEBUG: bool = True
    SECRET_KEY: str = "dev-secret-key-change-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480  # 8 hours

    # 数据库（默认使用 SQLite，无需安装 PostgreSQL）
    DATABASE_URL: str = "sqlite+aiosqlite:///./training.db"
    # 使用 PostgreSQL 时取消注释：
    # DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/linux_security_training"

    # Redis（可选，没有 Redis 时使用内存状态）
    REDIS_URL: Optional[str] = None
    USE_REDIS: bool = False

    # Celery（可选，没有 Redis 时任务同步执行）
    CELERY_BROKER_URL: Optional[str] = None
    CELERY_RESULT_BACKEND: Optional[str] = None
    USE_CELERY: bool = False

    # LLM API（可选，没有 API Key 时使用预设回复）
    LLM_PROVIDER: str = "mock"  # mock / openai / anthropic / deepseek
    LLM_API_KEY: Optional[str] = None
    LLM_MODEL: str = "gpt-4o"
    LLM_BASE_URL: Optional[str] = None

    # Docker 沙箱（可选，没有 Docker 时使用命令模拟）
    DOCKER_ENABLED: bool = False
    DOCKER_NETWORK: str = "training_net"
    DOCKER_BASE_IMAGE: str = "linux-training:latest"
    SANDBOX_CPU_LIMIT: float = 2.0
    SANDBOX_MEMORY_LIMIT: str = "2g"
    SANDBOX_TIMEOUT_MINUTES: int = 150

    # 训练配置
    TRAINING_DURATION_MINUTES: int = 120
    NPC_LEADER_TRIGGER_INTERVAL: int = 30
    NPC_COLLEAGUE_IDLE_TRIGGER: int = 5

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()