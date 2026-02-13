"""
报告管理 API
"""
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.models.report import Report, ReportSection
from app.schemas.report import (
    ReportResponse,
    ReportGenerateRequest,
    ReportGenerateResponse,
    SectionUpdate,
    SectionResponse,
)

router = APIRouter()


@router.get("/project/{project_id}", response_model=ReportResponse)
async def get_project_report(
    project_id: str,
    db: AsyncSession = Depends(get_db),
):
    """获取项目报告"""
    result = await db.execute(
        select(Report).where(Report.project_id == project_id)
    )
    report = result.scalar_one_or_none()

    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="报告不存在"
        )

    return report


@router.post("/project/{project_id}/generate", response_model=ReportGenerateResponse)
async def generate_report(
    project_id: str,
    generate_request: ReportGenerateRequest,
    db: AsyncSession = Depends(get_db),
):
    """生成报告"""
    # TODO: 实现报告生成任务调度
    from app.services.report.tasks import generate_analysis_report

    task = generate_analysis_report.delay(
        project_id=project_id,
        template=generate_request.template,
    )

    return ReportGenerateResponse(
        report_id=None,
        task_id=task.id,
        status="generating",
        estimated_time=120,
    )


@router.get("/{report_id}", response_model=ReportResponse)
async def get_report(
    report_id: str,
    db: AsyncSession = Depends(get_db),
):
    """获取报告详情"""
    result = await db.execute(select(Report).where(Report.id == report_id))
    report = result.scalar_one_or_none()

    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="报告不存在"
        )

    return report


@router.put("/{report_id}/sections/{section_id}", response_model=SectionResponse)
async def update_section(
    report_id: str,
    section_id: str,
    section_in: SectionUpdate,
    db: AsyncSession = Depends(get_db),
):
    """更新报告章节"""
    result = await db.execute(
        select(ReportSection).where(
            ReportSection.id == section_id,
            ReportSection.report_id == report_id,
        )
    )
    section = result.scalar_one_or_none()

    if not section:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="章节不存在"
        )

    if section.is_locked:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="章节已锁定，无法编辑"
        )

    section.content = section_in.content
    await db.commit()
    await db.refresh(section)

    return section


@router.post("/{report_id}/sections/{section_id}/lock", response_model=SectionResponse)
async def lock_section(
    report_id: str,
    section_id: str,
    db: AsyncSession = Depends(get_db),
):
    """锁定报告章节"""
    result = await db.execute(
        select(ReportSection).where(
            ReportSection.id == section_id,
            ReportSection.report_id == report_id,
        )
    )
    section = result.scalar_one_or_none()

    if not section:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="章节不存在"
        )

    section.is_locked = True
    await db.commit()
    await db.refresh(section)

    return section


@router.post("/{report_id}/sections/{section_id}/unlock", response_model=SectionResponse)
async def unlock_section(
    report_id: str,
    section_id: str,
    db: AsyncSession = Depends(get_db),
):
    """解锁报告章节"""
    result = await db.execute(
        select(ReportSection).where(
            ReportSection.id == section_id,
            ReportSection.report_id == report_id,
        )
    )
    section = result.scalar_one_or_none()

    if not section:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="章节不存在"
        )

    section.is_locked = False
    await db.commit()
    await db.refresh(section)

    return section


@router.get("/{report_id}/export/word")
async def export_word(
    report_id: str,
    db: AsyncSession = Depends(get_db),
):
    """导出 Word 文档"""
    # TODO: 实现 Word 导出
    return {
        "download_url": f"/downloads/reports/{report_id}.docx",
        "message": "导出成功",
    }
