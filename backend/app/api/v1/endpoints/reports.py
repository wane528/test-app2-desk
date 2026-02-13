"""
报告管理 API
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime
import tempfile
import os

from app.core.database import get_db
from app.models.project import Project
from app.models.fact import Fact
from app.models.report_v2 import Report, ReportSection, ChangeLog
from app.services.report.engine import ReportEngine, ReportContext
from app.services.analytics.calculator import MetricsCalculator
from app.services.analytics.metrics import metric_registry
from app.services.llm.client import DeepSeekClient

router = APIRouter()


@router.post("/project/{project_id}/report/generate")
async def generate_report(
    project_id: str,
    db: AsyncSession = Depends(get_db),
):
    """生成报告"""
    # 获取项目信息
    project_result = await db.execute(select(Project).where(Project.id == project_id))
    project = project_result.scalar_one_or_none()

    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="项目不存在"
        )

    # 获取 Fact 数据
    fact_result = await db.execute(
        select(Fact).where(Fact.company_id == project.target_company_id)
    )
    facts = fact_result.scalars().all()

    # 获取 Evidence 数据
    from app.models.evidence import Evidence
    evidence_result = await db.execute(
        select(Evidence).where(Evidence.document_id.in_([f.document_id for f in facts]))
    )
    evidences = [
        {
            "id": e.id,
            "section": e.section,
            "text": e.text,
            "page_number": e.page_number,
        }
        for e in evidence_result.scalars().all()
    ]

    # 计算指标
    calculator = MetricsCalculator(metric_registry)
    periods = sorted(set(f.period for f in facts))

    if not periods:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="暂无数据，请先解析年报"
        )

    latest_period = periods[-1]
    metrics = calculator.calculate_metrics(facts, latest_period)

    # 同行对比
    peer_facts = []
    peer_company_ids = project.peer_company_codes or []

    for peer_code in peer_company_ids:
        peer_result = await db.execute(
            select(Fact).where(Fact.company_id == peer_code)
        )
        peer_facts.append(list(peer_result.scalars().all()))

    peer_metrics_list = [calculator.calculate_metrics(facts, latest_period) for facts in peer_facts]
    metric_ids = list(metric_registry.get_all_metrics().keys())
    comparison = calculator.calculate_peer_comparison(
        target_metrics=metrics,
        peer_metrics_list=peer_metrics_list,
        metric_ids=metric_ids
    )

    # 异常检测
    anomalies = calculator.detect_anomalies(facts, metrics)

    # 构建报告上下文
    context = ReportContext(
        project_id=project_id,
        project_name=project.name,
        target_company={
            "code": project.target_company_id,
            "name": f"公司{project.target_company_id}",
            "industry": "未知",
            "exchange": "未知",
        },
        peer_companies=[
            {"code": code, "name": f"公司{code}"}
            for code in peer_company_ids
        ],
        years=[p for p in periods if p.isdigit()],
        metrics=metrics,
        comparison=comparison,
        anomalies=anomalies,
        evidences=evidences,
    )

    # 生成报告
    engine = ReportEngine(DeepSeekClient())
    report_data = engine.generate_report(context)

    # 保存报告
    report = Report(
        project_id=project_id,
        version=1,
        status="completed",
        content=report_data,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
        created_by="system",
    )
    db.add(report)
    await db.flush()

    # 保存章节
    for section_data in report_data.get("sections", []):
        section = ReportSection(
            report_id=report.id,
            section_type=section_data.get("section_type"),
            title=section_data.get("title"),
            content=section_data.get("content"),
            order=section_data.get("order", 0),
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        db.add(section)

    await db.commit()

    return {
        "report_id": report.id,
        "status": "completed",
        "sections_count": len(report_data.get("sections", [])),
    }


@router.get("/project/{project_id}/report")
async def get_report(
    project_id: str,
    db: AsyncSession = Depends(get_db),
):
    """获取项目报告"""
    result = await db.execute(
        select(Report).where(Report.project_id == project_id).order_by(Report.version.desc())
    )
    report = result.scalar_one_or_none()

    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="报告不存在"
        )

    return report


@router.get("/{report_id}")
async def get_report_detail(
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

    # 获取章节
    section_result = await db.execute(
        select(ReportSection).where(ReportSection.report_id == report_id).order_by(ReportSection.order)
    )
    sections = section_result.scalars().all()

    return {
        **report.__dict__,
        "sections": [s.__dict__ for s in sections],
    }


@router.put("/sections/{section_id}")
async def update_section(
    section_id: str,
    data: dict,
    db: AsyncSession = Depends(get_db),
):
    """更新章节内容"""
    result = await db.execute(select(ReportSection).where(ReportSection.id == section_id))
    section = result.scalar_one_or_none()

    if not section:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="章节不存在"
        )

    if section.is_locked:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="章节已锁定，无法修改"
        )

    # 记录变更
    old_content = section.content
    section.content = data.get("content", section.content)
    section.updated_at = datetime.utcnow()

    # 创建变更记录
    change_log = ChangeLog(
        project_id=section.report.project_id,
        report_id=section.report_id,
        section_id=section_id,
        user_id=data.get("user_id", "unknown"),
        action="update",
        old_value=old_content,
        new_value=section.content,
        created_at=datetime.utcnow(),
    )
    db.add(change_log)

    await db.commit()

    return {"status": "success"}


@router.post("/sections/{section_id}/lock")
async def lock_section(
    section_id: str,
    data: dict,
    db: AsyncSession = Depends(get_db),
):
    """锁定章节"""
    result = await db.execute(select(ReportSection).where(ReportSection.id == section_id))
    section = result.scalar_one_or_none()

    if not section:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="章节不存在"
        )

    section.is_locked = True
    section.locked_by = data.get("user_id", "unknown")
    section.locked_at = datetime.utcnow()

    await db.commit()

    return {"status": "locked"}


@router.post("/sections/{section_id}/unlock")
async def unlock_section(
    section_id: str,
    data: dict,
    db: AsyncSession = Depends(get_db),
):
    """解锁章节"""
    result = await db.execute(select(ReportSection).where(ReportSection.id == section_id))
    section = result.scalar_one_or_none()

    if not section:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="章节不存在"
        )

    section.is_locked = False
    section.locked_by = None
    section.locked_at = None

    await db.commit()

    return {"status": "unlocked"}


@router.get("/{report_id}/export/word")
async def export_word(
    report_id: str,
    db: AsyncSession = Depends(get_db),
):
    """导出 Word 文档"""
    result = await db.execute(select(Report).where(Report.id == report_id))
    report = result.scalar_one_or_none()

    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="报告不存在"
        )

    # 获取章节
    section_result = await db.execute(
        select(ReportSection).where(ReportSection.report_id == report_id).order_by(ReportSection.order)
    )
    sections = section_result.scalars().all()

    # 生成 Word 文档
    from docx import Document
    from docx.shared import Pt

    doc = Document()
    doc.add_heading(report.project.name, 0)

    for section in sections:
        doc.add_heading(section.title, level=1)
        # 添加内容（HTML 转 纯文本）
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(section.content, 'html.parser')
        doc.add_paragraph(soup.get_text())

    # 添加免责声明
    doc.add_paragraph("")
    doc.add_paragraph("免责声明", style='Heading 2')
    disclaimer = """
    本报告仅供研究参考，不构成任何投资建议。报告中的数据和结论均来源于公开披露信息，
    我们不对数据的准确性和完整性作任何保证。使用者应自行判断并承担相关风险。
    """
    doc.add_paragraph(disclaimer)

    # 保存到临时文件
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".docx")
    doc.save(temp_file.name)

    # 返回文件
    return FileResponse(
        temp_file.name,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        filename=f"{report.project.name}_报告.docx"
    )