from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any

@dataclass
class MedicalCode:
    """医疗编码（诊断或手术操作）"""
    code: str           # 编码，如 'S72.001' 或 '86.4x01'
    name: str           # 名称，如 '股骨颈骨折'
    type: str           # 'diagnosis' 或 'operation'
    is_primary: bool = False  # 是否主要诊断/手术

@dataclass
class DRGCode:
    """DRG分组代码"""
    code: str           # 分组代码，如 'IF35'
    name: str           # 分组名称，如 '髋关节置换术'
    weight: float       # 权重/CMI值

@dataclass
class ADRGRule:
    """ADRG（核心诊断相关组）规则"""
    adrg_code: str
    adrg_name: str
    included_codes: List[str]     # 包含的手术/操作编码
    required_codes: List[str]     # 必须包含的编码（缺一不可）
    exclude_codes: List[str]       # 排除编码（若有则不入此组）
    subgroup_of: str = ''         # 所属MDC

@dataclass
class MDCRule:
    """MDC（主要诊断分类）规则"""
    mdc_code: str
    mdc_name: str
    primary_diagnosis_range: List[str]  # 主要诊断编码范围
    adrg_rules: List[ADRGRule] = field(default_factory=list)

@dataclass
class DRGGroup:
    """DRG分组结果"""
    drg_code: DRGCode
    mdc_code: str
    mdc_name: str
    adrg_code: str
    adrg_name: str
    grouping_path: List[str]      # 分组路径说明
    matched_codes: List[MedicalCode] = field(default_factory=list)  # 命中的编码
    reasoning: str = ''            # 分组理由

@dataclass
class GroupingResult:
    """完整分组结果"""
    primary_group: Optional[DRGGroup]
    alternative_groups: List[DRGGroup]  # 相邻可能组
    not_matched_rules: List[str]   # 未满足的规则
    risk_flags: List[str]          # 风险提示

    def to_dict(self) -> Dict[str, Any]:
        return {
            'primary_group': self._group_to_dict(self.primary_group),
            'alternative_groups': [self._group_to_dict(g) for g in self.alternative_groups],
            'not_matched_rules': self.not_matched_rules,
            'risk_flags': self.risk_flags
        }

    def _group_to_dict(self, g: Optional[DRGGroup]) -> Optional[Dict]:
        if g is None: return None
        return {
            'code': g.drg_code.code,
            'name': g.drg_code.name,
            'weight': g.drg_code.weight,
            'mdc': g.mdc_code,
            'mdc_name': g.mdc_name,
            'adrg': g.adrg_code,
            'adrg_name': g.adrg_name,
            'grouping_path': g.grouping_path,
            'matched_codes': [{'code': c.code, 'name': c.name, 'type': c.type} for c in g.matched_codes],
            'reasoning': g.reasoning
        }