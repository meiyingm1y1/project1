"""WebSocket 终端和实时通信 - 连接实际业务逻辑"""
import json
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import async_session_factory
from app.models.evaluation import ActionLog, NPCInteraction
from app.models.session import TrainingSession
from app.services.sandbox_service import sandbox_service
from app.agents.knowledge_mapper import KnowledgeMapper
from app.agents.npc_leader import NPCLeader
from app.agents.npc_colleague import NPCColleague
from app.agents.npc_media import NPCMedia
from app.core.session_registry import get_engine

router = APIRouter()
knowledge_mapper = KnowledgeMapper()
npc_leader = NPCLeader()
npc_colleague = NPCColleague()
npc_media = NPCMedia()


class ConnectionManager:
    """WebSocket 连接管理器"""

    def __init__(self):
        self.active_connections: dict[str, WebSocket] = {}

    async def connect(self, session_id: str, websocket: WebSocket):
        await websocket.accept()
        self.active_connections[session_id] = websocket

    def disconnect(self, session_id: str):
        self.active_connections.pop(session_id, None)

    async def send_to_session(self, session_id: str, message: dict):
        if session_id in self.active_connections:
            ws = self.active_connections[session_id]
            await ws.send_json(message)

    async def broadcast(self, message: dict):
        for ws in self.active_connections.values():
            await ws.send_json(message)


manager = ConnectionManager()


@router.websocket("/terminal/{session_id}")
async def terminal_websocket(websocket: WebSocket, session_id: str):
    """终端交互 WebSocket - 双向通信"""
    await manager.connect(session_id, websocket)

    # 获取剧情引擎和沙箱信息
    engine = get_engine(session_id)
    container_id = ""

    # 从数据库获取沙箱信息
    async with async_session_factory() as db:
        result = await db.execute(
            select(TrainingSession).where(TrainingSession.id == session_id)
        )
        session = result.scalar_one_or_none()
        if session:
            container_id = session.sandbox_container_id or ""

    # 发送初始场景信息
    if engine:
        await manager.send_to_session(session_id, {
            "type": "scenario:transition",
            "data": {
                "new_scene": engine.state_machine.current_state,
                "scene_name": engine.get_current_scene_name(),
            },
        })

    # 发送初始沙箱状态
    if container_id:
        status = await sandbox_service.get_sandbox_status(container_id)
    else:
        status = {
            "container_running": True, "cpu_usage": 23.5, "memory_usage": 45.2,
            "process_count": 128, "network_connections": 23,
        }
    await manager.send_to_session(session_id, {
        "type": "sandbox:status",
        "data": status,
    })

    try:
        while True:
            data = await websocket.receive_json()
            msg_type = data.get("type")

            if msg_type == "terminal:input":
                command = data.get("data", "")
                await _handle_terminal_input(session_id, command, container_id)

            elif msg_type == "scenario:decision":
                decision_data = data.get("data", {})
                decision = decision_data if isinstance(decision_data, str) else decision_data.get("decision", "")
                await _handle_scenario_decision(session_id, decision)

            elif msg_type == "agent:query":
                query_data = data.get("data", {})
                query = query_data.get("query", "") if isinstance(query_data, dict) else str(query_data)
                npc_type = query_data.get("npc", "colleague") if isinstance(query_data, dict) else "colleague"
                await _handle_agent_query(session_id, npc_type, query)

    except WebSocketDisconnect:
        manager.disconnect(session_id)
    except Exception as e:
        manager.disconnect(session_id)
        print(f"WebSocket error: {e}")


async def _handle_terminal_input(session_id: str, command: str, container_id: str):
    """处理终端输入 - 执行命令、映射知识、推进剧情、触发 NPC"""
    engine = get_engine(session_id)
    if not engine:
        await manager.send_to_session(session_id, {
            "type": "terminal:output",
            "data": "错误: 训练会话未初始化\n",
        })
        return

    # 1. 在沙箱中执行命令
    cmd_result = await sandbox_service.execute_in_sandbox(container_id, command)
    command_output = cmd_result.get("output", "")

    # 2. 发送终端输出
    await manager.send_to_session(session_id, {
        "type": "terminal:output",
        "data": command_output + "\n" if command_output else f"$ {command}\n(命令已执行，无输出)\n",
    })

    # 3. 知识映射
    knowledge = await knowledge_mapper.map_operation(command)
    if knowledge:
        await manager.send_to_session(session_id, {
            "type": "knowledge:trigger",
            "data": knowledge,
        })

    # 4. 剧情引擎处理
    action_dict = {
        "action_type": "command",
        "command": command,
        "decision": "",
        "scene_id": engine.state_machine.current_state,
    }
    engine_result = await engine.process_action(action_dict)

    # 5. NPC 触发检查
    npc_context = {
        "current_scene": engine.state_machine.current_state,
        "last_command": command,
        "trigger": "action",
    }
    npc_messages = await engine.check_npc_triggers(npc_context)

    # 6. 发送 NPC 消息
    for npc_msg in npc_messages:
        await manager.send_to_session(session_id, {
            "type": "npc:message",
            "data": {
                "npc": npc_msg["npc_type"],
                "message": npc_msg["message"],
            },
        })

    # 7. 发送场景转换
    if engine_result.get("transition"):
        new_scene = engine_result["new_scene"]
        await manager.send_to_session(session_id, {
            "type": "scenario:transition",
            "data": {
                "new_scene": new_scene,
                "scene_name": engine.get_current_scene_name(),
            },
        })

        # 如果场景是 COMPLETE，发送评估更新
        if new_scene == "SCENE_COMPLETE":
            await manager.send_to_session(session_id, {
                "type": "evaluation:update",
                "data": {"message": "训练完成，正在生成评估报告..."},
            })

    # 8. 记录操作日志（异步，不影响响应）
    try:
        async with async_session_factory() as db:
            log = ActionLog(
                session_id=session_id,
                command=command,
                output=command_output[:500] if command_output else "",
                action_type="command",
                scene_id=engine.state_machine.current_state,
                knowledge_points=[knowledge] if knowledge else None,
            )
            db.add(log)

            # 记录 NPC 交互
            for npc_msg in npc_messages:
                interaction = NPCInteraction(
                    session_id=session_id,
                    npc_type=npc_msg["npc_type"],
                    trigger_type="command",
                    message=npc_msg["message"],
                )
                db.add(interaction)

            # 更新会话场景
            if engine_result.get("transition"):
                result = await db.execute(
                    select(TrainingSession).where(TrainingSession.id == session_id)
                )
                session = result.scalar_one_or_none()
                if session:
                    session.current_scene = engine_result["new_scene"]
                    if engine_result["new_scene"] == "SCENE_COMPLETE":
                        from datetime import datetime
                        session.completed_at = datetime.utcnow()
                        session.status = "completed"

            await db.commit()
    except Exception as e:
        print(f"DB log error: {e}")


async def _handle_scenario_decision(session_id: str, decision: str):
    """处理剧情分支决策"""
    engine = get_engine(session_id)
    if not engine:
        return

    action_dict = {
        "action_type": "decision",
        "decision": decision,
        "command": "",
        "scene_id": engine.state_machine.current_state,
    }
    engine_result = await engine.process_action(action_dict)

    if engine_result.get("transition"):
        new_scene = engine_result["new_scene"]
        await manager.send_to_session(session_id, {
            "type": "scenario:transition",
            "data": {
                "new_scene": new_scene,
                "scene_name": engine.get_current_scene_name(),
            },
        })

        # 场景进入时触发 NPC
        npc_context = {
            "current_scene": new_scene,
            "last_command": "",
            "trigger": "decision",
        }
        npc_messages = await engine.check_npc_triggers(npc_context)
        for npc_msg in npc_messages:
            await manager.send_to_session(session_id, {
                "type": "npc:message",
                "data": {
                    "npc": npc_msg["npc_type"],
                    "message": npc_msg["message"],
                },
            })

        # 记录到数据库
        try:
            async with async_session_factory() as db:
                result = await db.execute(
                    select(TrainingSession).where(TrainingSession.id == session_id)
                )
                session = result.scalar_one_or_none()
                if session:
                    session.current_scene = new_scene
                    if new_scene == "SCENE_COMPLETE":
                        from datetime import datetime
                        session.completed_at = datetime.utcnow()
                        session.status = "completed"
                await db.commit()
        except Exception as e:
            print(f"DB log error: {e}")


async def _handle_agent_query(session_id: str, npc_type: str, query: str):
    """处理主动询问 NPC"""
    context = {"query": query, "trigger": "user_query"}

    npc_map = {
        "leader": npc_leader,
        "colleague": npc_colleague,
        "media": npc_media,
    }
    npc = npc_map.get(npc_type, npc_colleague)

    message = await npc.generate_response(context)

    await manager.send_to_session(session_id, {
        "type": "npc:message",
        "data": {
            "npc": npc_type,
            "message": message,
        },
    })

    # 记录 NPC 交互
    try:
        async with async_session_factory() as db:
            interaction = NPCInteraction(
                session_id=session_id,
                npc_type=npc_type,
                trigger_type="user_query",
                message=message,
            )
            db.add(interaction)
            await db.commit()
    except Exception as e:
        print(f"DB log error: {e}")