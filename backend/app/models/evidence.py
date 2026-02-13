"""
证据数据模型（文本片段）
"""
from sqlalchemy import Column, String, Integer, Text, JSON, ForeignKey
from sqlalchemy.orm import relationship

from app.models.base import Base, TimestampMixin, generate_uuid


class Evidence(Base, TimestampMixin):
    """证据数据（文本片段）"""
    __tablename__ = "evidences"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    document_id = Column(String(36), ForeignKey("documents.id"), nullable=False, comment="文档ID")
    chunk_id = Column(String(50), comment="切块ID")
    page_number = Column(Integer, comment="页码")
    section = Column(String(50), comment="章节: MDA/RISK/ACCOUNTING/SEGMENT")
    title = Column(String(200), comment="标题")
    text = Column(Text, nullable=False, comment="文本内容")
    char_start = Column(Integer, comment="字符起始位置")
    char_end = Column(Integer, comment="字符结束位置")
    keywords = Column(JSON, comment="关键词列表")

    # 关联
    document = relationship("Document", back_populates="evidences")

    def __repr__(self):
        return f"<Evidence {self.section}: {self.title}>"
