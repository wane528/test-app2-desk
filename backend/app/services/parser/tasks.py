"""
解析任务（Celery）
"""
from celery import Celery
from app.core.config import settings

celery_app = Celery(
    "tasks",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL
)


@celery_app.task
def parse_annual_report(document_id: str) -> dict:
    """解析年报任务"""
    # TODO: 实现解析逻辑
    return {
        "document_id": document_id,
        "status": "completed",
        "facts_count": 0,
        "evidences_count": 0,
    }