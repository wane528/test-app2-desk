"""
报告模型
"""
from sqlalchemy import Column, String, Integer, Boolean, DateTime, Text, JSON, ForeignKey
from sqlalchemy.orm import relationship

from app.models.base import Base, TimestampMixin, generate_uuid


class Report(Base, TimestampMixin):
    """报告"""
    __tablename__ = "reports"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    project_id = Column(String(36), ForeignKey("projects.id"), nullable=False, comment="项目ID")
    version = Column(Integer, default=1, comment="版本号")
    status = Column(String(20), default="draft", comment="状态: draft/reviewing/finalized")
    content = Column(JSON, comment="报告内容（结构化）")

    # 关联
    project = relationship("Project", back_populates="reports")
    sections = relationship("ReportSection", back_populates="report", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Report {self.id} v{self.version}>"


class ReportSection(Base, TimestampMixin):
    """报告章节"""
    __tablename__ = "report_sections"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    report_id = Column(String(36), ForeignKey("reports.id"), nullable=False, comment="报告ID")
    section_type = Column(String(50), comment="章节类型: summary/overview/financial/peer_compare/risk")
    content = Column(Text, comment="HTML内容")
    is_locked = Column(Boolean, default=False, comment="是否锁定")
    locked_by = Column(String(36), comment="锁定用户ID")
    locked_at = Column(DateTime, comment="锁定时间")
    evidence_ids = Column(JSON, comment="关联证据ID列表")
    fact_ids = Column(JSON, comment="关联Fact ID列表")

    # 关联
    report = relationship("Report", back_populates="sections")

    def __repr__(self):
        return f"<ReportSection {self.section_type}>"


class ChangeLog(Base, TimestampMixin):
    """变更记录"""
    __tablename__ = "change_logs"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    project_id = Column(String(36), ForeignKey("projects.id"), comment="项目ID")
    report_id = Column(String(36), ForeignKey("reports.id"), comment="报告ID")
    user_id = Column(String(36), comment="用户ID")
    action = Column(String(20), comment="操作: create/update/lock/unlock/export")
    section_id = Column(String(36), comment="章节ID")
    old_value = Column(Text, comment="旧值")
    new_value = Column(Text, comment="新值")

    def __repr__(self):
        return f"<ChangeLog {self.action}>"
