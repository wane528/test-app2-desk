"""
报告模型
"""
from sqlalchemy import Column, String, Integer, DateTime, JSON, Boolean, ForeignKey, Text
from sqlalchemy.orm import relationship

from app.models.base import Base
import uuid


class Report(Base):
    """报告"""
    __tablename__ = "reports"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(String, ForeignKey("projects.id"), nullable=False)
    version = Column(Integer, default=1)
    status = Column(String, 20), default="draft")  # draft/generating/completed
    content = Column(JSON)  # 报告内容（结构化）
    created_at = Column(DateTime)
    updated_at = Column(DateTime)
    created_by = Column(String)  # 创建用户ID

    # 关系
    sections = relationship("ReportSection", back_populates="report", cascade="all, delete-orphan")
    change_logs = relationship("ChangeLog", back_populates="report", cascade="all, delete-orphan")


class ReportSection(Base):
    """报告章节"""
    __tablename__ = "report_sections"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    report_id = Column(String, ForeignKey("reports.id"), nullable=False)
    section_type = Column(String(50))  # summary/overview/financial/peer_compare/risk
    title = Column(String(200))
    content = Column(Text)  # HTML内容
    is_locked = Column(Boolean, default=False)
    locked_by = Column(String)  # 锁定用户ID
    locked_at = Column(DateTime)
    evidence_ids = Column(JSON)  # 关联证据ID列表
    fact_ids = Column(JSON)  # 关联Fact ID列表
    order = Column(Integer, default=0)  # 章节顺序
    created_at = Column(DateTime)
    updated_at = Column(DateTime)

    # 关系
    report = relationship("Report", back_populates="sections")


class ChangeLog(Base):
    """变更记录"""
    __tablename__ = "change_logs"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(String, ForeignKey("projects.id"))
    report_id = Column(String, ForeignKey("reports.id"))
    section_id = Column(String, ForeignKey("report_sections.id"))
    user_id = Column(String)
    action = Column(String(20))  # create/update/lock/unlock/export
    old_value = Column(Text)
    new_value = Column(Text)
    created_at = Column(DateTime)

    # 关系
    report = relationship("Report", back_populates="change_logs")