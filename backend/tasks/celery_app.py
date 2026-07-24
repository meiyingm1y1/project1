"""Celery 异步任务配置"""
from celery import Celery
from app.config import settings

celery_app = Celery(
    "linux_security_training",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Shanghai",
    enable_utc=True,
    beat_schedule={},
)

# 自动发现任务
celery_app.autodiscover_tasks(["app.tasks"])