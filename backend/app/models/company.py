"""
公司模型
"""
from sqlalchemy import Column, String, DateTime
from sqlalchemy.orm import relationship

from app.models.base import Base, TimestampMixin, generate_uuid


class Company(Base, TimestampMixin):
    """公司"""
    __tablename__ = "companies"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    code = Column(String(10), unique=True, nullable=False, index=True, comment="证券代码")
    name = Column(String(100), nullable=False, comment="公司名称")
    exchange = Column(String(10), comment="交易所 SSE/SZSE")
    industry = Column(String(50), comment="行业")

    # 关联
    projects = relationship("Project", back_populates="target_company")
    documents = relationship("Document", back_populates="company")

    def __repr__(self):
        return f"<Company {self.code}: {self.name}>"
