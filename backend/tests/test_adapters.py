"""
适配器测试
"""
import pytest

from app.services.crawler.adapters import (
    AdapterFactory,
    SSEAdapter,
    SZSEAdapter,
    CNINFOAdapter,
)


@pytest.mark.asyncio
async def test_adapter_factory_get_sse():
    """测试获取 SSE 适配器"""
    adapter = AdapterFactory.get_adapter("SSE")
    assert adapter is not None
    assert adapter.source_name == "SSE"


@pytest.mark.asyncio
async def test_adapter_factory_get_szse():
    """测试获取 SZSE 适配器"""
    adapter = AdapterFactory.get_adapter("SZSE")
    assert adapter is not None
    assert adapter.source_name == "SZSE"


@pytest.mark.asyncio
async def test_adapter_factory_get_cninfo():
    """测试获取 CNINFO 适配器"""
    adapter = AdapterFactory.get_adapter("CNINFO")
    assert adapter is not None
    assert adapter.source_name == "CNINFO"


@pytest.mark.asyncio
async def test_adapter_factory_get_invalid():
    """测试获取无效适配器"""
    adapter = AdapterFactory.get_adapter("INVALID")
    assert adapter is None


@pytest.mark.asyncio
async def test_adapter_factory_get_all():
    """测试获取所有适配器"""
    adapters = AdapterFactory.get_all_adapters()
    assert len(adapters) == 3
    assert "SSE" in adapters
    assert "SZSE" in adapters
    assert "CNINFO" in adapters


@pytest.mark.asyncio
async def test_sse_adapter_validate_source():
    """测试 SSE 适配器 URL 验证"""
    adapter = SSEAdapter()
    assert adapter.validate_source("https://www.sse.com.cn/disclosure") is True
    assert adapter.validate_source("https://www.szse.cn/disclosure") is False


@pytest.mark.asyncio
async def test_szse_adapter_validate_source():
    """测试 SZSE 适配器 URL 验证"""
    adapter = SZSEAdapter()
    assert adapter.validate_source("https://www.szse.cn/disclosure") is True
    assert adapter.validate_source("https://www.sse.com.cn/disclosure") is False


@pytest.mark.asyncio
async def test_cninfo_adapter_validate_source():
    """测试 CNINFO 适配器 URL 验证"""
    adapter = CNINFOAdapter()
    assert adapter.validate_source("https://www.cninfo.com.cn/disclosure") is True
    assert adapter.validate_source("https://www.sse.com.cn/disclosure") is False