"""
同行对比 API
"""
from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.models.fact import Fact
from app.models.project import Project
from app.services.analytics.calculator import MetricsCalculator
from app.services.analytics.metrics import metric_registry

router = APIRouter()


@router.get("/project/{project_id}/comparison")
async def get_peer_comparison(
    project_id: str,
    db: AsyncSession = Depends(get_db),
):
    """获取同行对比数据"""
    # 获取项目信息
    project_result = await db.execute(select(Project).where(Project.id == project_id))
    project = project_result.scalar_one_or_none()

    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="项目不存在"
        )

    # 获取目标公司的数据
    target_facts_result = await db.execute(
        select(Fact).where(Fact.company_id == project.target_company_id)
    )
    target_facts = target_facts_result.scalars().all()

    # 获取同行公司的数据
    peer_facts = []
    peer_company_ids = project.peer_company_codes or []

    for peer_code in peer_company_ids:
        peer_facts_result = await db.execute(
            select(Fact).where(Fact.company_id == peer_code)
        )
        peer_facts.append(list(peer_facts_result.scalars().all()))

    # 计算目标公司指标
    calculator = MetricsCalculator(metric_registry)
    periods = sorted(set(f.period for f in target_facts))

    if not periods:
        return {"message": "暂无数据"}

    latest_period = periods[-1]
    target_metrics = calculator.calculate_metrics(target_facts, latest_period)

    # 计算同行指标
    peer_metrics_list = [calculator.calculate_metrics(facts, latest_period) for facts in peer_facts]

    # 获取所有指标ID
    metric_ids = list(metric_registry.get_all_metrics().keys())

    # 计算同行对比
    comparison = calculator.calculate_peer_comparison(
        target_metrics=target_metrics,
        peer_metrics_list=peer_metrics_list,
        metric_ids=metric_ids
    )

    # 异常检测
    anomalies = calculator.detect_anomalies(target_facts, target_metrics)

    return {
        "project_id": project_id,
        "period": latest_period,
        "target_metrics": target_metrics,
        "comparison": comparison,
        "anomalies": anomalies,
        "peer_count": len(peer_facts),
    }


@router.get("/project/{project_id}/trend")
async def get_trend_data(
    project_id: str,
    metric_ids: str = "revenue,net_margin,roe",
    db: AsyncSession = Depends(get_db),
):
    """获取趋势数据"""
    # 获取项目信息
    project_result = await db.execute(select(Project).where(Project.id == project_id))
    project = project_result.scalar_one_or_none()

    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="项目不存在"
        )

    # 获取目标公司的数据
    target_facts_result = await db.execute(
        select(Fact).where(Fact.company_id == project.target_company_id)
    )
    target_facts = target_facts_result.scalars().all()

    # 按期间分组
    periods = sorted(set(f.period for f in target_facts))
    calculator = MetricsCalculator(metric_registry)

    # 生成趋势数据
    trend_data = {}
    metric_id_list = metric_ids.split(",")

    for metric_id in metric_id_list:
        metric_data = {
            "metric_id": metric_id,
            "name": metric_registry.get_metric(metric_id).name if metric_registry.get_metric(metric_id) else metric_id,
            "unit": metric_registry.get_metric(metric_id).unit if metric_registry.get_metric(metric_id) else "",
            "data": [],
        }

        for period in periods:
            period_metrics = calculator.calculate_metrics(target_facts, period)
            metric_result = period_metrics.get(metric_id)

            metric_data["data"].append({
                "period": period,
                "value": metric_result.value if metric_result else None,
                "error": metric_result.error if metric_result else None,
            })

        trend_data[metric_id] = metric_data

    return {
        "project_id": project_id,
        "periods": periods,
        "trend_data": trend_data,
    }


@router.get("/project/{project_id}/anomalies")
async def get_anomalies(
    project_id: str,
    db: AsyncSession = Depends(get_db),
):
    """获取异常检测结果"""
    # 获取项目信息
    project_result = await db.execute(select(Project).where(Project.id == project_id))
    project = project_result.scalar_one_or_none()

    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="项目不存在"
        )

    # 获取目标公司的数据
    target_facts_result = await db.execute(
        select(Fact).where(Fact.company_id == project.target_company_id)
    )
    target_facts = target_facts_result.scalars().all()

    # 计算指标
    calculator = MetricsCalculator(metric_registry)
    periods = sorted(set(f.period for f in target_facts))

    if not periods:
        return {"anomalies": []}

    latest_period = periods[-1]
    metrics = calculator.calculate_metrics(target_facts, latest_period)

    # 异常检测
    anomalies = calculator.detect_anomalies(target_facts, metrics)

    return {
        "project_id": project_id,
        "period": latest_period,
        "anomalies": anomalies,
        "total": len(anomalies),
    }