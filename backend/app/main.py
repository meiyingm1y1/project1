"""FastAPI 应用入口"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.api.training import router as training_router
from app.api.scenario import router as scenario_router
from app.api.sandbox import router as sandbox_router
from app.api.evaluation import router as evaluation_router
from app.api.websocket import router as websocket_router
from app.api.auth import router as auth_router
from app.db.session import engine, Base


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    print(f"=== {settings.APP_NAME} 启动中 ===")
    print(f"  数据库: {settings.DATABASE_URL}")
    print(f"  沙箱模式: {'Docker' if settings.DOCKER_ENABLED else '模拟'}")
    print(f"  LLM 模式: {settings.LLM_PROVIDER}")

    # 创建数据库表
    async with engine.begin() as conn:
        from app.models import (  # noqa: F401
            User, TrainingSession, ScenarioTemplate,
            ActionLog, NPCInteraction, KnowledgeCard,
        )
        await conn.run_sync(Base.metadata.create_all)
        print("  [OK] 数据库表已创建")

    yield

    print("=== 服务已关闭 ===")


app = FastAPI(
    title=settings.APP_NAME,
    version="0.1.0",
    lifespan=lifespan,
)

# CORS 配置（允许前端开发服务器访问）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(auth_router, prefix="/api/auth", tags=["Auth"])
app.include_router(training_router, prefix="/api/training", tags=["Training"])
app.include_router(scenario_router, prefix="/api/scenario", tags=["Scenario"])
app.include_router(sandbox_router, prefix="/api/sandbox", tags=["Sandbox"])
app.include_router(evaluation_router, prefix="/api/evaluation", tags=["Evaluation"])
app.include_router(websocket_router, prefix="/ws", tags=["WebSocket"])


@app.get("/health")
async def health_check():
    return {
        "status": "ok",
        "service": settings.APP_NAME,
        "mode": {
            "database": "sqlite" if "sqlite" in settings.DATABASE_URL else "postgresql",
            "sandbox": "docker" if settings.DOCKER_ENABLED else "simulated",
            "llm": settings.LLM_PROVIDER,
        },
    }