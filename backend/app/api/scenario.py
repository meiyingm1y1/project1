"""剧情控制 API"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models.evaluation import NPCInteraction
from app.models.session import TrainingSession
from app.core.session_registry import get_engine

router = APIRouter()


@router.post("/{session_id}/decision")
async def make_decision(session_id: str, data: dict, db: AsyncSession = Depends(get_db)):
    """剧情分支决策"""
    engine = get_engine(session_id)
    if not engine:
        raise HTTPException(status_code=400, detail="Engine not found for this session")

    decision = data.get("decision", "")
    if not decision:
        raise HTTPException(status_code=400, detail="Missing 'decision' field")

    action_dict = {
        "action_type": "decision",
        "decision": decision,
        "command": "",
        "scene_id": engine.state_machine.current_state,
    }
    result = await engine.process_action(action_dict)

    # 更新数据库中的场景
    if result.get("transition"):
        result_db = await db.execute(
            select(TrainingSession).where(TrainingSession.id == session_id)
        )
        session = result_db.scalar_one_or_none()
        if session:
            session.current_scene = result["new_scene"]
            await db.commit()

    return {
        "session_id": session_id,
        "decision": decision,
        "new_scene": result.get("new_scene", engine.state_machine.current_state),
        "transition": result.get("transition", False),
    }


@router.get("/{session_id}/npc-history")
async def get_npc_history(session_id: str, db: AsyncSession = Depends(get_db)):
    """获取 NPC 交互历史"""
    result = await db.execute(
        select(NPCInteraction)
        .where(NPCInteraction.session_id == session_id)
        .order_by(NPCInteraction.timestamp)
    )
    interactions = result.scalars().all()

    return {
        "interactions": [
            {
                "npc_type": i.npc_type,
                "message": i.message,
                "trigger_type": i.trigger_type,
                "timestamp": i.timestamp.isoformat() if i.timestamp else None,
            }
            for i in interactions
        ]
    }