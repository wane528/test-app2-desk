"""
项目模型
"""
from sqlalchemy import Column, String, Integer, JSON, DateTime, ForeignKey
from sqlalchemy.orm import relationship

from app.models.base import Base, TimestampMixin, generate_uuid


class Project(Base, TimestampMixin):
    """项目"""
    __tablename__ = "projects"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    name = Column(String(200), nullable=False, comment="项目名称")
    target_company_id = Column(String(36), ForeignKey("companies.id"), nullable=False, comment="目标公司ID")
    year_start = Column(Integer, nullable=False, comment="起始年度")
    year_end = Column(Integer, nullable=False, comment="结束年度")
    peer_company_codes = Column(JSON, comment="同行公司代码列表")
    focus_points = Column(JSON, comment="关注点列表")
    status = Column(String(20), default="draft", comment="状态: draft/processing/completed")

    # 关联
    target_company = relationship("Company", back_populates="projects")
    documents = relationship("Document", back_populates="project")
    reports = relationship("Report", back_populates="project")

    def __repr__(self):
        return f"<Project {self.name}>"
