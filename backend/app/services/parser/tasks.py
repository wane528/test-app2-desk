"""
解析任务（Celery）
"""
from celery import Celery
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pathlib import Path
import tempfile

from app.core.config import settings
from app.core.database import get_db
from app.models.document import Document
from app.models.fact import Fact
from app.models.evidence import Evidence
from app.services.parser.pdf_extractor import PDFExtractor
from app.services.parser.text_chunker import TextChunker
from app.services.parser.mapping import account_mapping_registry
from app.services.analytics.metrics import metric_registry
from app.services.analytics.calculator import MetricsCalculator

celery_app = Celery(
    "tasks",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL
)


@celery_app.task
def parse_annual_report(document_id: str) -> dict:
    """解析年报任务"""
    from app.core.database import async_session_maker

    try:
        # 获取文档信息
        async with async_session_maker() as db:
            result = await db.execute(select(Document).where(Document.id == document_id))
            document = result.scalar_one_or_none()

            if not document:
                return {"document_id": document_id, "status": "failed", "error": "文档不存在"}

            # 更新状态为解析中
            document.parse_status = "parsing"
            await db.commit()

            # 下载 PDF 到临时文件
            # TODO: 从 MinIO 下载文件
            # 暂时使用文件路径
            pdf_path = document.file_path
            if not pdf_path or not Path(pdf_path).exists():
                return {"document_id": document_id, "status": "failed", "error": "文件不存在"}

            # 提取文本和表格
            extractor = PDFExtractor(pdf_path)
            pages_text = extractor.extract_full_text()
            tables = extractor.extract_tables()

            # 文本切块
            chunker = TextChunker(extractor)
            chunks = chunker.chunk_document(document_id)

            # 保存 Evidence
            evidence_count = 0
            for chunk in chunks:
                evidence = Evidence(
                    document_id=document_id,
                    chunk_id=chunk.chunk_id,
                    page_number=chunk.page_number,
                    section=chunk.section,
                    title=chunk.title,
                    text=chunk.text,
                    char_start=chunk.char_start,
                    char_end=chunk.char_end,
                    keywords=[chunk.section, chunk.title],
                )
                db.add(evidence)
                evidence_count += 1

            # 解析表格并保存 Fact
            fact_count = 0
            for table in tables:
                for row in table["rows"]:
                    if len(row) < 2:
                        continue

                    account_name = str(row[0]).strip()
                    value_str = str(row[1]).strip()

                    # 提取数值
                    value = _extract_number(value_str)
                    if value is None:
                        continue

                    # 映射科目名称
                    standard_name = account_mapping_registry.match_account(account_name)
                    category = account_mapping_registry.get_category(standard_name)

                    # 识别单位
                    unit = _detect_unit(value_str)

                    fact = Fact(
                        company_id=document.company_id,
                        document_id=document_id,
                        period=document.report_period,
                        metric_id=standard_name,
                        value=value,
                        unit=unit,
                        currency="CNY",
                        statement_type=category,
                        source_page=table["page_number"],
                        source_table_anchor=f"page_{table['page_number']}_table_{table['table_index']}",
                    )
                    db.add(fact)
                    fact_count += 1

            # 计算指标
            await db.flush()  # 刷新以获取 fact ID
            calculator = MetricsCalculator(metric_registry)
            metrics = calculator.calculate_metrics([], document.report_period)

            # 更新状态为已完成
            document.parse_status = "parsed"
            await db.commit()

            return {
                "document_id": document_id,
                "status": "completed",
                "facts_count": fact_count,
                "evidences_count": evidence_count,
                "metrics_count": len(metrics),
            }

    except Exception as e:
        # 更新状态为失败
        async with async_session_maker() as db:
            result = await db.execute(select(Document).where(Document.id == document_id))
            document = result.scalar_one_or_none()
            if document:
                document.parse_status = "failed"
                await db.commit()

        return {
            "document_id": document_id,
            "status": "failed",
            "error": str(e),
        }


def _extract_number(s: str):
    """从字符串中提取数字"""
    import re
    s = s.replace(",", "").strip()
    match = re.search(r'-?\d+\.?\d*', s)
    if match:
        try:
            return float(match.group())
        except ValueError:
            return None
    return None


def _detect_unit(s: str) -> str:
    """检测单位"""
    s = s.lower()
    if "万元" in s or "万" in s:
        return "万元"
    elif "亿元" in s or "亿" in s:
        return "亿元"
    else:
        return "元"