"""
API v1 路由
"""
from fastapi import APIRouter

from app.api.v1.endpoints import projects, documents, reports, comparison

api_router = APIRouter()

api_router.include_router(projects.router, prefix="/projects", tags=["projects"])
api_router.include_router(documents.router, prefix="/documents", tags=["documents"])
api_router.include_router(reports.router, prefix="/reports", tags=["reports"])
api_router.include_router(comparison.router, prefix="/comparison", tags=["comparison"])