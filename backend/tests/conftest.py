"""
Pytest 配置
"""
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.core.database import Base, get_db
from app.models import Company, Project, Document


# 测试数据库
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest.fixture
async def test_db():
    """创建测试数据库"""
    engine = create_async_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    async_session_maker = async_sessionmaker(
        engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async def override_get_db():
        async with async_session_maker() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db

    yield async_session_maker

    app.dependency_overrides.clear()


@pytest.fixture
async def client(test_db):
    """创建测试客户端"""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac


@pytest.fixture
async def test_company(test_db):
    """创建测试公司"""
    async with test_db() as session:
        company = Company(
            code="600000",
            name="测试公司",
            exchange="SSE",
        )
        session.add(company)
        await session.commit()
        await session.refresh(company)
        return company


@pytest.fixture
async def test_project(test_db, test_company):
    """创建测试项目"""
    async with test_db() as session:
        project = Project(
            name="测试项目",
            target_company_id=test_company.id,
            year_start=2021,
            year_end=2024,
            peer_company_codes=["600001", "600002"],
        )
        session.add(project)
        await session.commit()
        await session.refresh(project)
        return project