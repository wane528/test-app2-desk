"""
项目 API 测试
"""
import pytest


@pytest.mark.asyncio
async def test_create_project(client, test_company):
    """测试创建项目"""
    response = await client.post(
        "/api/v1/projects",
        json={
            "name": "新测试项目",
            "target_company_code": "600000",
            "target_company_name": "测试公司",
            "year_start": 2021,
            "year_end": 2024,
            "peer_company_codes": ["600001"],
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "新测试项目"
    assert data["target_company_id"] is not None


@pytest.mark.asyncio
async def test_list_projects(client, test_project):
    """测试获取项目列表"""
    response = await client.get("/api/v1/projects")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 1
    assert len(data["items"]) >= 1


@pytest.mark.asyncio
async def test_get_project(client, test_project):
    """测试获取项目详情"""
    response = await client.get(f"/api/v1/projects/{test_project.id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == test_project.id
    assert data["name"] == test_project.name


@pytest.mark.asyncio
async def test_get_project_not_found(client):
    """测试获取不存在的项目"""
    response = await client.get("/api/v1/projects/nonexistent-id")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_update_project(client, test_project):
    """测试更新项目"""
    response = await client.put(
        f"/api/v1/projects/{test_project.id}",
        json={"name": "更新后的项目名称"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "更新后的项目名称"


@pytest.mark.asyncio
async def test_delete_project(client, test_project):
    """测试删除项目"""
    response = await client.delete(f"/api/v1/projects/{test_project.id}")
    assert response.status_code == 204

    # 验证删除
    response = await client.get(f"/api/v1/projects/{test_project.id}")
    assert response.status_code == 404