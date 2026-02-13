"""
报告生成任务（Celery）
"""
from celery import Celery
from app.core.config import settings

celery_app = Celery(
    "tasks",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL
)


@celery_app.task
def generate_analysis_report(project_id: str, template: str) -> dict:
    """生成分析报告任务"""
    # TODO: 实现报告生成逻辑
    return {
        "project_id": project_id,
        "template": template,
        "status": "completed",
        "report_id": None,
    }