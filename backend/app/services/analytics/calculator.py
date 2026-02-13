"""
指标计算引擎
"""
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
import math

from app.services.analytics.metrics import MetricRegistry, MetricDefinition
from app.models.fact import Fact


@dataclass
class MetricResult:
    """指标计算结果"""
    metric_id: str
    value: Optional[float]
    formula: str
    sources: List[str]
    error: Optional[str] = None


class MetricsCalculator:
    """指标计算引擎"""

    def __init__(self, metric_registry: Optional[MetricRegistry] = None):
        self.metric_registry = metric_registry or MetricRegistry()

    def calculate_metrics(
        self,
        facts: List[Fact],
        period: str
    ) -> Dict[str, MetricResult]:
        """计算单个公司单个期间的所有指标"""
        results = {}

        # 按期间过滤 facts
        period_facts = {f.metric_id: f for f in facts if f.period == period}

        for metric_id, metric_def in self.metric_registry.get_all_metrics().items():
            result = self._calculate_single_metric(
                metric_def=metric_def,
                facts_dict=period_facts,
                period=period
            )
            results[metric_id] = result

        return results

    def _calculate_single_metric(
        self,
        metric_def: MetricDefinition,
        facts_dict: Dict[str, Fact],
        period: str
    ) -> MetricResult:
        """计算单个指标"""
        try:
            # 检查所需科目是否齐全
            missing_facts = [
                name for name in metric_def.required_facts
                if name not in facts_dict
            ]

            if missing_facts:
                return MetricResult(
                    metric_id=metric_def.metric_id,
                    value=None,
                    formula=metric_def.formula,
                    sources=[],
                    error=f"缺失科目: {', '.join(missing_facts)}",
                )

            # 获取数值并统一单位
            values = {}
            for fact_name in metric_def.required_facts:
                fact = facts_dict[fact_name]
                # 转换为元（统一单位）
                values[fact_name] = self._convert_to_yuan(fact.value, fact.unit)

            # 根据公式计算
            value = self._evaluate_formula(
                formula=metric_def.formula,
                values=values
            )

            # 获取来源
            sources = [
                f"{facts_dict[name].source_page}页"
                for name in metric_def.required_facts
            ]

            return MetricResult(
                metric_id=metric_def.metric_id,
                value=value,
                formula=metric_def.formula,
                sources=sources,
                error=None,
            )

        except Exception as e:
            return MetricResult(
                metric_id=metric_def.metric_id,
                value=None,
                formula=metric_def.formula,
                sources=[],
                error=str(e),
            )

    def _convert_to_yuan(self, value: float, unit: str) -> float:
        """转换为元"""
        if unit == "元":
            return value
        elif unit == "万元":
            return value * 10000
        elif unit == "亿元":
            return value * 100000000
        else:
            return value

    def _evaluate_formula(self, formula: str, values: Dict[str, float]) -> float:
        """评估公式"""
        # 处理特殊公式
        if formula == "直接取值":
            return list(values.values())[0]

        # 替换科目名称为数值
        expression = formula
        for name, value in values.items():
            expression = expression.replace(name, str(value))

        # 安全计算
        allowed_names = {
            '__builtins__': {},
            'abs': abs,
            'round': round,
            'pow': pow,
            'sqrt': math.sqrt,
        }
        allowed_names.update(values)

        try:
            result = eval(expression, allowed_names, values)
            return round(result, 2) if isinstance(result, float) else result
        except Exception as e:
            raise ValueError(f"公式计算失败: {e}")

    def calculate_peer_comparison(
        self,
        target_metrics: Dict[str, MetricResult],
        peer_metrics_list: List[Dict[str, MetricResult]],
        metric_ids: List[str]
    ) -> Dict[str, Dict[str, Any]]:
        """同行对比分析"""
        comparison = {}

        for metric_id in metric_ids:
            target_result = target_metrics.get(metric_id)

            if not target_result or target_result.value is None:
                comparison[metric_id] = {"error": "目标公司数据缺失"}
                continue

            # 收集同行数值
            peer_values = []
            for peer_metrics in peer_metrics_list:
                peer_result = peer_metrics.get(metric_id)
                if peer_result and peer_result.value is not None:
                    peer_values.append(peer_result.value)

            if not peer_values:
                comparison[metric_id] = {"error": "无同行数据"}
                continue

            # 计算统计量
            sorted_values = sorted(peer_values)
            n = len(sorted_values)

            comparison[metric_id] = {
                "target_value": target_result.value,
                "peer_mean": sum(peer_values) / n,
                "peer_median": sorted_values[n // 2] if n > 0 else None,
                "peer_max": max(peer_values),
                "peer_min": min(peer_values),
                "rank": self._get_rank(target_result.value, sorted_values),
                "percentile": self._get_percentile(target_result.value, sorted_values),
                "peer_count": n,
            }

        return comparison

    def _get_rank(self, value: float, sorted_values: List[float]) -> int:
        """获取排名（从大到小）"""
        rank = 1
        for v in sorted_values:
            if v > value:
                rank += 1
        return rank

    def _get_percentile(self, value: float, sorted_values: List[float]) -> float:
        """获取百分位数"""
        n = len(sorted_values)
        if n == 0:
            return 0

        count_smaller = sum(1 for v in sorted_values if v < value)
        return (count_smaller / n) * 100

    def detect_anomalies(
        self,
        facts: List[Fact],
        metrics: Dict[str, MetricResult]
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

    def _detect_unit_mismatch(self, facts: List[Fact]) -> List[Dict[str, Any]]:
        """检测单位错位"""
        anomalies = []

        # 按科目分组
        fact_groups = {}
        for fact in facts:
            if fact.metric_id not in fact_groups:
                fact_groups[fact.metric_id] = []
            fact_groups[fact.metric_id].append(fact)

        # 检查同一科目不同期间单位是否一致
        for metric_id, group_facts in fact_groups.items():
            units = set(f.unit for f in group_facts if f.unit)
            if len(units) > 1:
                anomalies.append({
                    "type": "unit_mismatch",
                    "metric_id": metric_id,
                    "units": list(units),
                    "message": f"{metric_id} 存在单位不一致: {', '.join(units)}",
                })

        return anomalies

    def _detect_extreme_changes(self, facts: List[Fact]) -> List[Dict[str, Any]]:
        """检测同比极端变化"""
        anomalies = []

        # 按科目和期间分组
        fact_dict = {}
        for fact in facts:
            key = f"{fact.metric_id}_{fact.period}"
            fact_dict[key] = fact

        # 检测营收、利润等关键指标的极端变化
        key_metrics = ["营业收入", "净利润", "营业利润"]
        threshold = 0.5  # 50% 变化阈值

        for metric_id in key_metrics:
            periods = sorted(set(f.period for f in facts if f.metric_id == metric_id))

            for i in range(1, len(periods)):
                prev_period = periods[i - 1]
                curr_period = periods[i]

                prev_key = f"{metric_id}_{prev_period}"
                curr_key = f"{metric_id}_{curr_period}"

                if prev_key in fact_dict and curr_key in fact_dict:
                    prev_fact = fact_dict[prev_key]
                    curr_fact = fact_dict[curr_key]

                    # 统一单位
                    prev_value = self._convert_to_yuan(prev_fact.value, prev_fact.unit)
                    curr_value = self._convert_to_yuan(curr_fact.value, curr_fact.unit)

                    if prev_value == 0:
                        continue

                    change_rate = abs((curr_value - prev_value) / prev_value)

                    if change_rate > threshold:
                        anomalies.append({
                            "type": "extreme_change",
                            "metric_id": metric_id,
                            "prev_period": prev_period,
                            "curr_period": curr_period,
                            "change_rate": round(change_rate * 100, 2),
                            "message": f"{metric_id} 从 {prev_period} 到 {curr_period} 变化 {change_rate * 100:.2f}%",
                        })

        return anomalies

    def _detect_accounting_issues(
        self,
        facts: List[Fact],
        metrics: Dict[str, MetricResult]
    ) -> List[Dict[str, Any]]:
        """检测勾稽关系异常"""
        anomalies = []

        # 利润与现金流趋势背离
        profit_metric = metrics.get("net_margin")
        cash_metric = metrics.get("operating_cash_flow_ratio")

        if profit_metric and cash_metric:
            if profit_metric.value is not None and cash_metric.value is not None:
                # 净利率为正但现金流率为负
                if profit_metric.value > 0 and cash_metric.value < -10:
                    anomalies.append({
                        "type": "accounting_issue",
                        "issue": "profit_cash_divergence",
                        "message": "净利率为正但经营现金流率为负，需关注",
                        "net_margin": profit_metric.value,
                        "cash_flow_ratio": cash_metric.value,
                    })

        return anomalies