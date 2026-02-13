"""
报告相关 Schemas
"""
from typing import List, Optional
from datetime import datetime

from pydantic import BaseModel, Field


class ReportGenerateRequest(BaseModel):
    """报告生成请求"""
    template: str = Field(default="standard", description="报告模板")


class ReportGenerateResponse(BaseModel):
    """报告生成响应"""
    report_id: Optional[str]
    task_id: str
    status: str
    estimated_time: int


class SectionUpdate(BaseModel):
    """章节更新请求"""
    content: str = Field(..., description="章节HTML内容")


class SectionResponse(BaseModel):
    """章节响应"""
    id: str
    report_id: str
    section_type: str
    content: str
    is_locked: bool
    locked_by: Optional[str]
    locked_at: Optional[datetime]
    evidence_ids: Optional[List[str]]
    fact_ids: Optional[List[str]]

    class Config:
        from_attributes = True


class ReportResponse(BaseModel):
    """报告响应"""
    id: str
    project_id: str
    version: int
    status: str
    content: Optional[dict]
    created_at: datetime
    updated_at: datetime
    sections: List[SectionResponse] = Field(default_factory=list)

    class Config:
        from_attributes = True