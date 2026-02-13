"""
数据源适配器
"""
import os
import hashlib
from abc import ABC, abstractmethod
from typing import List, Optional
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import httpx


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

    def __init__(self):
        self.client = httpx.AsyncClient(timeout=30.0, follow_redirects=True)

    async def close(self):
        """关闭客户端"""
        await self.client.aclose()

    @property
    @abstractmethod
    def source_name(self) -> str:
        """数据源名称"""
        pass

    @abstractmethod
    async def search_reports(
        self,
        company_code: str,
        year: int,
        report_type: str = "annual"
    ) -> List[DocumentMetadata]:
        """搜索报告列表"""
        pass

    async def download_report(
        self,
        metadata: DocumentMetadata,
        save_dir: str
    ) -> DownloadResult:
        """下载报告"""
        try:
            os.makedirs(save_dir, exist_ok=True)

            # 下载文件
            response = await self.client.get(metadata.source_url)
            response.raise_for_status()

            # 计算文件哈希
            file_hash = hashlib.sha256(response.content).hexdigest()

            # 生成文件名
            filename = self._generate_filename(metadata)
            file_path = os.path.join(save_dir, filename)

            # 保存文件
            with open(file_path, "wb") as f:
                f.write(response.content)

            # 更新元数据
            metadata.file_hash = file_hash
            metadata.file_size = len(response.content)
            metadata.crawl_time = datetime.utcnow()

            return DownloadResult(
                success=True,
                file_path=file_path,
                metadata=metadata,
                error_message=None
            )
        except Exception as e:
            return DownloadResult(
                success=False,
                file_path=None,
                metadata=None,
                error_message=str(e)
            )

    def _generate_filename(self, metadata: DocumentMetadata) -> str:
        """生成文件名"""
        return f"{metadata.company_code}_{metadata.report_period}_{metadata.report_type}.pdf"

    def validate_source(self, url: str) -> bool:
        """验证URL是否属于该数据源"""
        return False


class SSEAdapter(BaseAdapter):
    """上交所适配器"""

    BASE_URL = "https://www.sse.com.cn"

    @property
    def source_name(self) -> str:
        return "SSE"

    async def search_reports(
        self,
        company_code: str,
        year: int,
        report_type: str = "annual"
    ) -> List[DocumentMetadata]:
        """搜索上交所报告列表"""
        # TODO: 实现上交所公告搜索逻辑
        # 这里需要实际解析上交所的公告页面
        return []

    def validate_source(self, url: str) -> bool:
        return "sse.com.cn" in url


class SZSEAdapter(BaseAdapter):
    """深交所适配器"""

    BASE_URL = "https://www.szse.cn"

    @property
    def source_name(self) -> str:
        return "SZSE"

    async def search_reports(
        self,
        company_code: str,
        year: int,
        report_type: str = "annual"
    ) -> List[DocumentMetadata]:
        """搜索深交所报告列表"""
        # TODO: 实现深交所公告搜索逻辑
        return []

    def validate_source(self, url: str) -> bool:
        return "szse.cn" in url


class CNINFOAdapter(BaseAdapter):
    """巨潮资讯适配器"""

    BASE_URL = "https://www.cninfo.com.cn"
    API_URL = "https://www.cninfo.com.cn/new/hisAnnouncement/query"

    @property
    def source_name(self) -> str:
        return "CNINFO"

    async def search_reports(
        self,
        company_code: str,
        year: int,
        report_type: str = "annual"
    ) -> List[DocumentMetadata]:
        """搜索巨潮资讯报告列表"""
        try:
            # 巨潮资讯 API 参数
            params = {
                "stock": f"{company_code},",
                "searchkey": "",
                "plate": "",
                "category": "",
                "trade": "",
                "column": "szse",  # szse 或 sse
                "columnTitle": "",
                "pageNum": 1,
                "pageSize": 30,
                "tabName": "fulltext",
                "sortName": "",
                "sortType": "",
                "limit": "",
                "showTitle": "",
            }

            response = await self.client.post(self.API_URL, json=params)
            response.raise_for_status()

            data = response.json()
            results = []

            if data.get("announcements"):
                for item in data["announcements"]:
                    # 解析公告日期和报告期
                    announcement_date = item.get("announcementTime", "")
                    announcement_title = item.get("announcementTitle", "")

                    # 提取报告期（从标题中解析，如"2024年年度报告"）
                    report_period = self._extract_period(announcement_title)

                    if report_period and str(year) in report_period:
                        metadata = DocumentMetadata(
                            company_code=company_code,
                            company_name=item.get("secName", company_code),
                            report_period=report_period,
                            report_type=report_type,
                            announce_date=datetime.fromisoformat(announcement_date.replace("T", " ")[:19]),
                            source_url=item.get("adjunctUrl", ""),
                        )
                        results.append(metadata)

            return results
        except Exception as e:
            print(f"搜索巨潮资讯报告失败: {e}")
            return []

    def _extract_period(self, title: str) -> Optional[str]:
        """从标题中提取报告期"""
        # 简单实现：提取年份
        import re
        match = re.search(r"(\d{4})年", title)
        return match.group(1) if match else None

    def validate_source(self, url: str) -> bool:
        return "cninfo.com.cn" in url


class AdapterFactory:
    """适配器工厂"""

    _adapters = {
        "SSE": SSEAdapter,
        "SZSE": SZSEAdapter,
        "CNINFO": CNINFOAdapter,
    }

    @classmethod
    def get_adapter(cls, source: str) -> Optional[BaseAdapter]:
        """获取适配器实例"""
        adapter_class = cls._adapters.get(source.upper())
        return adapter_class() if adapter_class else None

    @classmethod
    def get_all_adapters(cls) -> List[str]:
        """获取所有适配器名称"""
        return list(cls._adapters.keys())

    @classmethod
    def register_adapter(cls, name: str, adapter_class: type):
        """注册自定义适配器"""
        cls._adapters[name.upper()] = adapter_class