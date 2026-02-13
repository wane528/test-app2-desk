# 技术设计文档

> 项目：财务咨询师年报对比案头分析报告生成应用  
> 版本：V1.0  
> 更新日期：2026-02-13

---

## 1. 系统架构

### 1.1 整体架构图

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              前端层 (Frontend)                               │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐        │
│  │  项目列表页  │  │  项目详情页  │  │  报告编辑页  │  │   导出页    │        │
│  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘        │
│                              ↓ API Gateway ↓                                │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│                              后端服务层 (Backend)                            │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐        │
│  │ 项目服务    │  │ 文档服务    │  │ 解析服务    │  │ 报告服务    │        │
│  │ ProjectSvc  │  │ DocumentSvc │  │ ParserSvc   │  │ ReportSvc   │        │
│  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘        │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐                         │
│  │ 采集服务    │  │ 分析服务    │  │ 导出服务    │                         │
│  │ CrawlerSvc  │  │AnalyticsSvc │  │ ExportSvc   │                         │
│  └─────────────┘  └─────────────┘  └─────────────┘                         │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│                              数据层 (Data Layer)                             │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐        │
│  │  PostgreSQL │  │    Redis    │  │ MinIO/OSS   │  │ Elasticsearch│       │
│  │  关系数据   │  │   缓存      │  │  文件存储   │  │   全文检索   │        │
│  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘        │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│                              外部服务层 (External)                           │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐        │
│  │ SSE 上交所  │  │ SZSE 深交所 │  │ CNINFO 巨潮 │  │   LLM API   │        │
│  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘        │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 1.2 技术栈选型

| 层级 | 技术选型 | 说明 |
|------|----------|------|
| 前端 | React + TypeScript + Ant Design | 企业级UI组件库，支持复杂表格和富文本编辑 |
| 后端 | Python + FastAPI | 高性能异步框架，适合数据处理场景 |
| 数据库 | PostgreSQL | 关系型数据库，支持JSON字段 |
| 缓存 | Redis | 任务队列、会话缓存 |
| 文件存储 | MinIO / 阿里云OSS | PDF/HTML原文存储 |
| 搜索引擎 | Elasticsearch | 文本证据检索 |
| 任务队列 | Celery + Redis | 异步任务处理 |
| LLM | DeepSeek API | 报告生成与摘要（国产大模型，性价比高） |

---

## 2. 核心模块设计

### 2.1 模块概览

```
┌─────────────────────────────────────────────────────────────────┐
│                        核心模块架构                              │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐      │
│  │ Source       │    │ Document     │    │ Parser       │      │
│  │ Adapter      │───▶│ Store        │───▶│ (解析器)     │      │
│  │ (数据源适配) │    │ (文档存储)   │    │              │      │
│  └──────────────┘    └──────────────┘    └──────────────┘      │
│         │                                        │              │
│         ▼                                        ▼              │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐      │
│  │ Data Model   │◀───│ Analytics    │◀───│ Facts/       │      │
│  │ (数据模型)   │    │ Engine       │    │ Evidence     │      │
│  │              │    │ (分析引擎)   │    │ (数据存储)   │      │
│  └──────────────┘    └──────────────┘    └──────────────┘      │
│         │                   │                                   │
│         ▼                   ▼                                   │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐      │
│  │ Report       │    │ Review       │    │ Exporter     │      │
│  │ Engine       │───▶│ UI           │───▶│ (导出器)     │      │
│  │ (报告引擎)   │    │ (审阅界面)   │    │              │      │
│  └──────────────┘    └──────────────┘    └──────────────┘      │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### 2.2 Source Adapter（数据源适配器）

#### 2.2.1 适配器接口设计

```python
from abc import ABC, abstractmethod
from typing import List, Optional
from dataclasses import dataclass
from datetime import datetime

@dataclass
class DocumentMetadata:
    """文档元信息"""
    company_code: str           # 公司代码
    company_name: str           # 公司名称
    report_period: str          # 报告期 (如 "2024")
    report_type: str            # 报告类型 (annual/semi/quarterly)
    announce_date: datetime     # 公告日期
    source_url: str             # 来源URL
    file_hash: str              # 文件哈希
    file_size: int              # 文件大小
    crawl_time: datetime        # 抓取时间
    is_latest: bool             # 是否最新版本

@dataclass
class DownloadResult:
    """下载结果"""
    success: bool
    file_path: Optional[str]    # 本地存储路径
    metadata: Optional[DocumentMetadata]
    error_message: Optional[str]

class BaseAdapter(ABC):
    """数据源适配器基类"""
    
    @property
    @abstractmethod
    def source_name(self) -> str:
        """数据源名称"""
        pass
    
    @abstractmethod
    def search_reports(
        self, 
        company_code: str, 
        year: int,
        report_type: str = "annual"
    ) -> List[DocumentMetadata]:
        """搜索报告列表"""
        pass
    
    @abstractmethod
    def download_report(
        self, 
        metadata: DocumentMetadata,
        save_dir: str
    ) -> DownloadResult:
        """下载报告"""
        pass
    
    def validate_source(self, url: str) -> bool:
        """验证URL是否属于该数据源"""
        pass
```

#### 2.2.2 适配器实现示例

```python
# SSE 上交所适配器
class SSEAdapter(BaseAdapter):
    source_name = "SSE"
    BASE_URL = "https://www.sse.com.cn"
    
    def search_reports(self, company_code: str, year: int, report_type: str = "annual") -> List[DocumentMetadata]:
        # 实现上交所公告搜索逻辑
        pass
    
    def download_report(self, metadata: DocumentMetadata, save_dir: str) -> DownloadResult:
        # 实现PDF下载逻辑
        pass

# SZSE 深交所适配器
class SZSEAdapter(BaseAdapter):
    source_name = "SZSE"
    BASE_URL = "https://www.szse.cn"
    # ...

# CNINFO 巨潮资讯适配器
class CNINFOAdapter(BaseAdapter):
    source_name = "CNINFO"
    BASE_URL = "https://www.cninfo.com.cn"
    # ...

# 适配器工厂
class AdapterFactory:
    _adapters = {
        "SSE": SSEAdapter,
        "SZSE": SZSEAdapter,
        "CNINFO": CNINFOAdapter,
    }
    
    @classmethod
    def get_adapter(cls, source: str) -> BaseAdapter:
        return cls._adapters.get(source)()
    
    @classmethod
    def get_all_adapters(cls) -> List[BaseAdapter]:
        return [adapter() for adapter in cls._adapters.values()]
```

### 2.3 Parser（解析器）

#### 2.3.1 表格抽取器

```python
from dataclasses import dataclass
from typing import List, Dict, Any, Optional

@dataclass
class TableExtraction:
    """表格抽取结果"""
    table_type: str              # 表格类型: balance_sheet / income_statement / cash_flow
    page_number: int             # 页码
    table_anchor: str            # 表格位置标识
    headers: List[str]           # 表头
    rows: List[Dict[str, Any]]   # 行数据
    confidence: float            # 置信度 0-1
    source_doc_id: str           # 来源文档ID

class TableExtractor:
    """表格抽取器"""
    
    def extract_tables(self, pdf_path: str) -> List[TableExtraction]:
        """
        从PDF中抽取表格
        优先使用规则匹配，失败时降级到模型抽取
        """
        tables = []
        
        # 1. 尝试规则匹配（基于关键词定位）
        rule_based_tables = self._extract_by_rules(pdf_path)
        tables.extend(rule_based_tables)
        
        # 2. 对于规则未能识别的页面，使用模型辅助
        # ...
        
        return tables
    
    def _extract_by_rules(self, pdf_path: str) -> List[TableExtraction]:
        """基于规则的表格抽取"""
        # 查找"资产负债表"、"利润表"、"现金流量表"关键词
        # 定位表格区域
        # 解析表格结构
        pass
```

#### 2.3.2 文本切块器

```python
@dataclass
class TextChunk:
    """文本切块"""
    chunk_id: str               # 块ID
    doc_id: str                 # 文档ID
    page_number: int            # 页码
    section: str                # 章节 (MD&A / 风险因素 / 会计政策 / 分部信息)
    title: str                  # 标题
    text: str                   # 文本内容
    char_start: int             # 字符起始位置
    char_end: int               # 字符结束位置
    embedding: Optional[List[float]]  # 向量嵌入

class TextChunker:
    """文本切块器"""
    
    SECTION_MARKERS = {
        "MD&A": ["管理层讨论与分析", "经营情况讨论与分析"],
        "RISK": ["风险因素", "可能面对的风险"],
        "ACCOUNTING": ["重要会计政策", "会计政策变更"],
        "SEGMENT": ["分部信息", "主营业务分行业"],
    }
    
    def chunk_document(self, pdf_path: str, doc_id: str) -> List[TextChunk]:
        """将文档切块"""
        chunks = []
        
        # 1. 提取全文文本（含页码信息）
        full_text = self._extract_text_with_pages(pdf_path)
        
        # 2. 识别章节边界
        sections = self._identify_sections(full_text)
        
        # 3. 按章节切块
        for section_name, (start, end) in sections.items():
            section_chunks = self._chunk_section(
                full_text[start:end], 
                section_name
            )
            chunks.extend(section_chunks)
        
        # 4. 生成向量嵌入
        for chunk in chunks:
            chunk.embedding = self._generate_embedding(chunk.text)
        
        return chunks
```

### 2.4 Data Model（数据模型）

#### 2.4.1 核心数据模型

```python
from sqlalchemy import Column, String, Float, Integer, DateTime, JSON, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

# ========== 基础实体 ==========

class Company(Base):
    """公司"""
    __tablename__ = "companies"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    code = Column(String(10), unique=True, nullable=False)  # 证券代码
    name = Column(String(100), nullable=False)              # 公司名称
    exchange = Column(String(10))                           # 交易所 SSE/SZSE
    industry = Column(String(50))                           # 行业
    created_at = Column(DateTime, default=datetime.utcnow)

class Project(Base):
    """项目"""
    __tablename__ = "projects"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(200), nullable=False)
    target_company_id = Column(String, ForeignKey("companies.id"))
    year_start = Column(Integer, nullable=False)
    year_end = Column(Integer, nullable=False)
    peer_company_ids = Column(JSON)  # 同行公司ID列表
    status = Column(String(20), default="draft")  # draft/processing/completed
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, onupdate=datetime.utcnow)

# ========== 文档相关 ==========

class Document(Base):
    """文档"""
    __tablename__ = "documents"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    company_id = Column(String, ForeignKey("companies.id"))
    report_period = Column(String(10), nullable=False)  # 2024
    report_type = Column(String(20), default="annual")
    source = Column(String(20))              # SSE/SZSE/CNINFO
    source_url = Column(String(500))
    file_path = Column(String(500))          # 存储路径
    file_hash = Column(String(64))           # SHA256
    file_size = Column(Integer)
    announce_date = Column(DateTime)
    crawl_time = Column(DateTime, default=datetime.utcnow)
    is_latest = Column(Boolean, default=True)
    parse_status = Column(String(20), default="pending")  # pending/parsing/parsed/failed

# ========== 数据相关 ==========

class Fact(Base):
    """事实数据（结构化数字）"""
    __tablename__ = "facts"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    company_id = Column(String, ForeignKey("companies.id"))
    document_id = Column(String, ForeignKey("documents.id"))
    period = Column(String(10), nullable=False)       # 2024 / 2024Q1
    metric_id = Column(String(50), nullable=False)    # 指标ID: revenue / net_profit
    value = Column(Float, nullable=False)             # 数值
    unit = Column(String(10))                         # 单位: 元/万元/亿元
    currency = Column(String(10), default="CNY")
    statement_type = Column(String(20))               # balance_sheet/income/cash_flow
    source_page = Column(Integer)                     # 来源页码
    source_table_anchor = Column(String(100))         # 表格位置
    confidence = Column(Float, default=1.0)           # 置信度
    is_locked = Column(Boolean, default=False)        # 是否锁定
    created_at = Column(DateTime, default=datetime.utcnow)

class Evidence(Base):
    """证据数据（文本片段）"""
    __tablename__ = "evidences"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    document_id = Column(String, ForeignKey("documents.id"))
    chunk_id = Column(String(50))
    page_number = Column(Integer)
    section = Column(String(50))            # MD&A / RISK / ACCOUNTING / SEGMENT
    title = Column(String(200))
    text = Column(String, nullable=False)   # 文本内容
    char_start = Column(Integer)
    char_end = Column(Integer)
    keywords = Column(JSON)                 # 关键词列表

# ========== 报告相关 ==========

class Report(Base):
    """报告"""
    __tablename__ = "reports"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(String, ForeignKey("projects.id"))
    version = Column(Integer, default=1)
    status = Column(String(20), default="draft")  # draft/reviewing/finalized
    content = Column(JSON)                  # 报告内容（结构化）
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, onupdate=datetime.utcnow)

class ReportSection(Base):
    """报告章节"""
    __tablename__ = "report_sections"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    report_id = Column(String, ForeignKey("reports.id"))
    section_type = Column(String(50))       # summary / overview / financial / peer_compare / risk
    content = Column(String)                # HTML内容
    is_locked = Column(Boolean, default=False)
    locked_by = Column(String)              # 锁定用户ID
    locked_at = Column(DateTime)
    evidence_ids = Column(JSON)             # 关联证据ID列表
    fact_ids = Column(JSON)                 # 关联Fact ID列表

class ChangeLog(Base):
    """变更记录"""
    __tablename__ = "change_logs"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(String, ForeignKey("projects.id"))
    report_id = Column(String, ForeignKey("reports.id"))
    user_id = Column(String)
    action = Column(String(20))             # create/update/lock/unlock/export
    section_id = Column(String)
    old_value = Column(String)
    new_value = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
```

#### 2.4.2 指标定义模型

```python
@dataclass
class MetricDefinition:
    """指标定义"""
    metric_id: str               # 指标ID
    name: str                    # 指标名称
    category: str                # 分类: growth/profitability/efficiency/leverage
    formula: str                 # 计算公式
    required_facts: List[str]    # 所需科目
    unit: str                    # 默认单位
    description: str             # 口径说明
    notes: str                   # 注意事项
    missing_handling: str        # 缺失处理策略

# V1 核心指标字典
METRIC_DEFINITIONS = [
    # 增长类
    MetricDefinition(
        metric_id="revenue",
        name="营业收入",
        category="growth",
        formula="直接取值",
        required_facts=["营业收入"],
        unit="元",
        description="利润表营业收入科目",
        notes="注意区分合并口径与母公司口径",
        missing_handling="标记缺失，不估算"
    ),
    MetricDefinition(
        metric_id="revenue_yoy",
        name="营业收入同比增长率",
        category="growth",
        formula="(本期营业收入 - 上期营业收入) / 上期营业收入 * 100",
        required_facts=["营业收入"],
        unit="%",
        description="同比增速",
        notes="需要连续两年数据",
        missing_handling="若无上期数据则无法计算"
    ),
    # 盈利类
    MetricDefinition(
        metric_id="gross_margin",
        name="毛利率",
        category="profitability",
        formula="(营业收入 - 营业成本) / 营业收入 * 100",
        required_facts=["营业收入", "营业成本"],
        unit="%",
        description="毛利占收入比例",
        notes="部分公司可能无营业成本披露，用主营业务成本替代",
        missing_handling="缺营业成本时标记无法计算"
    ),
    MetricDefinition(
        metric_id="net_margin",
        name="净利率",
        category="profitability",
        formula="净利润 / 营业收入 * 100",
        required_facts=["净利润", "营业收入"],
        unit="%",
        description="净利润占收入比例",
        notes="注意区分归母净利润与少数股东损益",
        missing_handling="缺净利润时标记无法计算"
    ),
    # 费用类
    MetricDefinition(
        metric_id="sales_expense_ratio",
        name="销售费用率",
        category="efficiency",
        formula="销售费用 / 营业收入 * 100",
        required_facts=["销售费用", "营业收入"],
        unit="%",
        description="销售费用占收入比例",
        notes="注意费用科目口径变化",
        missing_handling="缺销售费用时用0或标记"
    ),
    # 现金流类
    MetricDefinition(
        metric_id="operating_cash_flow_ratio",
        name="经营现金流率",
        category="efficiency",
        formula="经营活动现金流量净额 / 营业收入 * 100",
        required_facts=["经营活动现金流量净额", "营业收入"],
        unit="%",
        description="经营现金流与收入比",
        notes="与净利润差异大时需关注",
        missing_handling="缺现金流数据时标记"
    ),
    # 资本结构类
    MetricDefinition(
        metric_id="asset_liability_ratio",
        name="资产负债率",
        category="leverage",
        formula="负债总额 / 资产总额 * 100",
        required_facts=["负债总额", "资产总额"],
        unit="%",
        description="负债占资产比例",
        notes="需关注是否有优先股、永续债等",
        missing_handling="缺数据时无法计算"
    ),
]
```

### 2.5 Analytics Engine（分析引擎）

```python
from typing import List, Dict, Any
import pandas as pd

class AnalyticsEngine:
    """分析引擎"""
    
    def __init__(self, metric_definitions: List[MetricDefinition]):
        self.metric_definitions = {m.metric_id: m for m in metric_definitions}
    
    def calculate_metrics(
        self, 
        facts: List[Fact], 
        period: str
    ) -> Dict[str, Any]:
        """计算单个公司单个期间的所有指标"""
        results = {}
        facts_dict = {f.metric_id: f for f in facts if f.period == period}
        
        for metric_id, definition in self.metric_definitions.items():
            try:
                value = self._calculate_single_metric(definition, facts_dict)
                results[metric_id] = {
                    "value": value,
                    "formula": definition.formula,
                    "sources": self._get_sources(definition, facts_dict)
                }
            except Exception as e:
                results[metric_id] = {
                    "value": None,
                    "error": str(e)
                }
        
        return results
    
    def peer_comparison(
        self,
        target_metrics: Dict[str, Any],
        peer_metrics_list: List[Dict[str, Any]],
        metric_ids: List[str]
    ) -> Dict[str, Any]:
        """同行对比分析"""
        comparison = {}
        
        for metric_id in metric_ids:
            # 收集同行数值
            peer_values = [
                pm.get(metric_id, {}).get("value") 
                for pm in peer_metrics_list
                if pm.get(metric_id, {}).get("value") is not None
            ]
            
            if not peer_values:
                comparison[metric_id] = {"error": "无同行数据"}
                continue
            
            target_value = target_metrics.get(metric_id, {}).get("value")
            
            # 计算统计量
            sorted_values = sorted(peer_values)
            comparison[metric_id] = {
                "target_value": target_value,
                "peer_mean": sum(peer_values) / len(peer_values),
                "peer_median": sorted_values[len(sorted_values) // 2],
                "peer_max": max(peer_values),
                "peer_min": min(peer_values),
                "rank": self._get_rank(target_value, peer_values) if target_value else None,
                "percentile": self._get_percentile(target_value, peer_values) if target_value else None
            }
        
        return comparison
    
    def detect_anomalies(
        self,
        facts: List[Fact],
        metrics: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """异常检测"""
        anomalies = []
        
        # 1. 单位错位检测
        anomalies.extend(self._detect_unit_mismatch(facts))
        
        # 2. 同比极端变化检测
        anomalies.extend(self._detect_extreme_changes(facts))
        
        # 3. 勾稽关系检测
        anomalies.extend(self._detect_accounting_issues(facts, metrics))
        
        return anomalies
```

### 2.6 Report Engine（报告引擎）

```python
from typing import List, Dict, Any
from dataclasses import dataclass

@dataclass
class ReportContext:
    """报告上下文"""
    project: Project
    company: Company
    peers: List[Company]
    documents: List[Document]
    facts: List[Fact]
    evidences: List[Evidence]
    metrics: Dict[str, Any]
    peer_comparison: Dict[str, Any]
    anomalies: List[Dict]

class ReportEngine:
    """报告引擎"""
    
    def __init__(self, llm_client):
        self.llm_client = llm_client
    
    def generate_report(self, context: ReportContext) -> Report:
        """生成完整报告"""
        report = Report(project_id=context.project.id)
        sections = []
        
        # 1. 执行摘要
        sections.append(self._generate_summary(context))
        
        # 2. 公司概览
        sections.append(self._generate_overview(context))
        
        # 3. 财务概览
        sections.append(self._generate_financial_overview(context))
        
        # 4. 同行对比
        sections.append(self._generate_peer_comparison(context))
        
        # 5. 风险与会计政策
        sections.append(self._generate_risk_section(context))
        
        # 6. 附录
        sections.append(self._generate_appendix(context))
        
        report.sections = sections
        return report
    
    def _generate_summary(self, context: ReportContext) -> ReportSection:
        """生成执行摘要"""
        # 收集关键事实和证据
        key_facts = self._select_key_facts(context.facts)
        key_evidences = self._select_key_evidences(context.evidences)
        
        # LLM生成摘要（只做写作，不做推理）
        prompt = self._build_summary_prompt(key_facts, key_evidences)
        summary_content = self.llm_client.generate(prompt)
        
        # 校验：确保所有数字都有来源
        self._validate_facts_in_text(summary_content, key_facts)
        
        return ReportSection(
            section_type="summary",
            content=summary_content,
            fact_ids=[f.id for f in key_facts],
            evidence_ids=[e.id for e in key_evidences]
        )
    
    def _validate_facts_in_text(self, text: str, facts: List[Fact]):
        """校验文本中的数字是否有来源"""
        import re
        numbers = re.findall(r'\d+\.?\d*', text)
        # 验证每个数字都能在facts中找到
        # ...
        pass
```

### 2.7 LLM 客户端（DeepSeek）

DeepSeek 是国产大模型，具有高性价比和优秀的中文理解能力，非常适合财务报告生成场景。

#### 2.7.1 客户端配置

```python
import os
from openai import OpenAI
from typing import Optional, List, Dict, Any

class DeepSeekClient:
    """DeepSeek LLM 客户端"""
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: str = "https://api.deepseek.com",
        model: str = "deepseek-chat"
    ):
        self.api_key = api_key or os.getenv("DEEPSEEK_API_KEY")
        self.base_url = base_url
        self.model = model
        
        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url
        )
    
    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.3,
        max_tokens: int = 4096
    ) -> str:
        """生成文本"""
        messages = []
        
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        
        messages.append({"role": "user", "content": prompt})
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens
        )
        
        return response.choices[0].message.content
    
    def generate_with_context(
        self,
        prompt: str,
        facts: List[Dict[str, Any]],
        evidences: List[Dict[str, Any]],
        system_prompt: Optional[str] = None
    ) -> str:
        """基于事实和证据生成文本（防止幻觉）"""
        
        # 构建约束性系统提示
        constraint_prompt = """你是一个专业的财务分析师，负责撰写财务分析报告。

**重要约束**：
1. 你只能使用提供的【事实数据】和【证据文本】来撰写报告
2. 所有数字必须来自【事实数据】，禁止编造或估算任何数字
3. 每个关键论断必须有【证据文本】支撑
4. 如果某些信息缺失，请明确标注"数据缺失"而非猜测
5. 保持客观、专业的分析风格

【事实数据】：
{facts_text}

【证据文本】：
{evidences_text}

请根据以上信息，完成用户要求的分析任务。"""
        
        # 格式化事实数据
        facts_text = "\n".join([
            f"- {f['name']}: {f['value']} {f.get('unit', '')} (来源: {f.get('source', '年报')})"
            for f in facts
        ])
        
        # 格式化证据文本
        evidences_text = "\n".join([
            f"- [{e['section']}] {e['text'][:200]}..."
            for e in evidences[:10]  # 限制证据数量
        ])
        
        full_system_prompt = constraint_prompt.format(
            facts_text=facts_text,
            evidences_text=evidences_text
        )
        
        return self.generate(
            prompt=prompt,
            system_prompt=full_system_prompt,
            temperature=0.3  # 较低温度，减少创意性，提高准确性
        )


# 使用示例
llm_client = DeepSeekClient(
    model="deepseek-chat"  # 或 "deepseek-reasoner" 用于复杂推理
)

# 生成摘要
summary = llm_client.generate_with_context(
    prompt="请根据提供的财务数据，撰写一份执行摘要（3-5条要点）",
    facts=facts_list,
    evidences=evidences_list
)
```

#### 2.7.2 模型选择

| 模型 | 适用场景 | 特点 |
|------|----------|------|
| `deepseek-chat` | 报告生成、摘要撰写 | 通用对话模型，响应快，成本低 |
| `deepseek-reasoner` | 复杂分析、推理判断 | 推理能力强，适合深度分析 |

#### 2.7.3 环境配置

```bash
# .env 文件
DEEPSEEK_API_KEY=sk-xxxxxxxxxxxxxxxx
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat
```

#### 2.7.4 成本估算

| 操作 | 预估Token数 | 单次成本（约） |
|------|-------------|----------------|
| 执行摘要生成 | 2000-4000 | ¥0.01-0.02 |
| 同行对比分析 | 3000-6000 | ¥0.02-0.04 |
| 风险分析段落 | 2000-4000 | ¥0.01-0.02 |
| 完整报告生成 | 15000-30000 | ¥0.1-0.2 |

> DeepSeek 价格参考：输入 ¥0.5/M tokens，输出 ¥2/M tokens（以官方为准）

### 2.8 Exporter（导出器）

```python
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

class WordExporter:
    """Word导出器"""
    
    def export(self, report: Report, output_path: str):
        """导出报告为Word文档"""
        doc = Document()
        
        # 添加标题
        doc.add_heading(report.project.name, 0)
        
        # 添加各章节
        for section in report.sections:
            self._add_section(doc, section)
        
        # 添加附录
        self._add_appendix(doc, report)
        
        # 添加免责声明
        self._add_disclaimer(doc)
        
        doc.save(output_path)
    
    def _add_section(self, doc: Document, section: ReportSection):
        """添加章节"""
        # 添加章节标题
        doc.add_heading(self._get_section_title(section.section_type), level=1)
        
        # 添加内容
        for paragraph in section.content.split('\n'):
            p = doc.add_paragraph(paragraph)
            
            # 添加引用脚注
            if section.evidence_ids:
                self._add_footnotes(p, section.evidence_ids)
    
    def _add_appendix(self, doc: Document, report: Report):
        """添加附录"""
        doc.add_heading("附录", level=1)
        
        # A. 指标定义
        doc.add_heading("A. 指标定义与计算公式", level=2)
        # ...
        
        # B. 数据来源清单
        doc.add_heading("B. 数据来源清单", level=2)
        # ...
    
    def _add_disclaimer(self, doc: Document):
        """添加免责声明"""
        doc.add_paragraph("")
        doc.add_paragraph("免责声明", style='Heading 2')
        disclaimer = """
        本报告仅供研究参考，不构成任何投资建议。报告中的数据和结论均来源于公开披露信息，
        我们不对数据的准确性和完整性作任何保证。使用者应自行判断并承担相关风险。
        """
        p = doc.add_paragraph(disclaimer)
        p.style = 'Quote'
```

---

## 3. API 设计

### 3.1 核心 API 列表

| 模块 | API | 方法 | 描述 |
|------|-----|------|------|
| 项目 | `/api/projects` | POST | 创建项目 |
| 项目 | `/api/projects/{id}` | GET | 获取项目详情 |
| 项目 | `/api/projects/{id}` | PUT | 更新项目 |
| 文档 | `/api/projects/{id}/documents` | GET | 获取项目文档列表 |
| 文档 | `/api/projects/{id}/documents/crawl` | POST | 触发文档抓取 |
| 文档 | `/api/documents/{id}/parse` | POST | 触发文档解析 |
| 报告 | `/api/projects/{id}/report` | GET | 获取报告 |
| 报告 | `/api/projects/{id}/report/generate` | POST | 生成报告 |
| 报告 | `/api/reports/{id}/sections/{section_id}` | PUT | 更新章节 |
| 报告 | `/api/reports/{id}/sections/{section_id}/lock` | POST | 锁定章节 |
| 导出 | `/api/reports/{id}/export/word` | GET | 导出Word |

### 3.2 API 详细设计

```yaml
# 项目创建
POST /api/projects
Request:
  {
    "name": "XX公司年报分析",
    "target_company_code": "600000",
    "year_start": 2021,
    "year_end": 2024,
    "peer_company_codes": ["600001", "600002", "600003"],
    "focus_points": ["盈利能力", "现金流"]
  }
Response:
  {
    "id": "proj_123",
    "status": "created",
    "created_at": "2026-02-13T10:00:00Z"
  }

# 触发文档抓取
POST /api/projects/{id}/documents/crawl
Request:
  {
    "sources": ["SSE", "CNINFO"]
  }
Response:
  {
    "task_id": "task_456",
    "status": "pending"
  }

# 生成报告
POST /api/projects/{id}/report/generate
Request:
  {
    "template": "standard"
  }
Response:
  {
    "report_id": "report_789",
    "status": "generating",
    "estimated_time": 120
  }
```

---

## 4. 数据库设计

### 4.1 ER 图

```
┌─────────────┐       ┌─────────────┐       ┌─────────────┐
│  Company    │       │   Project   │       │   Report    │
├─────────────┤       ├─────────────┤       ├─────────────┤
│ id          │◀──────│ target_co   │       │ id          │
│ code        │       │ id          │──────▶│ project_id  │
│ name        │       │ name        │       │ version     │
│ exchange    │       │ year_start  │       │ status      │
│ industry    │       │ year_end    │       └─────────────┘
└─────────────┘       │ peer_ids    │              │
                      └─────────────┘              ▼
                            │              ┌─────────────┐
                            ▼              │ReportSection│
                      ┌─────────────┐      ├─────────────┤
                      │  Document   │      │ id          │
                      ├─────────────┤      │ report_id   │
                      │ id          │      │ section_type│
                      │ company_id  │      │ content     │
                      │ period      │      │ is_locked   │
                      │ source      │      │ fact_ids    │
                      │ file_path   │      │ evidence_ids│
                      └─────────────┘      └─────────────┘
                            │
              ┌─────────────┴─────────────┐
              ▼                           ▼
      ┌─────────────┐             ┌─────────────┐
      │    Fact     │             │  Evidence   │
      ├─────────────┤             ├─────────────┤
      │ id          │             │ id          │
      │ document_id │             │ document_id │
      │ period      │             │ page_number │
      │ metric_id   │             │ section     │
      │ value       │             │ text        │
      │ source_page │             │ keywords    │
      │ confidence  │             └─────────────┘
      └─────────────┘
```

### 4.2 索引设计

```sql
-- Company 表
CREATE INDEX idx_company_code ON companies(code);

-- Document 表
CREATE INDEX idx_document_company_period ON documents(company_id, report_period);
CREATE INDEX idx_document_source ON documents(source);

-- Fact 表
CREATE INDEX idx_fact_company_period ON facts(company_id, period);
CREATE INDEX idx_fact_metric ON facts(metric_id);
CREATE INDEX idx_fact_document ON facts(document_id);

-- Evidence 表
CREATE INDEX idx_evidence_document ON evidences(document_id);
CREATE INDEX idx_evidence_section ON evidences(section);

-- 全文检索索引 (PostgreSQL)
CREATE INDEX idx_evidence_text ON evidences USING gin(to_tsvector('chinese', text));
```

---

## 5. 安全设计

### 5.1 认证与授权

```python
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

async def get_current_user(token: str = Depends(oauth2_scheme)):
    """获取当前用户"""
    # 验证JWT Token
    user = verify_token(token)
    if not user:
        raise HTTPException(status_code=401, detail="无效的认证凭据")
    return user

async def check_project_access(
    project_id: str, 
    user: User = Depends(get_current_user)
):
    """检查项目访问权限"""
    member = await get_project_member(project_id, user.id)
    if not member:
        raise HTTPException(status_code=403, detail="无权访问该项目")
    return member
```

### 5.2 数据加密

```python
from cryptography.fernet import Fernet

class DataEncryption:
    """数据加密服务"""
    
    def __init__(self, key: bytes):
        self.fernet = Fernet(key)
    
    def encrypt(self, data: str) -> str:
        """加密"""
        return self.fernet.encrypt(data.encode()).decode()
    
    def decrypt(self, encrypted: str) -> str:
        """解密"""
        return self.fernet.decrypt(encrypted.encode()).decode()

# 敏感字段加密存储
class SecureField:
    """安全字段"""
    
    def __init__(self, encryption: DataEncryption):
        self.encryption = encryption
    
    def __get__(self, obj, objtype=None):
        if obj is None:
            return self
        encrypted = obj.__dict__.get(self.name)
        return self.encryption.decrypt(encrypted) if encrypted else None
    
    def __set__(self, obj, value):
        encrypted = self.encryption.encrypt(value) if value else None
        obj.__dict__[self.name] = encrypted
```

### 5.3 审计日志

```python
from functools import wraps

def audit_log(action: str):
    """审计日志装饰器"""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # 执行前记录
            user = kwargs.get('current_user')
            project_id = kwargs.get('project_id')
            
            result = await func(*args, **kwargs)
            
            # 记录审计日志
            await create_change_log(
                project_id=project_id,
                user_id=user.id if user else None,
                action=action,
                details=kwargs
            )
            
            return result
        return wrapper
    return decorator

# 使用示例
@audit_log("report_update")
async def update_report_section(section_id: str, content: str, current_user: User):
    # ...
    pass
```

---

## 6. 部署架构

### 6.1 部署架构图

```
┌─────────────────────────────────────────────────────────────────┐
│                         负载均衡 (Nginx)                         │
└─────────────────────────────────────────────────────────────────┘
                                │
        ┌───────────────────────┼───────────────────────┐
        ▼                       ▼                       ▼
┌───────────────┐       ┌───────────────┐       ┌───────────────┐
│   API Server  │       │   API Server  │       │   API Server  │
│   (FastAPI)   │       │   (FastAPI)   │       │   (FastAPI)   │
└───────────────┘       └───────────────┘       └───────────────┘
        │                       │                       │
        └───────────────────────┼───────────────────────┘
                                │
        ┌───────────────────────┼───────────────────────┐
        ▼                       ▼                       ▼
┌───────────────┐       ┌───────────────┐       ┌───────────────┐
│   PostgreSQL  │       │     Redis     │       │    MinIO      │
│   (主从复制)   │       │   (集群)      │       │   (对象存储)   │
└───────────────┘       └───────────────┘       └───────────────┘

                                │
                                ▼
                       ┌───────────────┐
                       │ Elasticsearch │
                       │   (全文检索)   │
                       └───────────────┘
```

### 6.2 容器化配置

```yaml
# docker-compose.yml
version: '3.8'

services:
  api:
    build: ./api
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:pass@postgres:5432/financial_report
      - REDIS_URL=redis://redis:6379
      - MINIO_URL=http://minio:9000
      - DEEPSEEK_API_KEY=${DEEPSEEK_API_KEY}
      - DEEPSEEK_BASE_URL=https://api.deepseek.com
      - DEEPSEEK_MODEL=deepseek-chat
    depends_on:
      - postgres
      - redis
      - minio
  
  worker:
    build: ./api
    command: celery -A tasks worker -l info
    environment:
      - DATABASE_URL=postgresql://user:pass@postgres:5432/financial_report
      - REDIS_URL=redis://redis:6379
      - DEEPSEEK_API_KEY=${DEEPSEEK_API_KEY}
      - DEEPSEEK_BASE_URL=https://api.deepseek.com
      - DEEPSEEK_MODEL=deepseek-chat
    depends_on:
      - postgres
      - redis
  
  postgres:
    image: postgres:15
    volumes:
      - postgres_data:/var/lib/postgresql/data
    environment:
      - POSTGRES_DB=financial_report
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=pass
  
  redis:
    image: redis:7
    volumes:
      - redis_data:/data
  
  minio:
    image: minio/minio
    command: server /data --console-address ":9001"
    volumes:
      - minio_data:/data
    environment:
      - MINIO_ROOT_USER=minioadmin
      - MINIO_ROOT_PASSWORD=minioadmin

volumes:
  postgres_data:
  redis_data:
  minio_data:
```

---

## 7. 监控与告警

### 7.1 监控指标

| 类别 | 指标 | 说明 |
|------|------|------|
| 系统 | CPU/内存/磁盘使用率 | 基础资源监控 |
| 应用 | 请求QPS/响应时间/错误率 | API性能监控 |
| 任务 | 任务队列长度/处理时间/失败率 | Celery任务监控 |
| 业务 | 报告生成数/解析成功率/导出数 | 业务指标监控 |

### 7.2 告警规则

```yaml
# 告警规则配置
alerts:
  - name: high_error_rate
    condition: error_rate > 0.05
    duration: 5m
    severity: critical
    message: "API错误率超过5%"
  
  - name: slow_response
    condition: p99_latency > 5s
    duration: 10m
    severity: warning
    message: "API响应时间P99超过5秒"
  
  - name: task_failure
    condition: task_failure_rate > 0.1
    duration: 15m
    severity: critical
    message: "任务失败率超过10%"
```

---

## 8. 技术风险与对策

| 风险 | 影响 | 对策 |
|------|------|------|
| PDF解析质量不稳定 | 数据准确性受影响 | 多解析引擎备份+置信度标注+人工校正入口 |
| 爬虫被封禁 | 数据获取中断 | 多源冗余+请求限速+代理池 |
| LLM幻觉 | 报告结论不可信 | 强约束生成+后处理校验+锁定机制 |
| 大文件存储成本高 | 运营成本增加 | 文件压缩+冷热分层+定期清理 |

---

## 修订历史

| 版本 | 日期 | 修订内容 | 作者 |
|------|------|----------|------|
| V1.0 | 2026-02-13 | 初始版本 | - |
