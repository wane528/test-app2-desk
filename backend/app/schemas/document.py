"""
文档相关 Schemas
"""
from typing import List, Optional
from datetime import datetime

from pydantic import BaseModel, Field


class CrawlRequest(BaseModel):
    """文档抓取请求"""
    sources: List[str] = Field(
        default_factory=lambda: ["SSE", "SZSE", "CNINFO"],
        description="数据源列表"
    )


class CrawlResponse(BaseModel):
    """文档抓取响应"""
    task_id: str
    status: str
    message: str


class DocumentResponse(BaseModel):
    """文档响应"""
    id: str
    project_id: str
    company_id: str
    report_period: str
    report_type: str
    source: Optional[str]
    source_url: Optional[str]
    file_path: Optional[str]
    file_hash: Optional[str]
    file_size: Optional[int]
    announce_date: Optional[datetime]
    is_latest: bool
    parse_status: str
    created_at: datetime

    class Config:
        from_attributes = True


class DocumentListResponse(BaseModel):
    """文档列表响应"""
    items: List[DocumentResponse]
    total: int