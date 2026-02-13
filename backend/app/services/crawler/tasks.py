"""
爬虫任务（Celery）
"""
from datetime import datetime
from typing import List

from celery import Celery
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.config import settings
from app.core.database import async_session_maker
from app.models.project import Project
from app.models.document import Document
from app.models.company import Company
from app.services.crawler.adapters import AdapterFactory, DocumentMetadata
from app.services.storage.minio_client import get_storage

celery_app = Celery(
    "tasks",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL
)


@celery_app.task
def crawl_annual_reports(project_id: str, sources: List[str]) -> dict:
    """抓取年报任务"""
    import asyncio

    async def _crawl():
        async with async_session_maker() as db:
            # 获取项目信息
            result = await db.execute(select(Project).where(Project.id == project_id))
            project = result.scalar_one_or_none()

            if not project:
                return {"error": "项目不存在"}

            # 获取目标公司
            result = await db.execute(select(Company).where(Company.id == project.target_company_id))
            target_company = result.scalar_one_or_none()

            if not target_company:
                return {"error": "目标公司不存在"}

            storage = await get_storage()
            await storage.ensure_bucket()

            documents_created = []
            years = range(project.year_start, project.year_end + 1)

            # 对每个数据源进行抓取
            for source in sources:
                adapter = AdapterFactory.get_adapter(source)
                if not adapter:
                    continue

                try:
                    for year in years:
                        # 搜索报告
                        reports = await adapter.search_reports(
                            company_code=target_company.code,
                            year=year,
                            report_type="annual"
                        )

                        for metadata in reports:
                            # 下载报告
                            download_result = await adapter.download_report(
                                metadata=metadata,
                                save_dir=f"/tmp/{project_id}"
                            )

                            if download_result.success and download_result.file_path:
                                # 上传到 MinIO
                                object_name = f"{project_id}/{metadata.company_code}_{metadata.report_period}.pdf"
                                await storage.upload_file(
                                    file_path=download_result.file_path,
                                    object_name=object_name
                                )

                                # 创建文档记录
                                document = Document(
                                    project_id=project_id,
                                    company_id=target_company.id,
                                    report_period=metadata.report_period,
                                    report_type="annual",
                                    source=source,
                                    source_url=metadata.source_url,
                                    file_path=object_name,
                                    file_hash=metadata.file_hash,
                                    file_size=metadata.file_size,
                                    announce_date=metadata.announce_date,
                                    is_latest=True,
                                    parse_status="pending"
                                )
                                db.add(document)
                                documents_created.append(document.id)

                    await adapter.close()
                except Exception as e:
                    print(f"抓取 {source} 失败: {e}")
                    continue

            # 保存所有文档
            await db.commit()

            return {
                "project_id": project_id,
                "sources": sources,
                "status": "completed",
                "documents_count": len(documents_created),
            }

    return asyncio.run(_crawl())