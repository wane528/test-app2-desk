"""
事实数据模型（结构化数字）
"""
from sqlalchemy import Column, String, Float, Integer, Boolean, ForeignKey
from sqlalchemy.orm import relationship

from app.models.base import Base, TimestampMixin, generate_uuid


class Fact(Base, TimestampMixin):
    """事实数据（结构化数字）"""
    __tablename__ = "facts"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    company_id = Column(String(36), ForeignKey("companies.id"), nullable=False, comment="公司ID")
    document_id = Column(String(36), ForeignKey("documents.id"), nullable=False, comment="文档ID")
    period = Column(String(10), nullable=False, comment="报告期: 2024/2024Q1")
    metric_id = Column(String(50), nullable=False, index=True, comment="指标ID: revenue/net_profit")
    value = Column(Float, nullable=False, comment="数值")
    unit = Column(String(10), comment="单位: 元/万元/亿元")
    currency = Column(String(10), default="CNY", comment="币种")
    statement_type = Column(String(20), comment="报表类型: balance_sheet/income/cash_flow")
    source_page = Column(Integer, comment="来源页码")
    source_table_anchor = Column(String(100), comment="表格位置标识")
    confidence = Column(Float, default=1.0, comment="置信度")
    is_locked = Column(Boolean, default=False, comment="是否锁定")

    # 关联
    document = relationship("Document", back_populates="facts")

    def __repr__(self):
        return f"<Fact {self.metric_id}: {self.value}>"
