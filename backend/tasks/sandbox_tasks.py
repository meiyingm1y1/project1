"""沙箱管理异步任务"""
from app.tasks.celery_app import celery_app


@celery_app.task
def cleanup_expired_containers():
    """清理过期容器 - 定时任务"""
    # TODO: 扫描所有过期容器并销毁
    return "cleanup done"


@celery_app.task
def check_sandbox_health(container_id: str):
    """检查沙箱健康状态"""
    # TODO: 检查容器是否正常运行
    return {"container_id": container_id, "healthy": True}