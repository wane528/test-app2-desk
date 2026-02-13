"""
报告生成引擎
"""
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from datetime import datetime

from app.services.analytics.calculator import MetricsCalculator
from app.services.analytics.metrics import metric_registry
from app.services.llm.client import DeepSeekClient


@dataclass
class ReportContext:
    """报告上下文"""
    project_id: str
    project_name: str
    target_company: Dict[str, Any]
    peer_companies: List[Dict[str, Any]]
    years: List[str]
    metrics: Dict[str, Any]
    comparison: Dict[str, Any]
    anomalies: List[Dict[str, Any]]
    evidences: List[Dict[str, Any]]


class ReportEngine:
    """报告生成引擎"""

    def __init__(self, llm_client: Optional[DeepSeekClient] = None):
        self.llm_client = llm_client or DeepSeekClient()

    def generate_report(self, context: ReportContext) -> Dict[str, Any]:
        """生成完整报告"""
        report = {
            "project_id": context.project_id,
            "project_name": context.project_name,
            "sections": [],
            "metadata": {
                "generated_at": datetime.utcnow().isoformat(),
                "target_company": context.target_company,
                "peer_count": len(context.peer_companies),
                "years": context.years,
            },
        }

        # 1. 执行摘要
        report["sections"].append(self._generate_summary_section(context))

        # 2. 公司概览
        report["sections"].append(self._generate_overview_section(context))

        # 3. 财务概览
        report["sections"].append(self._generate_financial_section(context))

        # 4. 同行对比
        report["sections"].append(self._generate_peer_comparison_section(context))

        # 5. 风险与会计政策
        report["sections"].append(self._generate_risk_section(context))

        # 6. 附录
        report["sections"].append(self._generate_appendix_section(context))

        return report

    def _generate_summary_section(self, context: ReportContext) -> Dict[str, Any]:
        """生成执行摘要"""
        # 收集关键指标
        key_metrics = {
            "revenue": context.metrics.get("revenue", {}),
            "revenue_yoy": context.metrics.get("revenue_yoy", {}),
            "net_margin": context.metrics.get("net_margin", {}),
            "roe": context.metrics.get("roe", {}),
            "operating_cash_flow": context.metrics.get("operating_cash_flow", {}),
        }

        # 同行对比摘要
        comparison_summary = {}
        for metric_id, comp_data in context.comparison.items():
            if metric_id in key_metrics:
                comparison_summary[metric_id] = {
                    "target_value": comp_data.get("target_value"),
                    "peer_mean": comp_data.get("peer_mean"),
                    "percentile": comp_data.get("percentile"),
                    "rank": comp_data.get("rank"),
                }

        # 生成摘要文本
        summary_text = self._generate_summary_text(context, key_metrics, comparison_summary)

        return {
            "section_type": "summary",
            "title": "执行摘要",
            "order": 1,
            "content": summary_text,
            "metrics": key_metrics,
            "comparison": comparison_summary,
        }

    def _generate_summary_text(
        self,
        context: ReportContext,
        metrics: Dict[str, Any],
        comparison: Dict[str, Any]
    ) -> str:
        """生成摘要文本"""
        company_name = context.target_company.get("name", "目标公司")
        years = context.years

        prompt = f"""作为财务分析师，请基于以下数据为公司生成一份简明的执行摘要（3-6条要点）。

公司名称：{company_name}
分析期间：{years[0]} - {years[-1]}

关键指标：
- 营业收入：{metrics.get('revenue', {}).get('value', 'N/A')} 元
- 营收同比增长：{metrics.get('revenue_yoy', {}).get('value', 'N/A')}%
- 净利率：{metrics.get('net_margin', {}).get('value', 'N/A')}%
- 净资产收益率：{metrics.get('roe', {}).get('value', 'N/A')}%

同行对比：
- 营收规模排名：第 {comparison.get('revenue', {}).get('rank', 'N/A')} 名 / {context.peer_companies or 0} 家同行
- 盈利能力排名：第 {comparison.get('net_margin', {}).get('rank', 'N/A')} 名

要求：
1. 每条要点控制在20-50字
2. 突出与同行的差异
3. 使用数据支撑结论
4. 语气客观专业

输出格式（直接输出要点，不要包含其他文字）：
1. [要点]
2. [要点]
3. [要点]
..."""

        try:
            response = self.llm_client.generate(
                prompt=prompt,
                model="deepseek-chat",
                max_tokens=500,
                temperature=0.3,
            )
            return response.strip()
        except Exception as e:
            # 降级：返回固定模板
            return f"""1. {company_name} 在分析期间营业收入为 {metrics.get('revenue', {}).get('value', 'N/A')} 元
2. 营收同比增长 {metrics.get('revenue_yoy', {}).get('value', 'N/A')}%
3. 净利率为 {metrics.get('net_margin', {}).get('value', 'N/A')}%
4. 在同行中排名第 {comparison.get('revenue', {}).get('rank', 'N/A')}"""

    def _generate_overview_section(self, context: ReportContext) -> Dict[str, Any]:
        """生成公司概览"""
        # 从 evidences 中提取公司信息
        company_info_evidences = [
            e for e in context.evidences
            if e.get("section") in ["MD&A", "SEGMENT"]
        ]

        return {
            "section_type": "overview",
            "title": "公司概览",
            "order": 2,
            "content": f"""<h3>基本情况</h3>
<p>公司代码：{context.target_company.get('code', 'N/A')}</p>
<p>行业：{context.target_company.get('industry', 'N/A')}</p>
<p>交易所：{context.target_company.get('exchange', 'N/A')}</p>

<h3>业务概述</h3>
<p>（待补充：从年报中提取业务描述）</p>

<h3>分部信息</h3>
<p>（待补充：从年报中提取分部信息）</p>""",
            "evidence_count": len(company_info_evidences),
        }

    def _generate_financial_section(self, context: ReportContext) -> Dict[str, Any]:
        """生成财务概览"""
        return {
            "section_type": "financial",
            "title": "财务概览",
            "order": 3,
            "content": f"""<h3>关键指标</h3>
<table>
  <tr>
    <th>指标</th>
    <th>数值</th>
    <th>说明</th>
  </tr>
  <tr>
    <td>营业收入</td>
    <td>{context.metrics.get('revenue', {}).get('value', 'N/A')} 元</td>
    <td>利润表营业收入科目</td>
  </tr>
  <tr>
    <td>净利润</td>
    <td>{context.metrics.get('net_margin', {}).get('value', 'N/A')} 元</td>
    <td>净利润占收入比例</td>
  </tr>
  <tr>
    <td>经营现金流</td>
    <td>{context.metrics.get('operating_cash_flow', {}).get('value', 'N/A')} 元</td>
    <td>经营活动产生的现金流量净额</td>
  </tr>
</table>

<h3>盈利能力</h3>
<p>毛利率：{context.metrics.get('gross_margin', {}).get('value', 'N/A')}%</p>
<p>净利率：{context.metrics.get('net_margin', {}).get('value', 'N/A')}%</p>
<p>净资产收益率：{context.metrics.get('roe', {}).get('value', 'N/A')}%</p>

<h3>运营效率</h3>
<p>销售费用率：{context.metrics.get('sales_expense_ratio', {}).get('value', 'N/A')}%</p>
<p>管理费用率：{context.metrics.get('admin_expense_ratio', {}).get('value', 'N/A')}%</p>
<p>研发费用率：{context.metrics.get('rd_expense_ratio', {}).get('value', 'N/A')}%</p>""",
            "metrics": context.metrics,
        }

    def _generate_peer_comparison_section(self, context: ReportContext) -> Dict[str, Any]:
        """生成同行对比"""
        comparison_rows = []
        for metric_id, comp_data in context.comparison.items():
            metric_def = metric_registry.get_metric(metric_id)
            if metric_def:
                comparison_rows.append({
                    "metric": metric_def.name,
                    "target": comp_data.get("target_value"),
                    "peer_mean": comp_data.get("peer_mean"),
                    "rank": comp_data.get("rank"),
                    "percentile": comp_data.get("percentile"),
                    "unit": metric_def.unit,
                })

        # 生成对比解读
        interpretation = self._generate_comparison_interpretation(context, comparison_rows)

        return {
            "section_type": "peer_comparison",
            "title": "同行对比",
            "order": 4,
            "content": f"""<h3>同行对比分析</h3>
<p>本次分析共对比 {context.peer_companies or 0} 家同行公司。</p>

<h4>关键指标对比</h4>
{self._render_comparison_table(comparison_rows)}

<h4>对比解读</h4>
<p>{interpretation}</p>""",
            "comparison_data": comparison_rows,
        }

    def _render_comparison_table(self, rows: List[Dict]) -> str:
        """渲染对比表格"""
        if not rows:
            return "<p>暂无对比数据</p>"

        table_html = """<table>
  <tr>
    <th>指标</th>
    <th>目标公司</th>
    <th>同行均值</th>
    <th>排名</th>
    <th>百分位</th>
  </tr>
"""
        for row in rows[:10]:  # 限制显示前10个指标
            table_html += f"""  <tr>
    <td>{row['metric']}</td>
    <td>{row['target']:.2f} {row['unit']}</td>
    <td>{row['peer_mean']:.2f} {row['unit']}</td>
    <td>第 {row['rank']} 名</td>
    <td>{row['percentile']:.1f}%</td>
  </tr>
"""
        table_html += "</table>"
        return table_html

    def _generate_comparison_interpretation(
        self,
        context: ReportContext,
        rows: List[Dict]
    ) -> str:
        """生成对比解读"""
        # 找出表现最好和最差的指标
        top_metrics = [r for r in rows if r.get("percentile", 0) >= 75]
        bottom_metrics = [r for r in rows if r.get("percentile", 100) <= 25]

        interpretation_parts = []

        if top_metrics:
            top_names = ", ".join([m["metric"] for m in top_metrics[:3]])
            interpretation_parts.append(
                f"公司在 {top_names} 等指标上表现优于同行，位于前25%。"
            )

        if bottom_metrics:
            bottom_names = ", ".join([m["metric"] for m in bottom_metrics[:3]])
            interpretation_parts.append(
                f"公司在 {bottom_names} 等指标上低于同行平均水平，需要关注。"
            )

        if not interpretation_parts:
            interpretation_parts.append(
                "公司各项指标与同行平均水平相当，无明显优势或劣势。"
            )

        return " ".join(interpretation_parts)

    def _generate_risk_section(self, context: ReportContext) -> Dict[str, Any]:
        """生成风险与会计政策"""
        risk_evidences = [
            e for e in context.evidences
            if e.get("section") in ["RISK", "ACCOUNTING"]
        ]

        risk_alerts = []
        for anomaly in context.anomalies:
            risk_alerts.append({
                "type": anomaly.get("type"),
                "message": anomaly.get("message"),
                "severity": "high" if anomaly.get("type") in ["unit_mismatch", "extreme_change"] else "medium",
            })

        return {
            "section_type": "risk",
            "title": "风险与会计政策要点",
            "order": 5,
            "content": f"""<h3>会计政策</h3>
<p>（待补充：从年报中提取关键会计政策）</p>

<h3>风险提示</h3>
<ul>
{"".join([f"<li>{a['message']}</li>" for a in risk_alerts]) or "<li>暂无重大风险提示</li>"}
</ul>

<h3>相关证据</h3>
<p>引用了 {len(risk_evidences)} 条文本证据。</p>""",
            "evidence_count": len(risk_evidences),
            "alerts": risk_alerts,
        }

    def _generate_appendix_section(self, context: ReportContext) -> Dict[str, Any]:
        """生成附录"""
        return {
            "section_type": "appendix",
            "title": "附录",
            "order": 6,
            "content": f"""<h3>A. 指标定义与计算公式</h3>
{self._render_metrics_definitions()}

<h3>B. 数据来源清单</h3>
{self._render_data_sources(context)}

<h3>C. 同行公司列表</h3>
<ul>
{"".join([f"<li>{c.get('name', c.get('code', 'N/A'))}</li>" for c in context.peer_companies]) or "<li>暂无同行数据</li>"}
</ul>""",
        }

    def _render_metrics_definitions(self) -> str:
        """渲染指标定义"""
        all_metrics = metric_registry.get_all_metrics()
        html = "<ul>"
        for metric_def in all_metrics.values():
            html += f"""
<li><strong>{metric_def.name} ({metric_def.metric_id})</strong>
  <ul>
    <li>公式：{metric_def.formula}</li>
    <li>单位：{metric_def.unit}</li>
    <li>说明：{metric_def.description}</li>
  </ul>
</li>"""
        html += "</ul>"
        return html

    def _render_data_sources(self, context: ReportContext) -> str:
        """渲染数据来源"""
        sources = {}
        for evidence in context.evidences:
            source = evidence.get("source", "未知")
            if source not in sources:
                sources[source] = 0
            sources[source] += 1

        if not sources:
            return "<p>暂无数据来源信息</p>"

        html = "<ul>"
        for source, count in sources.items():
            html += f"<li>{source}：{count} 条引用</li>"
        html += "</ul>"
        return html