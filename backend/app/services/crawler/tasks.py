"""
爬虫任务（Celery）
"""
from celery import Celery
from app.core.config import settings

celery_app = Celery(
    "tasks",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL
)


@celery_app.task
def crawl_annual_reports(project_id: str, sources: list) -> dict:
    """抓取年报任务"""
    # TODO: 实现抓取逻辑
    return {
        "project_id": project_id,
        "sources": sources,
        "status": "completed",
        "count": 0,
    }