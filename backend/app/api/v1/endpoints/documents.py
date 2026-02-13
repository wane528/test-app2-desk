"""
文档管理 API
"""
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.models.document import Document
from app.models.fact import Fact
from app.schemas.document import (
    DocumentResponse,
    DocumentListResponse,
    CrawlRequest,
    CrawlResponse,
)

router = APIRouter()


@router.get("/project/{project_id}", response_model=DocumentListResponse)
async def list_project_documents(
    project_id: str,
    db: AsyncSession = Depends(get_db),
):
    """获取项目文档列表"""
    result = await db.execute(
        select(Document).where(Document.project_id == project_id)
    )
    documents = result.scalars().all()

    return DocumentListResponse(items=documents, total=len(documents))


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(
    document_id: str,
    db: AsyncSession = Depends(get_db),
):
    """获取文档详情"""
    result = await db.execute(select(Document).where(Document.id == document_id))
    document = result.scalar_one_or_none()

    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="文档不存在"
        )

    return document


@router.get("/{document_id}/preview")
async def preview_document(
    document_id: str,
    db: AsyncSession = Depends(get_db),
):
    """预览文档（重定向到预签名URL）"""
    result = await db.execute(select(Document).where(Document.id == document_id))
    document = result.scalar_one_or_none()

    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="文档不存在"
        )

    if not document.file_path:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="文档文件不存在"
        )

    # 生成预签名 URL
    from app.services.storage.minio_client import get_storage

    storage = get_storage()
    presigned_url = await storage.get_presigned_url(
        object_name=document.file_path,
        expires=3600  # 1小时
    )

    return RedirectResponse(url=presigned_url)


@router.post("/project/{project_id}/crawl", response_model=CrawlResponse)
async def crawl_documents(
    project_id: str,
    crawl_request: CrawlRequest,
    db: AsyncSession = Depends(get_db),
):
    """触发文档抓取"""
    from app.services.crawler.tasks import crawl_annual_reports

    task = crawl_annual_reports.delay(
        project_id=project_id,
        sources=crawl_request.sources,
    )

    return CrawlResponse(
        task_id=task.id,
        status="pending",
        message="抓取任务已提交",
    )


@router.post("/{document_id}/parse")
async def parse_document(
    document_id: str,
    db: AsyncSession = Depends(get_db),
):
    """触发文档解析"""
    from app.services.parser.tasks import parse_annual_report

    task = parse_annual_report.delay(document_id=document_id)

    return {
        "task_id": task.id,
        "status": "pending",
        "message": "解析任务已提交",
    }


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
):
    """上传文档"""
    # TODO: 实现文件上传逻辑
    return {
        "filename": file.filename,
        "content_type": file.content_type,
        "message": "上传成功",
    }


@router.get("/project/{project_id}/facts")
async def get_project_facts(
    project_id: str,
    db: AsyncSession = Depends(get_db),
):
    """获取项目 Fact 数据"""
    result = await db.execute(
        select(Fact).where(Fact.company_id == project_id).order_by(Fact.period, Fact.metric_id)
    )
    facts = result.scalars().all()

    return {
        "items": [
            {
                "id": f.id,
                "company_id": f.company_id,
                "document_id": f.document_id,
                "period": f.period,
                "metric_id": f.metric_id,
                "value": f.value,
                "unit": f.unit,
                "currency": f.currency,
                "statement_type": f.statement_type,
                "source_page": f.source_page,
                "source_table_anchor": f.source_table_anchor,
                "is_locked": f.is_locked,
            }
            for f in facts
        ],
        "total": len(facts),
    }


@router.get("/project/{project_id}/metrics")
async def get_project_metrics(
    project_id: str,
    db: AsyncSession = Depends(get_db),
):
    """获取项目指标数据"""
    # 获取所有 Fact
    result = await db.execute(
        select(Fact).where(Fact.company_id == project_id).order_by(Fact.period)
    )
    facts = result.scalars().all()

    # 计算指标
    from app.services.analytics.calculator import MetricsCalculator
    from app.services.analytics.metrics import metric_registry

    calculator = MetricsCalculator(metric_registry)

    # 获取所有期间
    periods = sorted(set(f.period for f in facts))
    metrics_data = {}

    if periods:
        # 计算最新期间的指标
        latest_period = periods[-1]
        metrics = calculator.calculate_metrics(facts, latest_period)

        for metric_id, metric_result in metrics.items():
            metric_def = metric_registry.get_metric(metric_id)
            if metric_def:
                metrics_data[metric_id] = {
                    "metric_id": metric_id,
                    "name": metric_def.name,
                    "category": metric_def.category,
                    "value": metric_result.value,
                    "unit": metric_def.unit,
                    "formula": metric_result.formula,
                    "sources": metric_result.sources,
                    "error": metric_result.error,
                }

    return metrics_data