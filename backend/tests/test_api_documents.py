"""
文档 API 测试
"""
import pytest


@pytest.mark.asyncio
async def test_list_project_documents(client, test_project):
    """测试获取项目文档列表"""
    response = await client.get(f"/api/v1/documents/project/{test_project.id}")
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data


@pytest.mark.asyncio
async def test_get_document_not_found(client):
    """测试获取不存在的文档"""
    response = await client.get("/api/v1/documents/nonexistent-id")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_preview_document_not_found(client):
    """测试预览不存在的文档"""
    response = await client.get("/api/v1/documents/nonexistent-id/preview")
    assert response.status_code == 404