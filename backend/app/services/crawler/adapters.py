"""
数据源适配器
"""
from abc import ABC, abstractmethod
from typing import List, Optional
from dataclasses import dataclass
from datetime import datetime


@dataclass
class DocumentMetadata:
    """文档元信息"""
    company_code: str
    company_name: str
    report_period: str
    report_type: str
    announce_date: datetime
    source_url: str
    file_hash: Optional[str] = None
    file_size: Optional[int] = None
    crawl_time: Optional[datetime] = None
    is_latest: bool = True


@dataclass
class DownloadResult:
    """下载结果"""
    success: bool
    file_path: Optional[str]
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
        return False


class AdapterFactory:
    """适配器工厂"""

    @classmethod
    def get_adapter(cls, source: str) -> Optional[BaseAdapter]:
        """获取适配器"""
        # TODO: 实现适配器注册
        return None

    @classmethod
    def get_all_adapters(cls) -> List[BaseAdapter]:
        """获取所有适配器"""
        # TODO: 返回所有已注册的适配器
        return []