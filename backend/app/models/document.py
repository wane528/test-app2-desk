"""
文档模型
"""
from datetime import datetime
from sqlalchemy import Column, String, Integer, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship

from app.models.base import Base, TimestampMixin, generate_uuid


class Document(Base, TimestampMixin):
    """文档"""
    __tablename__ = "documents"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    project_id = Column(String(36), ForeignKey("projects.id"), comment="项目ID")
    company_id = Column(String(36), ForeignKey("companies.id"), nullable=False, comment="公司ID")
    report_period = Column(String(10), nullable=False, comment="报告期")
    report_type = Column(String(20), default="annual", comment="报告类型")
    source = Column(String(20), comment="来源: SSE/SZSE/CNINFO")
    source_url = Column(String(500), comment="来源URL")
    file_path = Column(String(500), comment="文件存储路径")
    file_hash = Column(String(64), comment="文件SHA256哈希")
    file_size = Column(Integer, comment="文件大小(字节)")
    announce_date = Column(DateTime, comment="公告日期")
    is_latest = Column(Boolean, default=True, comment="是否最新版本")
    parse_status = Column(String(20), default="pending", comment="解析状态: pending/parsing/parsed/failed")

    # 关联
    project = relationship("Project", back_populates="documents")
    company = relationship("Company", back_populates="documents")
    facts = relationship("Fact", back_populates="document")
    evidences = relationship("Evidence", back_populates="document")

    def __repr__(self):
        return f"<Document {self.company_id} {self.report_period}>"
