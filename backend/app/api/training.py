"""训练会话 API - 连接实际业务逻辑"""
import uuid
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.training import (
    TrainingSessionResponse,
    ActionRequest,
    ActionResponse,
    NPCReply,
    TrainingStartRequest,
    TimelineEntry,
)
from app.models.user import User
from app.models.session import TrainingSession
from app.models.evaluation import ActionLog, NPCInteraction
from app.services.sandbox_service import sandbox_service
from app.agents.scenario_engine import ScenarioEngine
from app.agents.knowledge_mapper import KnowledgeMapper
from app.core.session_registry import set_engine, get_engine
from app.config import settings

router = APIRouter()
knowledge_mapper = KnowledgeMapper()


@router.post("/start", response_model=TrainingSessionResponse)
async def start_training(
    request: TrainingStartRequest,
    db: AsyncSession = Depends(get_db),
):
    """开始新的训练会话"""
    # 1. 查找或创建用户
    username = request.username or f"学员{uuid.uuid4().hex[:4]}"
    result = await db.execute(select(User).where(User.username == username))
    user = result.scalar_one_or_none()
    if not user:
        user = User(username=username)
        db.add(user)
        await db.flush()

    # 2. 创建训练会话
    expires_at = datetime.utcnow() + timedelta(minutes=settings.TRAINING_DURATION_MINUTES)
    session = TrainingSession(
        user_id=user.id,
        scenario_id=request.scenario_id,
        current_scene="SCENE_INTRO",
        status="active",
        expires_at=expires_at,
    )
    db.add(session)
    await db.flush()

    # 3. 创建沙箱（模拟或 Docker）
    sandbox = await sandbox_service.create_sandbox(session.id)
    session.sandbox_container_id = sandbox.get("container_id")
    session.sandbox_port = sandbox.get("port")

    # 4. 初始化剧情引擎并存入内存注册表
    engine = ScenarioEngine(scenario_id=request.scenario_id)
    set_engine(str(session.id), engine)

    await db.commit()
    await db.refresh(session)

    return TrainingSessionResponse(
        id=str(session.id),
        scenario_id=session.scenario_id,
        status=session.status,
        current_scene=session.current_scene,
        started_at=session.started_at,
        expires_at=session.expires_at,
    )


@router.get("/{session_id}", response_model=TrainingSessionResponse)
async def get_training_session(session_id: str, db: AsyncSession = Depends(get_db)):
    """获取训练会话状态"""
    result = await db.execute(
        select(TrainingSession).where(TrainingSession.id == session_id)
    )
    session = result.scalar_one_or_none()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    return TrainingSessionResponse(
        id=str(session.id),
        scenario_id=session.scenario_id,
        status=session.status,
        current_scene=session.current_scene,
        started_at=session.started_at,
        expires_at=session.expires_at,
        score=session.score,
    )


@router.post("/{session_id}/action", response_model=ActionResponse)
async def submit_action(
    session_id: str,
    action: ActionRequest,
    db: AsyncSession = Depends(get_db),
):
    """提交学员操作（命令/决策）"""
    # 1. 获取会话
    result = await db.execute(
        select(TrainingSession).where(TrainingSession.id == session_id)
    )
    session = result.scalar_one_or_none()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    # 2. 获取剧情引擎
    engine = get_engine(session_id)
    if not engine:
        raise HTTPException(status_code=400, detail="Training session engine not initialized")

    # 3. 处理命令执行
    command_output = ""
    if action.action_type == "command" and action.command:
        cmd_result = await sandbox_service.execute_in_sandbox(
            session.sandbox_container_id or "", action.command
        )
        command_output = cmd_result.get("output", "")

    # 4. 知识映射
    knowledge_points = []
    if action.command:
        knowledge = await knowledge_mapper.map_operation(action.command)
        if knowledge:
            knowledge_points.append(knowledge)

    # 5. 剧情引擎处理
    action_dict = {
        "action_type": action.action_type,
        "command": action.command or "",
        "decision": action.decision or "",
        "scene_id": action.scene_id or session.current_scene,
    }
    engine_result = await engine.process_action(action_dict)

    # 6. NPC 触发检查
    npc_context = {
        "current_scene": engine.state_machine.current_state,
        "last_command": action.command or "",
        "trigger": "action",
    }
    npc_messages_raw = await engine.check_npc_triggers(npc_context)

    # 7. 记录操作日志
    log = ActionLog(
        session_id=session_id,
        command=action.command,
        output=command_output,
        action_type=action.action_type,
        scene_id=session.current_scene,
        knowledge_points=knowledge_points or None,
    )
    db.add(log)

    # 8. 记录 NPC 交互
    npc_messages = []
    for npc_msg in npc_messages_raw:
        npc_interaction = NPCInteraction(
            session_id=session_id,
            npc_type=npc_msg["npc_type"],
            trigger_type=npc_msg.get("trigger_type", "action"),
            message=npc_msg["message"],
        )
        db.add(npc_interaction)
        npc_messages.append(
            NPCReply(
                npc_type=npc_msg["npc_type"],
                message=npc_msg["message"],
            )
        )

    # 9. 更新场景
    if engine_result.get("transition"):
        session.current_scene = engine_result["new_scene"]

    await db.commit()

    return ActionResponse(
        success=True,
        new_scene=engine_result.get("new_scene", session.current_scene),
        output=command_output,
        knowledge_points=knowledge_points,
        npc_messages=npc_messages,
    )


@router.get("/{session_id}/timeline", response_model=list[TimelineEntry])
async def get_timeline(session_id: str, db: AsyncSession = Depends(get_db)):
    """获取操作时间线"""
    result = await db.execute(
        select(ActionLog)
        .where(ActionLog.session_id == session_id)
        .order_by(ActionLog.timestamp)
    )
    logs = result.scalars().all()

    return [
        TimelineEntry(
            timestamp=log.timestamp,
            action_type=log.action_type,
            command=log.command,
            scene_id=log.scene_id,
        )
        for log in logs
    ]