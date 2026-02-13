"""
科目映射规则
"""
from typing import Dict, List
from dataclasses import dataclass


@dataclass
class AccountMapping:
    """科目映射"""
    standard_name: str
    aliases: List[str]
    category: str  # balance_sheet / income / cash_flow
    priority: int  # 优先级，数字越小优先级越高


class AccountMappingRegistry:
    """科目映射注册表"""

    def __init__(self):
        self.mappings: Dict[str, AccountMapping] = {}
        self._init_mappings()

    def _init_mappings(self):
        """初始化科目映射"""

        # === 资产负债表 ===
        self._add_mapping(AccountMapping(
            standard_name="资产总额",
            aliases=["资产总计", "总资产", "资产合计"],
            category="balance_sheet",
            priority=1,
        ))
        self._add_mapping(AccountMapping(
            standard_name="负债总额",
            aliases=["负债合计", "总负债"],
            category="balance_sheet",
            priority=1,
        ))
        self._add_mapping(AccountMapping(
            standard_name="所有者权益总额",
            aliases=["股东权益合计", "所有者权益合计", "归属于母公司所有者权益合计"],
            category="balance_sheet",
            priority=1,
        ))
        self._add_mapping(AccountMapping(
            standard_name="流动资产合计",
            aliases=["流动资产"],
            category="balance_sheet",
            priority=2,
        ))
        self._add_mapping(AccountMapping(
            standard_name="非流动资产合计",
            aliases=["非流动资产"],
            category="balance_sheet",
            priority=2,
        ))
        self._add_mapping(AccountMapping(
            standard_name="货币资金",
            aliases=["现金及现金等价物", "货币资金及现金等价物"],
            category="balance_sheet",
            priority=3,
        ))
        self._add_mapping(AccountMapping(
            standard_name="应收账款",
            aliases=["应收账款净额", "应收账款合计"],
            category="balance_sheet",
            priority=3,
        ))
        self._add_mapping(AccountMapping(
            standard_name="存货",
            aliases=["存货净额", "存货合计"],
            category="balance_sheet",
            priority=3,
        ))

        # === 利润表 ===
        self._add_mapping(AccountMapping(
            standard_name="营业收入",
            aliases=["主营业务收入", "收入合计", "总收入"],
            category="income",
            priority=1,
        ))
        self._add_mapping(AccountMapping(
            standard_name="营业成本",
            aliases=["主营业务成本", "成本合计"],
            category="income",
            priority=1,
        ))
        self._add_mapping(AccountMapping(
            standard_name="营业利润",
            aliases=["营业利润总额"],
            category="income",
            priority=2,
        ))
        self._add_mapping(AccountMapping(
            standard_name="利润总额",
            aliases=["税前利润"],
            category="income",
            priority=1,
        ))
        self._add_mapping(AccountMapping(
            standard_name="净利润",
            aliases=["净收益", "净利润额"],
            category="income",
            priority=1,
        ))
        self._add_mapping(AccountMapping(
            standard_name="归属于母公司所有者的净利润",
            aliases=["归属于母公司股东的净利润", "归属于母公司所有者的净利润额"],
            category="income",
            priority=1,
        ))
        self._add_mapping(AccountMapping(
            standard_name="销售费用",
            aliases=["销售费用合计", "营业费用"],
            category="income",
            priority=3,
        ))
        self._add_mapping(AccountMapping(
            standard_name="管理费用",
            aliases=["管理费用合计"],
            category="income",
            priority=3,
        ))
        self._add_mapping(AccountMapping(
            standard_name="研发费用",
            aliases=["研究与开发费用", "R&D费用"],
            category="income",
            priority=3,
        ))
        self._add_mapping(AccountMapping(
            standard_name="财务费用",
            aliases=["财务费用合计"],
            category="income",
            priority=3,
        ))

        # === 现金流量表 ===
        self._add_mapping(AccountMapping(
            standard_name="经营活动现金流量净额",
            aliases=["经营活动产生的现金流量净额", "经营现金流净额"],
            category="cash_flow",
            priority=1,
        ))
        self._add_mapping(AccountMapping(
            standard_name="投资活动现金流量净额",
            aliases=["投资活动产生的现金流量净额"],
            category="cash_flow",
            priority=2,
        ))
        self._add_mapping(AccountMapping(
            standard_name="筹资活动现金流量净额",
            aliases=["筹资活动产生的现金流量净额"],
            category="cash_flow",
            priority=2,
        ))
        self._add_mapping(AccountMapping(
            standard_name="现金及现金等价物净增加额",
            aliases=["现金净增加额"],
            category="cash_flow",
            priority=1,
        ))

    def _add_mapping(self, mapping: AccountMapping):
        """添加映射"""
        for alias in mapping.aliases:
            self.mappings[alias] = mapping

    def match_account(self, account_name: str) -> str:
        """匹配科目名称"""
        account_name = account_name.strip()
        if account_name in self.mappings:
            return self.mappings[account_name].standard_name

        # 模糊匹配
        for alias, mapping in self.mappings.items():
            if alias in account_name or account_name in alias:
                return mapping.standard_name

        return account_name  # 未匹配则返回原名

    def get_category(self, account_name: str) -> str:
        """获取科目分类"""
        account_name = account_name.strip()
        if account_name in self.mappings:
            return self.mappings[account_name].category

        for alias, mapping in self.mappings.items():
            if alias in account_name or account_name in alias:
                return mapping.category

        return "unknown"


# 全局实例
account_mapping_registry = AccountMappingRegistry()