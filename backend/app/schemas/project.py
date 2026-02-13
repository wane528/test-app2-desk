"""
项目相关 Schemas
"""
from typing import List, Optional
from datetime import datetime

from pydantic import BaseModel, Field


class ProjectCreate(BaseModel):
    """创建项目请求"""
    name: str = Field(..., min_length=1, max_length=200, description="项目名称")
    target_company_code: str = Field(..., description="目标公司代码")
    target_company_name: Optional[str] = Field(None, description="目标公司名称")
    year_start: int = Field(..., ge=2000, le=2100, description="起始年度")
    year_end: int = Field(..., ge=2000, le=2100, description="结束年度")
    peer_company_codes: List[str] = Field(default_factory=list, description="同行公司代码列表")
    focus_points: List[str] = Field(default_factory=list, description="关注点列表")


class ProjectUpdate(BaseModel):
    """更新项目请求"""
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    peer_company_codes: Optional[List[str]] = None
    focus_points: Optional[List[str]] = None
    status: Optional[str] = None


class ProjectResponse(BaseModel):
    """项目响应"""
    id: str
    name: str
    target_company_id: str
    year_start: int
    year_end: int
    peer_company_codes: List[str]
    focus_points: List[str]
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ProjectListResponse(BaseModel):
    """项目列表响应"""
    items: List[ProjectResponse]
    total: int