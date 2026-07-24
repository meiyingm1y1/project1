"""评估 API"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models.evaluation import ActionLog
from app.models.session import TrainingSession
from app.agents.evaluator import Evaluator
from app.core.report_generator import ReportGenerator

router = APIRouter()
evaluator = Evaluator()


@router.get("/{session_id}")
async def get_evaluation(session_id: str, db: AsyncSession = Depends(get_db)):
    """获取训练评估结果"""
    # 1. 获取会话
    result = await db.execute(
        select(TrainingSession).where(TrainingSession.id == session_id)
    )
    session = result.scalar_one_or_none()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    # 2. 获取操作日志
    logs_result = await db.execute(
        select(ActionLog)
        .where(ActionLog.session_id == session_id)
        .order_by(ActionLog.timestamp)
    )
    action_logs = logs_result.scalars().all()

    # 3. 转换为字典列表
    log_dicts = [
        {
            "command": log.command,
            "output": log.output,
            "action_type": log.action_type,
            "scene_id": log.scene_id,
            "timestamp": log.timestamp.isoformat() if log.timestamp else None,
        }
        for log in action_logs
    ]

    # 4. 调用评估器
    scores = await evaluator.evaluate_session(log_dicts)

    # 5. 生成反馈
    feedback = "学员已完成训练。" if session.status == "completed" else "训练进行中。"
    if scores.get("overall", 0) >= 85:
        feedback = "优秀！你系统性地完成了关键排查步骤，展现了良好的安全思维。"
    elif scores.get("overall", 0) >= 70:
        feedback = "良好！大部分步骤正确，建议加强安全审计方面的练习。"
    elif scores.get("overall", 0) >= 60:
        feedback = "合格。基本完成了任务，但遗漏了一些关键步骤。"
    else:
        feedback = "需要改进。建议复习安全排查流程和常用命令。"

    return {
        "session_id": session_id,
        "overall_score": round(scores.get("overall", 0), 1),
        "dimensions": {
            "completeness": scores.get("completeness", 0),
            "correctness": scores.get("correctness", 0),
            "efficiency": scores.get("efficiency", 0),
            "mindset": scores.get("mindset", 0),
        },
        "feedback": feedback,
        "total_actions": len(log_dicts),
        "status": session.status,
    }


@router.get("/report/{session_id}")
async def get_report(session_id: str, db: AsyncSession = Depends(get_db)):
    """获取安全报告"""
    # 1. 获取会话
    result = await db.execute(
        select(TrainingSession).where(TrainingSession.id == session_id)
    )
    session = result.scalar_one_or_none()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    # 2. 获取操作日志
    logs_result = await db.execute(
        select(ActionLog)
        .where(ActionLog.session_id == session_id)
        .order_by(ActionLog.timestamp)
    )
    action_logs = logs_result.scalars().all()

    log_dicts = [
        {
            "command": log.command,
            "output": log.output,
            "action_type": log.action_type,
            "scene_id": log.scene_id,
            "timestamp": log.timestamp.isoformat() if log.timestamp else None,
        }
        for log in action_logs
    ]

    # 3. 计算评估分数
    scores = await evaluator.evaluate_session(log_dicts)

    # 4. 计算训练时长
    duration = 0
    if session.started_at:
        end = session.completed_at or session.started_at
        duration = int((end - session.started_at).total_seconds() / 60)

    # 5. 生成报告
    session_data = {
        "duration_minutes": duration,
        "scenario_id": session.scenario_id,
        "status": session.status,
    }
    report = ReportGenerator.generate_incident_report(session_data, log_dicts, scores)

    return report