"""
文档管理 API
"""
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.models.document import Document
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


@router.post("/project/{project_id}/crawl", response_model=CrawlResponse)
async def crawl_documents(
    project_id: str,
    crawl_request: CrawlRequest,
    db: AsyncSession = Depends(get_db),
):
    """触发文档抓取"""
    # TODO: 实现文档抓取任务调度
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
    # TODO: 实现文档解析任务调度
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
