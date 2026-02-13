"""
指标定义模块
"""
from typing import List, Dict
from dataclasses import dataclass


@dataclass
class MetricDefinition:
    """指标定义"""
    metric_id: str
    name: str
    category: str
    formula: str
    required_facts: List[str]
    unit: str
    description: str
    notes: str
    missing_handling: str


class MetricRegistry:
    """指标注册表"""

    def __init__(self):
        self.metrics: Dict[str, MetricDefinition] = {}
        self._init_metrics()

    def _init_metrics(self):
        """初始化指标"""

        # === 增长类 ===
        self._add_metric(MetricDefinition(
            metric_id="revenue",
            name="营业收入",
            category="growth",
            formula="直接取值",
            required_facts=["营业收入"],
            unit="元",
            description="利润表营业收入科目",
            notes="注意区分合并口径与母公司口径",
            missing_handling="标记缺失，不估算",
        ))
        self._add_metric(MetricDefinition(
            metric_id="revenue_yoy",
            name="营业收入同比增长率",
            category="growth",
            formula="(本期营业收入 - 上期营业收入) / 上期营业收入 * 100",
            required_facts=["营业收入"],
            unit="%",
            description="同比增速",
            notes="需要连续两年数据",
            missing_handling="若无上期数据则无法计算",
        ))
        self._add_metric(MetricDefinition(
            metric_id="revenue_cagr_2y",
            name="营业收入两年CAGR",
            category="growth",
            formula="(本期营业收入 / 两年前营业收入) ** (1/2) - 1",
            required_facts=["营业收入"],
            unit="%",
            description="两年复合增长率",
            notes="需要连续三年数据",
            missing_handling="若无三年数据则无法计算",
        ))

        # === 盈利类 ===
        self._add_metric(MetricDefinition(
            metric_id="gross_margin",
            name="毛利率",
            category="profitability",
            formula="(营业收入 - 营业成本) / 营业收入 * 100",
            required_facts=["营业收入", "营业成本"],
            unit="%",
            description="毛利占收入比例",
            notes="部分公司可能无营业成本披露，用主营业务成本替代",
            missing_handling="缺营业成本时标记无法计算",
        ))
        self._add_metric(MetricDefinition(
            metric_id="operating_margin",
            name="营业利润率",
            category="profitability",
            formula="营业利润 / 营业收入 * 100",
            required_facts=["营业利润", "营业收入"],
            unit="%",
            description="营业利润占收入比例",
            notes="营业利润可能包含投资收益等",
            missing_handling="缺营业利润时标记无法计算",
        ))
        self._add_metric(MetricDefinition(
            metric_id="net_margin",
            name="净利率",
            category="profitability",
            formula="净利润 / 营业收入 * 100",
            required_facts=["净利润", "营业收入"],
            unit="%",
            description="净利润占收入比例",
            notes="注意区分归母净利润与少数股东损益",
            missing_handling="缺净利润时标记无法计算",
        ))
        self._add_metric(MetricDefinition(
            metric_id="roe",
            name="净资产收益率",
            category="profitability",
            formula="净利润 / 所有者权益总额 * 100",
            required_facts=["净利润", "所有者权益总额"],
            unit="%",
            description="净利润占净资产比例",
            notes="建议使用归母净利润和归属于母公司股东权益",
            missing_handling="缺数据时无法计算",
        ))
        self._add_metric(MetricDefinition(
            metric_id="roa",
            name="总资产收益率",
            category="profitability",
            formula="净利润 / 资产总额 * 100",
            required_facts=["净利润", "资产总额"],
            unit="%",
            description="净利润占总资产比例",
            notes="反映资产利用效率",
            missing_handling="缺数据时无法计算",
        ))

        # === 费用类 ===
        self._add_metric(MetricDefinition(
            metric_id="sales_expense_ratio",
            name="销售费用率",
            category="efficiency",
            formula="销售费用 / 营业收入 * 100",
            required_facts=["销售费用", "营业收入"],
            unit="%",
            description="销售费用占收入比例",
            notes="注意费用科目口径变化",
            missing_handling="缺销售费用时用0或标记",
        ))
        self._add_metric(MetricDefinition(
            metric_id="admin_expense_ratio",
            name="管理费用率",
            category="efficiency",
            formula="管理费用 / 营业收入 * 100",
            required_facts=["管理费用", "营业收入"],
            unit="%",
            description="管理费用占收入比例",
            notes="注意费用科目口径变化",
            missing_handling="缺管理费用时用0或标记",
        ))
        self._add_metric(MetricDefinition(
            metric_id="rd_expense_ratio",
            name="研发费用率",
            category="efficiency",
            formula="研发费用 / 营业收入 * 100",
            required_facts=["研发费用", "营业收入"],
            unit="%",
            description="研发费用占收入比例",
            notes="反映创新投入",
            missing_handling="缺研发费用时用0或标记",
        ))
        self._add_metric(MetricDefinition(
            metric_id="finance_expense_ratio",
            name="财务费用率",
            category="efficiency",
            formula="财务费用 / 营业收入 * 100",
            required_facts=["财务费用", "营业收入"],
            unit="%",
            description="财务费用占收入比例",
            notes="注意利息收入的影响",
            missing_handling="缺财务费用时用0或标记",
        ))

        # === 现金流类 ===
        self._add_metric(MetricDefinition(
            metric_id="operating_cash_flow",
            name="经营活动现金流量净额",
            category="cash_flow",
            formula="直接取值",
            required_facts=["经营活动现金流量净额"],
            unit="元",
            description="经营活动产生的现金流量净额",
            notes="注意与净利润的差异",
            missing_handling="标记缺失",
        ))
        self._add_metric(MetricDefinition(
            metric_id="operating_cash_flow_ratio",
            name="经营现金流率",
            category="cash_flow",
            formula="经营活动现金流量净额 / 营业收入 * 100",
            required_facts=["经营活动现金流量净额", "营业收入"],
            unit="%",
            description="经营现金流与收入比",
            notes="与净利润差异大时需关注",
            missing_handling="缺现金流数据时标记",
        ))
        self._add_metric(MetricDefinition(
            metric_id="cash_to_profit_ratio",
            name="现金利润比",
            category="cash_flow",
            formula="经营活动现金流量净额 / 净利润",
            required_facts=["经营活动现金流量净额", "净利润"],
            unit="倍",
            description="经营现金流与净利润比值",
            notes="大于1通常较好，小于1需关注",
            missing_handling="缺数据时无法计算",
        ))

        # === 资本结构类 ===
        self._add_metric(MetricDefinition(
            metric_id="asset_liability_ratio",
            name="资产负债率",
            category="leverage",
            formula="负债总额 / 资产总额 * 100",
            required_facts=["负债总额", "资产总额"],
            unit="%",
            description="负债占资产比例",
            notes="需关注是否有优先股、永续债等",
            missing_handling="缺数据时无法计算",
        ))
        self._add_metric(MetricDefinition(
            metric_id="equity_ratio",
            name="权益比率",
            category="leverage",
            formula="所有者权益总额 / 资产总额 * 100",
            required_facts=["所有者权益总额", "资产总额"],
            unit="%",
            description="权益占资产比例",
            notes="与资产负债率互补",
            missing_handling="缺数据时无法计算",
        ))
        self._add_metric(MetricDefinition(
            metric_id="current_ratio",
            name="流动比率",
            category="leverage",
            formula="流动资产合计 / 流动负债合计",
            required_facts=["流动资产合计", "流动负债合计"],
            unit="倍",
            description="流动资产与流动负债比值",
            notes="反映短期偿债能力",
            missing_handling="缺数据时无法计算",
        ))

    def _add_metric(self, metric: MetricDefinition):
        """添加指标"""
        self.metrics[metric.metric_id] = metric

    def get_metric(self, metric_id: str) -> MetricDefinition:
        """获取指标定义"""
        return self.metrics.get(metric_id)

    def get_all_metrics(self) -> Dict[str, MetricDefinition]:
        """获取所有指标"""
        return self.metrics

    def get_metrics_by_category(self, category: str) -> List[MetricDefinition]:
        """按分类获取指标"""
        return [m for m in self.metrics.values() if m.category == category]


# 全局实例
metric_registry = MetricRegistry()