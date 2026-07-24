"""Agent 异步推理任务"""
from app.tasks.celery_app import celery_app


@celery_app.task
def trigger_npc_agent(npc_type: str, session_id: str, context: dict):
    """异步触发 NPC Agent 推理"""
    # TODO: 调用对应 NPC Agent 生成回复
    # 结果通过 WebSocket 推送到前端
    return {"npc_type": npc_type, "session_id": session_id, "message": "placeholder"}


@celery_app.task
def evaluate_session_task(session_id: str):
    """异步评估训练会话"""
    # TODO: 调用 Evaluator 进行完整评估
    return {"session_id": session_id, "score": 0}


@celery_app.task
def generate_report_task(session_id: str):
    """异步生成安全报告"""
    # TODO: 调用 ReportGenerator 生成报告
    return {"session_id": session_id, "status": "completed"}